"""Oyun içi telsiz menüsü (F1 Kanat Adamı, F2 Kol, F5 Kule, AWACS, Tanker, JTAC, Yer Ekibi) metinleri.

Kaynak (salt okunur): Scripts/UI/RadioCommandDialogPanel/**/*.lua ve kurulu uçakların comm.lua dosyaları.
Lua yorumları (-- ve --[[ ]]) içindeki _('...') metinleri menüde görünmediği için alınmaz.
Her etkin metnin aşağıdaki sözlükte çevirisi olmalı; yoksa betik hata verir.
Çıktı: satirlar/menu_ceviri_telsiz.csv  (ingilizce;turkce)
"""
import csv
import glob
import os
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
DCS = "C:/Program Files/Eagle Dynamics/DCS World"

# Kısa, askerî, baş harfleri büyük. Orijinali BÜYÜK harfli olanlar büyük kalır.
TR = {
    "F11. Parent Menu": "F11. Üst Menü", "F11. Previous Menu": "F11. Önceki Menü", "F12. Exit": "F12. Çıkış",
    "Main": "Ana Menü", "Other": "Diğer", "Next": "Sonraki",
    # Kule
    "ATC": "Kule", "ATC2": "Kule 2", "ATC_SC": "Gemi Kulesi",
    "Inbound": "Yaklaşıyorum", "Abort Inbound": "Yaklaşmayı İptal Et", "I'm lost": "Kayboldum",
    "Request startup": "Çalıştırma İzni İste", "Departure Airdrome": "Kalkış Meydanı",
    "Departure Helipad": "Kalkış Helipadi", "Departure Ship": "Kalkış Gemisi", "Arrival": "Varış",
    "Ready to taxi to runway": "Taksiye Hazırım", "Request to taxi to runway": "Taksi İzni İste",
    "Request control hover": "Askı Kontrolü İste", "Hover Check": "Askı Kontrolü",
    "Ready to takeoff": "Kalkışa Hazırım", "Request takeoff": "Kalkış İzni İste", "Abort takeoff": "Kalkışı İptal Et",
    "Taking Off": "Kalkıyorum", "Ready to land": "İnişe Hazırım", "Request Landing": "İniş İzni İste",
    "Orbit": "Bekleme Turu", "Approach": "Yaklaşma", "Landing": "İniş", "Parking": "Park",
    "Inbound carrier": "Gemiye Yaklaşıyorum", "Inbound carrier CASE 2 and 3": "Gemiye Yaklaşma CASE 2-3",
    "Carrier approach CASE 2 and 3": "Gemi Yaklaşması CASE 2-3", "Ready to land carrier": "Gemiye İnişe Hazırım",
    "See you at 10": "Saat 10'da Görüşürüz", "ESTABLISHED": "YERLEŞTİM", "COMMENCING": "BAŞLIYORUM",
    "CHECK IN": "GİRİŞ BİLDİR", "Platform": "Platform", "Ball": "Top", "Clara": "Clara",
    "Hornet ball": "Hornet, Top", "Tomcat ball": "Tomcat, Top", "Hawkeye ball": "Hawkeye, Top",
    "Viking ball": "Viking, Top", "Phantom ball": "Phantom, Top", "Greyhound ball": "Greyhound, Top",
    "Intruder ball": "Intruder, Top", "Lightning ball": "Lightning, Top", "Prowler ball": "Prowler, Top",
    "Skyhawk ball": "Skyhawk, Top",
    "Landing carrier CASE I Ball": "Gemiye İniş CASE I, Top", "Landing carrier CASE I Clara": "Gemiye İniş CASE I, Clara",
    "Flight Kiss Off": "Kol Ayrılışı", "Flight Check": "Kol Kontrolü", "Flight Check-in menu": "Kol Bildirimi",
    "Flight Check-In": "Kol Bildirimi",
    "Ground Control: Request taxi for takeoff": "Yer: Kalkış İçin Taksi İste",
    "Tower: Request takeoff": "Kule: Kalkış İzni İste",
    "Approach Control: Visual Overhead": "Yaklaşma: Görerek, Meydan Üstü",
    "Approach Control: Visual Straight-in": "Yaklaşma: Görerek, Düz Giriş",
    "Approach Control: Instrument Approach": "Yaklaşma: Aletli",
    "Tower: Report inbound for the straight-in": "Kule: Düz Girişe Yaklaşıyorum",
    "Tower: Report Abeam": "Kule: Yan Hizadayım", "Ground Control: Request Taxi to Park": "Yer: Parka Taksi İste",
    "ATC2 Departure Airdrome": "Kule 2: Kalkış Meydanı", "ATC2 Ready to takeoff": "Kule 2: Kalkışa Hazırım",
    "ATC2 Abort takeoff": "Kule 2: Kalkışı İptal Et", "ATC2 Taking Off": "Kule 2: Kalkıyorum",
    # AWACS
    "AWACS": "AWACS", "Vector to bullseye": "Bullseye Yönü", "Vector to home plate": "Üs Yönü",
    "Vector to tanker": "Tanker Yönü", "Request BOGEY DOPE": "Tehdit Bilgisi İste",
    "Request PICTURE": "Taktik Resim İste", "DECLARE": "TANIMLA",
    # Tanker
    "Tanker": "Tanker", "Intent to refuel": "İkmal İstiyorum", "Pre-contact": "Temas Öncesi",
    "Ready pre-contact": "Temas Öncesi Hazırım", "Abort refuel": "İkmali İptal Et", "Trail": "Arkada",
    "Cleared contact": "Temasa İzinli", "Contact ": "Temas ", "Fuel transfering": "Yakıt Aktarılıyor",
    # Yer ekibi (F-16C dahil)
    "Ground Crew": "Yer Ekibi", "Ground power": "Yer Güç Ünitesi", "On": "Açık", "Off": "Kapalı",
    "Rearm & Refuel": "Silah ve Yakıt İkmali", "Request Repair": "Onarım İste", "Wheel chocks": "Teker Takozları",
    "Place_": "Yerleştir", "Remove_": "Kaldır", "Change helmet-mounted device": "Kask Cihazını Değiştir",
    "Setup JHMCS": "JHMCS Tak", "Setup NVG": "Gece Gözlüğü Tak", "DTC Interface": "DTC Arayüzü",
    "Show": "Göster", "Hide": "Gizle",
    # Yük / indirme
    "Cargos": "Yükler", "All Cargos": "Tüm Yükler", "Descent": "İndirme", "Airborne Troops": "Hava İndirme Birliği",
    "Embark": "Bindir", "Embarking": "Biniyor", "Disembark": "İndir", "Mark": "İşaretle", "Mark zone": "Bölgeyi İşaretle",
    # JTAC
    "JTAC": "JTAC", "Check-in 15 min": "Giriş, 15 Dk", "Check-in 30 min": "Giriş, 30 Dk",
    "Check-in 45 min": "Giriş, 45 Dk", "Check-in 60 min": "Giriş, 60 Dk", "Repeat BDA": "Hasar Raporunu Tekrarla",
    "Ready to task": "Göreve Hazırım", "Request tasking": "Görev İste", "Check out": "Ayrılıyorum",
    "Ready for 9-line": "9 Satıra Hazırım", "Ready to copy": "Almaya Hazırım", "Ready for remarks": "Notlara Hazırım",
    "Ready to copy remarks": "Notları Almaya Hazırım", "Unable to comply": "Uygulayamıyorum",
    "9-line readback": "9 Satır Tekrarı", "Ready for action": "Harekâta Hazırım", "IP INBOUND": "IP'DEN GİRİYORUM",
    "Repeat brief": "Brifingi Tekrarla", "What is my target?": "Hedefim Ne?", "Contact": "Temas",
    "Contact the mark": "İşaret Görüldü", "WP Wait for smoke": "Fosfor: Dumanı Bekle",
    "WP Wait for smoke spot": "Fosfor: Duman Noktasını Bekle", "WPLaser Wait for smoke": "Fosfor+Lazer: Dumanı Bekle",
    "WPLaser Wait for smoke spot": "Fosfor+Lazer: Duman Noktasını Bekle", "LASER ON": "LAZER AÇIK",
    "Waiting for SPARKLE": "IŞIK Bekleniyor", "SPARKLE": "IŞIK", "CONTACT SPARKLE": "IŞIK GÖRÜLDÜ",
    "IR-Pointer. STEADY": "IR İşaretçi: SABİT", "IR-Pointer. SNAKE": "IR İşaretçi: YILAN",
    "IR-Pointer. PULSE": "IR İşaretçi: DARBE", "SNAKE": "YILAN", "STEADY": "SABİT", "STOP": "DUR",
    "TEN SECONDS TO LASER": "LAZERE ON SANİYE", "TEN SECONDS": "ON SANİYE", "Wait for laser": "Lazeri Bekle",
    "Wait for laser spot": "Lazer Noktasını Bekle", "SPOT": "NOKTA", "TERMINATE": "BİTİR", "SHIFT": "KAYDIR",
    "IN": "GİRİYORUM", "RUNNING IN": "SALDIRIYA GİRİYORUM", "OFF": "ÇIKIYORUM", "ENGAGEMENT": "ANGAJMAN",
    "ATTACK COMPLETE": "SALDIRI TAMAM",
    # Kanat adamı / kol
    "Wingman": "Kanat Adamı", "Wingman ": "Kanat Adamı ", "Flight": "Kol", "Second Element": "İkinci Eleman",
    "Engage": "Angaje Ol", "Engage Ground Targets": "Yer Hedeflerine Angaje Ol", "Engage Armor": "Zırhlıya Angaje Ol",
    "Engage Artillery": "Topçuya Angaje Ol", "Engage Air Defenses": "Hava Savunmasına Angaje Ol",
    "Engage Utility Vehicles": "Destek Araçlarına Angaje Ol", "Engage Infantry": "Piyadeye Angaje Ol",
    "Engage Ships": "Gemilere Angaje Ol", "Engage Bandits": "Düşmana Angaje Ol", "Engage with": "Silahla Angaje Ol",
    "Primary and Rejoin": "Asıl Görev, Sonra Katıl", "Primary and RTB": "Asıl Görev, Sonra Üsse Dön",
    "Mission and Rejoin": "Görev, Sonra Katıl", "Mission and RTB": "Görev, Sonra Üsse Dön",
    "Weapon": "Silah", "Unguided Bomb": "Güdümsüz Bomba", "Rocket": "Roket", "Gun": "Top",
    "Maneuvers": "Manevralar", "Break Right": "Sağa Kır", "Break Left": "Sola Kır", "Break High": "Yukarı Kır",
    "Break Low": "Aşağı Kır", "Clear Right": "Sağı Temizle", "Clear Left": "Solu Temizle", "Pump": "Pump (Ayrıl)",
    "Navigation": "Seyrüsefer", "Anchor Here": "Burada Bekle", "Return to base": "Üsse Dön",
    "Return to Base": "Üsse Dön", "Route": "Rotaya Dön", "Hold Position": "Yerinde Kal", "Fly to Tanker": "Tankere Git",
    "Go To": "Git", "Formation": "Düzen", "Go Formation": "Düzene Geç", "Rejoin Formation": "Düzene Katıl",
    "Go Line Abreast": "Yan Yana Hat", "Go Trail": "Arka Arkaya", "Go Wedge": "Kama Düzeni",
    "Go Echelon Right": "Sağ Kademe", "Go Echelon Left": "Sol Kademe", "Go Finger Four": "Parmak Dörtlü",
    "Go Spread Four": "Açık Dörtlü", "Open formation": "Açık Düzen", "Close formation": "Sıkı Düzen",
    "Close Group formation": "Sıkı Grup Düzeni", "Cover Me": "Beni Koru", "Bomb after me": "Benden Sonra Bombala",
    "My Target": "Hedefim", "My Enemy": "Düşmanım", "Bandits": "Düşman Uçakları", "Air Defences": "Hava Savunması",
    "Ground Targets": "Yer Hedefleri", "Go Pincher": "Kıskaç", "Heigh": "Yüksek", "Low": "Alçak",
    "Right": "Sağ", "Left": "Sol", "Radar": "Radar", "ECM": "Karıştırıcı", "Smoke": "Duman",
    "Jettison Weapons": "Silahları At", "Reconnaissance": "Keşif",
    "1 km": "1 km", "2 km": "2 km", "3 km": "3 km", "5 km": "5 km", "8 km": "8 km", "10 km": "10 km",
    # Yer birlikleri (Combined Arms telsiz menüsü)
    "ROE": "Angajman Kuralları", "Fire": "Ateş Serbest", "Return fire": "Karşılık Ver", "Hold fire": "Ateşi Kes",
    "Alarm State": "Alarm Durumu", "AUTO": "OTOMATİK", "AlarmStateRed": "Alarm: Kırmızı",
    "AlarmStateGreen": "Alarm: Yeşil", "Column": "Kol", "Row": "Sıra", "Wedge": "Kama", "Vee": "V Düzeni",
    "Diamond": "Elmas", "EchelonR": "Sağ Kademe", "EchelonL": "Sol Kademe", "Free": "Serbest",
    "Following leader": "Lideri İzle", "Infantry": "Piyade", "Unknown": "Bilinmiyor",
    # Uçaklara özel (AH-64D, F/A-18C, MiG-29A)
    "Heavy": "Ağır", "Echelon": "Kademe", "Spread": "Açık Düzen", "Overwatch": "Gözetleme", "Tight": "Sıkı",
    "Cruise": "Seyir", "Combat": "Muharebe", "Ground Air Supply": "Yer Hava Beslemesi", "Connect": "Bağla",
    "Disconnect": "Ayır", "Apply": "Uygula", "Heading": "Baş", "Heading N(000)": "Baş K(000)",
    "Heading NE(045)": "Baş KD(045)", "Heading E(090)": "Baş D(090)", "Heading SE(135)": "Baş GD(135)",
    "Heading S(180)": "Baş G(180)", "Heading SW(225)": "Baş GB(225)", "Heading W(270)": "Baş B(270)",
    "Heading NW(315)": "Baş KB(315)", "Small Tac turns": "Küçük Taktik Dönüşler",
    "Large Tac turns": "Büyük Taktik Dönüşler", "30 left go": "30 Sola Dön", "30 right go": "30 Sağa Dön",
    "45 left go": "45 Sola Dön", "45 right go": "45 Sağa Dön", "60 left go": "60 Sola Dön",
    "60 right go": "60 Sağa Dön", "90 left go": "90 Sola Dön", "90 right go": "90 Sağa Dön",
    "Turnabout left go": "Soldan Geri Dön", "Turnabout right go": "Sağdan Geri Dön", "Rotate go": "Yer Değiştir",
    "Shackle go": "Çapraz Geçiş", "Widen": "Açıl", "Close Up": "Yaklaş", "Salute!": "Selam Ver",
    "Request Launch": "Fırlatma İste", "Stow boarding ladder": "Merdiveni Kaldır",
    # Frekans etiketleri
    "MHz": "MHz", "AM": "AM", "FM": "FM", "N/A": "Yok", "(Neutral)": "(Tarafsız)", " ...VoIP...": " ...VoIP...",
}

