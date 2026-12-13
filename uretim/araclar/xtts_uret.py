"""v0.4: oyuncu dışındaki tüm rol seslerini üretir (.venv_xtts içinde çalışır).

- edge rolleri (Kule=Ahmet, AWACS=Emel): edge-tts -> son işleme.
- xtts rolleri: XTTS-v2 hazır konuşmacı, language="tr". Her dosya Whisper large-v3 (tr) ile yazıya dökülüp
  hedef metinle karşılaştırılır (Whisper'a hedef metin initial_prompt olarak verilir). Özel isimlerde
  (çağrı adı/meydan, silah, hava savunma, alfabe klasörleri) metin benzerliğine ek olarak fonetik bulanık
  eşleştirme (metin ve fonetik benzerliğin ortalaması) kullanılır ve eşik ESIK_OZEL'dir. Geçemeyen metin farklı seed ile yeniden üretilir (en çok 3 deneme);
  satirlar/sade_okunus.csv'de o konuşmacı için sadeleştirilmiş okunuşu varsa onunla 5 deneme daha yapılır. Sondaki fazladan
  ses Whisper kelime zamanlarına göre kırpılır. Tek kelimelik metinler noktalamayla desteklenir ("Bir.").
  Hiçbir metin başka bir konuşmacıya düşmez: yine geçemeyen metinde aynı konuşmacının en yüksek puanlı
  denemesi kullanılır ve kayda "dusuk_puan" olarak geçer.
- Son işleme: telsiz filtresi (Betty hariç), -11 LUFS, tepe <= -1 dBTP; hedefin 1,5 dB'den fazla altında
  kalan kısa kliplerde sınırlayıcıdan önce hafif kompresör; süre orijinalin 1,5 katını aşarsa perde
  değişmeden atempo (en çok 1,35).
Çıktı: cikti/_onbellek_v04/<anahtar>.ogg ve _olcum.json (kaldığı yerden devam eder).
"""
import argparse
import asyncio
import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v04_ortak as o  # noqa: E402
import dcs_tr_ses as d  # noqa: E402

ESIK = 0.85
ESIK_OZEL = 0.75  # özel isimler, fonetik eşleştirmeyle
DENEME = 3  # okunuş başına en çok deneme (ilk üretim dahil)
OZEL_KLASORLER = {"Callsign", "Weapon", "AirDefence", "Alphabet"}
SADE_CSV = o.KOK.parent / "satirlar" / "sade_okunus.csv"
# Acil (stres) tonu: daha yüksek temperature, biraz daha hızlı tempo; birkaç geçen deneme arasından en enerjik
ACIL_XTTS = {"temperature": 0.9, "speed": 1.1}
ACIL_EDGE_HIZ = "+15%"
ACIL_ADAY = 2
KUYRUK = 24  # XTTS'in işçilerin önüne geçebileceği en çok deneme sayısı
ENERJI_OLCULERI = ("rms_db", "f0_std_yarim_ton", "hece_hizi", "b")


def enerji_olc(wav, metin, sure_sn):
    """Ham XTTS çıktısında enerji ölçüleri: RMS (dBFS, sesli bölüm), perde değişkenliği (yarım ton std),
    tempo (hece/sn, nihai süreye göre). Yükseklik son işlemde eşitlendiği için RMS ham sesten ölçülür."""
    import numpy as np
    import librosa
    import xtts_ortak as x
    y = np.asarray(wav, dtype=np.float32)
    kare = y[np.abs(y) > 0.02] ** 2
    rms_db = float(10 * np.log10(kare.mean() + 1e-12)) if len(kare) else -99.0
    y16 = librosa.resample(y, orig_sr=x.XTTS_SR, target_sr=16000)
    f0, voiced, _ = librosa.pyin(y16, fmin=60, fmax=500, sr=16000)
    f0 = f0[voiced & ~np.isnan(f0)]
    f0_std = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 3 else 0.0
    hece = len(re.findall(r"[aeıioöuüâîû]", x.normalize(metin)))
    return {"rms_db": round(rms_db, 2), "f0_std_yarim_ton": round(f0_std, 2),
            "hece_hizi": round(hece / max(sure_sn, 0.1), 2)}


