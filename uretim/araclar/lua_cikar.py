"""DCS Scripts/Speech/*.lua dosyalarından rol bazında ses parçalarını çıkarır (salt okuma).

Çıktı: <cikti_csv> sütunları  rol ; klasor ; dosya ; altyazi ; kaynak
  rol    : PLAYER, WINGMAN, FLIGHT, AWACS, TANKER, JTAC, GROUND_CREW
  klasor : '' (rol kökü) | Messages | Callsign | Digits | Numbers | Alphabet | Target | Weapon | AirDefence ...
  dosya  : uzantısız ses dosyası adı (DCS'in aradığı ad)
  altyazi: _('...') içindeki gettext metni (altyazı/.po için), yoksa boş

Rol ataması üst düzey Lua bloklarına göre yapılır (aşağıdaki BLOK_ROLLERI); bir parçanın
birden fazla role yazılması zararsızdır (kullanılmayan dosya oyunda yok sayılır).
"""
import csv
import re
import sys
from pathlib import Path

HEPSI = ["PLAYER", "WINGMAN", "FLIGHT", "AWACS", "TANKER", "JTAC"]

# (dosya, üst düzey blok adı) -> roller. Listede olmayan bloklar HEPSI'ne gider.
BLOK_ROLLERI = {
    "NATO.lua": {
        "PhoneticAlphabet": ["JTAC", "PLAYER"], "Time": ["JTAC", "PLAYER"], "MGRS": ["JTAC", "PLAYER"],
        "ClientAndTankerHandler": ["TANKER", "PLAYER"], "IntentToRefuelHandler": ["TANKER", "PLAYER"],
        "ClearedPreContactHandler": ["TANKER", "PLAYER"], "ChicksInTowHandler": ["TANKER", "PLAYER"],
        "AWACSpictureHandler": ["AWACS", "PLAYER"], "AWACSVectorToBullseyeHandler": ["AWACS", "PLAYER"],
        "AWACSBullVectorHandler": ["AWACS", "PLAYER"],
        "Inbound": [],  # ATC modunda
        "handlersTable": [], "rangeHandlersTable": [],
        "*JTAC": ["JTAC", "PLAYER"],  # 390-1347 arası JTAC/CAS blokları
    },
    "common.lua": {
        "WingmanMessageHandler": ["WINGMAN", "PLAYER"], "BearingOClock": ["WINGMAN", "FLIGHT"],
        "WingmanBearingHandler": ["WINGMAN"], "WingmanContactHandler": ["WINGMAN"],
        "AirbaseName": [], "ATCToLeaderHandler": [], "airdromeNames": [],
        "ToWingmen": ["PLAYER"],
        "ClientAndAWACSHandler": ["AWACS", "PLAYER"], "ClientToAWACSHandler": ["PLAYER"],
        "AWACSToClientHandler": ["AWACS"], "AWACSTargetBullseye": ["AWACS"], "AWACSTargetDir": ["AWACS"],
        "AWACSbanditBearingHandler": ["AWACS"], "AWACSContactAffiliation": ["AWACS"],
        "StartEndHandler": [], "Start_Sender_Callsign_End_Handler": [], "Start_Receiver_Callsign_End_Handler": [],
        "LeaderToATCHandler": [], "role": [], "language": [], "languageByCountry": [], "accentTable": [],
        "airdromeNameVariants": [], "unitSystems": [], "unitSystemByCountry": [],
        "USNAVYPlayerAircraftCallsign": [],
        "*FLIGHT": ["FLIGHT", "WINGMAN"],  # TargetShortDescription .. TurnStopHandler
        "*handlers": None,  # handlersTable içinde yorum satırına göre
    },
}
FLIGHT_BLOKLARI = {"TargetShortDescription", "FlightMessageHandler", "PassingWaypointHandler",
                   "OnStationHandler", "DepartingWaypointHandler", "TargetHandler", "EngagingHandler",
                   "BanditHandler", "RTBHandler", "MemberDownHandler", "TurnPreStartHandler",
                   "TurnStartHandler", "TurnStopHandler"}

