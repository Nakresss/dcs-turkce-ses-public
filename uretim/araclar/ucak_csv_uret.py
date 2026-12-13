"""Uçaklara özel uyarı ve mürettebat satırlarını üretir: satirlar/ucaklar/<uçak>.csv

Sütunlar: dcs_yolu ; orijinal ; turkce ; okunus ; guven
  KESİN        özgün metin oyunun konuşma tablosundan (Scripts/Speech/common_events.lua) ya da uçağın
               kılavuzundan doğrulandı
  KESİN-ANLAM  dosya, modülün kendi betiğinde anlamı açık bir anahtarla çağrılıyor; birebir özgün metin görünmüyor
  TAHMİN       yalnızca dosya adından çevrildi

Kaynaklar salt okunur: Scripts/Speech/common_events.lua, AH-64D PrestonAI_sound.lua,
Doc/Sounds/sdef_and_wave_list.txt. Anlamı açık olmayan dosyalar ATLANAN listesindedir ve CSV'ye girmez.
Kullanım: python araclar/ucak_csv_uret.py [--dcs <DCS klasörü>]
"""
import argparse
import collections
import csv
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "araclar"))
from rol_sozluk import sayi_oku  # noqa: E402

CIKTI = KOK.parent / "satirlar" / "ucaklar"
K, A, T = "KESİN", "KESİN-ANLAM", "TAHMİN"

# Türkçe metindeki kısaltmaların okunuşu (yazım -> okunuş)
OKUNUS = [(r"\bAPU\b", "a pe u"), (r"\bSA-(\d+)\b", lambda m: "sam " + sayi_oku(m[1])), (r"\bIFF\b", "ay ef ef"),
          (r"\bHawk\b", "Hok"), (r"\bPatriot\b", "Petriyot"), (r"\bRapier\b", "Rapiyer"), (r"\bHQ-7\b", "ha kü yedi"),
          (r"\b2S6\b", "iki se altı"), (r"\bZSU\b", "ze se u"), (r"\bZU\b", "ze u"), (r"\bSAM\b", "sam"),
          (r"\bAPR-39\b", "a pe re otuz dokuz"), (r"\bGPS\b", "ge pe se"), (r"\bAMAD\b", "amad"),
          (r"\bkt\b", "not"), (r"\bft\b", "fit"), (r"\bM(\d{3})\b", lambda m: "em " + sayi_oku(m[1])),
          (r"\d+", lambda m: sayi_oku(m[0]))]


def buyuk(s):
    """Türkçe baş harf: str.capitalize "iki"yi "Iki" yapar."""
    return {"i": "İ", "ı": "I"}.get(s[:1], s[:1].upper()) + s[1:]


def okunus(tr):
    for desen, yeni in OKUNUS:
        tr = re.sub(desen, yeni, tr)
    return re.sub(r"\s+", " ", tr).strip()


