"""satirlar/roller/_ham.csv + rol_sozluk -> her rol modu için üretim CSV'si (dcs_yolu;ingilizce;turkce;okunus).

Modlar (her biri ayrı Saved Games mod klasörü):
  TurkceSesModu_Wingman    : WINGMAN (ses 1-3) + uçuş üyeleri (Allied Flight/USA 1-3) + oyuncunun kanat adamı komutları
  TurkceSesModu_AWACS      : AWACS + oyuncunun AWACS istekleri
  TurkceSesModu_Tanker     : TANKER + oyuncunun tanker istekleri
  TurkceSesModu_JTAC       : JTAC + oyuncunun JTAC mesajları
  TurkceSesModu_GroundCrew : yer ekibi + oyuncunun yer ekibi istekleri
Oyuncunun (PLAYER) olay dışı ortak parçaları (silah, hedef, yön, sayı, çağrı adı) bağımsızlık için
Wingman/AWACS/Tanker/JTAC modlarının her birine kopyalanır (aynı içerik; çakışma zararsız).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rol_sozluk import ALFABE, BIRLER, CAGRI_EK, cevir, sayi_oku  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
B = "Speech/ENG/Common"
DIZIN = {  # rol -> klasör kökleri (ses alt klasörleri dahil)
    "WINGMAN": [f"{B}/WINGMAN/{i}" for i in (1, 2, 3)],
    "FLIGHT": [f"{B}/Allied Flight/USA/{i}" for i in (1, 2, 3)],
    "AWACS": [f"{B}/AWACS"], "TANKER": [f"{B}/TANKER"], "JTAC": [f"{B}/JTAC"],
    "GROUND_CREW": [f"{B}/Ground Crew"], "PLAYER": [f"{B}/PLAYER"],
}
MODLAR = {
    "TurkceSesModu_Wingman": (["WINGMAN", "FLIGHT"], "WINGMAN"),
    "TurkceSesModu_AWACS": (["AWACS"], "AWACS"),
    "TurkceSesModu_Tanker": (["TANKER"], "TANKER"),
    "TurkceSesModu_JTAC": (["JTAC"], "JTAC"),
    "TurkceSesModu_GroundCrew": (["GROUND_CREW"], "GROUND_CREW"),
}
RAKAM_DIZINI = {"WINGMAN", "FLIGHT", "AWACS", "TANKER", "JTAC", "PLAYER"}
SAYI_DIZINI = {"FLIGHT", "AWACS", "TANKER", "JTAC", "PLAYER"}
CAGRI_DIZINI = {"FLIGHT", "AWACS", "TANKER", "JTAC", "PLAYER"}
ALFABE_DIZINI = {"JTAC", "PLAYER"}
POZ = ["begin", "continue", "end"]


def noktalama(metin, poz):
    return metin + ("." if poz == "end" else ",")


def ortak_parcalar(rol, atc_cagri):
    """(klasör/dosya, ingilizce, türkçe, okunuş) — rakam, sayı, çağrı adı, alfabe."""
    out = []
    if rol in RAKAM_DIZINI:
        for d in range(10):
            ad = BIRLER[d] or "sıfır"
            for p in POZ:
                out.append((f"Digits/{d}-{p}", f"{d}", ad, noktalama(ad, p)))
        for p in POZ:
            out.append((f"Digits/point-{p}", "point", "virgül", "virgül,"))
    if rol in SAYI_DIZINI:
        sayilar = list(range(10, 20)) + list(range(20, 100, 10)) + list(range(100, 1000, 100)) \
            + list(range(1000, 10000, 1000))
        for n in sayilar:
            for p in POZ:
                out.append((f"Numbers/{n}-{p}", str(n), sayi_oku(n), noktalama(sayi_oku(n), p)))
        for p in POZ:
            out.append((f"Numbers/1000s-{p}", "thousand", "bin", noktalama("bin", p)))
    if rol in CAGRI_DIZINI:
        for ing, (tr, ok) in atc_cagri.items():
            out.append((f"Callsign/{ing}", ing, tr, ok))
        for ing, ok in CAGRI_EK.items():
            out.append((f"Callsign/{ing}", ing, ing, ok))
    if rol in ALFABE_DIZINI:
        for ing, ok in ALFABE.items():
            for p in POZ:
                out.append((f"Alphabet/{ing}-{p}", ing, ok, noktalama(ok, p)))
    return out


def main():
    ham = list(csv.DictReader(open(KOK.parent / "satirlar/roller/_ham.csv", encoding="utf-8"), delimiter=";"))
    atc_cagri = {}
    for r in csv.DictReader(open(KOK.parent / "satirlar/atc_ceviri.csv", encoding="utf-8-sig"), delimiter=";"):
        if "/ATC/Callsign/" in r["dcs_yolu"]:
            atc_cagri[r["ingilizce"]] = (r["turkce"], r["okunus"])
    cikti_dizin = KOK.parent / "satirlar" / "roller"
    ozet = {}
    for mod, (roller, muhatap) in MODLAR.items():
        satirlar = {}

        def ekle(rol, rel, ing, tr, ok):
            for kok in DIZIN[rol]:
                satirlar[f"{kok}/{rel}.ogg"] = (ing, tr, ok)

        for r in ham:
            rel = f"{r['klasor']}/{r['dosya']}" if r["klasor"] else r["dosya"]
            ing = r["altyazi"] or r["dosya"]
            if r["rol"] in roller:
                tr = cevir(r["dosya"])
                ekle(r["rol"], rel, ing, tr, tr)
            elif r["rol"] == "PLAYER":
                hedef = r["kaynak"].split("|")[1] if "|" in r["kaynak"] else None
                if hedef == muhatap or (hedef is None and muhatap != "GROUND_CREW"):
                    tr = cevir(r["dosya"])
                    ekle("PLAYER", rel, ing, tr, tr)
        for rol in roller + (["PLAYER"] if muhatap != "GROUND_CREW" else []):
            for rel, ing, tr, ok in ortak_parcalar(rol, atc_cagri):
                ekle(rol, rel, ing, tr, ok)
        yol = cikti_dizin / f"{mod}.csv"
        with open(yol, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["dcs_yolu", "ingilizce", "turkce", "okunus"])
            for k in sorted(satirlar):
                w.writerow([k, *satirlar[k]])
        ozet[mod] = (len(satirlar), len({v[2] for v in satirlar.values()}))
    for m, (n, u) in ozet.items():
        print(f"{m}: {n} dosya, {u} benzersiz okunuş")


if __name__ == "__main__":
    main()