_TOK = re.compile(r"""--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|.""", re.S)
_CAGRI = re.compile(r"""_\(\s*(?:(['"])((?:\\.|(?!\1).)*)\1\s*,\s*)?(['"])((?:\\.|(?!\3).)*)\3\s*\)""")


def lua_kaynaklari():
    return sorted(glob.glob(DCS + "/Scripts/UI/RadioCommandDialogPanel/**/*.lua", recursive=True)) + \
        sorted(glob.glob(DCS + "/Mods/aircraft/*/comm.lua"), key=lambda f: ("F-16C" not in f, f))


def kaynak_dosyalari():
    """Yorum dışındaki _('...') metinleri -> geçtiği dosyalar (sırayla)."""
    bul = {}
    for f in lua_kaynaklari():
        t = open(f, encoding="utf-8", errors="replace").read()
        kod = "".join(" " if m.group(0).startswith("--") else m.group(0) for m in _TOK.finditer(t))
        for m in _CAGRI.finditer(kod):
            msg = (m.group(2) if m.group(2) is not None else m.group(4)).replace("\\'", "'").replace('\\"', '"')
            bul.setdefault(msg, []).append(os.path.relpath(f, DCS).replace("\\", "/"))
    return bul


def etkin_metinler():
    """Etkin metin -> ilk görüldüğü dosya."""
    return {k: v[0] for k, v in kaynak_dosyalari().items()}


def main():
    bul = etkin_metinler()
    eksik = [k for k in bul if k not in TR]
    fazla = [k for k in TR if k not in bul]
    if eksik:
        sys.exit(f"Çevirisi olmayan telsiz menüsü metni: {eksik}")
    if fazla:
        print(f"Uyarı: sözlükte olup Lua'da etkin olmayan metin (yazılmadı): {fazla}")
    unlem = [v for v in TR.values() if "!" in v]
    if unlem:
        sys.exit(f"Ünlem içeren çeviri: {unlem}")
    hedef = KOK.parent / "satirlar/menu_ceviri_telsiz.csv"
    with open(hedef, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ingilizce", "turkce", "kaynak"])
        for k, src in bul.items():
            w.writerow([k, TR[k], src])
    print(f"{hedef.name}: {len(bul)} metin")


if __name__ == "__main__":
    main()
