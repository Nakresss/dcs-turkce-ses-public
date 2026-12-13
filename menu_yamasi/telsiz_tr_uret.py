"""Dağıtılacak telsiz_tr.csv dosyasını üretir (yalnızca bizim çevirilerimiz; ED dosyası içermez).

Sütunlar: alan;msgid;msgstr
  alan = dcs       -> <DCS>/l10n/<dil>/LC_MESSAGES/dcs.mo            (ortak telsiz menüsü)
         <uçak>    -> <DCS>/Mods/aircraft/<uçak>/l10n/<dil>/LC_MESSAGES/messages.mo  (o uçağın telsiz menüsü;
                      bu bilgisayarda kurulu modüller: F-16C, FA-18C, AH-64D, ...)
         ucak      -> kendi alanı olmayan bütün uçak modüllerinin messages.mo dosyası (ortak menü metinleri)
         speeches  -> <DCS>/l10n/<dil>/LC_MESSAGES/speeches.mo       (telsiz altyazıları)

gettext bağlam ayırmadığı için bir msgid'in çevirisi o alanın her kullanımında görünür. Bu yüzden:
  - dcs alanından, oyunun telsiz dışı herhangi bir Lua/dlg dosyasında da geçen msgid'ler çıkarılır
    (ana menü, görev editörü, tuş atamaları, başka uçakların ayarları İngilizce kalsın diye);
  - uçak alanlarından, o uçağın telsiz dışı dosyalarında da geçen msgid'ler çıkarılır (On, Off, Landing...);
  - ucak alanından, kurulu uçakların herhangi birinin telsiz dışı dosyalarında geçen msgid'ler çıkarılır;
  - yalnızca belirli bir uçağın comm.lua dosyasında geçen metinler (AH-64D "Echelon", F/A-18C "Shackle go")
    dcs ve ucak alanlarına girmez, o uçağın alanında kalır.
F-16C telsiz menüsü önce F-16C alanına, sonra dcs alanına baktığı için (Almanca dosyalarla doğrulandı)
F-16C'de menünün tamamına yakını Türkçe görünür.
Kullanım: python araclar/menu_yamasi/telsiz_tr_uret.py [--dcs <DCS klasörü>]
"""
import argparse
import collections
import csv
import glob
import os
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "araclar"))
from l10n_derle import altyazi_ceviri, menu_ceviri  # noqa: E402
from telsiz_menu import kaynak_dosyalari  # noqa: E402

_CAGRI = re.compile(r"""_\(\s*(?:(['"])(?:\\.|(?!\1).)*\1\s*,\s*)?(['"])((?:\\.|(?!\2).)*)\2\s*\)""")


def telsiz_dosyasi(rel):
    return "RadioCommandDialogPanel/" in rel or rel.endswith("/comm.lua") or rel.startswith("Scripts/Speech/")


