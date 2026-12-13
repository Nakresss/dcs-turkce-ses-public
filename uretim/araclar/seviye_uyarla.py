"""yukseklik_azami.py'den sonra çalışır (.venv_xtts): yükseltme bir sesin anlaşılırlığını düşürdüyse o dosyayı
ham hâlinden daha hafif sınırlama ile yeniden işler.

Her ham ses ve işlenmiş hâli Whisper ile yazıya dökülüp hedef metne göre puanlanır (hedef yoksa ham sesin yazısına
göre). Puanı düşenler -22, -26, -30 dB bozulma sınırıyla denenir; ilk geçen kullanılır. Hiçbiri geçmezse en yüksek
puanlı (eşitse en yüksek sesli) deneme kalır. Aynı içerikli dosyalar bir kez ölçülür.

python araclar/seviye_uyarla.py <ham> <islenmis> <seviye.json>
"""
import csv
import hashlib
import json
import os
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yukseklik_azami as ya  # noqa: E402

SINIRLAR = (-22.0, -26.0, -30.0)


def hedefler(kok):
    h = {}
    for f in sorted(kok.rglob("*.csv")):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                t = r.get("okunus") or r.get("okunus_normal") or r.get("metin")
                if r.get("dcs_yolu") and t:
                    h.setdefault(r["dcs_yolu"], t)
    return h


def _is(a):
    return a[0], ya.isle(Path(a[1]), Path(a[2]), a[3])


def main():
    import ucak_ortak as u
    import xtts_ortak as x
    ham, son, olcum_yolu = (Path(p) for p in sys.argv[1:4])
    olcum, metin = json.loads(olcum_yolu.read_text(encoding="utf-8")), hedefler(u.KOK.parent / "satirlar")
    gruplar = {}
    for f in sorted(ham.rglob("*.ogg")):
        ad = f.relative_to(ham).as_posix()
        gruplar.setdefault(hashlib.sha1(f.read_bytes()).hexdigest(), []).append(ad)
    w, durum, bekleyen = x.Whisper(), {}, []
    for i, (k, adlar) in enumerate(gruplar.items(), 1):
        once = w.dosya_yaz(ham / adlar[0])
        h = next((metin[y] for a in adlar if (y := a.split("/Sounds/", 1)[1]) in metin), None) or once
        po, ps = (x.benzerlik(h, t) for t in (once, w.dosya_yaz(son / adlar[0])))
        durum[k] = {"hedef": h, "once": po, "denemeler": [(ps, olcum[adlar[0]]["lufs"], son / adlar[0], olcum[adlar[0]])]}
        if ps < 0.85 and ps < po - 0.1:
            bekleyen.append(k)
        if i % 500 == 0:
            print(f"{i}/{len(gruplar)}  düşen {len(bekleyen)}", flush=True)
    dusen = list(bekleyen)
    with tempfile.TemporaryDirectory(dir=son.parent) as g, ProcessPoolExecutor(max(1, (os.cpu_count() or 4) // 2)) as hv:
        for sinir in SINIRLAR:
            isler = [(k, str(ham / gruplar[k][0]), str(Path(g) / f"{k}{sinir}.ogg"), sinir) for k in bekleyen]
            for k, o in hv.map(_is, isler):
                yol = Path(g) / f"{k}{sinir}.ogg"
                durum[k]["denemeler"].append((x.benzerlik(durum[k]["hedef"], w.dosya_yaz(yol)), o["lufs"], yol, o))
            bekleyen = [k for k in bekleyen
                        if durum[k]["denemeler"][-1][0] < min(0.85, durum[k]["once"] - 0.1)]
            print(f"sınır {sinir}: {len(isler)} dosya denendi, geçemeyen {len(bekleyen)}", flush=True)
        for k in dusen:
            d = durum[k]["denemeler"]
            _, _, yol, o = d[-1] if k not in bekleyen else max(d, key=lambda t: (t[0], t[1]))
            if yol.parent == Path(g):
                for ad in gruplar[k]:
                    shutil.copyfile(yol, son / ad)
                    olcum[ad] = o
    olcum_yolu.write_text(json.dumps(olcum, ensure_ascii=False, indent=0), encoding="utf-8")
    v = [o["lufs"] for o in olcum.values()]
    print(f"{len(gruplar)} benzersiz ses, {len(dusen)} tanesi yeniden işlendi, {len(bekleyen)} geçemedi. "
          f"{len(v)} dosya: LUFS ortalama {sum(v) / len(v):.2f}, en düşük {min(v)}, en yüksek {max(v)}; "
          f"tepe {max(o['tepe'] for o in olcum.values())}; sınırlayıcı {sum(o['sinirlayici'] for o in olcum.values())}")


if __name__ == "__main__":
    main()