def en_enerjik(adaylar):
    """Her ölçüde (RMS, perde değişkenliği, tempo) adaylar sıralanır; sıra toplamı en yüksek olan seçilir,
    eşitlikte kalite puanı yüksek olan."""
    toplam = [0] * len(adaylar)
    for olcu in ("rms_db", "f0_std_yarim_ton", "hece_hizi"):
        for r, i in enumerate(sorted(range(len(adaylar)), key=lambda i: adaylar[i][olcu])):
            toplam[i] += r
    return adaylar[max(range(len(adaylar)), key=lambda i: (toplam[i], adaylar[i]["b"]))]
LUFS, TAVAN = -11.0, -1.3
ESKI_ING = o.KOK / "cikti" / "_onbellek" / "_ing"


def dcs_sure_tahmini(ingilizce):
    """phrase.lua getTextDuration'ın Python karşılığı (toplu_uret ile aynı)."""
    rakam = {"0": "ZERO", "1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR", "5": "FIVE",
             "6": "SIX", "7": "SEVEN", "8": "EIGHT", "9": "NINE"}
    t = re.sub(r"<[^>]*>|\(.*?\)", "", ingilizce).upper()
    s = 0.0
    for c in t:
        if c in "AEIOUY&+":
            s += 0.28
        elif c in "-;,.":
            s += 0.13
        elif c == "\n":
            s += 0.26
        elif c in rakam:
            s += sum(0.28 for x in rakam[c] if x in "AEIOUY")
    return s


def sure(yol):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(yol)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def tepe_olc(yol):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-stream_loop", "19", "-i", str(yol), "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    tp = re.findall(r"Peak:\s*(-?[\d.]+|-inf) dBFS", r.stderr)
    lu = re.findall(r"^\s*I:\s*(-?[\d.]+) LUFS", r.stderr, re.M)
    return float(tp[-1]), float(lu[-1])


async def edge(metin, ses, yol, hiz="+5%"):
    import edge_tts
    for i in range(4):
        try:
            await edge_tts.Communicate(metin, ses, rate=hiz).save(str(yol))
            if Path(yol).stat().st_size > 0:
                return
        except Exception as e:  # ağ hatasında yeniden dene, 4. denemede yükselt
            if i == 3:
                raise RuntimeError(f"edge-tts başarısız: {metin!r}: {e}") from e
        await asyncio.sleep(2 * (i + 1))


def orijinal_sure(ingilizceler, gecici):
    ing = max(ingilizceler, key=len)
    yol = ESKI_ING / f"{hashlib.sha1(ing.encode()).hexdigest()[:16]}.mp3"
    if not yol.is_file():
        yol.parent.mkdir(parents=True, exist_ok=True)
        asyncio.run(edge(ing, "en-US-GuyNeural", yol, "+0%"))
    return max(max(dcs_sure_tahmini(x) for x in ingilizceler), sure(yol) * 0.85, 0.45)


def sade_okunuslar():
    import csv
    if not SADE_CSV.is_file():
        return {}
    with open(SADE_CSV, encoding="utf-8-sig", newline="") as f:
        return {(r["ses"].strip(), r["okunus"].strip()): r["sade"].strip()
                for r in csv.DictReader(f, delimiter=";") if r.get("sade")}


def puan(ozel, hedef, duyulan):
    """Kalite puanı. Özel isimde metin ve fonetik benzerliğin ortalaması: yalnız fonetik anahtar kısa adlarda
    fazla bağışlayıcı (Ayışığı ~ "Ayşe"), yalnız metin ise yazım farkını cezalandırır."""
    import xtts_ortak as x
    b = x.benzerlik(hedef, duyulan)
    return max(b, (b + x.fonetik_benzerlik(hedef, duyulan)) / 2) if ozel else b


def sonislem(src, hedef, telsiz, orijinal):
    ara = hedef.with_name(hedef.stem + "_son.ogg")
    tempo, tavan, komp = 1.0, TAVAN, False
    for _ in range(5):
        d.son_isleme(src, ara, telsiz, 0.0, LUFS, tempo=tempo, tavan_db=tavan, kompresor=komp)
        s = sure(ara)
        tp, lu = tepe_olc(ara)
        if s > 1.5 * orijinal and tempo < 1.35:
            tempo = min(1.35, tempo * s / (1.5 * orijinal))
            continue
        if tp > -1.0:
            tavan -= 0.5
            continue
        if lu < LUFS - 1.5 and not komp:  # kısa klip sınırlayıcıda kısık kaldı: kompresörle yeniden
            komp = True
            continue
        break
    shutil.move(str(ara), hedef)
    return {"sure": round(s, 3), "orijinal_tahmin": round(orijinal, 3), "oran": round(s / orijinal, 2),
            "tempo": round(tempo, 3), "lufs": lu, "tepe_dbtp": tp, "kompresor": komp}


