"""XTTS-v2 + Whisper ortak yardımcıları (yalnızca .venv_xtts içinde çalışır).

XTTS-v2 modeli Coqui Public Model License (CPML, ticari olmayan) ile lisanslıdır; yalnızca hazır
(yerleşik) konuşmacılar kullanılır, kimsenin sesi klonlanmaz.
"""
import os
import re
import sys
from pathlib import Path

import numpy as np
import torch

os.environ.setdefault("COQUI_TOS_AGREED", "1")  # CPML (ticari olmayan) koşulları README/LICENSE'ta belirtildi
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rol_sozluk import sayi_oku  # noqa: E402

XTTS_SR = 24000
_TR_KUCUK = str.maketrans({"I": "ı", "İ": "i"})


HARF = {"A": "a", "B": "be", "C": "ce", "Ç": "çe", "D": "de", "E": "e", "F": "fe", "G": "ge", "H": "ha",
        "I": "ı", "İ": "i", "J": "je", "K": "ke", "L": "le", "M": "me", "N": "ne", "O": "o", "Ö": "ö", "P": "pe",
        "R": "re", "S": "se", "Ş": "şe", "T": "te", "U": "u", "Ü": "ü", "V": "ve", "Y": "ye", "Z": "ze",
        "Q": "kü", "W": "dabılyu", "X": "iks"}


def _harfle(m, hepsi=False):
    """Whisper'ın harf harf yazdığı kısaltmaları (E-P-P-U, E, P, P, U, EPPU gibi 2-4 büyük harf) Türkçe harf
    adlarına çevirir; hedef metinler kısaltmaları zaten harf adlarıyla yazar."""
    def tek(x):
        harfler = re.findall(r"[A-ZÇĞİÖŞÜ]", x.group())
        return " " + " ".join(HARF.get(h, h.lower()) for h in harfler) + " "
    m = re.sub(r"\b[A-ZÇİÖŞÜ](?:[-.,]\s?[A-ZÇİÖŞÜ]\b)+", tek, m)
    desen = r"\b[A-ZÇİÖŞÜ]{2,5}\b" if hepsi else r"\b[BCÇDFGHJKLMNPRSŞTVYZQWX]{2,4}\b"
    return re.sub(desen, tek, m)


def normalize(metin, hepsi=False):
    """Karşılaştırma için: kısaltmalar harf adıyla, küçük harf (Türkçe), rakamlar yazıyla, noktalama yok.
    hepsi=True: 2-5 harfli tüm büyük harf sözcükleri kısaltma say (GBU -> ge be u)."""
    m = _harfle(metin, hepsi).translate(_TR_KUCUK).lower()
    m = re.sub(r"\d+", lambda x: " " + sayi_oku(x.group()) + " " if len(x.group()) <= 4 else x.group(), m)
    m = m.replace("â", "a").replace("î", "i").replace("û", "u")
    m = re.sub(r"[^\w\s]", " ", m)
    return re.sub(r"\s+", " ", m).strip()


def benzerlik(hedef, duyulan):
    """1 - karakter hata oranı (boşluksuz), 0..1."""
    import jiwer
    h = normalize(hedef).replace(" ", "")
    en = 0.0
    for hepsi in (False, True):
        d = normalize(duyulan, hepsi).replace(" ", "")
        if not h or not d:
            en = max(en, 1.0 if h == d else 0.0)
        else:
            en = max(en, 1.0 - jiwer.cer(h, d))
    return en


# Fonetik anahtar: Whisper'ın özel isimleri farklı yazmasını (Herzliya/Hertzliya, Gudauta/Gudavuta,
# Kutaisi/Kutaysi) affetmek için ötümlü/ötümsüz ve yakın sesleri birleştirir, ğ/h/y gibi zayıf sesleri atar,
# çift harfleri teke indirir.
_FONETIK = str.maketrans({"b": "p", "d": "t", "g": "k", "ğ": "", "c": "ç", "j": "ş", "v": "f", "w": "f",
                          "z": "s", "q": "k", "x": "k", "h": "", "y": "i", "ı": "i", "ü": "u", "ö": "o",
                          "â": "a", "î": "i", "û": "u"})


def fonetik_anahtar(metin, hepsi=False):
    m = normalize(metin, hepsi).replace(" ", "")
    m = m.replace("ts", "s").replace("tz", "s").replace("sh", "ş").replace("ch", "ç").replace("ph", "f")
    m = m.translate(_FONETIK)
    return re.sub(r"(.)\1+", r"\1", m)


