"""Supercarrier ve Combined Arms konuşma satırlarını üretir -> satirlar/ucaklar/{Supercarrier,CombinedArms}.csv

Kaynak (salt okunur keşif):
  Supercarrier   Scripts/Speech/common.lua, common_events.lua, NATO.lua: İngilizce metin + dosya adı (KESİN)
  Combined Arms  Doc/Sounds/sdef_and_wave_list.txt: yalnızca dosya ve olay adı. Adı cümleyi açıkça veren
                 dosyalar KESİN-ANLAM, vurgusu/ifadesi bilinmeyen çeşitler TAHMİN.
Sondaki virgül: ses, oyunda başka sesle birleşerek devam eder.
"""
import csv

from rol_sozluk import sayi_oku as yaziyla
from v04_ortak import CAGRI, KOK

HEDEF = KOK.parent / "satirlar" / "ucaklar"
GEMI = {68: "Old Salt", 69: "Ike", 70: "Gold Eagle", 71: "Rough Rider", 72: "Union", 73: "Warfighter",
        74: "Courage", 75: "Lone Warrior", 76: "Freedom", 77: "Avenger"}
RAKAM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]


def marshal():
    s = []
    for n in range(1, 11):
        s.append((f"visibility_is_{n}", f"mother's weather is visibility {n} miles", f"Gemide görüş {yaziyla(n)} mil,"))
    s.append(("visibility_is_11", "mother's weather is visibility ten plus miles", "Gemide görüş on milden fazla,"))
    for n in range(1, 11):
        s.append((f"MARSHAL{n}K", f"{n} thousand, altimeter is", f"{yaziyla(n * 1000)} feet, altimetre,"))
    s.append(("MARSHAL10K+", "ten thousand plus, altimeter is", "on bin feet üzerinde, altimetre,"))
    s += [("clear", "clear", "Hava açık,"), ("altimeter_is", "altimeter is", "altimetre,"),
          ("clouds_scattered", "scattered clouds at", "Parçalı bulut,"), ("solid_layer", "solid layer at", "Kapalı bulut,"),
          ("case_I_recovery_expected_BRC", "CASE one recovery, expected BRC",
           "Birinci usul iniş, beklenen gemi rotası,")]
    for n, ad in GEMI.items():
        s += [(f"MARSHAL-{n}-CASE2", f"{ad} marshal, CASE two recovery, CV-1 approach, expected BRC",
               f"{CAGRI[ad]} Marşal, ikinci usul iniş, birinci yaklaşma, beklenen gemi rotası,"),
              (f"MARSHAL-{n}-CASE3", f"{ad} marshal, CASE three recovery, CV-1 approach",
               f"{CAGRI[ad]} Marşal, üçüncü usul iniş, birinci yaklaşma,")]
    s += [("MARSHAL-MOTHERS", "Marshal mother's", "Bekleme noktası, gemiden,"), ("RADIAL", "radial", "radyal,"),
          ("DME_angels", "DME, angels", "mil, bin feet olarak irtifa,"),
          ("EAT_TIME", "Expected approach time is", "Beklenen yaklaşma saati,"),
          ("MARSHAL-15", "Approach button is 15", "Yaklaşma kanalı on beş."),
          ("expect_fb", "expected final bearing", "beklenen son yaklaşma yönü,"),
          ("report_see_me_at_10", "report see me at 10.", "On milde gemiyi görünce bildir."),
          ("SWITCH_TOWER", "update state, switch tower", "Yakıtını bildir, Kule'ye geç."),
          ("READBACK", "readback correct.", "Tekrar doğru."), ("ROGER_STATE", "roger, state", "Anlaşıldı, yakıt,"),
          ("RADAR", "radar contact", "radar teması,"),
          ("MARSHAL-FINAL", "miles, expected final bearing", "mil, beklenen son yaklaşma yönü,"),
          ("SWITCH_APP", "switch approach.", "Yaklaşma'ya geç.")]
    return s


