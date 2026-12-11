"""v0.4 mod klasörlerini önbelleklerden kurar.

  --oyuncu-csv : oyuncu (PLAYER) satırlarını toplu_uret.py için CSV'ye yazar (RVC benim.pth ile üretilecek)
  (varsayılan) : cikti/modlar/<Mod> klasörlerini kurar; --kur ile Saved Games'e de kopyalar.
Oyuncu sesleri cikti/_onbellek (RVC), diğerleri cikti/_onbellek_v04 (edge/XTTS) içinden gelir.
"""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v04_ortak as o  # noqa: E402
import toplu_uret as tu  # noqa: E402
import dcs_tr_ses as d  # noqa: E402

OYUNCU_CSV = o.KOK / "cikti" / "_v04_oyuncu.csv"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--oyuncu-csv", action="store_true")
    p.add_argument("--kur", action="store_true")
    p.add_argument("--surum", default="0.4")
    a = p.parse_args()
    tum = o.tum_satirlar()
    if a.oyuncu_csv:
        with open(OYUNCU_CSV, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["dcs_yolu", "okunus", "ingilizce"])
            for rs in tum.values():
                for r in rs:
                    if r["ses"] == "PLAYER":
                        w.writerow([r["dcs_yolu"], r["okunus"], r["ingilizce"]])
        print(f"yazıldı: {OYUNCU_CSV}")
        return

    sesler = o.sesler()
    cfg = json.loads((o.KOK / "config.json").read_text(encoding="utf-8"))
    eski = o.KOK / "cikti" / "_onbellek"
    eksik = []
    for mod, rs in tum.items():
        kok = o.KOK / "cikti" / "modlar" / mod
        shutil.rmtree(kok, ignore_errors=True)
        for r in rs:
            if r["ses"] == "PLAYER":
                src = eski / f"{tu.anahtar(r['okunus'])}.ogg"
            else:
                src = o.ONBELLEK / f"{o.anahtar(o.ses_tanimi(sesler, r), r['okunus'])}.ogg"
            if not src.is_file():
                eksik.append((mod, r["dcs_yolu"]))
                continue
            rel = Path(r["dcs_yolu"].replace("\\", "/"))
            if rel.suffix.lower() != ".ogg":
                rel = rel.with_name(rel.name + ".ogg")
            h = kok / "Sounds" / rel
            h.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, h)
        (kok / "entry.lua").write_text(d.ENTRY_LUA_RESOURCE.format(
            ad=mod, gorunen=o.MODLAR[mod][1], surum=a.surum, gelistirici="dcs-turkce-ses",
            bilgi="Türkçe ses modu - oyuncu: RVC; diğer roller: edge-tts / XTTS-v2"), encoding="utf-8")
        print(f"{mod}: {sum(1 for _ in (kok / 'Sounds').rglob('*.ogg'))} .ogg")
    if eksik:
        print(f"HATA: {len(eksik)} dosyanın sesi önbellekte yok, ör. {eksik[:5]}")
        sys.exit(1)
    if a.kur:
        for mod in tum:
            sg = Path(cfg["saved_games"]) / "Mods" / "resource" / mod
            if sg.exists():
                shutil.rmtree(sg)
            shutil.copytree(o.KOK / "cikti" / "modlar" / mod, sg)
        print("Saved Games'e kuruldu.")


if __name__ == "__main__":
    main()