def fonetik_benzerlik(hedef, duyulan):
    """Özel isimler (yer, meydan, çağrı adı, silah adı) için bulanık eşleştirme: fonetik anahtarlar
    arasında 1 - karakter hata oranı, 0..1."""
    import jiwer
    h = fonetik_anahtar(hedef)
    en = 0.0
    for hepsi in (False, True):
        d = fonetik_anahtar(duyulan, hepsi)
        if not h or not d:
            en = max(en, 1.0 if h == d else 0.0)
        else:
            en = max(en, 1.0 - jiwer.cer(h, d))
    return en


class Xtts:
    def __init__(self):
        from TTS.api import TTS
        self.tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cuda")
        self.model = self.tts.synthesizer.tts_model
        self.konusmacilar = sorted(self.model.speaker_manager.speakers.keys())

    def uret(self, metin, konusmaci, seed=0, **kw):
        torch.manual_seed(seed)
        np.random.seed(seed)
        sp = self.model.speaker_manager.speakers[konusmaci]
        out = self.model.inference(metin, "tr", sp["gpt_cond_latent"], sp["speaker_embedding"],
                                   **{"enable_text_splitting": False, **kw})
        return np.asarray(out["wav"], dtype=np.float32)

    def gomme(self, wav_yolu):
        """Bir ses dosyasından XTTS konuşmacı gömmesi (512 boyut, birim uzunluk)."""
        _, emb = self.model.get_conditioning_latents(audio_path=[str(wav_yolu)])
        v = emb.squeeze().float().cpu().numpy()
        return v / (np.linalg.norm(v) + 1e-9)


class Whisper:
    """Whisper large-v3 (faster-whisper / CTranslate2, float16, GPU), language="tr"."""

    def __init__(self, model="large-v3"):
        os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), "lib"))  # cuBLAS/cuDNN
        from faster_whisper import WhisperModel
        self.m = WhisperModel(model, device="cuda", compute_type="float16")

    def yaz(self, wav, sr, kelime_zamani=False, ipucu=None):
        """-> (metin, [(kelime, bitiş_sn), ...] | None). ipucu: Whisper initial_prompt (hedef metin)."""
        import librosa
        y = np.asarray(wav, dtype=np.float32)
        if sr != 16000:
            y = librosa.resample(y, orig_sr=sr, target_sr=16000)
        seg, _ = self.m.transcribe(y, language="tr", beam_size=5, word_timestamps=kelime_zamani,
                                   condition_on_previous_text=False, vad_filter=False,
                                   initial_prompt=ipucu)
        seg = list(seg)
        metin = "".join(s.text for s in seg).strip()
        if kelime_zamani:
            return metin, [(w.word, w.end) for s in seg for w in (s.words or [])]
        return metin, None

    def dosya_yaz(self, yol, ipucu=None, bosluk=0.5):
        """Nihai (son işlenmiş) dosyayı yazıya döker; kısa klipler için başa/sona sessizlik eklenir."""
        import librosa
        y, _ = librosa.load(str(yol), sr=16000)
        z = np.zeros(int(bosluk * 16000), np.float32)
        return self.yaz(np.concatenate([z, y, z]), 16000, ipucu=ipucu)[0]


def en_iyi_onek(hedefler, kelimeler, olcut=None):
    """Whisper kelimelerinin hedefe en çok benzeyen önekini bulur (sondaki fazladan sesi atmak için).
    -> (benzerlik, önek metni, önekin bitiş zamanı | None)"""
    en = (-1.0, "", None)
    metin = ""
    for kelime, bitis in kelimeler:
        metin += kelime
        b = max((olcut or benzerlik)(h, metin) for h in hedefler)
        if b > en[0] + 1e-9:
            en = (b, metin.strip(), bitis)
    return en


def f0_medyan(wav, sr):
    import librosa
    y = librosa.resample(np.asarray(wav, dtype=np.float32), orig_sr=sr, target_sr=16000)
    f0, voiced, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000)
    f0 = f0[voiced & ~np.isnan(f0)]
    return float(np.median(f0)) if len(f0) else 0.0


def wav_yaz(yol, wav, sr):
    import soundfile as sf
    sf.write(str(yol), np.asarray(wav, dtype=np.float32), sr)