KULE = [
    ("tower_roger", "Tower, Roger.", "Kule, anlaşıldı."), ("case", "case", "iniş usulü,"),
    ("in effect", "in effect", "geçerli."), ("BRC", "BRC is", "gemi rotası,"),
    ("tower_CHARLIE", "signal is Charlie", "İşaret Çarli, inişe gel."),
    ("FINAL", "final bearing", "son yaklaşma yönü,"), ("approach", "approach", "yaklaşma,"),
    ("RADAR_CONTACT", "final radar contact", "son yaklaşmada radar teması,"), ("miles", "miles", "mil kala,"),
    ("ACLS", "ACLS lock on", "Otomatik iniş kilidi,"), ("SAY_NEEDLES", "say needles.", "İbreleri bildir."),
    ("CALL_THE_BALL", "three quarter mile, call the ball.", "Topu bildir."),
    ("BELOW_GP", "below glidepath", "Süzülüşün altındasın,"), ("ON_GP", "on glidepath", "Süzülüş tamam,"),
    ("ABOVE_GP", "above glidepath", "Süzülüşün üstündesin,"),
    ("LEFT_OF_CRS", "left of course", "hattın solundasın,"), ("ON_CRS", "on course", "hat tamam,"),
    ("RIGHT_OF_CRS", "right of course", "hattın sağındasın,"), ("ROGER", "roger", "Anlaşıldı."),
    ("FLY_THE_BULL", "fly bullseye.", "Bulzay ibresini takip et."),
    ("CONCUR", "Concur, Fly Mode 2.", "Doğru, ikinci modda uç."),
    ("APPROACH_GLIDEPATH", "approaching glidepath.", "Süzülüşe yaklaşıyorsun."),
]
KALKIS = [("DEPARTURE-REPORT", "radar contact, altimeter 29.92.", "Radar teması, altimetre yirmi dokuz doksan iki."),
          ("SWITCH", "cleared to switch.", "Frekans değiştirebilirsin.")]


def lso():
    s = [("LSO-ROGER-BALL", "Roger ball", "Top tamam.")]
    for n in range(21, 31):
        s += [(f"LSO-ROGERBALL-{n}", f"Roger ball, {n} knots", f"Top tamam, {yaziyla(n)} not."),
              (f"LSO-ROGERBALL-{n}-ANGLE", f"Roger ball, {n} knots, down the angle", f"Top tamam, {yaziyla(n)} not, açıdan.")]
    s += [("LSO-LOW", "you are low", "Alçaksın!"), ("LSO-LITTLE-LOW", "you are little low", "Biraz alçak!"),
          ("LSO-ON-GLIDESLOPE", "you are on glideslope", "Süzülüş tamam."),
          ("LSO-LITTLE-HIGH", "you are little high", "Biraz yüksek!"), ("LSO-HIGH", "you are high", "Yüksektesin!"),
          ("LSO-LINED-UP-RIGHT", "you are lined up right", "Sağdasın!"),
          ("LSO-LITTLE-COME-LEFT", "little come left", "Hafif sola!"),
          ("LSO-CENTER", "you are on centerline", "Hat tamam."),
          ("LSO-LITTLE-RIGHT", "little right for line up", "Hafif sağa!"),
          ("LSO-LINED-UP-LEFT", "you are lined up left", "Soldasın!"), ("LSO-FLY-THE-BALL", "fly the ball", "Topu takip et!"),
          ("wave off, gear", "wave off, gear", "Pas geç, iniş takımı!"),
          ("wave off, flaps", "wave off, flaps", "Pas geç, flaplar!"),
          ("LSO-WAVE-OFF", "Wave off, wave off, wave off", "Pas geç! Pas geç!"),
          ("LSO-GOING-HIGH", "You are going high", "Yükseliyorsun!"), ("LSO-GOING-LOW", "You are going low", "Alçalıyorsun!"),
          ("LSO-DRIFTING-LEFT", "You drifting left", "Sola kayıyorsun!"),
          ("LSO-DRIFTING-RIGHT", "You drifting right", "Sağa kayıyorsun!"), ("LSO-FAST", "You are fast", "Hızlısın!"),
          ("LSO-SLOW", "You are slow", "Yavaşsın!"), ("Easy with the nose", "Easy with the nose", "Burnu yumuşat!"),
          ("LSO-EASY-WINGS", "Easy with your wings", "Kanatları yumuşat!"), ("LSO-EASY", "Easy with it", "Yumuşak!"),
          ("LSO-POWER", "Power", "Güç!"), ("LSO-POWER-", "power, Power", "Güç! Güç!"),
          ("LSO-POWER-POWER-POWER", "power, Power, POWER", "Güç! Güç! Güç!"),
          ("LSO-RIGHT-LINEUP", "Right for lineup", "Hizaya sağ!"), ("COME_LEFT", "Come left", "Hizaya sol!"),
          ("LSO-WAVE-OFF-FOUL", "Wave off, wave off, wave off, foul deck", "Pas geç! Güverte dolu!"),
          ("LSO-BOLTER", "Bolter! Bolter! Bolter!", "Tutmadı! Tam güç!"),
          ("NOTAUTHORIZED", "You are not authorized to land", "İnişe yetkin yok.")]
    return s


