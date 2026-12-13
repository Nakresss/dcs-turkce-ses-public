"""TurkceSesModu_v<sürüm> dağıtım (kullanım: paketle_dagitim.py 0.4) paketini kurar ve doğrular.

TurkceSesModu_v<sürüm>/
  1_Sesler/<Mod>/Mods/resource/<Mod>/...      (OvGME/JSGME: hedef = Saved Games\\DCS)
  2_TelsizMenusu_Istege_Bagli/TurkceMenuYamasi.exe, telsiz_tr.csv
  3_Ucaklar/<Mod>/Mods/resource/<Mod>/...              (ucak_ortak.MODLAR, deneysel olmayanlar)
  4_Ucaklar_Deneysel/<Mod>_DENEYSEL/Mods/resource/...  (deneysel olanlar)
  README_TR.md, README_EN.md, test_ucaklar.md, LICENSE
Son adımda zip içeriği listelenir; yasaklı dosya ya da kişisel iz varsa betik hata verir.
"""
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ucak_ortak import MODLAR as UCAK_MODLARI  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
SURUM = sys.argv[1] if len(sys.argv) > 1 else "0.4"
AD = f"TurkceSesModu_v{SURUM}"
YASAK_UZANTI = {".pth", ".index", ".wav", ".mp3", ".pt", ".json", ".py", ".pyc", ".po", ".mo", ".log", ".spec", ".miz"}
YASAK_AD = {"config.json"}
# Kişisel iz kalıpları çalışma anında ortamdan alınır (kodda kullanıcı adı tutulmaz).
_ad = os.environ.get("USERNAME", "").encode()
KISISEL = [k for k in (_ad, _ad.lower(), _ad.capitalize(), b"@gmail", b"@outlook", b"C:\\Users\\", b"C:/Users/") if k]
KISISEL += [k.encode() for k in os.environ.get("DCS_TR_GIZLI", "").split(",") if k]  # ek kalıplar (ör. soyad)
# LICENSE'taki telif satırı lisans sahibinin adını bilerek taşır (kullanıcının kararı); taramada yalnızca
# bu tek satır yok sayılır.
TELIF_SATIRI = re.compile(r"^Telif hakkı / Copyright \(c\) 2026 .*$".encode(), re.M)
# README ve LICENSE'taki kaynak kodu bağlantısı (kullanıcının kararı) taramada yok sayılır; yalnızca bu tam adres.
KAYNAK_BAGLANTI = b"https://github.com/Nakresss/dcs-turkce-ses-public"
EXE_TELIF = "Serkan Acar (Nakresss) 2026".encode("utf-16le")


def main():
    cik = KOK / "cikti"
    hedef = cik / AD
    if hedef.exists():
        shutil.rmtree(hedef)
    modlar = [(m, "1_Sesler") for m in sorted((cik / "modlar").iterdir()) if m.is_dir()]
    modlar += [(cik / "modlar_ucak" / m, "4_Ucaklar_Deneysel" if t[3] else "3_Ucaklar") for m, t in UCAK_MODLARI.items()]
    for mod, bolum in modlar:
        dst = hedef / bolum / mod.name / "Mods" / "resource" / mod.name
        shutil.copytree(mod, dst)
        e = dst / "entry.lua"
        e.write_text(re.sub(r'version\s*=\s*"[^"]*"', f'version       = "{SURUM}"', e.read_text(encoding="utf-8")),
                     encoding="utf-8")
    menu = hedef / "2_TelsizMenusu_Istege_Bagli"
    menu.mkdir(parents=True)
    shutil.copy2(cik / "dagitim_exe" / "TurkceMenuYamasi.exe", menu)
    shutil.copy2(KOK.parent / "menu_yamasi" / "telsiz_tr.csv", menu)
    for f in ("README_TR.md", "README_EN.md", "LICENSE", "LICENSE_CPML.txt", "test_ucaklar.md"):
        shutil.copy2(KOK.parent / ("README.md" if f == "README_TR.md" else f), hedef / f)

    zp = cik / f"{AD}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(hedef.rglob("*")):
            if f.is_file():
                z.write(f, Path(AD) / f.relative_to(hedef))

    # ---- son kontrol: zip içeriği
    hatalar, sayac = [], {}
    with zipfile.ZipFile(zp) as z:
        if z.testzip() is not None:
            hatalar.append("zip bozuk")
        for i in z.infolist():
            p = Path(i.filename)
            ext = p.suffix.lower()
            sayac[ext] = sayac.get(ext, 0) + 1
            if ext in YASAK_UZANTI or p.name.lower() in YASAK_AD:
                hatalar.append(f"yasaklı dosya: {i.filename}")
            if any(k.decode() in i.filename for k in KISISEL):
                hatalar.append(f"kişisel iz (ad): {i.filename}")
            if ext in {".md", ".lua", ".csv", ".txt", ""} or p.name == "LICENSE":
                veri = z.read(i).replace(KAYNAK_BAGLANTI, b"")
                if p.name == "LICENSE":
                    veri, n = TELIF_SATIRI.subn(b"", veri, count=1)
                    if n != 1:
                        hatalar.append("LICENSE: telif satırı bulunamadı")
                for k in KISISEL:
                    if k in veri:
                        hatalar.append(f"kişisel iz ({k.decode()}): {i.filename}")
            if ext == ".exe":
                # sürüm bilgisindeki LegalCopyright (kullanıcının kararı) yalnızca bu tam metinle yok sayılır
                veri = z.read(i).replace(EXE_TELIF, b"")
                for k in KISISEL[:3]:
                    if k in veri or k.decode().encode("utf-16le") in veri:
                        hatalar.append(f"kişisel iz exe içinde ({k.decode()})")
        print(f"{zp.name}: {zp.stat().st_size / 1e6:.1f} MB, {len(z.infolist())} dosya, uzantılar: {sayac}")
        ust = sorted({"/".join(Path(i.filename).parts[:3]) for i in z.infolist()})
        print("Yapı:\n  " + "\n  ".join(ust))
    if hatalar:
        print("HATA:\n  " + "\n  ".join(hatalar))
        sys.exit(1)
    print("Son kontrol temiz: yasaklı dosya ve kişisel iz yok.")


if __name__ == "__main__":
    main()
