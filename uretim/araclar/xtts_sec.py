"""XTTS-v2 hazır konuşmacılarından rol seslerini otomatik seçer ve seslerim.json'u yazar (.venv_xtts).

1) Her konuşmacıyla aynı iki Türkçe test cümlesi üretilir (sabit seed).
2) Whisper large-v3 (tr) ile yazıya dökülür; karakter benzerliği = telaffuz puanı.
3) Cinsiyet: XTTS'in yerleşik konuşmacı gömmelerinin birinci ana bileşeninin işareti (iki küme arasında
   belirgin boşluk var) VE üretilen sesin medyan temel frekansı (kadın >= 165 Hz, erkek <= 155 Hz).
   İki ölçüt çelişirse konuşmacı "belirsiz" sayılır ve aday olmaz.
4) XTTS konuşmacı gömmeleri üretilen Türkçe seslerden çıkarılır; Ahmet ve Emel (edge-tts) için de.
5) Açgözlü maximin: her rol için, gereken cinsiyetten, seçilmişlere + Ahmet/Emel'e en uzak ve
   telaffuzu iyi olan konuşmacı seçilir (puan = en yakın kosinüs uzaklığı - 0,5 x hata oranı).
   Aday havuzu: telaffuz benzerliği en az 0,85 olanlar (yetmezse en iyi yarı).
Çıktı: seslerim.json, cikti/xtts_secim/secim.json (tüm ölçümler)
"""
import asyncio
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xtts_ortak as x  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
CIK = KOK / "cikti" / "xtts_secim"
CUMLELER = ["Kule, Yıldırım bir bir, meydanın yirmi kilometre batısındayım, iniş izni istiyorum.",
            "Anlaşıldı, hedefe angaje oluyorum, iki dakika sonra ateş serbest."]
ROLLER = [  # (anahtar, cinsiyet, açıklama) - seçim sırası
    ("BETTY", "K", "F-16C sesli uyarı (Betty)"),
    ("TANKER", "E", "Tanker"),
    ("JTAC", "E", "JTAC"),
    ("W2", "K", "Kanat adamı 2"),
    ("A2", "K", "Uçuş üyesi 2 (Allied Flight USA/2)"),
    ("W1", "E", "Kanat adamı 1"),
    ("W3", "E", "Kanat adamı 3"),
    ("A1", "E", "Uçuş üyesi 1 (Allied Flight USA/1)"),
    ("A3", "E", "Uçuş üyesi 3 (Allied Flight USA/3)"),
    ("GROUND", "E", "Yer ekibi"),
]


async def edge_ornek(ses, yol):
    import edge_tts
    await edge_tts.Communicate(" ".join(CUMLELER), ses).save(str(yol))