PILOT = [
    ("marshal", "Marshal", "Marşal,"), ("mom", "Marking mom's", "Gemiye göre yerim,"),
    ("angels", "angels", "bin feet olarak irtifa,"), ("PLAYER-ANGELS", "angels", "bin feet olarak irtifa,"),
    ("flight_of_1", "flight of one", "bir uçak,"), ("flight_of_2", "flight of two", "iki uçaklık kol,"),
    ("flight_of_3", "flight of three", "üç uçaklık kol,"), ("flight_of_4", "flight of four", "dört uçaklık kol,"),
    ("low_state", "low state", "en düşük yakıt,"), ("state", "state", "yakıt,"),
    ("hands", "holding hands with", "kolda benimle,"), ("SEE_YOU", "see you at 10.", "On milde gemi görüldü."),
    ("TOWER", "Tower", "Kule,"), ("OVERHEAD", "overhead, angels", "gemi üstündeyim, bin feet olarak irtifa,"),
    ("airborn", "airborne", "havalandım."), ("PASSING_25", "passing two point five, Kilo.", "iki bin beş yüz feet geçiliyor, Kilo."),
    ("marshal_on", "marshal on the", "bekleme noktası,"), ("dme", "DME, angels", "mil, bin feet olarak irtifa,"),
    ("EAT_TIME_IS", "expected approach time is", "beklenen yaklaşma saati,"),
    ("approach_button", "approach button is 15.", "yaklaşma kanalı on beş."),
    ("established", "established angels", "yerleştim, bin feet olarak irtifa,"), ("commence", "commencing", "yaklaşmaya başlıyorum,"),
    ("altimeter", "altimeter", "altimetre,"), ("checking_in", "checking in", "giriş bildiriyorum,"), ("miles", "miles", "mil."),
    ("PLATFORM", "platform", "Platform."), ("Kiss_off", "Kiss Off", "Koldan ayrıl."), ("clara", "Clara", "Clara, top görünmüyor."),
    ("ball", "Ball", "Top,"), ("needles", "needles", "ibreler,"),
    ("down_left", "down and left", "aşağıda ve solda."), ("down_on", "down and on", "aşağıda ve ortada."),
    ("down_right", "down and right", "aşağıda ve sağda."), ("ON_LEFT", "on and left", "ortada ve solda."),
    ("ON_ON", "on and on", "ikisi de ortada."), ("ON_RIGHT", "on and right", "ortada ve sağda."),
    ("UP_LEFT", "up and left", "yukarıda ve solda."), ("UP_ON", "up and on", "yukarıda ve ortada."),
    ("UP_RIGHT", "up and right", "yukarıda ve sağda."),
] + [(f"{k}_b", f"{ad.lower()} ball", f"{ad}, top,") for k, ad in
     [("h", "Hornet"), ("t", "Tomcat"), ("ha", "Hawkeye"), ("v", "Viking"), ("p", "Phantom"), ("g", "Greyhound"),
      ("l", "Lightning"), ("pr", "Prowler"), ("s", "Skyhawk")]]


def sayilar(rol, buyuk=False):
    s = [(f"Digits/{i}", RAKAM[i], yaziyla(i)) for i in range(10)] + [("Digits/point", "point", "virgül")]
    if buyuk:
        s += [(f"Numbers/{n}", str(n), yaziyla(n)) for n in
              [*range(10, 21), *range(30, 100, 10), *range(100, 1000, 100), *range(1000, 10000, 1000)]]
        s.append(("Numbers/1000s", "thousand", "bin"))
    return [(f"Speech/ENG/Common/{rol}/{ad}-{ek}.ogg", en, tr,
             tr + ("." if ek == "end" and ad != "Digits/point" else ","), "KESİN")
            for ad, en, tr in s for ek in ("begin", "continue", "end")]


def supercarrier():
    out = []
    for rol, liste in [("ATC_NAVY_Marshal", marshal()), ("ATC_NAVY_Approach_Tower", KULE), ("ATC_NAVY_Departure", KALKIS),
                       ("ATC_NAVY_LSO", lso()), ("NAVY_Player", PILOT)]:
        for ad, en, tr in liste:
            okunus = OKUNUS.get(tr, tr)
            for k, v in (("Clara", "Klara"), ("feet", "fit")):
                okunus = okunus.replace(k, v)
            out.append((f"Speech/ENG/Common/{rol}/Messages/{ad}.ogg", en, tr.rstrip(","), okunus, "KESİN"))
        if rol != "ATC_NAVY_LSO":
            out += sayilar(rol, rol == "NAVY_Player")
    out.append(("Speech/ENG/Common/NAVY_Player/for.ogg", "for", "mesafe", "mesafe", "KESİN"))
    return out


OKUNUS = {f"{ad}, top,": f"{ok}, top," for ad, ok in [
    ("Hornet", "Hornet"), ("Tomcat", "Tomket"), ("Hawkeye", "Hokay"), ("Viking", "Viking"), ("Phantom", "Fantom"),
    ("Greyhound", "Greyhaund"), ("Lightning", "Laytning"), ("Prowler", "Pravlır"), ("Skyhawk", "Skayhok")]}
