"""Uçak uyarı sesleri için XTTS konuşmacısı seçer -> sesler_ucak.json (.venv_xtts).

araclar/xtts_sec.py'nin ölçümlerini (cikti/xtts_secim: telaffuz, cinsiyet, örnek sesler) kullanır. Açgözlü
maximin: v1.0'da kullanılan bütün konuşmacılara ve daha önce seçilenlere en uzak, telaffuzu iyi konuşmacı.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ucak_ortak as u  # noqa: E402
import v04_ortak as o  # noqa: E402
import xtts_ortak as x  # noqa: E402

CIK = o.KOK / "cikti" / "xtts_secim"
ROLLER = [("MURETTEBAT", "E", "Uçak mürettebatı (George, Mi-8, OH-58D)"), ("FC", "K", "FC uçakları ortak uyarı"),
          ("FA18", "K", "F/A-18C uyarı"), ("AH64", "K", "AH-64D uyarı"), ("MIG29", "K", "MiG-29A uyarı (RITA)"),
          ("A10", "K", "A-10 uyarı (VMU)"), ("KA50", "K", "Ka-50 uyarı (ALMAZ)"), ("MI8", "K", "Mi-8 uyarı (RI-65)"),
          ("MI24", "K", "Mi-24P uyarı (RI-65)"), ("CH47", "K", "CH-47F uyarı"), ("OH58", "K", "OH-58D uyarı"),
          ("C130", "K", "C-130J uyarı"), ("F15E", "K", "F-15E uyarı"),
          ("GEMI_MARSAL", "E", "Gemi: Marshal"), ("GEMI_KULE", "K", "Gemi: Yaklaşma ve Kule"),
          ("GEMI_KALKIS", "K", "Gemi: Kalkış"), ("GEMI_LSO", "E", "Gemi: LSO"),
          ("GEMI_PILOT", "E", "Gemiyle konuşan oyuncu pilotu"), ("TANK_KOMUTAN1", "E", "Tank komutanı 1"),
          ("TANK_KOMUTAN2", "E", "Tank komutanı 2"), ("TANK_NISANCI", "E", "Tank nişancısı"),
          ("TANK_DOLDURUCU", "E", "Tank doldurucusu")]


def main():
    olc = json.loads((CIK / "secim.json").read_text(encoding="utf-8"))["olcumler"]
    xt = x.Xtts()
    emb = {k: xt.gomme(CIK / f"{k}.wav") for k in olc}
    kullanilan = [t["konusmaci"] for t in o.sesler().values() if isinstance(t, dict) and t.get("tip") == "xtts"]
    secim, cikti = [], {"_aciklama": "Uçak sesleri (XTTS-v2 hazır konuşmacı). telsiz: false = filtre yok, "
                                    "interkom = hafif bant sınırlama (cızırtı yok)."}
    if u.SESLER_UCAK.is_file():  # seçilmiş sesler değişmez; yalnızca yeni roller seçilir
        cikti = u.sesler()
        secim = [t["konusmaci"] for t in cikti.values() if isinstance(t, dict)]
    for rol, cins, aciklama in ROLLER:
        if rol in cikti:
            continue
        aday = [k for k in olc if olc[k]["cinsiyet"] == cins and olc[k]["benzerlik"] >= 0.94
                and k not in kullanilan + secim]
        karsi = [emb[k] for k in kullanilan + secim]

        def uzaklik(k):
            return min(1 - float(np.dot(emb[k], r)) for r in karsi)
        en = max(aday, key=lambda k: uzaklik(k) - 0.5 * (1 - olc[k]["benzerlik"]))
        print(f"{rol}: {en}  en yakın uzaklık {uzaklik(en):.3f}  {olc[en]}", flush=True)
        secim.append(en)
        cikti[rol] = {"tip": "xtts", "konusmaci": en, "cinsiyet": cins, "aciklama": aciklama,
                      "telsiz": "interkom" if rol == "MURETTEBAT" or rol.startswith("TANK_") else rol.startswith("GEMI_")}
    u.SESLER_UCAK.write_text(json.dumps(cikti, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