# ---------------------------------------------------------------- konuşma tablosu (KESİN)
BETTY = {
    "LeftEngineFire": "Sol motor yangını!", "RightEngineFire": "Sağ motor yangını!",
    "MaximumAngleOfAttack": "Azami hücum açısı!", "AngleOfAttackOverLimit": "Hücum açısı sınırın üstünde!",
    "MaximumG": "Azami G!", "GearDown": "İniş takımı aç!", "GearUp": "İniş takımı topla!",
    "MaximumSpeed": "Azami hız!", "MinimumSpeed": "Asgari hız!",
    "Missile3OClockLow": "Füze, saat üç, alçakta!", "Missile3OClockHigh": "Füze, saat üç, yüksekte!",
    "Missile6OClockLow": "Füze, saat altı, alçakta!", "Missile6OClockHigh": "Füze, saat altı, yüksekte!",
    "Missile9OClockLow": "Füze, saat dokuz, alçakta!", "Missile9OClockHigh": "Füze, saat dokuz, yüksekte!",
    "Missile12OClockLow": "Füze, saat on iki, alçakta!", "Missile12OClockHigh": "Füze, saat on iki, yüksekte!",
    "Bingo": "Yakıt kritik!", "Attitude Indication Failure": "Durum göstergesi arızası!",
    "RadarFailure": "Radar arızası!", "EOSFailure": "Elektro-optik sistem arızası!", "SystemsFailure": "Sistem arızası!",
    "TWSFailure": "Radar ikaz arızası!", "MLWSFailure": "Füze ikaz arızası!", "ECMFailure": "Karıştırıcı arızası!",
    "NCSFailure": "Seyrüsefer sistemi arızası!", "A ci eS failure. Take manual control":
    "Otomatik kumanda arızası! Kumandayı al!", "ThrottleBackLeftEngine": "Sol motor gazını kes!",
    "ThrottleBackRightEngine": "Sağ motor gazını kes!", "Power": "Güç!", "HydrolicsFailure": "Hidrolik arızası!",
    "Eject": "Atla! Atla!", "GOverLimit": "G sınırı aşıldı!", "Fuel1500": "Yakıt bin beş yüz.",
    "Fuel800": "Yakıt sekiz yüz.", "Fuel500": "Yakıt beş yüz.", "PullUp": "Burnu kaldır!",
    "LaunchAuthorised": "Atış serbest.", "MissileMissile": "Füze! Füze!", "ShootShoot": "Ateş! Ateş!",
    "FlightControls": "Uçuş kumandaları!", "WarningWarning": "Uyarı! Uyarı!", "Upravlay vrutchnuiy": "Kumandayı al!",
}
VMU = {
    "A10_VMU_Alert": "Alarm!", "A10_VMU_Altitude": "İrtifa! İrtifa!", "A10_VMU_APdiseng": "Uyarı, otomatik pilot!",
    "A10_VMU_Ceiling": "Tavan irtifası!", "A10_VMU_IFF": "IFF!", "A10_VMU_Obstacle": "Engel!",
    "A10_VMU_Pullup": "Burnu kaldır! Burnu kaldır!", "A10_VMU_Speedbrk": "Hava freni! Hava freni!",
}
ALMAZ = {
    "IS_READY": "Sesli ikaz sistemi hazır.", "WATCH_EKRAN": "Ekrana bak.", "THREAT": "Saldırı! Dikkat!",
    "CHECK_OIL_PRESS_LEFT_TRANSM": "Sol dişli kutusu yağ basıncını kontrol et.",
    "CHECK_OIL_PRESS_RIGHT_TRANSM": "Sağ dişli kutusu yağ basıncını kontrol et.",
    "LEFT_ENG_FIRE": "Sol motor yangını!", "RIGHT_ENG_FIRE": "Sağ motor yangını!", "APU_FIRE": "APU yangını!",
    "HYDRO_FIRE": "Hidrolik bölmesi yangını!", "FAN_FIRE": "Fan bölmesi yangını!",
    "LEFT_ENG_TORQUE": "Sol türbin aşırı devirde!", "RIGHT_ENG_TORQUE": "Sağ türbin aşırı devirde!",
    "DANGER_ENG_VIBR": "Tehlikeli motor titreşimi!", "DATA": "Hedef verisini al.",
    "MAIN_HYDRO": "Ana hidrolik arızası!", "COMMON_HYDRO": "Ortak hidrolik arızası!", "LOWER_GEAR": "İniş takımı aç!",
    "CHECK_MAIN_TRANSM": "Ana dişli kutusunu kontrol et.", "TURN_ON_BACKUP_TRANSP": "Yedek transponder kodunu aç.",
    "ELEC_ON_ACCUM": "Elektrik aküde.", "USE_TV": "Televizyonu kullan.",
    "USE_MANUAL_ATTACK_KI_TV": "Elle atışa geç, televizyonu kullan.",
    "FAILURE_WCS_ROCKET": "Silah kontrol arızası, roket!", "GUN_ACTUATOR_FAILURE": "Top tahrik arızası!",
    "MIN_FUEL": "Yakıt az!", "TURN_ON_ROTOR_ANTIICE": "Rotor buz önlemeyi aç.", "RADIO_ALT": "Radyo altimetre arızası!",
    "INS": "Ataletsel seyrüsefer arızası!", "TURN_ON_GRID_USE_FIXED_GUN": "Nişangâhı aç, sabit topu kullan.",
    "TURN_ON_DC_AC_CONVERT": "Akım çeviriciyi aç.", "CHECK_LEFT_TRANSM": "Sol dişli kutusunu kontrol et.",
    "CHECK_RIGHT_TRANSM": "Sağ dişli kutusunu kontrol et.", "ACTUATOR_OIL_PRESSURE": "Tahrik yağ basıncı düşük!",
    "FAILURE_LEFT_PROBE_HEATER": "Sol pitot ısıtma arızası!", "FAILURE_RIGHT_PROBE_HEATER": "Sağ pitot ısıtma arızası!",
    "DNS": "Doppler arızası!", "FAILURE_NAV_POSITION": "Seyrüsefer konum arızası!",
    "GENERATOR_FAILURE": "Jeneratör arızası!", "DC_RECTIF_FAILURE": "Doğrultucu arızası!",
    "ENG_DIGITAL_CONTROL_FAILURE": "Motor dijital kontrol arızası!", "LOW_COCKPIT_PRESSURE": "Kokpit basıncı düşük!",
    "NO_HYDRO_PRESSURE": "Hidrolik basıncı yok!", "FAILURE_AIRCOND": "Klima ve havalandırma arızası!",
    "FAILURE_ROTOR_ANTIICE": "Rotor buz önleme arızası!", "NO_MOV_GUN_STOP": "Top kilidi yok!",
}
RI65 = {
    "device RI-65 is without fail": "Sesli ikaz cihazı çalışıyor.", "left engine fire": "Sol motor yangını!",
    "right engine fire": "Sağ motor yangını!", "main transmission fire": "Ana dişli kutusu yangını!",
    "aircraft heater fire": "Isıtıcı yangını!", "switch off left engine": "Sol motoru kapat!",
    "switch off right engine": "Sağ motoru kapat!", "left engine vibration": "Sol motor titreşimi!",
    "right engine vibration": "Sağ motor titreşimi!", "main hydraulics failure": "Ana hidrolik arızası!",
    "emergency fuel": "Yakıt kritik!", "icing": "Buzlanma!", "transmission malfunction": "Dişli kutusu arızası!",
    "first generator failure": "Birinci jeneratör arızası!", "second generator failure": "İkinci jeneratör arızası!",
    "pump the feeder fuel tank failure": "Besleme deposu pompası arızası!",
    "pumps the main fuel tanks failure": "Ana depo pompaları arızası!", "board": "Borda",
    # yalnızca Mi-24P'de
    "apu fire": "APU yangını!", "common hydro": "Ortak hidrolik arızası!", "generator failure": "Jeneratör arızası!",
    "lower gear": "İniş takımı aç!",
}
RITA = {
    "left_engine_fire": "Sol motor yangını!", "right_engine_fire": "Sağ motor yangını!",
    "gearbox_fire": "Dişli kutusu yangını!", "550_kilos_remaining": "Beş yüz elli kilo kaldı.",
    "no_fuel_boost": "Yakıt takviyesi yok!", "overheat_left": "Sol motor aşırı sıcak!",
    "overheat_right": "Sağ motor aşırı sıcak!", "overspeed_left": "Sol motor aşırı devirde!",
    "overspeed_right": "Sağ motor aşırı devirde!", "gearbox_vibration": "Dişli kutusu titreşimi!",
    "altitude_altitude": "İrtifa! İrtifa!", "low_oil_pressure_left": "Sol motor yağ basıncı düşük!",
    "low_oil_pressure_right": "Sağ motor yağ basıncı düşük!", "oil_pressure_gearbox_low": "Dişli kutusu yağ basıncı düşük!",
    "high_oil_temperature_left": "Sol motor yağ sıcaklığı yüksek!",
    "high_oil_temperature_right": "Sağ motor yağ sıcaklığı yüksek!",
    "boost_hydraulic_system_failure": "Takviye hidrolik arızası!", "main_hydraulic_system_failure": "Ana hidrolik arızası!",
    "vibration_left": "Sol motor titreşimi!", "vibration_right": "Sağ motor titreşimi!",
    "DC_generator_failure": "Doğru akım jeneratörü arızası!", "IFF_failure": "IFF arızası!",
    "switch_IFF_mode": "IFF kipini değiştir.", "launch_launch": "Atış serbest!",
    "upper_inlet_open": "Üst hava alığı açık!", "air_intake_failure_left": "Sol hava alığı arızası!",
    "air_intake_failure_right": "Sağ hava alığı arızası!", "engine_left_in_standby_system": "Sol motor yedek sistemde.",
    "engine_right_in_standby_system": "Sağ motor yedek sistemde.", "air_data_system_failure": "Hava veri sistemi arızası!",
    "chips_left_engine": "Sol motorda talaş!", "chips_right_engine": "Sağ motorda talaş!",
    "fuel_pressure_left_high": "Sol yakıt basıncı yüksek!", "fuel_pressure_right_high": "Sağ yakıt basıncı yüksek!",
    "check_fuel_amount": "Yakıt miktarını kontrol et.", "no_equipment_cooling": "Teçhizat soğutması yok!",
    "check_gear": "İniş takımını kontrol et!", "oxygen_low": "Oksijen az!",
    "wing_drop_tanks_transfer_failure": "Kanat tankı aktarım arızası!", "skin_overtemperature": "Gövde aşırı sıcak!",
    "canopy_canopy": "Kanopi! Kanopi!", "centerline_transfer_failure": "Gövde tankı aktarım arızası!",
    "oxygen_switch_100": "Oksijeni yüzde yüze al.", "check_AEKRAN": "Ekranı kontrol et.",
    "AEKRAN_failure": "Ekran arızası!", "feel_control_unit_failure": "Kumanda his ünitesi arızası!",
    "bingo_bingo": "Yakıt kritik! Yakıt kritik!", "rita_OK": "Sesli ikaz çalışıyor.", "board": "Borda",
}
LISTE = {  # Mi-8 kontrol listesi: özgün metin -> Türkçe
    "crew, I read the card BEFORE START THE APU": "Mürettebat, APU çalıştırma öncesi listeyi okuyorum.",
    "crew, I read the card WHEN THE APU RUNNING": "Mürettebat, APU çalışırken listesini okuyorum.",
    "crew, I read the card WITH ENGINES ON IDLE": "Mürettebat, motorlar rölantide listesini okuyorum.",
    "crew, I read the card WITH CORRECTION LEVER RIGHT": "Mürettebat, düzeltme kolu sağda listesini okuyorum.",
    "crew, I read the card BEFORE TAKE-OFF": "Mürettebat, kalkış öncesi listeyi okuyorum.",
    "crew, I read the card BEFORE LANDING": "Mürettebat, iniş öncesi listeyi okuyorum.",
    "accumulators": "Aküler?", "turned on, voltage normal": "Açık, voltaj normal.", "recorder": "Kayıt cihazı?",
    "turned on, working": "Açık, çalışıyor.", "spu hearing": "İnterkom duyuluyor mu?", "good": "İyi duyuyorum.",
    "collective lock": "Kolektif kilidi?", "opened": "Açık.", "spuu": "Kuyruk rotoru sınırlayıcı?",
    "turned on, OK": "Açık, normal.", "stick and pedals": "Lövye ve pedallar?", "neutral position": "Nötr konumda.",
    "circuit breakers for start and systems": "Çalıştırma ve sistem sigortaları?", "turned on": "Açıldı.",
    "flaps, doors, hatches": "Kapaklar ve kapılar?", "closed": "Kapalı.", "wheel brakes": "Tekerlek frenleri?",
    "OK, on the stopper, pressure normal": "Tamam, kilitli, basınç normal.", "rotor brake": "Rotor freni?",
    "disinhibited": "Serbest.", "throttles": "Gaz kolları?", "middle position, latched": "Orta konumda, kilitli.",
    "collective, correction lever": "Kolektif ve düzeltme kolu?", "lower position, left": "Aşağıda, solda.",
    "annunciator lights": "İkaz ışıkları?", "OK": "Normal.", "betty": "Sesli ikaz?",
    "vibration equipment": "Titreşim cihazı?", "flight recorder": "Uçuş kayıt cihazı?",
    "turned on, manual": "Açık, elle.", "fire extinguishing system": "Yangın söndürme sistemi?",
    "fire extinguishing OK": "Yangın söndürme normal.", "consumption switch": "Yakıt sarfiyat anahtarı?",
    "fuel gauge": "Yakıt göstergesi?", "generators": "Jeneratörler?", "disabled": "Devre dışı.",
    "fuel pumps": "Yakıt pompaları?", "fuel shutoff valves": "Yakıt kesme vanaları?",
    "engines shutdown valves levers": "Motor kapatma kolları?", "in the rear position": "Geri konumda.",
    "APU parameters": "APU değerleri?", "normal": "Değerler normal.", "standby generator": "Yedek jeneratör?",
    "hydraulic switches": "Hidrolik anahtarları?", "beacon light": "Çakar lamba?",
    "inverter 115 switch": "Yüz on beş volt çevirici?", "manual": "Elle.", "readiness for engines start":
    "Motor çalıştırmaya hazır mısınız?", "ready": "Hazırım.", "ready for start": "Çalıştırmaya hazırım.",
    "engines parameters": "Motor değerleri?", "anti dust": "Toz önleyici?", "gearboxes": "Dişli kutuları?",
    "warmed, OK": "Isındı, normal.", "hydraulics": "Hidrolik?", "radio": "Telsiz?",
    "turned on, checked": "Açık, kontrol edildi.", "generators and rectifiers": "Jeneratörler ve doğrultucular?",
    "standby generator and APU": "Yedek jeneratör ve APU?", "turned off": "Kapatıldı.",
    "inverters switches": "Çevirici anahtarları?", "auto": "Otomatikte.", "main rotor frequency": "Ana rotor devri?",
    "frequency achieved": "Devir tamam.", "attitude indicators": "Durum göstergeleri?",
    "turned on, readings normal": "Açık, göstergeler normal.", "course system": "Pusula sistemi?",
    "turned on, slaved": "Açık, eşlendi.", "ADF": "Yön bulucu?", "doppler navigation": "Doppler seyrüsefer?",
    "turned on, ready to work": "Açık, çalışmaya hazır.", "IFF": "IFF?", "radar altimeter": "Radar altimetre?",
    "QFE": "Meydan basıncı?", "is set": "Ayarlandı.", "EEC, emergency mode": "Motor regülatörü, acil durum kipi?",
    "OK, emergency mode turned on": "Normal, acil durum kipi açık.",
    "power plant and transmission parameters": "Motor ve aktarma değerleri?",
    "alarm and warning lamps": "Alarm ve ikaz lambaları?", "do not lit": "Yanmıyor.", "obstacles": "Engel var mı?",
    "no": "Yok.", "take-off course on HSI": "Göstergede kalkış başı?", "readings are equal": "Göstergeler eşit.",
    "autopilot, roll and pitch channels": "Otomatik pilot, yatış ve yunuslama kanalları?",
    "wheels disinhibited": "Tekerlekler serbest.", "ready to take off": "Kalkışa hazır mısınız?",
    "landing conditions": "İniş koşulları?", "known, landing provided": "Biliniyor, iniş uygun.",
    "autopilot": "Otomatik pilot?", "turned on, altitude channel turned off": "Açık, irtifa kanalı kapalı.",
    "systems serviceability": "Sistemler çalışıyor mu?", "height is set": "Yükseklik ayarlandı.", "slaved": "Eşlendi.",
    "landing course on HSI": "Göstergede iniş başı?", "readiness for landing": "İnişe hazır mısınız?",
    "Wind Front": "Rüzgâr önden.", "Wind Front Left": "Rüzgâr sol önden.", "Wind Front Right": "Rüzgâr sağ önden.",
    "Wind Back": "Rüzgâr arkadan.", "Wind Back Left": "Rüzgâr sol arkadan.", "Wind Back Right": "Rüzgâr sağ arkadan.",
    "Wind Left": "Rüzgâr soldan.", "Wind Right": "Rüzgâr sağdan.", "Calm": "Rüzgâr sakin.", "Light": "Hafif.",
    "Average": "Orta kuvvette.", "Strong": "Kuvvetli.", "Checklist Completed": "Kontrol listesi tamamlandı.",
}
PILOT_AYAR = {"adjusting pitch channel": "Yunuslama kanalını ayarlıyorum.",
              "adjusting roll channel": "Yatış kanalını ayarlıyorum."}
