"""Yükseltmeden sonra Whisper puanı düşen sesleri düzeltir (.venv_xtts). Başka dosyaya dokunmaz.

Düşen ses (işlenmiş puan < 0,85 ve ham puandan 0,1'den fazla düşük) ham hâlinden, kompresör ve faz döndürme
olmadan, yalnızca kazanç + sınırlayıcı ile yeniden işlenir. Hedef -8, -9, -10 LUFS'a adım adım indirilir; puan ham
puana dönen ilk adım kullanılır. Hiçbiri dönmezse ham (yükseltilmemiş) dosya aynen konur.
Puanlar <puan.json>'a ve her düzeltme dosyasına yazılır; kesilirse kaldığı yerden sürer.

python araclar/anlasilir_duzelt.py <ham> <islenmis> <seviye.json> <puan.json>
"""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yukseklik_azami as ya  # noqa: E402

HEDEFLER = (-8.0, -9.0, -10.0)


def hafif(kaynak, hedef, hedef_lufs):
    """Yalnızca kazanç + sınırlayıcı. -> ölçüm sözlüğü"""
    x, sr = sf.read(kaynak, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    once, tavan = ya.lufs(x, sr), ya.TAVAN - 0.1
    for _ in range(8):
        kazanc = hedef_lufs - once
        for _ in range(4):  # sınırlayıcının aldığı seviyeyi telafi et
            y = ya.sinirla(x * 10 ** (kazanc / 20), sr, 10 ** (tavan / 20))
            kazanc += min(hedef_lufs - ya.lufs(y, sr), 3.0)
        sf.write(hedef, y, sr, format="OGG", subtype="VORBIS", compression_level=0.3)
        z, _ = sf.read(hedef, dtype="float64")
        tp = float(ya.db(ya.tepe_zarfi(z).max()))
        if tp <= ya.TAVAN:
            break
        tavan -= tp - ya.TAVAN + 0.05
    else:
        raise RuntimeError(f"{kaynak}: tepe {tp:.2f} dBTP")
    return {"once": round(once, 2), "lufs": round(ya.lufs(z, sr), 2), "tepe": round(tp, 2),
            "bozulma": round(ya.bozulma(x, y, sr), 1), "sinirlayici": True, "sure": round(len(z) / sr, 2),
            "duzeltme": f"{hedef_lufs:g} LUFS"}


def ham_olcum(yol):
    x, sr = sf.read(yol, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    lu = round(ya.lufs(x, sr), 2)
    return {"once": lu, "lufs": lu, "tepe": round(float(ya.db(ya.tepe_zarfi(x).max())), 2), "bozulma": -99.0,
            "sinirlayici": False, "sure": round(len(x) / sr, 2), "duzeltme": "ham"}


def kaydet(yol, veri):
    g = yol.with_suffix(".tmp")
    g.write_text(json.dumps(veri, ensure_ascii=False, indent=0), encoding="utf-8")
    os.replace(g, yol)


def main():
    import seviye_uyarla as su
    import ucak_ortak as u
    import xtts_ortak as x
    ham, son, olcum_yolu, puan_yolu = (Path(p) for p in sys.argv[1:5])
    olcum, metin = json.loads(olcum_yolu.read_text(encoding="utf-8")), su.hedefler(u.KOK.parent / "satirlar")
    puan = json.loads(puan_yolu.read_text(encoding="utf-8")) if puan_yolu.is_file() else {}
    gruplar = {}
    for f in sorted(ham.rglob("*.ogg")):
        gruplar.setdefault(hashlib.sha1(f.read_bytes()).hexdigest(), []).append(f.relative_to(ham).as_posix())
    w = x.Whisper()
    gecici = puan_yolu.with_suffix(".aday.ogg")
    for i, (k, adlar) in enumerate(gruplar.items(), 1):
        if k in puan:
            continue
        h = next((metin[y] for a in adlar if (y := a.split("/Sounds/", 1)[1]) in metin), None)
        p = puan[k] = {"dosya": adlar[0], "hedef": h}
        duyulan = w.dosya_yaz(son / adlar[0])
        ps = x.benzerlik(h, duyulan) if h else 0.0
        if ps < 0.85:  # ham puan yalnızca gerektiğinde ölçülür
            ilk = w.dosya_yaz(ham / adlar[0])
            h = h or ilk
            po, ps = x.benzerlik(h, ilk), x.benzerlik(h, duyulan)
            p |= {"ham_puan": round(po, 3), "ham_duyulan": ilk}
            if ps < po - 0.1:
                p["duzeltildi"] = "ham"
                for lu in HEDEFLER:
                    if lu <= ya.lufs(*_oku(ham / adlar[0])) + 0.5:
                        break
                    o = hafif(ham / adlar[0], gecici, lu)
                    py = x.benzerlik(h, w.dosya_yaz(gecici))
                    if py >= po - 1e-6:
                        p |= {"duzeltildi": o["duzeltme"], "son_puan": round(py, 3)}
                        break
                kaynak = gecici if p["duzeltildi"] != "ham" else ham / adlar[0]
                if p["duzeltildi"] == "ham":
                    o, p["son_puan"] = ham_olcum(kaynak), p["ham_puan"]
                for ad in adlar:
                    shutil.copyfile(kaynak, son / ad)
                    olcum[ad] = o
                kaydet(olcum_yolu, olcum)
        p |= {"islenmis_puan": round(ps, 3), "duyulan": duyulan, "adlar": adlar if "duzeltildi" in p else len(adlar)}
        if i % 100 == 0 or "duzeltildi" in p:
            kaydet(puan_yolu, puan)
        if i % 500 == 0:
            print(f"{i}/{len(gruplar)}  düzeltilen {sum('duzeltildi' in q for q in puan.values())}", flush=True)
    kaydet(puan_yolu, puan)
    gecici.unlink(missing_ok=True)
    d = [q for q in puan.values() if "duzeltildi" in q]
    say = {}
    for q in d:
        say[q["duzeltildi"]] = say.get(q["duzeltildi"], 0) + 1
    v = np.array([o["lufs"] for o in olcum.values()])
    print(f"{len(gruplar)} benzersiz ses, düzeltilen {len(d)} ({sum(len(q['adlar']) for q in d)} dosya) {say}; "
          f"LUFS ortalama {v.mean():.2f}, en düşük {v.min()}, en yüksek {v.max()}; "
          f"tepe {max(o['tepe'] for o in olcum.values())}")


def _oku(yol):
    x, sr = sf.read(yol, dtype="float64", always_2d=True)
    return x.mean(axis=1), sr


if __name__ == "__main__":
    main()