# handlersTable/rangeHandlersTable içindeki "--A -> B" yorumları -> konuşan rol
YORUM_ROL = [
    (r"PLAYER\s*->\s*WINGMAN", ["PLAYER"]), (r"WINGMAN\s*->\s*PLAYER", ["WINGMAN"]),
    (r"PLAYER\s*->\s*AWACS", ["PLAYER"]), (r"AWACS\s*->\s*PLAYER", ["AWACS"]),
    (r"PLAYER\s*->\s*TANKER|Player\s*->\s*Tanker", ["PLAYER"]), (r"TANKER\s*->\s*PLAYER|Tanker\s*->\s*Player", ["TANKER"]),
    (r"PLAYER\s*->\s*JTAC|Player\s*->\s*JTAC", ["PLAYER"]), (r"JTAC\s*->\s*Player|JTAC\s*->\s*PLAYER", ["JTAC"]),
    (r"PLAYER\s*->\s*GROUND CREW", ["PLAYER"]), (r"GROUND CREW\s*->\s*PLAYER", ["GROUND_CREW"]),
    (r"PLAYER\s*->\s*ATC|ATC\s*->\s*PLAYER|NAVY|LSO|Marshal", []),
    (r"AI flight|Flight", ["FLIGHT"]), (r"BETTY|ALMAZ|RI65|Mi8|Autopilot|ExternalCargo|VMU|RITA", []),
]

UST_BLOK = re.compile(r"^(?:local\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\{")
YORUM = re.compile(r"^\s*--\s*(.+?)\s*$")
# {_('altyazi'), 'dosya' ...}  veya  {"metin", 'dosya'}  veya  { empty_string, '_end' }
_S = r"((?:\\.|(?!\{q}).)*)"  # kaçışlı tırnakları da kapsayan dize gövdesi
CIFT = re.compile(r"\{\s*(?:_\(\s*(['\"])" + _S.format(q=1) + r"\1(?:\s*,\s*['\"][^'\"]*['\"])?\s*\)|(['\"])"
                  + _S.format(q=3) + r"\3|empty_string)\s*,\s*(['\"])" + _S.format(q=5) + r"\5")


def kacis_coz(s):
    return s.replace("\\'", "'").replace('\\"', '"').replace("\\n", "\n")
PHRASE_YENI = re.compile(r"\b(Phrase|PhraseRandom|Phrases)\s*:\s*new\s*\(")


def dengeli_arguman(metin, bas):
    """metin[bas] '(' sonrası; eşleşen ')' konumuna kadar olan argüman metnini döndürür."""
    derinlik, i, tirnak = 1, bas, None
    while i < len(metin):
        c = metin[i]
        if tirnak:
            if c == "\\":
                i += 1
            elif c == tirnak:
                tirnak = None
        elif c in "'\"":
            tirnak = c
        elif c == "(":
            derinlik += 1
        elif c == ")":
            derinlik -= 1
            if derinlik == 0:
                return metin[bas:i]
        i += 1
    return metin[bas:]


def klasor_bul(arg):
    """Phrase:new({...}, 'Dir') argümanından son tablo dışındaki klasör adını bulur."""
    derinlik, i, tirnak = 0, 0, None
    son = -1
    while i < len(arg):
        c = arg[i]
        if tirnak:
            if c == "\\":
                i += 1
            elif c == tirnak:
                tirnak = None
        elif c in "'\"":
            tirnak = c
        elif c == "{":
            derinlik += 1
        elif c == "}":
            derinlik -= 1
            if derinlik == 0:
                son = i
        i += 1
    kalan = arg[son + 1:] if son >= 0 else ""
    m = re.match(r"\s*,\s*(['\"])(.*?)\1", kalan)
    return (m.group(2) if m else ""), arg[: son + 1]


def ciftler(tablo_metni):
    for m in CIFT.finditer(tablo_metni):
        altyazi = kacis_coz(m.group(2) if m.group(2) is not None else (m.group(4) or ""))
        dosya = kacis_coz(m.group(6))
        yield altyazi, dosya