YUK = {  # dış yük yönlendirmesi; metni boş olanların anlamı dosya adından açık
    "meter": "Bir metre", "two": "İki", "three": "Üç", "five": "Beş", "ten": "On", "fifteen": "On beş",
    "twenty": "Yirmi", "thirty": "Otuz", "fifty": "Elli", "sixty": "Altmış", "one_hundred": "Yüz",
    "one_hundred_and_fifty": "Yüz elli", "above": "Yukarı", "below": "Aşağı", "back": "Geri", "forward": "İleri",
    "left": "Sola doğru", "right": "Sağa doğru", "lock_closed": "Kilit kapandı.", "cargo_hooked": "Yük bağlandı.",
    "hold_height": "Yüksekliği koru.", "above_cargo": "Yükün üstündeyiz.", "taut_of_rope": "Halat geriliyor.",
    "rope_was_taut": "Halat gerildi.", "meter_ground": "Yük yerden bir metre.", "three_ground": "Yük yerden üç metre.",
    "five_ground": "Yük yerden beş metre.", "ten_ground": "Yük yerden on metre.",
    "fifteen_ground": "Yük yerden on beş metre.", "cargo_ropes_normal": "Yük ve halatlar normal.",
    "cargo_ropes_normal_2": "Yük normal, halatlar normal.", "longitudinal_swing": "Yük ileri geri sallanıyor.",
    "transverse_swing": "Yük yana sallanıyor.", "sixty_to_ground": "Yere altmış.", "thirty_to_ground": "Yere otuz.",
    "twenty_to_ground": "Yere yirmi.", "ten_to_ground": "Yere on.", "three_to_ground": "Yere üç.",
    "one_to_ground": "Yere bir.", "cargo_ground_reset": "Yük yerde, bırak.", "over_the_zone": "Bölgenin üstündeyiz.",
    "rope_is_torn": "Halat koptu!", "cargo_is_unhooked": "Yük bırakıldı.",
}
ISLEM = {  # Mi-8 mürettebat işlemleri: olay kimliği -> Türkçe (oyunda altyazısı boş)
    "OpenDoor": "Kapıyı aç.", "DoorOpened": "Kapı açıldı.", "CloseDoor": "Kapıyı kapat.", "DoorClosed": "Kapı kapandı.",
    "OpenLeaf": "Arka kapakları aç.", "LeafOpened": "Arka kapaklar açıldı.", "CloseLeaf": "Arka kapakları kapat.",
    "LeafClosed": "Arka kapaklar kapandı.", "StartAPU_Command": "APU'yu çalıştır.",
    "StartAPU_Answer": "APU'yu çalıştırıyorum.", "StartAPU_AutoOn": "Otomatik devrede.",
    "StartAPU_VoltageNorm": "Voltaj normal.", "StartAPU_TemprGrowsPressNorm": "Sıcaklık artıyor, basınç normal.",
    "StartAPU_ApuRunningReadingsNorm": "APU çalışıyor, göstergeler normal.",
    "StartEngines_StartLeftEngine_Command": "Sol motoru çalıştır.", "StartEngines_ClearPropLeft": "Solda pervaneden uzak dur!",
    "StartEngines_StartLeftEngine_Answer": "Sol motoru çalıştırıyorum.",
    "StartEngines_StartRightEngine_Command": "Sağ motoru çalıştır.",
    "StartEngines_ClearPropRight": "Sağda pervaneden uzak dur!",
    "StartEngines_StartRightEngine_Answer": "Sağ motoru çalıştırıyorum.", "StartEngines_SpeedGrows": "Devir artıyor.",
    "StartEngines_OilPressureGrows": "Yağ basıncı artıyor.", "StartEngines_TemperatureGrows": "Sıcaklık artıyor.",
    "StartEngines_LeftIdleParamsNormal": "Sol motor rölantide, değerler normal.",
    "StartEngines_RightIdleParamsNormal": "Sağ motor rölantide, değerler normal.", "TurnDevicesOn": "Cihazları aç.",
    "CheckDevices": "Cihazları kontrol et.", "TurnAutopilotOn": "Otomatik pilotu aç.",
    "AutopilotPitchRollOn": "Otomatik pilot, yunuslama ve yatış açık.", "PerformControlHover": "Kontrol askısı yapıyorum.",
    "CrewTakeOff": "Mürettebat, kalkıyoruz.", "IcingZoneEndedTurnAntiIceOff": "Buzlanma bitti, buz önlemeyi kapat.",
    "RotorsAntiIcingOff": "Rotor buz önleme kapalı.", "TurnDustProofDeviceOn": "Toz önleyiciyi aç.",
    "DustProofDeviceOn": "Toz önleyici açık.", "TurnDustProofDeviceOff": "Toz önleyiciyi kapat.",
    "DustProofDeviceOff": "Toz önleyici kapalı.", "Descent_H60Decision": "Yükseklik altmış, karar.",
    "Descent_CrewLanding": "Mürettebat, iniyoruz.", "CheckFuel_20min": "Yirmi dakika, yakıtı kontrol et.",
    "CheckFuel_40min": "Kırk dakika, yakıtı kontrol et.", "CheckFuel_60min": "Altmış dakika, yakıtı kontrol et.",
    "CheckFuel": "Yakıtı kontrol et.", "CrewLanding": "Mürettebat, inişe geçiyoruz.",
    "TurnOffConsumers_GetReadyToStopEngines": "Elektrikli cihazları kapat, motor kapatmaya hazırlan.",
    "CoolingTimeWasOver_ReadyToShutdown": "Soğuma süresi doldu, kapatmaya hazır.",
    "ReadyToShutdown_StopEngines": "Motorları kapat.", "ReadyToShutdown": "Kapatmaya hazır.",
    "RunningOutTimeOfEngineTurbinesNormal": "Türbinlerin durma süresi normal.", "FlightIsOver": "Uçuş bitti.",
}