def main():
    CIK.mkdir(parents=True, exist_ok=True)
    xt = x.Xtts()
    wh = x.Whisper()
    olc = {}
    onceki = CIK / "secim.json"
    if onceki.is_file():  # test cümleleri daha önce üretildiyse ölçümleri yeniden kullan
        olc = json.loads(onceki.read_text(encoding="utf-8"))["olcumler"]
    for i, k in enumerate(xt.konusmacilar):
        if k in olc and (CIK / f"{k}.wav").is_file():
            continue
        parcalar, benz = [], []
        for c in CUMLELER:
            w = xt.uret(c, k, seed=1234)
            metin, _ = wh.yaz(w, x.XTTS_SR)
            benz.append(x.benzerlik(c, metin))
            parcalar.append(w)
        tum = np.concatenate(parcalar)
        yol = CIK / f"{k}.wav"
        x.wav_yaz(yol, tum, x.XTTS_SR)
        olc[k] = {"benzerlik": round(float(np.mean(benz)), 3), "f0": round(x.f0_medyan(tum, x.XTTS_SR), 1)}
        print(f"[{i + 1}/{len(xt.konusmacilar)}] {k}: {olc[k]}", flush=True)

    # cinsiyet: yerleşik gömmelerin 1. ana bileşeni + F0 tutarlılığı
    E = np.stack([xt.model.speaker_manager.speakers[k]["speaker_embedding"].squeeze().float().cpu().numpy()
                  for k in xt.konusmacilar])
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    X = E - E.mean(0)
    pc = X @ np.linalg.svd(X, full_matrices=False)[2][0]
    yuksek = [k for k, v in zip(xt.konusmacilar, pc) if v > 0]
    isaret = 1 if np.mean([olc[k]["f0"] for k in yuksek]) > 165 else -1  # kadın kümesinin yönü
    for k, v in zip(xt.konusmacilar, pc):
        kume = "K" if v * isaret > 0 else "E"
        f0 = olc[k]["f0"]
        uyum = (kume == "K" and f0 >= 165) or (kume == "E" and f0 <= 155)
        olc[k].update({"pc1": round(float(v * isaret), 3), "cinsiyet": kume if uyum else "belirsiz"})
    print("belirsiz:", [k for k in xt.konusmacilar if olc[k]["cinsiyet"] == "belirsiz"], flush=True)

    ref = {}
    for ad, ses in (("Ahmet", "tr-TR-AhmetNeural"), ("Emel", "tr-TR-EmelNeural")):
        mp3 = CIK / f"_{ad}.mp3"
        asyncio.run(edge_ornek(ses, mp3))
        import librosa
        y, sr = librosa.load(str(mp3), sr=24000)
        x.wav_yaz(CIK / f"_{ad}.wav", y, sr)
        ref[ad] = xt.gomme(CIK / f"_{ad}.wav")
    emb = {k: xt.gomme(CIK / f"{k}.wav") for k in xt.konusmacilar}

    def uzak(a, b):
        return 1.0 - float(np.dot(a, b))

    iyi = [k for k in xt.konusmacilar if olc[k]["benzerlik"] >= 0.85]
    if len(iyi) < 14:
        iyi = sorted(xt.konusmacilar, key=lambda k: -olc[k]["benzerlik"])[:max(14, len(xt.konusmacilar) // 2)]
    secim, gerekce = {}, {}
    for rol, cins, aciklama in ROLLER:
        adaylar = [k for k in iyi if olc[k]["cinsiyet"] == cins and k not in secim.values()]
        karsi = list(ref.values()) + [emb[s] for s in secim.values()]

        def puan(k):
            return min(uzak(emb[k], r) for r in karsi) - 0.5 * (1 - olc[k]["benzerlik"])
        en = max(adaylar, key=puan)
        secim[rol] = en
        gerekce[rol] = {"konusmaci": en, "aciklama": aciklama, "cinsiyet": cins, **olc[en],
                        "en_yakin_uzaklik": round(min(uzak(emb[en], r) for r in karsi), 3),
                        "ahmet_uzaklik": round(uzak(emb[en], ref["Ahmet"]), 3),
                        "emel_uzaklik": round(uzak(emb[en], ref["Emel"]), 3), "aday_sayisi": len(adaylar)}
        print(f"{rol}: {en} {gerekce[rol]}", flush=True)

    sesler = {
        "_aciklama": "Rol -> ses. tip: rvc (benim.pth) | edge (Microsoft edge-tts) | xtts (XTTS-v2 hazır konuşmacı). "
                     "Ton/pitch değişikliği yok. Betty dışında hepsine telsiz filtresi uygulanır.",
        "PLAYER": {"tip": "rvc", "model": "benim.pth", "telsiz": True},
        "ATC": {"tip": "edge", "ses": "tr-TR-AhmetNeural", "telsiz": True},
        "AWACS": {"tip": "edge", "ses": "tr-TR-EmelNeural", "telsiz": True},
    }
    for rol, cins, aciklama in ROLLER:
        sesler[rol] = {"tip": "xtts", "konusmaci": secim[rol], "cinsiyet": cins, "aciklama": aciklama,
                       "telsiz": rol != "BETTY", "yedek_edge": "tr-TR-EmelNeural" if cins == "K" else "tr-TR-AhmetNeural"}
    (KOK / "seslerim.json").write_text(json.dumps(sesler, ensure_ascii=False, indent=1), encoding="utf-8")
    (CIK / "secim.json").write_text(json.dumps({"olcumler": olc, "secim": gerekce, "havuz": iyi,
                                                "cumleler": CUMLELER}, ensure_ascii=False, indent=1),
                                    encoding="utf-8")
    print("seslerim.json yazıldı")


if __name__ == "__main__":
    main()