def metin_varyanti(metin, i, acil=False):
    """Metni noktalamayla destekler; tek kelimede sonraki denemelerde noktalamayı çeşitlendirir.
    Acil metinde ünlem korunur."""
    m = metin.strip()
    if acil and m.endswith("!"):
        return m
    if len(m.split()) == 1:
        kok = m.rstrip(".!?,")
        return kok + [".", "!", "..."][i % 3]
    return m if re.search(r"[.!?]$", m) else m.rstrip(",;:") + "."


class Hat:
    """Paralel üretim hattı: XTTS ana iş parçacığında (GPU) üretir; Whisper ayrı süreçte (GPU), ffmpeg
    işlemci çekirdeği sayısı kadar işçide çalışır.

    Deneme akışı: XTTS -> ham .wav (diske) -> Whisper kelime zamanları -> kırpılmış adaylar -> ffmpeg (paralel)
    -> Whisper puanı (nihai dosyada) -> geçtiyse önbelleğe, geçmediyse sıradaki deneme için XTTS'e geri.
    Her denemenin sonucu _ara/<anahtar>.json'a yazılır; kesilen üretim aynı denemeden sürer."""

    def __init__(self, a, isler, olcum, olcum_yol, ara, sade):
        self.a, self.isler, self.olcum, self.olcum_yol, self.ara, self.sade = a, isler, olcum, olcum_yol, ara, sade
        self.kosul = threading.Condition()
        self.durum, self.geri, self.ucusta, self.biten, self.hata = {}, deque(), 0, 0, None
        self.wq = queue.Queue()
        self.cpu = ThreadPoolExecutor(os.cpu_count() or 4)

    # ------------------------------------------------------------ yardımcılar
    def korumali(self, f, *args):
        """İşçide çıkan ilk hata saklanır, ana iş parçacığı yükseltir."""
        try:
            f(*args)
        except BaseException as e:  # noqa: BLE001 - ana iş parçacığında yeniden yükseltilir
            with self.kosul:
                self.hata = self.hata or e
                self.kosul.notify_all()

    def json_yaz(self, yol, veri):
        g = yol.with_suffix(".tmp")
        g.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(g, yol)

    def plan(self, k):
        it = self.isler[k]
        sd = self.sade.get((it["ses"], it["okunus"]))
        if sd:  # asıl okunuşu daha önce geçememiş: sade_ara'nın yazımı seçtiği seed'ler (3000, 3001), sonra yenileri
            return [(sd, ([3000, 3001] + [2000 + i for i in range(self.a.deneme)])[i], i) for i in range(self.a.deneme)]
        return [(it["okunus"], 1000 + i, i) for i in range(self.a.deneme)]

    def hedefler(self, k):
        it = self.isler[k]
        sd = self.sade.get((it["ses"], it["okunus"]))
        # fonetik terimler İngilizce de yazılabilir
        return [it["okunus"]] + sorted(it["ingilizce"]) + ([sd] if sd else [])

    def olcut(self, k):
        ozel = self.isler[k]["ozel"]
        return lambda h, duyulan: puan(ozel, h, duyulan)

    # ------------------------------------------------------------ aynı metin + aynı konuşmacı bir kez
    def grupla(self, eksik):
        """XTTS'e aynen aynı metinle gidecek satırlar (ör. "sıfır," ve "sıfır.") bir kez üretilir. Temsilci, özgün
        süresi en kısa olan satırdır (1,5 kat sınırı hepsinde sağlansın)."""
        def g(k):
            it = self.isler[k]
            acil = it["tanim"].get("ton") == "acil"
            m = metin_varyanti(it["okunus"], 0, acil) if it["tanim"]["tip"] == "xtts" else it["okunus"]
            return json.dumps([it["tanim"], m, it["ozel"]], sort_keys=True, ensure_ascii=False)
        eksikler, hazir, gruplar = set(eksik), {}, {}
        for k in self.isler:
            if k not in eksikler and k in self.olcum and not self.olcum[k].get("dusuk_puan"):
                hazir.setdefault(g(k), k)
        for k in eksik:
            gruplar.setdefault(g(k), []).append(k)
        out = []
        for ad, ks in gruplar.items():
            h = hazir.get(ad)
            kalan = []
            for k in ks:
                if h and self.olcum[h]["sure"] <= 1.5 * self.isler[k]["orijinal"]:
                    self.kopyala(h, k)
                else:
                    kalan.append(k)
            if kalan:
                kalan.sort(key=lambda k: self.isler[k]["orijinal"])
                self.isler[kalan[0]]["kopyalar"] = kalan[1:]
                self.isler[kalan[0]]["ingilizce"] = set().union(*(self.isler[k]["ingilizce"] for k in kalan))
                out.append(kalan[0])
        return out

    def kopyala(self, kaynak, k):
        it = self.isler[k]
        shutil.copyfile(o.ONBELLEK / f"{kaynak}.ogg", o.ONBELLEK / f"{k}.ogg")
        self.olcum[k] = {**self.olcum[kaynak], "ses": it["ses"], "okunus": it["okunus"],
                         "ingilizce": sorted(it["ingilizce"]), "orijinal_tahmin": round(it["orijinal"], 3),
                         "oran": round(self.olcum[kaynak]["sure"] / it["orijinal"], 2), "kopya": kaynak}

    # ------------------------------------------------------------ ana akış
    def calistir(self, eksik):
        yeni = self.grupla(eksik)
        print(f"aynı metin ve konuşmacı birleştirildi: {len(yeni)} üretim", flush=True)
        xtts = [k for k in yeni if self.isler[k]["tanim"]["tip"] == "xtts"]
        self.toplam, self.bas = len(yeni), time.time()
        try:
            for f in [self.cpu.submit(self.korumali, self.edge_uret, k) for k in yeni if k not in set(xtts)]:
                f.result()
            if xtts and not self.hata:
                self.xtts_calistir(xtts)
            if self.hata:
                raise self.hata
        finally:
            self.cpu.shutdown(wait=True, cancel_futures=True)
            self.json_yaz(self.olcum_yol, self.olcum)

    def xtts_calistir(self, ks):
        import xtts_ortak as x
        self.x = x
        xt = x.Xtts()
        self.wh = x.WhisperSureci()
        isci = threading.Thread(target=self.whisper_dongu, daemon=True)
        isci.start()
        bekleyen = deque()
        for k in ks:
            yol = self.ara / f"{k}.json"
            d_ = json.loads(yol.read_text(encoding="utf-8")) if yol.is_file() else {"denemeler": [], "gecenler": []}
            self.durum[k] = d_
            bekleyen.append(k)
        while True:
            with self.kosul:
                self.kosul.wait_for(lambda: self.hata or self.geri or (bekleyen and self.ucusta < KUYRUK)
                                    or (not bekleyen and not self.ucusta))
                if self.hata or not (self.geri or bekleyen):
                    break
                k = self.geri.popleft() if self.geri else bekleyen.popleft()
                self.ucusta += 1
            d_ = self.durum[k]
            if self.bitti_mi(k):  # önceki çalıştırmada son denemesi puanlanmış
                self.cpu.submit(self.korumali, self.tamamla, k)
                continue
            n = len(d_["denemeler"])
            okunus, seed, i = self.plan(k)[n]
            it = self.isler[k]
            acil = it["tanim"].get("ton") == "acil"
            metin = metin_varyanti(okunus, i, acil)
            ham = self.ara / f"{k}_{n}.wav"
            if not ham.is_file():
                w = xt.uret(metin, it["tanim"]["konusmaci"], seed=seed, enable_text_splitting=len(metin) > 180,
                            **(ACIL_XTTS if acil else {}))
                g = ham.with_name(ham.stem + "_yazilan.wav")
                x.wav_yaz(g, w, x.XTTS_SR)
                os.replace(g, ham)
            self.wq.put((self.ham_dinle, (k, n, seed, metin, ham)))
        self.wq.put(None)
        isci.join()
        self.wh.kapat()

    def whisper_dongu(self):
        while (is_ := self.wq.get()) is not None:
            self.korumali(is_[0], *is_[1])

    def ham_dinle(self, k, n, seed, metin, ham):
        import numpy as np
        import soundfile as sf
        x, it = self.x, self.isler[k]
        w, _ = sf.read(ham, dtype="float32")
        sn = len(w) / x.XTTS_SR
        if sn > 4 * it["orijinal"] + 4:  # kontrolden çıkmış üretim
            self.deneme_bitti(k, n, {"seed": seed, "metin": metin, "benzerlik": 0.0, "not": "aşırı uzun"}, None, [])
            return
        _, kelimeler = self.wh.yaz(w, x.XTTS_SR, kelime_zamani=True, ipucu=it["okunus"].rstrip(".,!?"))
        _, _, son = x.en_iyi_onek(self.hedefler(k), kelimeler, self.olcut(k))
        adaylar = [w[: int((son + pay) * x.XTTS_SR)] for pay in (0.08, 0.2)  # sondaki fazladan ses kırpılmış hâller
                   if son is not None and son + pay < sn]
        adaylar.append(w)  # kırpılmamış hâl (kısa sözcüklerde Whisper'ın bitiş zamanı erken olabilir)
        bas = np.zeros(int(0.05 * x.XTTS_SR), np.float32)
        adaylar = [np.concatenate([bas, y]) for y in adaylar]
        self.cpu.submit(self.korumali, self.aday_isle, k, n, seed, metin, adaylar, 0, None)

    def aday_isle(self, k, n, seed, metin, adaylar, j, en):
        """ffmpeg işçisi: j. adayı son işlemden geçirir. Sıradaki aday yalnızca bu tam puan almazsa işlenir
        (hepsini baştan işlemek ffmpeg yükünü 2,5 katına çıkarıp XTTS'i yavaşlatıyordu)."""
        wav = self.ara / f"{k}_{n}_{j}.wav"
        self.x.wav_yaz(wav, adaylar[j], self.x.XTTS_SR)
        ogg = wav.with_suffix(".ogg")
        meta = sonislem(wav, ogg, self.isler[k]["tanim"]["telsiz"], self.isler[k]["orijinal"])
        self.wq.put((self.aday_puanla, (k, n, seed, metin, adaylar, j, en, ogg.name, meta)))

    def aday_puanla(self, k, n, seed, metin, adaylar, j, en, dosya, meta):
        """Puan, son işlemden geçmiş NİHAİ dosyada ölçülür; eşitlikte kırpılmış hâl (önce gelen) kalır."""
        olcut = self.olcut(k)
        duyulan = self.wh.dosya_yaz(self.ara / dosya, ipucu=self.isler[k]["okunus"].rstrip(".,!?"))
        b = max(olcut(h, duyulan) for h in self.hedefler(k))
        if en is None or b > en["b"] + 1e-9:
            en = {"b": b, "dosya": dosya, "metin": metin, "meta": meta, "duyulan": duyulan, "j": j}
        if en["b"] < 1.0 - 1e-9 and j + 1 < len(adaylar):
            self.cpu.submit(self.korumali, self.aday_isle, k, n, seed, metin, adaylar, j + 1, en)
            return
        kayit = {"seed": seed, "metin": metin, "duyulan": en["duyulan"], "benzerlik": round(en["b"], 3),
                 "kirpildi": en["j"] < len(adaylar) - 1}
        self.deneme_bitti(k, n, kayit, {a: en[a] for a in ("b", "dosya", "metin", "meta")}, adaylar[en["j"]])

    def deneme_bitti(self, k, n, kayit, aday, ham_sec):
        it, d_ = self.isler[k], self.durum[k]
        d_["denemeler"].append(kayit)
        if aday:
            if "en_iyi" not in d_ or aday["b"] > d_["en_iyi"]["b"]:
                d_["en_iyi"] = aday
            if aday["b"] >= self.esik(k) and it["tanim"].get("ton") == "acil":
                d_["gecenler"].append({**aday, "b": round(aday["b"], 3),
                                       **enerji_olc(ham_sec, it["okunus"], aday["meta"]["sure"])})
        self.json_yaz(self.ara / f"{k}.json", d_)
        tut = {x_["dosya"] for x_ in [d_.get("en_iyi", {"dosya": ""}), *d_["gecenler"]]}
        for f in self.ara.glob(f"{k}_{n}*"):
            if f.name not in tut:
                f.unlink()
        if self.bitti_mi(k):
            self.tamamla(k)
        else:
            with self.kosul:
                self.ucusta -= 1
                self.geri.append(k)
                self.kosul.notify_all()

    def esik(self, k):
        return ESIK_OZEL if self.isler[k]["ozel"] else ESIK

    def bitti_mi(self, k):
        d_ = self.durum[k]
        if len(d_["denemeler"]) >= self.a.deneme:
            return True
        if self.isler[k]["tanim"].get("ton") == "acil":  # acil: geçen denemeler arasından en enerjik olanı seçilir
            return len(d_["gecenler"]) >= ACIL_ADAY
        return "en_iyi" in d_ and d_["en_iyi"]["b"] >= self.esik(k)

    def tamamla(self, k):
        it, d_, t = self.isler[k], self.durum[k], self.isler[k]["tanim"]
        if "en_iyi" not in d_:
            raise RuntimeError(f"{it['ses']}: {it['okunus']!r} için hiçbir deneme kullanılabilir değil")
        sec, enerji = d_["en_iyi"], None
        if d_["gecenler"]:
            sec = en_enerjik(d_["gecenler"])
            enerji = {"aday_sayisi": len(d_["gecenler"]), "secilen": {x: sec[x] for x in ENERJI_OLCULERI},
                      "adaylar": [{x: g[x] for x in ENERJI_OLCULERI} for g in d_["gecenler"]]}
        kayit = {"ses": it["ses"], "okunus": it["okunus"], "ingilizce": sorted(it["ingilizce"]),
                 "denemeler": d_["denemeler"], "kaynak": f"xtts:{t['konusmaci']}", "benzerlik": round(sec["b"], 3),
                 "esik": self.esik(k), "ozel_isim": it["ozel"], "kullanilan_metin": sec["metin"],
                 "deneme_sayisi": len(d_["denemeler"]), "yeniden_uretildi": len(d_["denemeler"]) > 1, "yedek": False,
                 "nihai_dosyada_olculdu": True, "dusuk_puan": sec["b"] < self.esik(k),
                 "acil": t.get("ton") == "acil", **sec["meta"]}
        if enerji:
            kayit["enerji"] = enerji
        self.kaydet(k, kayit, self.ara / sec["dosya"])
        with self.kosul:
            self.ucusta -= 1
            self.kosul.notify_all()

    def edge_uret(self, k):
        it, t = self.isler[k], self.isler[k]["tanim"]
        mp3 = self.ara / f"{k}_edge.mp3"
        # acil mesaj (Kule/AWACS): yalnız edge-tts hızı hafifçe artar, ses aynı
        asyncio.run(edge(it["okunus"], t["ses"], mp3, ACIL_EDGE_HIZ if t.get("ton") == "acil" else "+5%"))
        ogg = self.ara / f"{k}_edge.ogg"
        self.kaydet(k, {"ses": it["ses"], "okunus": it["okunus"], "ingilizce": sorted(it["ingilizce"]),
                        "kaynak": t["ses"], **sonislem(mp3, ogg, t["telsiz"], it["orijinal"])}, ogg)

    def kaydet(self, k, kayit, dosya):
        with self.kosul:
            if "onceki" in self.olcum.get(k, {}):
                kayit["onceki"] = self.olcum[k]["onceki"]
            # önce ölçüm, sonra ses: kesilirse .ogg'si olmayan kayıt yeniden üretilir, kayıtsız .ogg kalmaz
            self.olcum[k] = kayit
            for c in self.isler[k].get("kopyalar", []):
                self.olcum[c] = None
            self.json_yaz(self.olcum_yol, {a_: b_ for a_, b_ in self.olcum.items() if b_ is not None})
            shutil.move(str(dosya), o.ONBELLEK / f"{k}.ogg")
            for c in self.isler[k].get("kopyalar", []):
                self.kopyala(k, c)
            for f in self.ara.glob(f"{k}*"):
                f.unlink()
            self.biten += 1
            if self.biten % 25 == 0 or self.biten == self.toplam:
                g = time.time() - self.bas
                print(f"   {self.biten}/{self.toplam}  kalan ~{g / self.biten * (self.toplam - self.biten) / 60:.0f} dk",
                      flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--rol", action="append", help="yalnızca bu ses anahtarları (ör. BETTY)")
    p.add_argument("--sinir", type=int, default=0, help="test için rol başına en çok N metin")
    p.add_argument("--deneme", type=int, default=DENEME, help="okunuş başına deneme sayısı (varsayılan 3)")
    p.add_argument("--anahtarlar", help="yalnızca bu dosyadaki (satır başına bir) önbellek anahtarlarını "
                                        "yeniden üret")
    p.add_argument("--yeniden", choices=["yedek", "dusuk"],
                   help="yedek: eski sürümde başka sese düşmüş metinleri; dusuk: düşük puanlı metinleri "
                        "yeniden üret")
    p.add_argument("--ucak", action="store_true", help="v1.0 rolleri yerine uçak modları (ucak_ortak.py)")
    a = p.parse_args()
    if a.ucak:
        import ucak_ortak
        globals()["o"] = ucak_ortak
    cfg = json.loads((o.KOK / "config.json").read_text(encoding="utf-8"))
    os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ["PATH"]
    sesler = o.sesler()
    o.ONBELLEK.mkdir(parents=True, exist_ok=True)
    gecici = o.ONBELLEK / "_ara"  # yarım kalan denemeler; silinmez, sonraki çalıştırma buradan sürer
    gecici.mkdir(exist_ok=True)
    olcum_yol = o.ONBELLEK / "_olcum.json"
    olcum = json.loads(olcum_yol.read_text(encoding="utf-8")) if olcum_yol.is_file() else {}

    # benzersiz (ses, metin) işleri
    isler = {}
    for mod, rs in o.tum_satirlar().items():
        for r in rs:
            if r["ses"] == "PLAYER" or (a.rol and r["ses"] not in a.rol):
                continue
            tanim = o.ses_tanimi(sesler, r)
            k = o.anahtar(tanim, r["okunus"])
            i = isler.setdefault(k, {"ses": r["ses"], "tanim": tanim, "okunus": r["okunus"], "ingilizce": set(),
                                     "ozel": False})
            i["ingilizce"].add(r["ingilizce"])
            i["ozel"] |= r["dcs_yolu"].split("/")[-2] in OZEL_KLASORLER
    if a.sinir:
        say = {}
        isler = {k: v for k, v in isler.items() if (say.__setitem__(v["ses"], say.get(v["ses"], 0) + 1)
                                                    or say[v["ses"]] <= a.sinir)}
    sade = sade_okunuslar()
    if a.yeniden:
        eski = o.ONBELLEK / f"_eski_{a.yeniden}"
        eski.mkdir(exist_ok=True)
        for k in isler:
            v = olcum.get(k, {})
            if (v.get("yedek") if a.yeniden == "yedek"
                    else v.get("dusuk_puan")):
                if (o.ONBELLEK / f"{k}.ogg").is_file():
                    shutil.move(str(o.ONBELLEK / f"{k}.ogg"), eski / f"{k}.ogg")
                olcum[k].setdefault("onceki", {x: v.get(x) for x in ("kaynak", "benzerlik", "deneme_sayisi")})
    if a.anahtarlar:
        eski = o.ONBELLEK / "_eski_anahtar"
        eski.mkdir(exist_ok=True)
        for k in Path(a.anahtarlar).read_text(encoding="utf-8").split():
            if k not in isler:
                raise SystemExit(f"bilinmeyen anahtar: {k}")
            if (o.ONBELLEK / f"{k}.ogg").is_file():
                shutil.move(str(o.ONBELLEK / f"{k}.ogg"), eski / f"{k}.ogg")
            v = olcum.get(k, {})
            olcum.setdefault(k, {}).setdefault("onceki", {x: v.get(x) for x in ("kaynak", "benzerlik", "deneme_sayisi")})
    eksik = [k for k in isler if not (o.ONBELLEK / f"{k}.ogg").is_file()]
    print(f"{len(isler)} benzersiz metin; üretilecek {len(eksik)}", flush=True)
    eksik.sort(key=lambda k: (isler[k]["tanim"]["tip"], isler[k]["ses"]))

    # özgün sürelerin referans seslerini önceden ve paralel indir (önbellekte olanlar atlanır)
    with ThreadPoolExecutor(8) as havuz:
        list(havuz.map(lambda k: orijinal_sure(isler[k]["ingilizce"], gecici),
                       {max(isler[k]["ingilizce"], key=len): k for k in eksik}.values()))
    print("süre referansları hazır", flush=True)
    for k in eksik:
        isler[k]["orijinal"] = orijinal_sure(isler[k]["ingilizce"], gecici)
    hat = Hat(a, isler, olcum, olcum_yol, gecici, sade)
    hat.calistir(eksik)
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
