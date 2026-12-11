"""Telsiz mesajlarını aciliyete göre sınıflandırır: normal / acil -> satirlar/acil_mesajlar.csv.

Acil: vuruldum, savunmadayım, füze/SAM atışı, kaçıyorum, yakıt kritik, temas, ateş altındayım, dost ateşi,
iptal gibi tehlike ve kaçınma çağrıları. İngilizce özgün metne göre (tam eşleşme, büyük/küçük harf
duyarsız) seçilir. Oyuncu pilotu (RVC, kullanıcının kendi sesi) ve Betty (sakin kalmalı) kapsam dışıdır.
Acil okunuş: cümle sonundaki nokta ünlem olur ("Vuruldum!"); cümle parçaları (devamı gelen) aynen kalır.
Kullanım: python araclar/acil_sinifla.py
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v04_ortak as o  # noqa: E402

# İngilizce metin -> neden
ACIL = {
    "i'm hit!": "vuruldum",
    "mayday, mayday, mayday, member down!": "imdat / kol üyesi düştü",
    "defending": "savunmadayım",
    "engaged, defensive": "savunmadayım",
    "break turn!": "kaçış dönüşü",
    "check six!": "arkada tehdit",
    "sam launch!": "füze geliyor",
    "sam launch": "füze geliyor",
    "missile launch!": "füze geliyor",
    "spike": "radar kilidi (tehdit)",
    "mud spike": "radar kilidi (tehdit)",
    "bug out": "kaçıyorum",
    "bingo fuel": "yakıt kritik",
    "bail out!": "atla",
    "ejecting!": "atlıyorum",
    "under attack and aborting recce": "ateş altındayım",
    "request csar": "arama kurtarma",
    "splash my bandit!": "yardım çağrısı",
    "contact": "temas",
    "tally bandit": "temas",
    "engaging bandit": "çatışma",
    "guns! guns! guns!": "top atışı",
    "breakaway, breakaway!": "acil ayrılma",
    "abort! abort! abort!": "iptal",
    "blue on blue blue on blue!": "dost ateşi",
    "that is not your target!": "yanlış hedef",
    "you are attacking a wrong target!": "yanlış hedef",
    "troops in contact": "dost birlikler temasta",
    "target is firing on our": "ateş altındaki dost birlik",
    "hey! what are you doing!": "yer ekibi tehlikede",
    "go around runway occupied": "pas geç, pist dolu",
    "merged": "kesişme",
    "pop-up group": "ani tehdit",
}
KAPSAM_DISI = {"PLAYER", "BETTY"}
ROL_HARIC = {"contact": {"TANKER"}}  # tankerde "contact" yakıt bağlantısıdır, tehlike değil


def acil_okunus(okunus):
    m = okunus.strip()
    if not re.search(r"[.!?]$", m):
        return m  # cümle parçası (devamı gelir): noktalama aynı, yalnız ton acil
    m = re.sub(r"\.\s+", "! ", m)
    return re.sub(r"[.!?]+$", "!", m)


def main():
    satir = []
    for mod, rs in o.tum_satirlar(acil=False).items():
        for r in rs:
            neden = ACIL.get(r["ingilizce"].strip().lower())
            ing = r["ingilizce"].strip().lower()
            if neden and r["ses"] not in KAPSAM_DISI and r["ses"] not in ROL_HARIC.get(ing, ()):
                satir.append([r["dcs_yolu"], r["ses"], r["ingilizce"], r["okunus"], acil_okunus(r["okunus"]), neden])
    satir.sort(key=lambda x: (x[1], x[0]))
    with open(o.ACIL_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["dcs_yolu", "ses", "ingilizce", "okunus_normal", "okunus_acil", "neden"])
        w.writerows(satir)
    print(f"{len(satir)} acil satır -> {o.ACIL_CSV}")


if __name__ == "__main__":
    main()