# ---------------------------------------------------------------- AH-64D / CH-47F uyarıları
YON = {"AFT": "Arkada.", "AFT_LEFT": "Sol arkada.", "AFT_RIGHT": "Sağ arkada.", "FORWARD": "Önde.",
       "FORWARD_LEFT": "Sol önde.", "FORWARD_RIGHT": "Sağ önde.", "LEFT": "Sol tarafta.", "RIGHT": "Sağ tarafta."}
TEHDIT = {"2S6": "2S6", "FIXED WING": "Uçak", "GUN": "Uçaksavar topu", "HAWK": "Hawk", "HQ7": "HQ-7",
          "PATRIOT": "Patriot", "RAPIER": "Rapier", "ROLAND": "Roland", "Radar": "Radar", "SAM": "SAM",
          "Unknown": "Bilinmeyen tehdit", "ZSU": "ZSU"}
AH64 = {"Aftdeck": ("Aft deck fire", "Arka bölme yangını!"), "Altlow": ("Altitude low, altitude low", "İrtifa düşük! İrtifa düşük!"),
        "Apufire": ("APU fire", "APU yangını!"), "Eng1fire": ("Engine 1 fire", "Birinci motor yangını!"),
        "Eng2fire": ("Engine 2 fire", "İkinci motor yangını!"), "Eng1out": ("Engine 1 out", "Birinci motor durdu!"),
        "Eng2out": ("Engine 2 out", "İkinci motor durdu!"), "Eng1ovsp": ("Engine 1 overspeed", "Birinci motor aşırı devirde!"),
        "Eng2ovsp": ("Engine 2 overspeed", "İkinci motor aşırı devirde!"), "Engchop": ("Engine chop", "Motor gücü kesildi!"),
        "Hydraul": ("Hydraulic failure", "Hidrolik arızası!"), "LO Airspeed": ("Low airspeed", "Hız düşük!"),
        "RotorHigh": ("Rotor RPM high", "Rotor devri yüksek!"), "RotorLow": ("Rotor RPM low", "Rotor devri düşük!"),
        "TailRotor": ("Tail rotor", "Kuyruk rotoru!")}
AH64_KILAVUZ = {"Aftdeck", "Altlow", "Apufire", "Eng1fire", "Eng2fire", "LASER_RANGING", "LASER_DESIGNATING",
                "LASER_BEAMING", "ASE LINES NORMAL_Unknown", "ASE LINES NORMAL_RADAR_SEARCHING_TERSE",
                "ASE LINES NORMAL_SA8"}  # sözleri AH-64D kılavuzunda (s. 107, 183, 628, 723) yazılı olanlar


def betty_ase(ad):
    """AH-64D/CH-47F ortak uyarı adı -> (özgün, Türkçe)."""
    if ad in AH64:
        return AH64[ad]
    if ad in ("CWMS_MISSILE MISSILE", "MISSILE MISSILE"):
        return "Missile, missile", "Füze! Füze!"
    if ad.startswith("CWMS_"):
        return ad[5:].replace("_", " ").capitalize(), YON[ad[5:]]
    if ad.startswith("LASER_"):
        return ad.replace("_", " ").capitalize(), {"RANGING": "Lazer mesafe ölçümü.", "DESIGNATING": "Lazer işaretlemesi.",
                                                  "BEAMING": "Lazer güdümü."}[ad[6:]]
    m = re.fullmatch(r"LASER WARNING NORMAL_(\d\d)", ad)
    if m:
        return f"{int(m[1])} o'clock", f"Saat {sayi_oku(str(int(m[1])))}."
    m = re.fullmatch(r"ASE LINES NORMAL_(\d\d)_(LAUNCH|SEARCHING|TRACKING)", ad)
    if m:
        return (f"{int(m[1])} o'clock, {m[2].lower()}", f"Saat {sayi_oku(str(int(m[1])))}, "
                + {"LAUNCH": "füze atışı!", "SEARCHING": "arama.", "TRACKING": "takip!"}[m[2]])
    m = re.fullmatch(r"(MISSILE|SEARCHING|TRACKING) (\d+) (HIGH|LOW)", ad)
    if m:
        return (f"{m[1].capitalize()}, {m[2]} o'clock, {m[3].lower()}",
                f"{ {'MISSILE': 'Füze', 'SEARCHING': 'Arama', 'TRACKING': 'Takip'}[m[1]]}, saat {sayi_oku(m[2])}, "
                f"{'yüksekte' if m[3] == 'HIGH' else 'alçakta'}.")
    ek = ad.removeprefix("ASE LINES NORMAL_")
    ozel = {"RADAR_LAUNCH": ("Radar, launch", "Radar, füze atışı!"), "RADAR_SEARCHING_TERSE": ("Radar searching", "Radar arıyor."),
            "RADAR_TRACKING_TERSE": ("Radar tracking", "Radar takipte!")}
    if ek in ozel:
        return ozel[ek]
    m = re.fullmatch(r"SA(\d+)", ek)
    return (f"SA-{m[1]}", f"SA-{m[1]}") if m else (ek.capitalize() if ek == "Unknown" else ek, TEHDIT[ek])


FA18 = {"altitude": "İrtifa! İrtifa!", "APU fire": "APU yangını! APU yangını!", "bingo": "Yakıt kritik! Yakıt kritik!",
        "bleed air left": "Sol hava tahliye! Sol hava tahliye!", "bleed air right": "Sağ hava tahliye! Sağ hava tahliye!",
        "caution": "Dikkat!", "check gear": "İniş takımını kontrol et!", "climb": "Tırman!",
        "engine fire left": "Sol motor yangını! Sol motor yangını!", "engine fire right": "Sağ motor yangını! Sağ motor yangını!",
        "engine left": "Sol motor! Sol motor!", "engine right": "Sağ motor! Sağ motor!", "engine right fire": "Sağ motor yangını!",
        "flight computer hot": "Uçuş bilgisayarı sıcak! Uçuş bilgisayarı sıcak!",
        "flight controls": "Uçuş kumandaları! Uçuş kumandaları!", "fuel low": "Yakıt az! Yakıt az!",
        "glide slope": "Süzülüş hattı!", "mode 4 reply": "IFF yanıtı!", "power": "Güç! Güç!", "pull up": "Burnu kaldır! Burnu kaldır!",
        "roll left": "Sola yat!", "roll out": "Düzelt!", "roll right": "Sağa yat!", "sink rate": "Alçalma hızı!"}
FA18_KILAVUZ = {"altitude", "APU fire", "bingo", "bleed air left", "bleed air right", "engine fire left",
                "engine fire right", "flight computer hot", "flight controls", "fuel low"}
F15E = {"AB burn thru lt": ("Burn-through left", "Sol art yakıcı delinmesi!"), "AB burn thru rt": ("Burn-through right", "Sağ art yakıcı delinmesi!"),
        "Amad fire": ("AMAD fire", "AMAD yangını!"), "BB_01_Pullup": ("Pull up", "Burnu kaldır!"), "Bingo": ("Bingo fuel", "Yakıt kritik!"),
        "Eng Fire Lt": ("Engine fire left", "Sol motor yangını!"), "Eng Fire Rt": ("Engine fire right", "Sağ motor yangını!"),
        "Fuel Low": ("Fuel low", "Yakıt az!"), "Low alt": ("Low altitude", "İrtifa düşük!"), "obstacle": ("Obstacle", "Engel!"),
        "OT Left": ("Overtemp left", "Sol motor aşırı sıcak!"), "OT Right": ("Overtemp right", "Sağ motor aşırı sıcak!"),
        "Over G": ("Over G", "Aşırı G!"), "TF Fail": ("TF failure", "Arazi takip arızası!"),
        "Transfer Pump": ("Transfer pump", "Aktarma pompası!")}
