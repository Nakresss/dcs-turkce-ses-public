"""Dağıtılacak telsiz_tr.csv dosyasını üretir (yalnızca bizim çevirilerimiz; ED dosyası içermez).

Sütunlar: alan;msgid;msgstr
  alan = dcs       -> <DCS>/l10n/<dil>/LC_MESSAGES/dcs.mo            (ortak telsiz menüsü)
         F-16C     -> <DCS>/Mods/aircraft/F-16C/l10n/<dil>/LC_MESSAGES/messages.mo  (F-16C telsiz menüsü)
         speeches  -> <DCS>/l10n/<dil>/LC_MESSAGES/speeches.mo       (telsiz altyazıları)

gettext bağlam ayırmadığı için bir msgid'in çevirisi o alanın her kullanımında görünür. Bu yüzden:
  - dcs alanından, oyunun telsiz dışı herhangi bir Lua/dlg dosyasında da geçen msgid'ler çıkarılır
    (ana menü, görev editörü, tuş atamaları, başka uçakların ayarları İngilizce kalsın diye);
  - F-16C alanından, F-16C'nin telsiz dışı dosyalarında da geçen msgid'ler çıkarılır (On, Off, Landing...).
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dcs", default="C:/Program Files/Eagle Dynamics/DCS World")
    p.add_argument("--cikti", default=str(KOK / "araclar/menu_yamasi/telsiz_tr.csv"))
    a = p.parse_args()
    dcs = os.path.normpath(a.dcs)

    menu = menu_ceviri()
    alt = altyazi_ceviri()
    kul = baska_kullanim(dcs, set(menu))
    dcs_cikan = sorted(kul)
    f16_cikan = sorted(k for k, v in kul.items() if any(x.startswith("Mods/aircraft/F-16C/") for x in v))

    satirlar = []
    for k, v in menu.items():
        if k not in kul:
            satirlar.append(("dcs", k, v))
    for k, v in menu.items():
        if k not in f16_cikan:
            satirlar.append(("F-16C", k, v))
    for k, v in alt.items():
        satirlar.append(("speeches", k, v))
    with open(a.cikti, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        w.writerow(["alan", "msgid", "msgstr"])
        w.writerows(satirlar)
    say = collections.Counter(s[0] for s in satirlar)
    print(f"{a.cikti}: {dict(say)}")
    print(f"dcs alanından çıkarılan ({len(dcs_cikan)}): {dcs_cikan}")
    print(f"F-16C alanından çıkarılan ({len(f16_cikan)}): {f16_cikan}")


if __name__ == "__main__":
    main()