SILAH = {"COAX": ("coax", "eş eksenli"), "HEAT": ("heat", "çukur imla"), "MISSILE": ("missile", "füze"),
         "SABOT": ("sabot", "zırh delici")}
HEDEFLER = {"CHOPPER": ("chopper", "helikopter"), "PC": ("PC", "zırhlı araç"), "PLANE": ("plane", "uçak"),
            "TANK": ("tank", "tank"), "TROOPS": ("troops", "piyade"), "TRUCK": ("truck", "kamyon")}
NISANCI = {
    "Been hit": ["Vurulduk!", "İsabet aldık!", "Bize isabet etti!", "Vurulduk, vurulduk!", "İsabet var, vurulduk!"],
    "Destroyed": ["Hedef imha!", "İmha edildi!", "Hedef yok edildi!", "Hedef imha edildi!", "Vurduk, imha!"],
    "Enemy is burning": ["Düşman yanıyor!", "Hedef yanıyor!", "Yanıyor!", "Düşman alev aldı!", "Hedef alev aldı!"],
    "Hit": ["İsabet!", "Hedefe isabet!", "Vurdum!", "Tam isabet!", "İsabet var!"],
    "NoPenetration": ["Delmedi!", "Zırhı delmedi!", "Mermi sekti!", "Zırh delinmedi!", "Sekti, delmedi!"],
    "Penetration": ["Zırh delindi!", "Zırhı deldi!", "Deldi!", "Mermi zırhı deldi!", "Delindi!"],
    "Under fire": ["Ateş altındayız!", "Bize ateş ediyorlar!", "Üzerimize ateş var!", "Düşman ateşi!", "Ateş altında kaldık!"],
}
NISANCI_EN = {"Been hit": "We've been hit!", "Destroyed": "Target destroyed!", "Enemy is burning": "Enemy is burning!",
              "Hit": "Target hit!", "NoPenetration": "No penetration!", "Penetration": "Armor penetrated!",
              "Under fire": "We are under fire!"}


def combined_arms():
    out = []
    for n in (1, 2):
        for sk, (se, st) in SILAH.items():
            for hk, (he, ht) in HEDEFLER.items():
                tr = f"Nişancı, {st}, {ht}!"
                out.append((f"Intercom/ENG/Commander/{n}/DESIGNATE_{sk}_{hk}.ogg", f"Gunner, {se}, {he}!", tr, tr, "KESİN-ANLAM"))
    for ad, en, tr, g in [
            ("ENG/Gunner/TARGET_CEASE_FIRE1", "Target, cease fire!", "Hedef imha, ateş kes!", "KESİN-ANLAM"),
            ("ENG/Gunner/TARGET_CEASE_FIRE2", "Target, cease fire!", "Hedef vuruldu, ateş kes!", "KESİN-ANLAM"),
            ("ENG/Gunner/TARGET_REENGAGE1", "Target, re-engage!", "İsabet, tekrar ateş!", "KESİN-ANLAM"),
            ("ENG/Gunner/TARGET_REENGAGE2", "Target, re-engage!", "Hedefe tekrar ateş!", "KESİN-ANLAM"),
            ("ENG/Loader/UP", "Up!", "Hazır!", "KESİN-ANLAM"), ("ENG/Loader/UP2", "Up!", "Top hazır!", "TAHMİN"),
            ("RUS/Loader/Loaded", "Loaded!", "Dolduruldu!", "KESİN-ANLAM"),
            ("RUS/Loader/Locked and loaded", "Locked and loaded!", "Dolduruldu, kilitlendi!", "KESİN-ANLAM"),
            ("RUS/Loader/Ready", "Ready!", "Hazır!", "KESİN-ANLAM"),
            ("RUS/Loader/Ready to fire", "Ready to fire!", "Ateşe hazır!", "KESİN-ANLAM"),
            ("RUS/Loader/Ready2", "Ready!", "Top hazır!", "TAHMİN")]:
        out.append((f"Intercom/{ad}.ogg", en, tr, tr, g))
    for ad, liste in NISANCI.items():
        for i, tr in enumerate(liste, 1):
            out.append((f"Intercom/RUS/Gunner/{ad}{i}.ogg", NISANCI_EN[ad], tr, tr, "KESİN-ANLAM" if i == 1 else "TAHMİN"))
    return out


def main():
    for ad, s in [("Supercarrier", supercarrier()), ("CombinedArms", combined_arms())]:
        yollar = [x[0].lower() for x in s]
        if len(yollar) != len(set(yollar)):
            raise SystemExit(f"{ad}: yinelenen yol {sorted({y for y in yollar if yollar.count(y) > 1})}")
        with open(HEDEF / f"{ad}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["dcs_yolu", "orijinal", "turkce", "okunus", "guven"])
            w.writerows(s)
        print(ad, len(s), "satır;", len({x[3] for x in s}), "farklı okunuş")


if __name__ == "__main__":
    main()
