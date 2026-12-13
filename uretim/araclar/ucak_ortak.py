"""Uçak modlarının ortak tanımları: mod -> satır CSV'si, ses, paket bölümü, ek dosya yolları.

v04_ortak.py ile aynı arayüzü (tum_satirlar, sesler, ses_tanimi, anahtar, ONBELLEK) sunar; v1.0 modlarının
tanımlarına ve önbellek anahtarlarına dokunmaz. Sesler: sesler_ucak.json (araclar/ucak_ses_sec.py yazar).
"""
import csv
import json
from pathlib import Path

from v04_ortak import KOK, ONBELLEK, anahtar  # noqa: F401  (xtts_uret bunları bu modülden de okur)

SESLER_UCAK = KOK / "sesler_ucak.json"
UCAKLAR = KOK.parent / "satirlar" / "ucaklar"
# mod -> (csv adı, görünen ad, ses anahtarı, deneysel mi)
MODLAR = {
    "TurkceSesModu_FC_Ortak": ("FC_Ortak", "Türkçe Ses Modu (FC uçakları ortak uyarı)", "FC", False),
    "TurkceSesModu_A10": ("A-10", "Türkçe Ses Modu (A-10 uyarı)", "A10", False),
    "TurkceSesModu_Ka50": ("Ka-50", "Türkçe Ses Modu (Ka-50 uyarı)", "KA50", False),
    "TurkceSesModu_MiG29A": ("MiG-29A", "Türkçe Ses Modu (MiG-29A uyarı)", "MIG29", False),
    "TurkceSesModu_FA18C": ("FA-18C", "Türkçe Ses Modu (F/A-18C uyarı)", "FA18", False),
    "TurkceSesModu_AH64D": ("AH-64D", "Türkçe Ses Modu (AH-64D uyarı)", "AH64", False),
    "TurkceSesModu_AH64D_George": ("AH-64D_George", "Türkçe Ses Modu (AH-64D George)", "MURETTEBAT", False),
    "TurkceSesModu_Mi8": ("Mi-8", "Türkçe Ses Modu (Mi-8 uyarı)", "MI8", False),
    "TurkceSesModu_Mi8_Murettebat": ("Mi-8_Murettebat", "Türkçe Ses Modu (Mi-8 mürettebat)", "MURETTEBAT", False),
    "TurkceSesModu_Mi24P_DENEYSEL": ("Mi-24P", "Türkçe Ses Modu (Mi-24P uyarı, deneysel)", "MI24", True),
    "TurkceSesModu_CH47F_DENEYSEL": ("CH-47F", "Türkçe Ses Modu (CH-47F uyarı, deneysel)", "CH47", True),
    "TurkceSesModu_OH58D_DENEYSEL": ("OH-58D", "Türkçe Ses Modu (OH-58D uyarı, deneysel)", "OH58", True),
    "TurkceSesModu_OH58D_Murettebat_DENEYSEL": (
        "OH-58D_Murettebat", "Türkçe Ses Modu (OH-58D yardımcı pilot, deneysel)", "MURETTEBAT", True),
    "TurkceSesModu_C130J_DENEYSEL": ("C-130J", "Türkçe Ses Modu (C-130J uyarı, deneysel)", "C130", True),
    "TurkceSesModu_F15E_DENEYSEL": ("F-15E", "Türkçe Ses Modu (F-15E uyarı, deneysel)", "F15E", True),
    # ses anahtarı sözlükse: yol parçası -> ses
    "TurkceSesModu_Supercarrier": ("Supercarrier", "Türkçe Ses Modu (Supercarrier)", {
        "/ATC_NAVY_Marshal/": "GEMI_MARSAL", "/ATC_NAVY_Approach_Tower/": "GEMI_KULE",
        "/ATC_NAVY_Departure/": "GEMI_KALKIS", "/ATC_NAVY_LSO/": "GEMI_LSO", "/NAVY_Player/": "GEMI_PILOT"}, False),
    "TurkceSesModu_CombinedArms": ("CombinedArms", "Türkçe Ses Modu (Combined Arms)", {
        "/Commander/1/": "TANK_KOMUTAN1", "/Commander/2/": "TANK_KOMUTAN2", "/Gunner/": "TANK_NISANCI",
        "/Loader/": "TANK_DOLDURUCU"}, False),
}
# Bu bilgisayarda modülü kurulu olan uçakların modları (Saved Games'e yalnızca bunlar kurulur).
# FC_Ortak, kurulu ücretsiz Su-25T içindir.
KURULU = ["TurkceSesModu_FC_Ortak", "TurkceSesModu_MiG29A", "TurkceSesModu_FA18C", "TurkceSesModu_AH64D",
          "TurkceSesModu_AH64D_George", "TurkceSesModu_Supercarrier", "TurkceSesModu_CombinedArms"]
# Oyun, uyarıyı uçağın/ülkenin diline göre ENG dışındaki klasörden de çalabiliyor (Scripts/Speech/speech.lua,
# aircraftNativeCountry): aynı ses o dillerin klasörüne de konur.
EK_DIL = {"/Common/BETTY/": ("RUS", "GER", "CHN"), "/ALMAZ/": ("RUS",), "/RITA/": ("RUS",), "/Mi-8MT/": ("RUS",),
          "/Common/External Cargo/": ("RUS",)}


def tum_yollar(dcs_yolu):
    """CSV'deki yol + aynı sesin konacağı diğer dil klasörleri."""
    out = [dcs_yolu]
    if dcs_yolu.startswith("Speech/ENG/"):
        for parca, diller in EK_DIL.items():
            if parca in dcs_yolu:
                out += [dcs_yolu.replace("Speech/ENG/", f"Speech/{d}/", 1) for d in diller]
    return out


def ses_anahtari(ses, dcs_yolu):
    if isinstance(ses, str):
        return ses
    uyan = [v for parca, v in ses.items() if parca in dcs_yolu]
    if len(uyan) != 1:
        raise ValueError(f"sesi belirsiz yol: {dcs_yolu}")
    return uyan[0]


def satirlar(mod):
    ad, _, ses, _ = MODLAR[mod]
    with open(UCAKLAR / f"{ad}.csv", encoding="utf-8-sig", newline="") as f:
        return [{"dcs_yolu": r["dcs_yolu"], "okunus": r["okunus"], "ingilizce": r["orijinal"].split(": ")[-1],
                 "ses": ses_anahtari(ses, r["dcs_yolu"]), "acil": False, "guven": r["guven"]} for r in csv.DictReader(f, delimiter=";")]


def tum_satirlar():
    return {m: satirlar(m) for m in MODLAR}


def sesler():
    return json.loads(SESLER_UCAK.read_text(encoding="utf-8"))


def ses_tanimi(sesler_, r):
    return sesler_[r["ses"]]
