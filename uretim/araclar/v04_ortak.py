"""v0.4 ortak tanımlar: Türkçe çağrı adları, dosya yolundan ses seçimi, satırlar ve önbellek anahtarı.

Yalnızca standart kütüphane kullanır; hem RVC hem XTTS ortamından içe aktarılabilir.
"""
import csv
import hashlib
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
SESLERIM = KOK / "seslerim.json"
ONBELLEK = KOK / "cikti" / "_onbellek_v04"
ACIL_CSV = KOK.parent / "satirlar" / "acil_mesajlar.csv"
MODLAR = {
    "TurkceSesModu": ([KOK.parent / "satirlar/f16c_vms.csv"], "Türkçe Ses Modu (F-16C Betty)"),
    "TurkceSesModu_ATC": ([KOK.parent / "satirlar/atc_ceviri.csv"], "Türkçe Ses Modu (Kule)"),
    "TurkceSesModu_Wingman": ([KOK.parent / "satirlar/roller/TurkceSesModu_Wingman.csv"], "Türkçe Ses Modu (Kanat adamı)"),
    "TurkceSesModu_AWACS": ([KOK.parent / "satirlar/roller/TurkceSesModu_AWACS.csv"], "Türkçe Ses Modu (AWACS)"),
    "TurkceSesModu_Tanker": ([KOK.parent / "satirlar/roller/TurkceSesModu_Tanker.csv"], "Türkçe Ses Modu (Tanker)"),
    "TurkceSesModu_JTAC": ([KOK.parent / "satirlar/roller/TurkceSesModu_JTAC.csv"], "Türkçe Ses Modu (JTAC)"),
    "TurkceSesModu_GroundCrew": ([KOK.parent / "satirlar/roller/TurkceSesModu_GroundCrew.csv"], "Türkçe Ses Modu (Yer ekibi)"),
}

# ---------------------------------------------------------------- Türkçe çağrı adları
# (ingilizce, türkçe, tür). Kısa, askerî, telsizde net ve birbirine benzemeyen adlar.
# Yalnızca SESTE değişir: menü/altyazıdaki çağrı adı oyunun derlenmiş veritabanından (v.Name) gelir;
# uçuş adları görev editörüyle ortak dcs.mo kaydını kullanır, AWACS/tanker/JTAC adları hiç gettext'ten geçmez.
CAGRI_ADLARI = [
    # uçuş (savaş uçağı grupları)
    ("Enfield", "Yıldırım", "uçuş"), ("Springfield", "Şahin", "uçuş"), ("Uzi", "Doğan", "uçuş"),
    ("Colt", "Tay", "uçuş"), ("Dodge", "Akbaba", "uçuş"), ("Ford", "Bora", "uçuş"), ("Chevy", "Çelik", "uçuş"),
    ("Pontiac", "Pars", "uçuş"), ("Hawg", "Balyoz", "uçuş"), ("Boar", "Toros", "uçuş"), ("Pig", "Bodur", "uçuş"),
    ("Tusk", "Hançer", "uçuş"), ("Viper", "Engerek", "uçuş"), ("Venom", "Zehir", "uçuş"), ("Lobo", "Sırtlan", "uçuş"),
    ("Cowboy", "Akıncı", "uçuş"), ("Python", "Ejder", "uçuş"), ("Rattler", "Çıngırak", "uçuş"),
    ("Panther", "Panter", "uçuş"), ("Wolf", "Kurt", "uçuş"), ("Weasel", "Gelincik", "uçuş"), ("Wild", "Vahşi", "uçuş"),
    ("Ninja", "Gölge", "uçuş"), ("Jedi", "Usta", "uçuş"), ("Hornet", "Arı", "uçuş"), ("Squid", "Ahtapot", "uçuş"),
    ("Ragin", "Öfke", "uçuş"), ("Roman", "Lejyon", "uçuş"), ("Sting", "İğne", "uçuş"), ("Jury", "Divan", "uçuş"),
    ("Jokey", "Şakacı", "uçuş"), ("Ram", "Koç", "uçuş"), ("Hawk", "Atmaca", "uçuş"), ("Devil", "Şeytan", "uçuş"),
    ("Check", "Damga", "uçuş"), ("Snake", "Yılan", "uçuş"),
    # AWACS
    ("Overlord", "Barış Kartalı", "AWACS"), ("Magic", "Tılsım", "AWACS"), ("Wizard", "Sihirbaz", "AWACS"),
    ("Focus", "Odak", "AWACS"), ("Darkstar", "Gecekuşu", "AWACS"),
    # tanker
    ("Texaco", "Pınar", "tanker"), ("Arco", "Irmak", "tanker"), ("Shell", "Sarnıç", "tanker"),
    # JTAC
    ("Axeman", "Baltacı", "JTAC"), ("Darknight", "Zifiri", "JTAC"), ("Warrior", "Savaşçı", "JTAC"),
    ("Pointer", "İşaretçi", "JTAC"), ("Eyeball", "Gözcü", "JTAC"), ("Moonbeam", "Ayışığı", "JTAC"),
    ("Whiplash", "Kamçı", "JTAC"), ("Finger", "Parmak", "JTAC"), ("Pinpoint", "Nişangâh", "JTAC"),
    ("Ferret", "Sansar", "JTAC"), ("Shaba", "Şaba", "JTAC"), ("Playboy", "Çapkın", "JTAC"),
    ("Hammer", "Çekiç", "JTAC"), ("Jaguar", "Jaguar", "JTAC"), ("Deathstar", "Azrail", "JTAC"),
    ("Anvil", "Örs", "JTAC"), ("Firefly", "Ateşböceği", "JTAC"), ("Mantis", "Avcı", "JTAC"),
    ("Badger", "Porsuk", "JTAC"),
    # gemi (Supercarrier) ve gemi rolleri
    ("Old Salt", "Deniz Kurdu", "gemi"), ("Ike", "Komutan", "gemi"), ("Gold Eagle", "Altın Pençe", "gemi"),
    ("Rough Rider", "Yaman Süvari", "gemi"), ("Union", "Birlik", "gemi"), ("Warfighter", "Cengâver", "gemi"),
    ("Courage", "Cesaret", "gemi"), ("Lone Warrior", "Yalnız Er", "gemi"), ("Freedom", "Özgürlük", "gemi"),
    ("Avenger", "İntikam", "gemi"), ("Marshal", "Marşal", "gemi rolü"), ("Tower", "Kule", "gemi rolü"),
    ("Approach", "Yaklaşma", "gemi rolü"), ("Mother", "Gemi", "gemi rolü"),
]
CAGRI = {e: t for e, t, _ in CAGRI_ADLARI}