C130 = {"1000_to_go": "Bin fite kaldı.", "Herc_AlertAutoThrottle": "Otomatik gaz!", "Herc_AlertTooLowFlaps": "Çok alçak, flaplar!",
        "alert_bank_angle": "Yatış açısı! Yatış açısı!", "alert_pullup": "Burnu kaldır!", "alert_stall": "Perdövites! Perdövites!",
        "altitude": "İrtifa!", "autopilot": "Otomatik pilot!", "autothrust": "Otomatik gaz!", "check_alt": "İrtifayı kontrol et!",
        "conflict": "Trafik çatışması!", "dont_sink": "Alçalma!", "engine_1_fail": "Birinci motor arızası!",
        "engine_2_fail": "İkinci motor arızası!", "engine_3_fail": "Üçüncü motor arızası!", "engine_4_fail": "Dördüncü motor arızası!",
        "flaps_alert": "Flaplar!", "glideslope": "Süzülüş hattı.", "glideslope_hard": "Süzülüş hattı!", "landing_gear": "İniş takımı!",
        "left_rudder": "Sol dümen!", "right_rudder": "Sağ dümen!", "minimums": "Asgari irtifa!", "obstacle_ahead": "İleride engel!",
        "obstacle_pull_up": "Engel! Burnu kaldır!", "overspeed": "Aşırı hız!", "pull_up": "Burnu kaldır!",
        "rwr/launch": "Füze atışı!", "rwr/new_air_threat": "Yeni hava tehdidi!", "rwr/new_ground_threat": "Yeni yer tehdidi!",
        "sideslip": "Yan kayış!", "sink_rate": "Alçalma hızı!", "terrain_ahead": "İleride arazi!",
        "terrain_pull_up": "Arazi! Burnu kaldır!", "terrain_terrain": "Arazi! Arazi!", "throttle_throttle": "Gaz! Gaz!",
        "too_low_flaps": "Çok alçak, flaplar!", "too_low_gear": "Çok alçak, iniş takımı!", "too_low_terrain": "Çok alçak, arazi!",
        "trim": "Trim!"}
SAYI_AD = dict(zip("one two three four five six seven eight nine ten eleven twelve twenty fiftyseven".split(),
                   "1 2 3 4 5 6 7 8 9 10 11 12 20 57".split()))
AAR57 = {"a": "A", "r": "R", "countermeasures": "Karşı tedbir.", "degraded": "Kısmi arıza.", "expendable": "Fişek",
         "failed": "Arızalı.", "missile": "Füze!", "oclock": "yönünde.", "selftest": "Öz sınama.", "warning": "Uyarı!"}
APR39 = {"Acquisition": "Hedef tespiti.", "APR39 Failure": "APR-39 arızası!", "APR39 Operational": "APR-39 çalışıyor.",
         "APR39 Powerup": "APR-39 açılıyor.", "Threat Detection Degraded": "Tehdit tespiti kısıtlı.",
         "Threat Detection Restored": "Tehdit tespiti düzeldi.", "Fixed Wing": "Uçak", "Gun": "Uçaksavar topu",
         "Helicopter": "Helikopter", "Laser": "Lazer", "Launch": "Füze atışı!", "Locks Broken": "Kilitler koptu.",
         "Missile": "Füze!", "O'Clock": "yönünde.", "Radar Searching": "Radar arıyor.", "SA": "Sam", "Self Test": "Öz sınama.",
         "Set Volume": "Sesi ayarla.", "Signals Lost": "Sinyal kayboldu.", "Tracking": "Takip!", "Unknown": "Bilinmeyen tehdit",
         "ZU": "ZU"}
OH_AI = {  # dosya adı -> (özgün anlam, Türkçe)
    "AIOff": "Kontrol sende.", "AIOff_1": "Kumandayı bıraktım.", "AIOff_2": "Kontrolü sana veriyorum.", "AIOff_3": "Helikopter sende.",
    "FollowingFlightPlan": "Uçuş planını izliyorum.", "FollowingFlightPlan_1": "Uçuş planındayım.",
    "FollowingFlightPlan_2": "Planlı rotayı izliyorum.", "GoingToActiveWaypoint": "Etkin yol noktasına gidiyorum.",
    "hovercheck": "Askı kontrolü.", "Hovering": "Askıdayım.", "landing": "İniyorum.", "RogerThat": "Anlaşıldı.",
    "FollowingTerrain": "Araziyi izliyorum.", "FollowingTerrain_1": "Arazi takibindeyim.", "FollowingTerrain_2": "Araziye uyuyorum.",
    "FollowingTerrain_3": "Alçak uçuşta araziyi izliyorum.", "FollowingTerrain_4": "Arazi takibine geçtim.",
    "FollowingTerrain_5": "Arazi takibi başladı.", "takeoff": "Kalkıyorum.", "takeoff_1": "Kalkışa geçiyorum.",
    "takeoff_2": "Havalanıyoruz.", "takeoff_3": "Kalkış yapıyorum.", "takeoff_4": "Yerden kesiliyoruz.",
    "TurningLeft": "Sola dönüyorum.", "TurningRight": "Sağa dönüyorum.", "UnableToComply": "Uygulayamıyorum.",
    "UnableToComply_1": "Bunu yapamam.", "UnableToComply_2": "Olumsuz, yapamıyorum.", "UnableToComply_3": "Mümkün değil."}

# ---------------------------------------------------------------- AH-64D George: betik anahtarı -> Türkçe çeşitler
SAAT = {f"sector_{i}_oclock": [f"Saat {sayi_oku(str(i))}."] for i in range(1, 13)}
SEKTOR = {**SAAT, "sector_12_oclock": ["Saat on iki.", "Tam önde."], "sector_in_front": ["Önümüzde."],
          "sector_left_side": ["Sol tarafta."], "sector_right_side": ["Sağ tarafta."]}