def baska_kullanim(dcs, msgidler):
    """msgid -> telsiz dışı kullanıldığı dosyalar (DCS köküne göre)."""
    kul = collections.defaultdict(set)
    for f in glob.glob(dcs + "/**/*.lua", recursive=True) + glob.glob(dcs + "/**/*.dlg", recursive=True):
        rel = os.path.relpath(f, dcs).replace("\\", "/")
        if telsiz_dosyasi(rel):
            continue
        try:
            t = open(f, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in _CAGRI.finditer(t):
            s = m.group(3).replace("\\'", "'").replace('\\"', '"')
            if s in msgidler:
                kul[s].add(rel)
    return kul


def gemi_altyazi(dcs):
    """Supercarrier konuşma altyazıları: betiklerdeki {_('metin'), 'dosya'} çiftleri, dosyanın Türkçe metniyle
    eşlenir. ED'nin İngilizce speeches.mo dosyasında bu msgid'ler yoktur; yama onları yeni kayıt olarak ekler.
    Baştaki/sondaki boşluk ve virgül korunur (cümleler parçalardan birleşir)."""
    tr = {}
    for s in csv.DictReader(open(KOK / "satirlar/ucaklar/Supercarrier.csv", encoding="utf-8-sig"), delimiter=";"):
        if "/Messages/" in s["dcs_yolu"]:
            rol, ad = s["dcs_yolu"].split("/")[3], s["dcs_yolu"].rsplit("/", 1)[1][:-4]
            tr.setdefault(ad.lower(), {})[rol] = s["turkce"]
    out, cakisan = {}, set()
    for f in ("common.lua", "common_events.lua", "NATO.lua"):
        for satir in open(f"{dcs}/Scripts/Speech/{f}", encoding="utf-8", errors="replace"):
            if satir.lstrip().startswith("--"):
                continue
            for m in re.finditer(r"\{\s*_\('((?:[^'\\]|\\.)*)'\)\s*,\s*'([^']*)'", satir):
                msgid, ad = m.group(1).replace("\\'", "'"), m.group(2).lower()
                metinler = sorted(set(tr.get(ad, {}).values()))
                if not metinler or not msgid.strip():
                    continue
                cekirdek = msgid.strip(" ,.")
                bas, son = msgid[: msgid.index(cekirdek)], msgid[msgid.index(cekirdek) + len(cekirdek):]
                yeni = bas + metinler[0].rstrip(".,") + son
                if out.setdefault(msgid, yeni) != yeni:
                    cakisan.add(msgid)
    return {k: v for k, v in out.items() if k not in cakisan}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dcs", default="C:/Program Files/Eagle Dynamics/DCS World")
    p.add_argument("--cikti", default=str(KOK / "araclar/menu_yamasi/telsiz_tr.csv"))
    a = p.parse_args()
    dcs = os.path.normpath(a.dcs)

    menu = menu_ceviri()
    alt = altyazi_ceviri()
    gemi = {k: v for k, v in gemi_altyazi(dcs).items() if k not in alt and k not in menu}
    ortak = baska_kullanim(dcs, set(gemi))  # arayüzde de geçen kısa sözcükler İngilizce kalır
    alt.update({k: v for k, v in gemi.items() if k not in ortak})
    print(f"gemi altyazısı: {len(gemi) - len(ortak)} eklendi; arayüzle ortak olduğu için çıkarılan: {sorted(ortak)}")
    kul = baska_kullanim(dcs, set(menu))
    dcs_cikan = sorted(kul)
    moduller = [os.path.basename(os.path.dirname(f)) for f in sorted(glob.glob(dcs + "/Mods/aircraft/*/comm.lua"))]
    moduller = [m for m in moduller if os.path.isfile(f"{dcs}/Mods/aircraft/{m}/l10n/en/LC_MESSAGES/messages.mo")]

    def cikan(on):
        return {k for k, v in kul.items() if any(x.startswith(on) for x in v)}
    ucak_cikan = {**{m: cikan(f"Mods/aircraft/{m}/") for m in moduller}, "ucak": cikan("Mods/aircraft/")}

    # Yalnızca F-16C dışındaki uçakların comm.lua dosyalarında geçen metinler o uçağın alanında kalır
    ozel = {k: {f.split("/")[2] for f in kaynaklar} for k, kaynaklar in kaynak_dosyalari().items()
            if all(f.startswith("Mods/aircraft/") for f in kaynaklar) and "Mods/aircraft/F-16C/comm.lua" not in kaynaklar}

    satirlar = []
    for k, v in menu.items():
        if k not in kul and k not in ozel:
            satirlar.append(("dcs", k, v))
    for alan, haric in ucak_cikan.items():
        satirlar += [(alan, k, v) for k, v in menu.items() if k not in haric and (k not in ozel or alan in ozel[k])]
    for k, v in alt.items():
        satirlar.append(("speeches", k, v))
    with open(a.cikti, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        w.writerow(["alan", "msgid", "msgstr"])
        w.writerows(satirlar)
    say = collections.Counter(s[0] for s in satirlar)
    print(f"{a.cikti}: {dict(say)}")
    print(f"dcs alanından çıkarılan ({len(dcs_cikan)}): {dcs_cikan}")
    for alan, haric in ucak_cikan.items():
        print(f"{alan} alanından çıkarılan ({len(haric)}): {sorted(haric)}")


if __name__ == "__main__":
    main()
