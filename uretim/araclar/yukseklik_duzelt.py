"""v0.4 önbelleğinde hedef yüksekliğin (-11 LUFS) 1,5 dB'den fazla altında kalan kısa klipleri düzeltir.

Telsiz filtresi ve kırpma yeniden uygulanmaz; yalnızca sınırlayıcıdan önce hafif kompresör + kazanç +
sınırlayıcı (tepe <= -1 dBTP). Yeniden üretilmiş (kompresörü zaten açık) dosyalara dokunmaz.
Kullanım (.venv_xtts veya rvczero python): python araclar/yukseklik_duzelt.py
"""
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v04_ortak as o  # noqa: E402
import dcs_tr_ses as d  # noqa: E402
from xtts_uret import LUFS, TAVAN, tepe_olc  # noqa: E402


def main():
    cfg = json.loads((o.KOK / "config.json").read_text(encoding="utf-8"))
    os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ["PATH"]
    olcum_yol = o.ONBELLEK / "_olcum.json"
    olcum = json.loads(olcum_yol.read_text(encoding="utf-8"))
    hedefler = [k for k, v in olcum.items() if v.get("lufs", 0) < LUFS - 1.5 and not v.get("kompresor")]
    print(f"{len(hedefler)} kısık dosya", flush=True)
    for n, k in enumerate(hedefler, 1):
        src = o.ONBELLEK / f"{k}.ogg"
        ara = o.ONBELLEK / f"{k}_yuk.ogg"
        tavan = TAVAN
        for _ in range(4):
            d.son_isleme(src, ara, False, 0.0, LUFS, tavan_db=tavan, kompresor=True, kirp=False)
            tp, lu = tepe_olc(ara)
            if tp > -1.0:
                tavan -= 0.5
                continue
            break
        else:
            raise RuntimeError(f"{k}: tepe -1 dBTP altına indirilemedi ({tp})")
        v = olcum[k]
        v["yukseklik_duzeltme"] = {"once_lufs": v["lufs"], "once_tepe": v.get("tepe_dbtp")}
        v.update({"lufs": lu, "tepe_dbtp": tp, "kompresor": True})
        shutil.move(str(ara), src)
        if n % 50 == 0 or n == len(hedefler):
            olcum_yol.write_text(json.dumps(olcum, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"   {n}/{len(hedefler)}", flush=True)
    olcum_yol.write_text(json.dumps(olcum, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