TEHDITLER = {
    "incoming_missile": ["Füze geliyor!", "Füze!", "Füze atışı!", "Füze bize geliyor!"],
    "incoming_gunfire": ["Bize ateş geliyor!", "Ateş altındayız!", "Bize ateş ediyorlar!"],
    "incoming_ground_fire": ["Yerden ateş!", "Düşman yer ateşi!"],
    "taking_fire": ["İsabet aldık!", "Vurulduk!", "İsabet alıyoruz!", "Helikopter isabet aldı!", "Bizi vurdular!",
                    "İsabet var!"],
}
PILOT = {
    "Break_180": ["Geri dönüyorum, yüz seksen."], "Aligining": ["Hizalanıyorum."], "Break_Left": ["Sola kırıyorum!"],
    "Break_Right": ["Sağa kırıyorum!"], "CMWS_Armed": ["Füze ikaz kurulu."], "CMWS_Auto": ["Füze ikaz otomatikte."],
    "CMWS_Bypass": ["Füze ikaz baypasta."], "CMWS_Safed": ["Füze ikaz emniyette."], "Decreasing_Alt": ["İrtifa azaltıyorum."],
    "Direct": ["Doğrudan gidiyorum."], "Increase_Alt": ["İrtifa artırıyorum."], "Left": ["Sola doğru."], "Location": ["Konuma gidiyorum."],
    "Move_Back": ["Geri gidiyorum."], "Move_Forward": ["İleri gidiyorum."], "Right": ["Sağa doğru."], "Slide_Left": ["Sola kayıyorum."],
    "Slide_Right": ["Sağa kayıyorum."], "Slow_Down": ["Yavaşlıyorum."], "Speed_Up": ["Hızlanıyorum."], "Stopping": ["Duruyorum."],
    "Coming_Up": ["Yükseliyorum."], "Coming_Down": ["Alçalıyorum."],
    "At_Speed": ["İstenen hızdayım.", "Hız tamam.", "İstediğin hızdayız."],
    "At_Alt": ["İstenen irtifadayım.", "İrtifa tamam.", "İstediğin irtifadayız."],
    "At_Course": ["İstenen baştayım.", "Baş tamam.", "İstediğin baştayız.", "Başa oturdum."],
    "At_Course_Slow": ["İstenen baştayım, yavaşım.", "Baş tamam, hız düşük.", "Baştayız, yavaş gidiyoruz."],
    "No_Takeoff": ["Kalkamıyorum.", "Kalkış mümkün değil.", "Şu an kalkamayız."],
    "Heavy_Takeoff": ["Kalkış için çok ağırız.", "Ağırlık fazla, kalkamıyoruz.", "Çok ağırız, kalkış olmaz.",
                      "Bu ağırlıkla kalkamayız."],
    "Heavy_Climb_IGE": ["Yer etkisinde tırmanmak için ağırız.", "Çok ağırız, yere yakın kalmalıyız.",
                        "Yer etkisinde tırmanamıyorum.", "Ağırlık fazla, yer etkisinde kalıyorum."],
    "Heavy_Climb_OGE": ["Yer etkisi dışında tırmanmak için ağırız.", "Yer etkisi dışında askı yapamayız.",
                        "Çok ağırız, daha fazla tırmanamam.", "Ağırlık fazla, yer etkisinden çıkamıyoruz."],
    "Speed_VSSE": ["Tek motor emniyet hızının altındayız.", "Hız, tek motor sınırının altında.",
                   "Dikkat, tek motor emniyet hızı.", "Tek motor hızının altına iniyoruz."],
    "Speed_OGE": ["Yer etkisi dışı askı için hızı düşüremem.", "Yavaşlarsak irtifa kaybederiz.",
                  "Bu ağırlıkta daha yavaş uçamam.", "Askı gücümüz yetmiyor, hızı koruyorum."],
    "Landed": ["İndik.", "Yerdeyiz.", "İniş tamam.", "Tekerlekler yerde."],
    "Cant_Do_That": ["Bunu yapamam.", "Yapamıyorum.", "Olumsuz.", "Mümkün değil."],
    "Roger": ["Alındı.", "Anlaşıldı.", "Uyguluyorum."],
    "Trees": ["Altımızda ağaç var.", "Dikkat, altta ağaçlar.", "Aşağısı ağaçlık.", "Ağaçların üstündeyiz."],
    "Takeoff": ["Kalkıyorum.", "Havalanıyoruz.", "Kalkış yapıyorum.", "Yerden kesiliyoruz.", "Kalkışa geçiyorum."],
    "Battery_On": ["Akü açık.", "Aküyü açıyorum.", "Akü devrede."], "Battery_Off": ["Akü kapalı.", "Aküyü kapatıyorum.", "Akü devre dışı."],
    "Fire_Test_1": ["Birinci yangın testi.", "Yangın testi bir.", "İlk yangın testini yapıyorum."],
    "Fire_Test_2": ["İkinci yangın testi.", "Yangın testi iki.", "İkinci yangın testini yapıyorum."],
    "APU_On": ["APU'yu çalıştırıyorum.", "APU çalışıyor.", "APU marşta.", "APU başlıyor."],
    "APU_Off": ["APU kapalı.", "APU'yu kapatıyorum.", "APU devre dışı."],
    "Helmet_Boresight": ["Kask hizalaması yapıyorum.", "Kaskı hizalıyorum.", "Kask hizalamada.", "Kask ayarı yapıyorum."],
    "PNVS_Power": ["Gece görüş sistemini açıyorum.", "Pilot gece görüşü açık.", "Gece görüşe güç veriyorum.", "Gece görüş devrede."],
    "FCR_Power": ["Atış radarını açıyorum.", "Atış radarına güç veriyorum.", "Atış radarı açık.", "Radarı başlatıyorum."],
    "FCR_Ready": ["Atış radarı hazır.", "Radar hazır.", "Atış radarı kullanıma hazır."],
    "RLWR_Power": ["Radar ikazı açıyorum.", "Radar ikaz açık.", "Radar ikaza güç veriyorum.", "Radar ikaz devrede."],
    "CMWS_Power": ["Füze ikazı açıyorum.", "Füze ikaz açık.", "Füze ikaza güç veriyorum.", "Füze ikaz devrede."],
    "CMWS_Off": ["Füze ikaz kapalı."],
    "Engine_Start_Ready": ["Motor çalıştırmaya hazır.", "Motorlar için hazırız.", "Çalıştırmaya hazırım."],
    "Engine_Start_1": ["Birinci motoru çalıştırıyorum.", "Bir numara marşta."],
    "Engine_Start_2": ["İkinci motoru çalıştırıyorum.", "İki numara marşta.", "İkinci motor başlıyor."],
    "Engine_Power_FLY": ["Motorlar uçuş konumunda.", "Gaz kolları uçuşta.", "Motorları uçuşa alıyorum."],
    "Engine_Power_IDLE": ["Motorlar rölantide.", "Gaz kolları rölantide.", "Motorları rölantiye alıyorum."],
    "Engine_Power_OFF": ["Motorlar kapalı.", "Motorları kapatıyorum.", "Gaz kolları kapalı."],
    "Wheelbrakes_On": ["Park freni çekili.", "Park frenini çekiyorum.", "Park freni devrede."],
    "Wheelbrakes_Off": ["Park freni serbest.", "Park frenini bırakıyorum.", "Park freni açıldı."],
    "Rotorbrake_On": ["Rotor freni devrede.", "Rotor frenini çekiyorum.", "Rotor freni çekili."],
    "Rotorbrake_Off": ["Rotor freni serbest.", "Rotor frenini bırakıyorum.", "Rotor freni kapalı."],
    "Shutdown": ["Kapatma tamam.", "Helikopter kapatıldı."], "Ready_Takeoff": ["Kalkışa hazırız.", "Kalkışa hazırım.", "Kalkış için hazır."],
    "Lights_Shutdown": ["Işıklar kapatma konumunda.", "Işıkları kapatma için ayarlıyorum.", "Kapatma ışıkları ayarlı."],
    "Lights_Off": ["Işıklar kapalı.", "Işıkları söndürüyorum.", "Işıklar söndü.", "Işıkları kapattım."],
    "Lights_Bright": ["Işıklar parlak.", "Işıkları parlağa alıyorum.", "Işıklar tam güçte."],
    "Lights_Dim": ["Işıklar kısık.", "Işıkları kısıyorum.", "Işıkları kıstım."],
    "Lights_Formation": ["Kol ışıkları açık.", "Kol ışıklarını açıyorum.", "Kol ışıkları yanıyor."],
    "orbit_overhead": ["Üstünde tur atıyorum.", "Tepesinde bekleme turundayım.", "Hedefin üstünde dönüyorum.", "Üzerinde dönüyoruz."],
    "orbit_near": ["Yakınında tur atıyorum.", "Yakın bekleme turundayım.", "Yakından dönüyoruz."],
    "orbit_far": ["Uzağında tur atıyorum.", "Uzak bekleme turundayım.", "Uzaktan dönüyoruz."],
    "add_battle_pos": ["Muharebe mevzii eklendi.", "Mevziyi kaydettim.", "Yeni mevzi işaretlendi."],
    "del_battle_pos": ["Muharebe mevzii silindi.", "Mevziyi sildim.", "Mevzi kaldırıldı."],
    "mask": ["Gizleniyorum.", "Siper alıyorum.", "Arazinin arkasına giriyorum."],
    "mask_at_cruise": ["Seyirde gizleniyorum.", "Alçaktan gizli uçuyorum.", "Seyir hızında siperdeyim.", "Araziyi siper alıp gidiyorum."],
    "mask_at_hover": ["Askıda gizleniyorum.", "Siperde askıdayım.", "Askıda siper alıyorum.", "Gizli askıya geçiyorum."],
    "mask_at_battle_pos": ["Mevziye gizlenerek gidiyorum.", "Siperden mevziye geçiyorum.", "Gizlice mevziye gidiyorum.",
                           "Mevziye alçaktan gidiyorum."],
    "hold_here": ["Burada bekliyorum.", "Yerimde kalıyorum.", "Burada tutuyorum.", "Konumu koruyorum."],
    "return_to_battle_pos": ["Mevziye dönüyorum.", "Muharebe mevziine dönüyorum.", "Mevziye geri gidiyorum."],
    "taking_gun": ["Topu ben alıyorum.", "Top bende.", "Topu devralıyorum.", "Top kontrolü bende."],
    "was_gun": ["Top seçili.", "Topu seçtim.", "Top hazır.", "Topa geçtim."],
    "dewas_gun": ["Top seçimi kaldırıldı.", "Topu bıraktım.", "Top devre dışı.", "Topu kapattım."],
    "evading_gunfire": ["Ateşten kaçınıyorum!", "Mermilerden kaçıyorum!", "Kaçınma yapıyorum!"],
    "evading_missile": ["Füzeden kaçınıyorum!", "Füzeden kaçıyorum!", "Füze, kaçınma yapıyorum!", "Füzeyi atlatıyorum!"],
    "evading_gun_radar": ["Top radarından kaçınıyorum!", "Top radarı, kaçıyorum!", "Uçaksavar radarından çıkıyorum!",
                          "Radar kilidinden kaçıyorum!"],
    "dispensing_chaff": ["Çaf atıyorum!", "Çaf atıldı!", "Çaf, çaf!"],
    "dispensing_flares": ["Fişek atıyorum!", "Fişek atıldı!", "Fişek, fişek!"], **TEHDITLER, **SEKTOR,
}
CPG = {
    "burst_10": ["Onluk atım.", "On mermi."], "burst_20": ["Yirmilik atım.", "Yirmi mermi."], "burst_50": ["Ellilik atım.", "Elli mermi."],
    "burst_100": ["Yüzlük atım.", "Yüz mermi."], "burst_all": ["Sınırsız atım.", "Bütün mermiler."],
    "cease_fire": ["Ateş kes.", "Ateşi kestim.", "Ateşi durduruyorum."],
    "out_of_range": ["Menzil dışında.", "Hedef menzil dışı.", "Menzile girmemiz lazım."],
    "deslaving": ["Bağlantı kesildi.", "Bağlantıyı kesiyorum.", "Nişan bağlantısını bıraktım."],
    "direct": ["Doğrudan atış.", "Doğrudan.", "Doğrudan kip."],
    "engaging": ["Angaje oluyorum.", "Hedefe angajeyim.", "Ateş ediyorum.", "Hedefe giriyorum."],
    "high": ["Yüksek atış.", "Yüksek.", "Yüksek kip."], "low": ["Alçak atış.", "Alçak.", "Alçak kip."],
    **{f"m{n}": [f"Roket, M{n}.", f"M{n} seçili."] for n in (151, 156, 229, 255, 257, 262, 274, 278, 282)},
    "quant_1": ["Tek roket.", "Bir roket.", "Teker teker."], "quant_2": ["İki roket.", "İkişer roket."],
    "quant_4": ["Dört roket.", "Dörder roket."], "quant_8": ["Sekiz roket.", "Sekizer roket."],
    "quant_12": ["On iki roket.", "On ikişer roket."], "quant_24": ["Yirmi dört roket.", "Yirmi dörder roket."],
    "quant_all": ["Bütün roketler.", "Roketlerin hepsi."],
    "slaving": ["Bağlanıyorum.", "Nişanı bağlıyorum.", "Hedefe bağlandım."],
    "target_stored": ["Hedef kaydedildi.", "Hedefi kaydettim.", "Hedef hafızada."],
    "was_gun": ["Top seçili.", "Topu seçtim."], "was_hellfire": ["Hellfire seçili.", "Hellfire'ı seçtim."],
    "was_rockets": ["Roket seçili.", "Roketleri seçtim."],
    "lobl": ["Atış öncesi kilit.", "Kilitleyip atacağım."], "loal": ["Atış sonrası kilit.", "Attıktan sonra kilitlenecek."],
    "msl_sal": ["Lazer güdümlü füze.", "Lazer güdümlü seçili."], "msl_rf": ["Radar güdümlü füze.", "Radar güdümlü seçili."],
    "laser_on": ["Lazer açık.", "Lazeri açtım."], "laser_off": ["Lazer kapalı."], "de_wased": ["Silah seçimi kaldırıldı."],
    "armed": ["Silahlar kurulu."], "safed": ["Silahlar emniyette.", "Ve emniyette."],
    "waiting_fcr": ["Radar taramasını bekliyorum.", "Radarı bekliyorum.", "Radar taraması sürüyor.", "Tarama bitsin, bekliyorum.",
                    "Radar sonucunu bekliyorum."],
    "targets_detected": ["Hedefler tespit edildi.", "Hedef tespit ettim.", "Hedefler var.", "Hedefleri görüyorum."],
    "aircraft_detected": ["Hava aracı tespit edildi.", "Hava aracı görüyorum.", "Hava teması.", "Havada hedef var.", "Uçan hedef tespit ettim."],
    "fast_mover_detected": ["Savaş uçağı tespit edildi.", "Hızlı uçak görüyorum.", "Jet tespit ettim.", "Havada jet var."],
    "helicopter_detected": ["Helikopter tespit edildi.", "Helikopter görüyorum.", "Helikopter teması.", "Havada helikopter var.",
                            "Helikopter tespit ettim."],
    "ground_detected": ["Yer hedefi tespit edildi.", "Yer hedefi görüyorum.", "Yerde hedef var.", "Yer teması.", "Yer hedefi tespit ettim."],
    "naval_detected": ["Deniz hedefi tespit edildi.", "Gemi görüyorum.", "Denizde hedef var.", "Deniz teması.", "Gemi tespit ettim."],
    "tads_power": ["Nişan sistemini açıyorum.", "Nişan sistemi açık.", "Nişan sistemine güç veriyorum.", "Nişan sistemi devrede."],
    "helmet_boresight": PILOT["Helmet_Boresight"], "fcr_power": PILOT["FCR_Power"], "rlwr_power": PILOT["RLWR_Power"],
    "fcr_ready": PILOT["FCR_Ready"], "startup_complete": ["Çalıştırma tamam."], "shutdown_begin": ["Kapatmaya başlıyorum.", "Kapatma işlemi başladı."],
    "shutdown_complete": ["Kapatma tamam.", "Her şey kapalı."],
    "tads_unavailable": ["Nişan sistemi kullanılamıyor.", "Nişan sistemi yok.", "Nişan sistemi devre dışı."],
    "cant_engage": ["Henüz angaje olamam.", "Daha ateş edemem.", "Şu an angaje olamıyorum."], "standby": ["Bekle."],
    "constraints": ["Atış sınırları dışında.", "Sınırlar dışındayız.", "Atış koşulları uygun değil.", "Önce sınırlara girmeliyiz."],
    "no_targets": ["Hedef tespit edilmedi.", "Hedef yok.", "Hedef göremiyorum.", "Hiç hedef bulamadım."], **TEHDITLER, **SEKTOR,
}
CPG_DOSYA = {  # dosya adı kendi sözünü taşıyanlar
    "target-destroyed": "Hedef imha edildi.", "target-destroyed-2": "Hedefi imha ettik.", "good-effects": "İsabet iyi.",
    "good-effects-2": "Güzel isabet.", "good-effects-3": "İyi atış.", "acquired": "Hedefi yakaladım.",
    "tracking target": "Hedefi takip ediyorum.", "lost": "Hedef kayıp.", "lost sight": "Hedefi gözden kaybettim.",
    "idk where": "Nerede, bilmiyorum.", "in range": "Menzilde.", "tgt in range": "Hedef menzilde.",
    "in range ready to launch": "Menzilde, füze atışına hazır.", "in range ready to fire": "Menzilde, ateşe hazır.",
    "match and shoot": "Ayarla ve at.", "match and shoot 2": "Ayarla, ateş et.",
    "scanning with TADS": "Nişan sistemiyle tarıyorum.", "scanning": "Tarıyorum.", "searching for targets": "Hedef arıyorum.",
    "searching": "Arıyorum.", "no intervisibility": "Görüş hattı yok.", "cant see target": "Hedefi göremiyorum.",
    "in sight": "Görüyorum.", "i got the target": "Hedef bende.", "copy": "Alındı.", "roger": "Anlaşıldı.", "unable-1": "Yapamıyorum.",
    "unable-2": "Olumsuz.", "cant do that-1": "Bunu yapamam.", "cant do that-2": "Mümkün değil.", "i got the TADS": "Nişan sistemi bende.",
    "I have TADS": "Nişan sistemini aldım.", "taking TADS": "Nişan sistemini alıyorum.", "moving to next": "Sonrakine geçiyorum.",
    "next tgt": "Sonraki hedef.", "slewing to next": "Sonraki hedefe dönüyorum.", "threat/incoming missile": "Füze geliyor!",
    "threat/missile launch": "Füze atışı!", "threat/missile on us": "Füze bize geliyor!", "threat/missile": "Füze!",
}