def cagri_csv_yaz(hedef=KOK.parent / "satirlar/cagri_adlari.csv"):
    with open(hedef, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ingilizce_editor", "turkce_ses", "tur", "menu_altyazi"])
        for e, t, tur in CAGRI_ADLARI:
            w.writerow([e, t, tur, "İngilizce kalır (veritabanı/editörle ortak)"])
    return hedef


# ---------------------------------------------------------------- yol -> ses
def ses_anahtari(dcs_yolu):
    """Dosya yolundan rol sesi: PLAYER, ATC, AWACS, TANKER, JTAC, GROUND, BETTY, W1..W3, A1..A3."""
    p = dcs_yolu.replace("\\", "/")
    if p.startswith("Effects/"):
        return "BETTY"
    parca = p.split("/")
    if len(parca) < 4 or parca[0] != "Speech":
        raise ValueError(f"tanınmayan yol: {dcs_yolu}")
    rol = parca[3]
    if rol == "WINGMAN":
        return "W" + parca[4]
    if rol == "Allied Flight":
        if parca[4].upper() != "USA":
            raise ValueError(f"beklenmeyen aksan: {dcs_yolu}")
        return "A" + parca[5]
    return {"PLAYER": "PLAYER", "ATC": "ATC", "AWACS": "AWACS", "TANKER": "TANKER", "JTAC": "JTAC",
            "Ground Crew": "GROUND"}[rol]


def okunus_duzelt(dcs_yolu, okunus):
    """Çağrı adı dosyaları Türkçe çağrı adıyla okunur."""
    p = Path(dcs_yolu)
    if p.parent.name == "Callsign" and p.stem in CAGRI:
        return CAGRI[p.stem]
    return okunus


def acil_tablosu():
    """dcs_yolu -> acil okunuş (satirlar/acil_mesajlar.csv; araclar/acil_sinifla.py üretir)."""
    if not ACIL_CSV.is_file():
        return {}
    with open(ACIL_CSV, encoding="utf-8-sig", newline="") as f:
        return {r["dcs_yolu"]: r["okunus_acil"] for r in csv.DictReader(f, delimiter=";")}


def satirlar(csvler, acil=None):
    """acil: dcs_yolu -> acil okunuş; eşleşen satır "acil": True ve acil okunuşla döner."""
    acil = acil or {}
    out = []
    for c in csvler:
        with open(c, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f, delimiter=";"):
                yol = (r.get("dcs_yolu") or "").strip()
                ok = (r.get("okunus") or r.get("turkce") or r.get("metin") or "").strip()
                if yol and ok:
                    ses = ses_anahtari(yol)
                    a = acil.get(yol) if ses not in ("PLAYER", "BETTY") else None
                    out.append({"dcs_yolu": yol, "okunus": a or okunus_duzelt(yol, ok),
                                "ingilizce": (r.get("ingilizce") or Path(yol).stem).strip(),
                                "ses": ses, "acil": bool(a)})
    return out


def tum_satirlar(acil=True):
    tablo = acil_tablosu() if acil else {}
    return {mod: satirlar(csvler, tablo) for mod, (csvler, _) in MODLAR.items()}


def ses_tanimi(sesler_, r):
    """Satırın etkin ses tanımı: acil satırda "ton": "acil" eklenir (önbellek anahtarı da ayrışır)."""
    t = sesler_[r["ses"]]
    return {**t, "ton": "acil"} if r.get("acil") else t


def sesler():
    return json.loads(SESLERIM.read_text(encoding="utf-8"))


def anahtar(ses_tanimi, metin):
    """Önbellek anahtarı: ses tanımı + metin + işleme sürümü."""
    return hashlib.sha1(json.dumps(["v04-1", ses_tanimi, metin], sort_keys=True, ensure_ascii=False)
                        .encode("utf-8")).hexdigest()[:16]
