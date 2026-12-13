"""Seviye yükseltmenin anlaşılırlığı bozup bozmadığını ölçer (.venv_xtts): her modun aynı dosyası, yükseltmeden
önce ve sonra Whisper ile yazıya dökülür.

python araclar/anlasilirlik.py <ham> <islenmis> <ornek_sayisi> <cikti.json>
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ucak_ortak as u  # noqa: E402
import xtts_ortak as x  # noqa: E402


def main():
    ham, son, n, cikti = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
    hedef = {(m, r["dcs_yolu"]): r["okunus"] for m, rs in u.tum_satirlar().items() for r in rs}
    dosyalar = sorted(p.relative_to(ham) for p in ham.rglob("*.ogg"))
    ucak = [p for p in dosyalar if (p.parts[0], "/".join(p.parts[2:])) in hedef]
    secim = random.Random(1).sample(ucak or dosyalar, min(n, len(ucak or dosyalar)))
    w, sonuc = x.Whisper(), []
    for p in secim:
        once, sonra = w.dosya_yaz(ham / p), w.dosya_yaz(son / p)
        k = {"dosya": p.as_posix(), "once": once, "sonra": sonra, "ayni": x.benzerlik(once, sonra) if once else None}
        h = hedef.get((p.parts[0], "/".join(p.parts[2:])))
        if h:
            k |= {"hedef": h, "puan_once": x.benzerlik(h, once), "puan_sonra": x.benzerlik(h, sonra)}
        sonuc.append(k)
    cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    a = [k["ayni"] for k in sonuc if k["ayni"] is not None]
    print(f"{len(sonuc)} dosya; önce/sonra aynı (>=0,85): {sum(v >= .85 for v in a)}/{len(a)}")
    if ucak:
        for ad in ("puan_once", "puan_sonra"):
            v = [k[ad] for k in sonuc]
            print(f"{ad}: ortalama {sum(v) / len(v):.3f}, >=0,85: {sum(i >= .85 for i in v)}")


if __name__ == "__main__":
    main()
