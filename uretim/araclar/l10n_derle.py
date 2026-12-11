"""Türkçe gettext dosyalarını üretir: .po (okunabilir kaynak) + .mo (DCS'in okuduğu ikili).

Çıktı (cikti/l10n/...):
  tr/LC_MESSAGES/dcs.mo          YALNIZCA oyun içi telsiz menüsü (menu_ceviri_telsiz.csv)
  tr/LC_MESSAGES/speeches.mo     telsiz konuşma altyazıları (kule, pilot, kanat adamı, AWACS, ...)
  F-16C/tr/LC_MESSAGES/messages.mo  F-16C'ye özel menü
--kur verilirse bunları oyunun YENİ l10n\\tr klasörlerine kopyalar (mevcut dosyaya dokunmaz; varsa durur).
"""
import argparse
import csv
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rol_sozluk import cevir, kod_mu  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
BASLIK = ("Project-Id-Version: dcs-turkce-ses 0.2\nLanguage: tr\nMIME-Version: 1.0\n"
          "Content-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: 8bit\n"
          "Plural-Forms: nplurals=2; plural=(n != 1);\n")


def po_kacis(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def po_yaz(yol, ceviriler):
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write('msgid ""\nmsgstr ""\n' + "".join(f'"{po_kacis(x)}\\n"\n' for x in BASLIK.splitlines()) + "\n")
        for k in sorted(ceviriler):
            f.write(f'msgid "{po_kacis(k)}"\nmsgstr "{po_kacis(ceviriler[k])}"\n\n')


def mo_yaz(yol, ceviriler):
    """GNU gettext .mo (küçük-endian, karma tablosu yok)."""
    girdiler = {"": BASLIK, **ceviriler}
    anahtarlar = sorted(girdiler)
    ids = [k.encode("utf-8") for k in anahtarlar]
    strs = [girdiler[k].encode("utf-8") for k in anahtarlar]
    n = len(anahtarlar)
    o_tab, t_tab = 28, 28 + n * 8
    veri_bas = 28 + n * 16
    id_blob, str_blob, o_ent, t_ent = b"", b"", [], []
    for b in ids:
        o_ent.append((len(b), veri_bas + len(id_blob)))
        id_blob += b + b"\0"
    str_bas = veri_bas + len(id_blob)
    for b in strs:
        t_ent.append((len(b), str_bas + len(str_blob)))
        str_blob += b + b"\0"
    out = struct.pack("<7I", 0x950412DE, 0, n, o_tab, t_tab, 0, veri_bas)
    out += b"".join(struct.pack("<2I", *e) for e in o_ent) + b"".join(struct.pack("<2I", *e) for e in t_ent)
    Path(yol).write_bytes(out + id_blob + str_blob)


def menu_ceviri():
    c = {}
    for r in csv.DictReader(open(KOK.parent / "satirlar/menu_ceviri_telsiz.csv", encoding="utf-8-sig"), delimiter=";"):
        if r["ingilizce"].strip() and r["turkce"].strip():
            c[r["ingilizce"]] = r["turkce"]
    return c


def altyazi_ceviri():
    c = {}
    # kule + oyuncunun kule istekleri: atc_ceviri.csv (ingilizce = dosya adı = çoğunlukla msgid)
    atc = {}
    for r in csv.DictReader(open(KOK.parent / "satirlar/atc_ceviri.csv", encoding="utf-8-sig"), delimiter=";"):
        if "/Callsign/" in r["dcs_yolu"] or "/Digits/" in r["dcs_yolu"]:
            continue
        atc[r["ingilizce"]] = r["turkce"].rstrip(",")
    for r in csv.DictReader(open(KOK.parent / "satirlar/roller/_ham.csv", encoding="utf-8"), delimiter=";"):
        msgid = r["altyazi"]
        if not msgid or "_" in msgid or msgid.strip().isdigit():
            continue
        if r["rol"] in ("ATC",) or (r["rol"] == "PLAYER" and r["kaynak"].endswith("|ATC")):
            tr = atc.get(r["dosya"])
        elif r["rol"] in ("BETTY", "CCC", "PLAYER_NAVY"):
            continue
        elif kod_mu(r["dosya"]):
            continue  # silah/sistem kodu ve adları altyazıda İngilizce kalır (ör. AGM-65K)
        else:
            tr = cevir(r["dosya"])
        if tr:
            c.setdefault(msgid, tr)
    for k, v in atc.items():
        c.setdefault(k, v)
    return c


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kur", action="store_true")
    p.add_argument("--dcs", default="C:/Program Files/Eagle Dynamics/DCS World")
    a = p.parse_args()
    menu, alt = menu_ceviri(), altyazi_ceviri()
    dcs = dict(menu)  # yalnızca telsiz menüsü; ana menü ve diğer arayüz İngilizce kalır
    cik = KOK / "cikti" / "l10n"
    hedefler = {
        cik / "tr/LC_MESSAGES/dcs": dcs,
        cik / "tr/LC_MESSAGES/speeches": alt,
        cik / "F-16C/tr/LC_MESSAGES/messages": menu,
    }
    for yol, c in hedefler.items():
        yol.parent.mkdir(parents=True, exist_ok=True)
        po_yaz(yol.with_suffix(".po"), c)
        mo_yaz(yol.with_suffix(".mo"), c)
        # doğrulama: Python gettext ile geri oku
        import gettext
        t = gettext.GNUTranslations(open(yol.with_suffix(".mo"), "rb"))
        hatali = [k for k, v in c.items() if t.gettext(k) != v]
        if hatali:
            raise SystemExit(f"{yol}.mo doğrulanamadı: {hatali[:3]}")
        print(f"{yol.relative_to(KOK)}.mo: {len(c)} metin (doğrulandı)")
    if a.kur:
        oyun = Path(a.dcs)
        kur = {oyun / "l10n/tr": cik / "tr", oyun / "Mods/aircraft/F-16C/l10n/tr": cik / "F-16C/tr"}
        import shutil
        for hedef, kaynak in kur.items():
            if hedef.exists() and not (hedef / ".dcs-turkce-ses").exists():
                raise SystemExit(f"{hedef} zaten var ve bizim değil; dokunulmadı.")
            (hedef / "LC_MESSAGES").mkdir(parents=True, exist_ok=True)
            for mo in (kaynak / "LC_MESSAGES").glob("*.mo"):
                shutil.copyfile(mo, hedef / "LC_MESSAGES" / mo.name)
            (hedef / ".dcs-turkce-ses").write_text("Bu klasör dcs-turkce-ses tarafından eklendi.\n", encoding="utf-8")
            print(f"Kuruldu: {hedef}")


if __name__ == "__main__":
    main()