ATLANAN = collections.defaultdict(list)


# ---------------------------------------------------------------- kaynak okuma
def olaylar(dcs):
    """common_events.lua -> [(olay kimliği, özgün metin, dosya adı)] (yorum satırları hariç)."""
    out = []
    metin = (dcs / "Scripts/Speech/common_events.lua").read_text(encoding="utf-8", errors="replace")
    dize = r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*\""""
    for s in metin.splitlines():
        m = re.match(r"\s*\[\s*Message\.wMsg(\w+)\s*\]\s*=\s*\{(.*)\}", s)
        if not m:
            continue
        d = [x[1:-1].replace("\\'", "'").replace('\\"', '"') for x in re.findall(dize, m[2])]
        if not d:
            continue
        out.append((m[1], d[0] if "_(" in m[2] else "", re.sub(r"/+", "/", d[-1])))
    return out


def dalga_listesi(dcs):
    t = (dcs / "Doc/Sounds/sdef_and_wave_list.txt").read_text(encoding="utf-8", errors="replace")
    return {x.strip().lstrip("/") for x in re.findall(r"^\t\t(.+)$", t, re.M)}


def george_tablolari(dcs):
    t = (dcs / "Mods/aircraft/AH-64D/Cockpit/Scripts/AI/PrestonAI_sound.lua").read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"--\[\[.*?\]\]", "", t, flags=re.S)
    t = re.sub(r"--[^\n]*", "", t)
    out = {}
    for ad, klasor in (("pilot_files", "George_Pilot"), ("cpg_files", "George_CPG")):
        govde = t[re.search(ad + r"\s*=\s*\{", t).end():]
        son = re.search(r"\n\t?\},?\s*\n\s*(?:\w+_files|\})", govde)
        govde = govde[: son.start()] if son else govde
        out[klasor] = [(k, re.findall(r'"([^"]+)"', v)) for k, v in re.findall(r"(\w+)\s*=\s*\{([^{}]*)\}", govde)]
    return out


def yaz(ad, satirlar):
    CIKTI.mkdir(parents=True, exist_ok=True)
    gorulen = set()
    with open(CIKTI / f"{ad}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["dcs_yolu", "orijinal", "turkce", "okunus", "guven"])
        say = collections.Counter()
        for yol, orj, tr, guven in satirlar:
            if yol in gorulen:
                continue
            gorulen.add(yol)
            say[guven] += 1
            w.writerow([yol + ".ogg", orj, tr, okunus(tr), guven])
    print(f"{ad}: {sum(say.values())} {dict(say)}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dcs", default="C:/Program Files/Eagle Dynamics/DCS World")
    dcs = Path(p.parse_args().dcs)
    ol, dalga = olaylar(dcs), dalga_listesi(dcs)

    def grup(on):
        return [(k[len(on):].lstrip("_"), m, f) for k, m, f in ol if k.startswith(on) and f]

    # FC uçakları (F-15C, Su-25, Su-25T, Su-27, Su-33, MiG-29 FC): ortak BETTY klasörü
    yaz("FC_Ortak", [(f"Speech/ENG/Common/BETTY/Messages/{f}", m, BETTY[f], K) for _, m, f in grup("Betty") if m])
    yaz("A-10", [(f"Speech/ENG/{u}/A-10 VMU/Messages/{f}", m, VMU[f], K)
                 for u in ("A-10A", "A-10C", "A-10C_2") for _, m, f in grup("A10_VMU")])
    yaz("Ka-50", [(f"Speech/ENG/{u}/ALMAZ/Messages/{f}", m, ALMAZ[f], K)
                  for u in ("Ka-50", "Ka-50_3") for _, m, f in grup("ALMAZ")])

    def rita(f):
        if f in RITA:
            return RITA[f]
        return buyuk(sayi_oku(re.match(r"(\d+)_(?:begin|end)$", f)[1]))
    yaz("MiG-29A", [(f"Speech/ENG/MiG-29 Fulcrum/RITA/Messages/{f}",
                     (f.split("_")[0] if re.fullmatch(r"\d+_(begin|end)", f) else m), rita(f), K)
                    for _, m, f in grup("MiG29_VMS")])

    def ri(f):
        return RI65[f] if f in RI65 else buyuk(sayi_oku(f.split("-")[0]))
    yaz("Mi-8", [(f"Speech/ENG/Mi-8MT/RI65/Messages/{f}", m, ri(f), K) for _, m, f in grup("RI65")])
    mur = [(f"Speech/ENG/Mi-8MT/Messages/{f}", m, LISTE[m], K) for _, m, f in grup("Mi8_Checklist")]
    for ev, _, f in grup("Mi8_CrewProcedures"):
        h = re.fullmatch(r"Descent_(H|Speed)(\d+)(Speed)?", ev)
        if h:
            tr = (f"Yükseklik {sayi_oku(h[2])}, hız?" if h[1] == "H" else f"Hız {sayi_oku(h[2])}.")
        else:
            tr = ISLEM[ev]
        mur.append((f"Speech/ENG/Mi-8MT/Messages/{f}", ev, tr, A))
    mur += [(f"Speech/ENG/Mi-8MT/Messages/{f}", m, PILOT_AYAR[f], K) for _, m, f in grup("AutopilotAdjustment")]
    for _, m, f in grup("ExternalCargo"):
        if f in YUK:
            mur.append((f"Speech/ENG/Common/External Cargo/Messages/{f}", m or f, YUK[f], K if m else A))
        else:
            ATLANAN["Mi-8 mürettebat"].append(f)
    yaz("Mi-8_Murettebat", mur)

    def efekt(on):
        return sorted(x[len(on):] for x in dalga if x.startswith(on))

    yol = "Effects/Aircrafts/Mi-24P/Cockpit/RI65/"
    yaz("Mi-24P", [(yol + f, f, ri(f), T) for f in efekt(yol)])
    yol = "Effects/Aircrafts/FA-18/Cockpit/Betty/"
    yaz("FA-18C", [(yol + f, f, FA18[f], K if f in FA18_KILAVUZ else T) for f in efekt(yol)])
    betik = "".join((dcs / "Mods/aircraft/AH-64D/Cockpit/Scripts" / x).read_text(encoding="utf-8", errors="replace").lower()
                    for x in ("ASE/APR39_param.lua", "ASE/CMWS/CMWS_params.lua", "Computers/CIU/device/CIU_Messages.lua"))
    yol = "Effects/Aircrafts/AH-64D/Cockpit/Betty/"
    yaz("AH-64D", [(yol + f, *betty_ase(f), K if f in AH64_KILAVUZ else A if f"betty/{f.lower()}\"" in betik else T)
                   for f in efekt(yol)])
    yol = "Effects/Aircrafts/CH-47/Cockpit/Betty/"
    yaz("CH-47F", [(yol + f, *betty_ase(f), T) for f in efekt(yol)])

    geo = []
    for klasor, tablo in george_tablolari(dcs).items():
        sozluk = PILOT if klasor == "George_Pilot" else CPG
        for anahtar, dosyalar in tablo:
            cesit = sozluk.get(anahtar, [])
            for i, f in enumerate(dict.fromkeys(dosyalar)):
                tr = (CPG_DOSYA.get(f) if klasor == "George_CPG" else None) or (cesit[i % len(cesit)] if cesit else None)
                if tr is None:
                    sys.exit(f"George: {klasor}/{f} ({anahtar}) için çeviri yok")
                geo.append((f"Speech/ENG/AH-64D/{klasor}/{f}", f"{anahtar}: {f.split('/')[-1]}", tr, A))
    yaz("AH-64D_George", geo)

    oh = []
    for f in efekt("Effects/AAR57/"):
        tr = (f"saat {sayi_oku(SAYI_AD[f])}," if f in SAYI_AD and f != "fiftyseven" else
              sayi_oku("57") if f == "fiftyseven" else AAR57[f])
        oh.append((f"Effects/AAR57/{f}", f, tr, T))
    for f in efekt("Effects/APR39/"):
        oh.append((f"Effects/APR39/{f}", f, sayi_oku(SAYI_AD[f.lower()]) if f.lower() in SAYI_AD else APR39[f], T))
    yaz("OH-58D", oh)
    ATLANAN["OH-58D uyarılar"] += ["CI/Laser"] + ["Warnings/" + f for f in efekt("Effects/Warnings/")]
    ai = []
    for f in efekt("Effects/AI/"):
        m = re.fullmatch(r"cap_(\d+)", f)
        n = re.fullmatch(r"set_(\d+)(ft|knt)(?:_(\d))?", f)
        if m:
            h = f"{int(m[1]):03d}"
            ai.append((f"Effects/AI/{f}", f"Heading {h}", "Baş " + " ".join(sayi_oku(c) for c in h) + ".", T))
        elif n:
            s = sayi_oku(n[1])
            tr = f"İrtifa {s} fit." if n[2] == "ft" else [f"Hız {s} not.", f"{buyuk(s)} nota geçiyorum.",
                                                         f"Hızı {s} nota alıyorum."][int(n[3] or 0)]
            ai.append((f"Effects/AI/{f}", f"Set {n[1]} {'feet' if n[2] == 'ft' else 'knots'}", tr, T))
        elif f in OH_AI:
            ai.append((f"Effects/AI/{f}", re.sub(r"_\d$", "", f), OH_AI[f], T))
        else:
            ATLANAN["OH-58D yapay zekâ"].append(f)
    yaz("OH-58D_Murettebat", ai)

    yol = "Effects/Cockpit/"
    yaz("C-130J", [(yol + f, f.split("/")[-1].replace("_", " "), C130[f], T) for f in efekt(yol) if f in C130])
    ATLANAN["C-130J"] += [f for f in ("rwr/recycle", "ske_command") if yol + f in dalga]
    yol = "Effects/Aircrafts/F-15E/Cockpit/"
    yaz("F-15E", [(yol + f, *F15E[f], T) for f in efekt(yol) if f in F15E])
    ATLANAN["F-15E"] += [f for f in ("1600", "250", "900", "AIM9", "BB_99_Void", "iff-warning", "Yaw rate") if yol + f in dalga]
    ATLANAN["F-100D"] += efekt("Effects/Aircrafts/F-100D/Cockpit/GroundCrew/")
    # F-16C v1.0'da yapıldı; tabloda görünmesi için aynı satırlar (yeniden üretilmez)
    kil = {"PullUp", "Altitude", "Warning", "Bingo", "Data", "Lock", "Counter", "ChaffFlare", "Low"}
    with open(KOK.parent / "satirlar/f16c_vms.csv", encoding="utf-8-sig", newline="") as f:
        yaz("F-16C", [(r["dcs_yolu"].removesuffix(".ogg"), Path(r["dcs_yolu"]).stem, r["metin"],
                       K if Path(r["dcs_yolu"]).stem in kil else T) for r in csv.DictReader(f, delimiter=";")])
    for k, v in ATLANAN.items():
        print(f"atlanan - {k} ({len(v)}): {', '.join(v)}")


if __name__ == "__main__":
    main()
