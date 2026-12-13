"""Uçak modlarını önbellekten kurar (.venv_xtts).

cikti/modlar_ucak_ham/<Mod>  : üretilen sesler (-11 LUFS)
cikti/modlar_ucak/<Mod>      : yukseklik_azami.py'den geçmiş, dağıtılacak hâli + entry.lua
--yalniz-kur: birleştirmeden, hazır modları kurar.
--kur: bu bilgisayarda modülü kurulu uçakların modlarını ve v1.0'ın 7 ses modunu Saved Games'e kopyalar.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dcs_tr_ses as d  # noqa: E402
import ucak_ortak as u  # noqa: E402

CIK = u.KOK / "cikti"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--surum", default="1.1.0-beta2")
    p.add_argument("--kur", action="store_true")
    p.add_argument("--yalniz-kur", action="store_true")
    p.add_argument("--mod", action="append", help="yalnızca bu mod(lar)ı yeniden kur; diğerlerine dokunma")
    a = p.parse_args()
    if not a.yalniz_kur:
        birlestir(a.surum, a.mod or list(u.MODLAR))
    if a.kur or a.yalniz_kur:
        kur()


def birlestir(surum, modlar):
    """Kısmi kurulum ayrı klasörde yapılır, bitince ana klasörlere taşınır."""
    ana_ham, ana_son, sesler, eksik = CIK / "modlar_ucak_ham", CIK / "modlar_ucak", u.sesler(), []
    ham, son, seviye = CIK / "_yeni_ham", CIK / "_yeni", CIK / "seviye_yeni.json"
    for k in (ham, son):
        shutil.rmtree(k, ignore_errors=True)
    for mod in modlar:
        for r in u.satirlar(mod):
            src = u.ONBELLEK / f"{u.anahtar(u.ses_tanimi(sesler, r), r['okunus'])}.ogg"
            if not src.is_file():
                eksik.append((mod, r["dcs_yolu"]))
                continue
            for yol in u.tum_yollar(r["dcs_yolu"]):
                h = ham / mod / "Sounds" / yol
                h.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, h)
    if eksik:
        sys.exit(f"HATA: {len(eksik)} dosyanın sesi önbellekte yok, ör. {eksik[:5]}")
    subprocess.run([sys.executable, str(Path(__file__).with_name("yukseklik_azami.py")), str(ham), str(son),
                    "--olcum", str(seviye)], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("seviye_uyarla.py")), str(ham), str(son),
                    str(seviye)], check=True)
    puan = CIK / "puan_yeni.json"
    puan.unlink(missing_ok=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("anlasilir_duzelt.py")), str(ham), str(son),
                    str(seviye), str(puan)], check=True)
    for mod in modlar:
        gorunen = u.MODLAR[mod][1]
        (son / mod / "entry.lua").write_text(d.ENTRY_LUA_RESOURCE.format(
            ad=mod, gorunen=gorunen, surum=surum, gelistirici="dcs-turkce-ses",
            bilgi="Türkçe ses modu - XTTS-v2"), encoding="utf-8")
        print(f"{mod}: {sum(1 for _ in (son / mod).rglob('*.ogg'))} .ogg")
        for k, ana in ((ham, ana_ham), (son, ana_son)):
            shutil.rmtree(ana / mod, ignore_errors=True)
            ana.mkdir(exist_ok=True)
            shutil.move(str(k / mod), ana / mod)


def kur():
    cfg = json.loads((u.KOK / "config.json").read_text(encoding="utf-8"))
    kok = Path(cfg["saved_games"]) / "Mods" / "resource"
    for src in [CIK / "modlar_ucak" / m for m in u.KURULU] + sorted(x for x in (CIK / "modlar").iterdir() if x.is_dir()):
        hedef = kok / src.name
        if hedef.exists():
            shutil.rmtree(hedef)
        shutil.copytree(src, hedef)
        print(f"Kuruldu: {src.name}")


if __name__ == "__main__":
    main()