def lua_dosyasi(yol, ad, kayitlar):
    satirlar = yol.read_text(encoding="utf-8", errors="replace").splitlines()
    kurallar = BLOK_ROLLERI.get(ad, {})
    blok, roller = None, HEPSI
    satir_rol = []
    for no, s in enumerate(satirlar, 1):
        m = UST_BLOK.match(s)
        if m:
            blok = m.group(1)
            if blok in kurallar:
                roller = kurallar[blok]
            elif ad == "NATO.lua" and 390 <= no < 1348:
                roller = kurallar["*JTAC"]
            elif ad == "common.lua" and blok in FLIGHT_BLOKLARI:
                roller = kurallar["*FLIGHT"]
            else:
                roller = HEPSI
        if blok in ("handlersTable", "rangeHandlersTable"):
            y = YORUM.match(s)
            if y:
                for desen, r in YORUM_ROL:
                    if re.search(desen, y.group(1)):
                        roller = r
                        break
        satir_rol.append((blok, list(roller)))
    metin = "\n".join(satirlar)
    satir_bas = [0]
    for s in satirlar:
        satir_bas.append(satir_bas[-1] + len(s) + 1)

    import bisect
    for m in PHRASE_YENI.finditer(metin):
        arg = dengeli_arguman(metin, m.end())
        no = bisect.bisect_right(satir_bas, m.start())
        if satirlar[no - 1].lstrip().startswith("--"):
            continue
        blok, roller = satir_rol[no - 1]
        klasor, tablo = klasor_bul(arg)
        tur = m.group(1)
        if tur == "Phrases" and not CIFT.search(tablo):
            # Phrases:new({'L','R'}, nil, '') gibi çıplak dosya adları
            for d in re.findall(r"(['\"])(.*?)\1", tablo):
                for rol in roller:
                    kayitlar.append((rol, klasor, d[1], "", f"{ad}:{no}"))
            continue
        for altyazi, dosya in ciftler(tablo):
            if dosya == "":
                continue
            for rol in roller:
                kayitlar.append((rol, klasor, dosya, altyazi, f"{ad}:{no}"))


# common_events.lua bölümleri -> (konuşan rol)
OLAY_BOLUM = [
    ("wMsgLeaderToWingmen", "PLAYER", "WINGMAN"), ("wMsgLeaderToATC", "PLAYER", "ATC"),
    ("wMsgLeaderToAWACS", "PLAYER", "AWACS"), ("wMsgLeaderToTanker", "PLAYER", "TANKER"),
    ("wMsgLeaderToFAC", "PLAYER", "JTAC"), ("wMsgLeaderToJTAC", "PLAYER", "JTAC"),
    ("wMsgLeaderToCCC", "PLAYER", "CCC"), ("wMsgLeaderToGroundCrew", "PLAYER", "GROUND_CREW"),
    ("wMsgLeaderToNavyATC", "PLAYER_NAVY", "ATC"),
    ("wMsgWingmen", "WINGMAN", "WINGMAN"), ("wMsgFlight", "FLIGHT", "FLIGHT"),
    ("wMsgATC", "ATC", "ATC"), ("wMsgAWACS", "AWACS", "AWACS"), ("wMsgTanker", "TANKER", "TANKER"),
    ("wMsgFAC", "JTAC", "JTAC"), ("wMsgCCC", "CCC", "CCC"), ("wMsgGroundCrew", "GROUND_CREW", "GROUND_CREW"),
    ("wMsgBetty", "BETTY", "BETTY"),
]


def olaylar(yol, kayitlar):
    yigin = []
    for no, s in enumerate(yol.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if s.lstrip().startswith("--"):
            continue
        m = re.search(r"\[Message\.(wMsg[A-Za-z0-9_]*?)(Null|Maximum)\]", s)
        if m:
            if m.group(2) == "Null":
                yigin.append(m.group(1))
            elif yigin:
                yigin.pop()
            continue
        if not yigin:
            continue
        bolum = None
        if True:
            for b in reversed(yigin):
                for onek, konusan, muhatap in OLAY_BOLUM:
                    if b == onek:
                        bolum = (konusan, muhatap)
                        break
                if bolum:
                    break
        if bolum is None:
            continue
        for altyazi, dosya in ciftler(s):
            if dosya:
                kayitlar.append((bolum[0], "Messages", dosya, altyazi, f"common_events.lua:{no}|{bolum[1]}"))


def main():
    kok = Path(sys.argv[1])  # .../Scripts/Speech
    cikti = Path(sys.argv[2])
    kayitlar = []
    olaylar(kok / "common_events.lua", kayitlar)
    for ad in ("common.lua", "NATO.lua"):
        lua_dosyasi(kok / ad, ad, kayitlar)
    gorulen, tekil = set(), []
    for k in kayitlar:
        anahtar = k[:3]
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar)
        tekil.append(k)
    with open(cikti, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["rol", "klasor", "dosya", "altyazi", "kaynak"])
        w.writerows(tekil)
    from collections import Counter
    print(len(tekil), "kayıt;", Counter(k[0] for k in tekil))


if __name__ == "__main__":
    main()
