"""Rol konuşmaları için Türkçe sözlük (dosya adı -> Türkçe okunuş).

İlkeler: kısa askerî telsiz üslubu; zincirleme parçalarda ünlem yok; özel isim ve kısaltmalarda
Türkçe okunuş. Sözlükte olmayan silah/sistem kodları kod_oku() ile harf harf Türkçe okunur.
"""
import re

HARF = {"A": "a", "B": "be", "C": "ce", "D": "de", "E": "e", "F": "fe", "G": "ge", "H": "ha", "I": "ı",
        "J": "je", "K": "ke", "L": "le", "M": "me", "N": "ne", "O": "o", "P": "pe", "Q": "ku", "R": "re",
        "S": "se", "T": "te", "U": "u", "V": "ve", "W": "dabılyu", "X": "iks", "Y": "ye", "Z": "ze"}
BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]


def sayi_oku(n):
    n = int(n)
    if n == 0:
        return "sıfır"
    p = []
    if n >= 1000:
        b = n // 1000
        p.append("bin" if b == 1 else f"{sayi_oku(b)} bin")
        n %= 1000
    if n >= 100:
        y = n // 100
        p.append("yüz" if y == 1 else f"{BIRLER[y]} yüz")
        n %= 100
    if n >= 10:
        p.append(ONLAR[n // 10])
        n %= 10
    if n:
        p.append(BIRLER[n])
    return " ".join(p)


KOD_OZEL = {"MK": "mark", "MK-": "mark", "AGM": "a ge me", "GBU": "ge be u", "CBU": "se be u", "SA": "sam",
            "BDU": "be de u", "BLU": "be le u", "FAB": "fab", "LS": "le se", "GB": "ge be", "BR": "be re",
            "SAMP": "samp", "AIR": "eyr", "HE": "ha e", "HD": "ha de", "LD": "le de", "LGB": "le ge be",
            "SFW": "se fe dabılyu", "API": "a pe ı", "HEI": "ha e ı", "TP": "te pe", "SM": "se me",
            "IR": "ı re", "TV": "te ve", "AK": "a ke", "AKG": "a ke ge", "ZU": "ze u", "AH": "a ha",
            "MI": "mi", "KA": "ka", "WTU": "dabılyu te u", "BIN": "bin", "BAP": "bap", "BAT": "bat",
            "BLG": "be le ge", "BRM": "be re me", "CM": "se me", "ARF": "a re fe", "UG": "u ge",
            "LD-": "le de", "M": "em", "Y": "ye", "A": "a", "B": "be", "C": "se", "D": "de", "E": "e",
            "F": "fe", "G": "ge", "H": "ha", "K": "ke", "L": "le"}


def kod_oku(kod):
    """'GBU-12' -> 'ge be u on iki', 'Mk-82 Snakeye' -> 'mark seksen iki snakeye'."""
    parcalar = re.findall(r"[A-Za-z]+|\d+", kod)
    cikti = []
    for x in parcalar:
        if x.isdigit():
            cikti.append(" ".join(BIRLER[int(c)] or "sıfır" for c in x) if x.startswith("0") or len(x) > 4
                         else sayi_oku(x))
        elif x.upper() in KOD_OZEL:
            cikti.append(KOD_OZEL[x.upper()])
        elif x.isupper() and len(x) <= 4:
            cikti.append(" ".join(HARF.get(c, c) for c in x))
        else:
            cikti.append(x.lower())
    return " ".join(cikti)


# dosya adı -> Türkçe (okunuş). Büyük/küçük harf duyarlı anahtarlar (DCS dosya adları).
TR = {
    # --- yön, saat, mesafe ---
    **{f"{h}oclock": f"saat {sayi_oku(h)}" for h in range(1, 13)},
    "1 km": "bir kilometre", "2 km": "iki kilometre", "3 km": "üç kilometre", "5 km": "beş kilometre",
    "8 km": "sekiz kilometre", "10 km": "on kilometre",
    "N": "kuzey", "NE": "kuzeydoğu", "E": "doğu", "SE": "güneydoğu", "S": "güney", "SW": "güneybatı",
    "W": "batı", "NW": "kuzeybatı",
    "from the N": "kuzeyden", "from the NE": "kuzeydoğudan", "from the E": "doğudan", "from the SE": "güneydoğudan",
    "from the S": "güneyden", "from the SW": "güneybatıdan", "from the W": "batıdan", "from the NW": "kuzeybatıdan",
    "left": "sol", "right": "sağ", "L": "sol", "R": "sağ", "above": "yukarıda", "below": "aşağıda",
    "bearing": "kerteriz", "for": "mesafe", "at": "derece,", "to": "yönü", "and": "ve", "plus": "artı",
    "feet": "fit", "meters": "metre", "meters per second": "metre saniye", "nautical": "deniz mili",
    "MSL": "deniz seviyesinden", "wind": "rüzgâr", "runway": "pist", "visibility": "görüş",
    "cloud base": "bulut tabanı", "clear sky": "açık hava", "cloudy sky": "bulutlu hava",
    "partly cloudy sky": "parçalı bulutlu", "overcast sky": "kapalı hava", "fog": "sis",
    "bulls": "bulls", "bullseye": "bulsay", "at bulls": "bulls'a göre", "at bullseye": "bulsay'e göre",
    "UTC": "u te se", "Zulu": "zulu", "NA": "yok",
    # --- kanat adamı numaraları ---
    "2-calm": "İki", "2-bright": "İki", "2-loud": "İki", "3-calm": "Üç", "3-bright": "Üç", "3-loud": "Üç",
    "4-calm": "Dört", "4-bright": "Dört", "4-loud": "Dört",
    "to 2": "İki", "to 3": "Üç", "to 4": "Dört", "to flight": "Kol",
    # --- genel cevaplar ---
    "copy": "Anlaşıldı.", "roger": "Anlaşıldı.", "affirm": "Olumlu.", "negative": "Olumsuz.",
    "unable": "Yapamıyorum.", "unable to comply": "Uygulayamıyorum.",
    "unable to comply, air source isn't connected": "Uygulayamıyorum, hava kaynağı bağlı değil.",
    "request": "talep", "repeat": "Tekrar edin.", "standby": "Şu an görev yok, bekleyin.",
    "standby data": "Veri için bekleyin.", "this is": "burası", "I have": "elimde", "use": "kullan",
    "stay": "kal", "remain": "kalan", "unit": "birlik", "units": "birlik", "target": "hedef",
    "good job": "İyi iş.", "nice work": "Güzel iş.", "Thanks for the support": "Destek için teşekkürler.",
    # --- AWACS ---
    "picture": "Durum raporu.", "request bogey dope": "En yakın temas?", "BRA": "Kerteriz, mesafe, irtifa.",
    "alpha check from bulls picture": "Bulls'a göre konum kontrolü.",
    "alpha check to home plate": "Ana üsse konum kontrolü.", "alpha check to tanker": "Tankere konum kontrolü.",
    "home plate": "ana üs", "contact": "Temas,", "contact bearing": "temas kerterizi",
    "contact is friendly": "temas dost", "contact is hostile": "temas düşman", "contact is neutral": "temas tarafsız",
    "contact is unknown": "temas bilinmiyor", "single group": "tek grup", "First group": "birinci grup",
    "Additional group": "ek grup", "groups": "grup", "pop-up group": "ani grup", "DECLARE": "Tanımla.",
    "clean": "Temiz.", "no factor": "tehdit değil", "flanking": "kanattan geliyor", "hot": "sıcak",
    "hot 2": "sıcak", "hot 3": "sıcak", "hot 4": "sıcak", "cold": "soğuk", "moving": "hareketli",
    "no tanker available": "Uygun tanker yok.",
    # --- tanker ---
    "proceed to pre-contact": "Ön temas noktasına geçin.", "ready pre-contact": "Ön temasa hazırım.",
    "cleared contact": "Temasa izin verildi.", "return pre-contact": "Ön temasa dönün.",
    "you are taking fuel": "Yakıt alıyorsunuz.", "transfer complete": "Aktarım tamamlandı.",
    "disconnect": "Ayrılın.", "chiks in tow": "Kol arkamda, bir mil geride.", "texaco": "Teksako",
    "go tanker": "Tankere git.", "request refueling": "Yakıt ikmali istiyorum.",
    # --- JTAC / CAS ---
    "checking in as fragged": "plana göre katılıyoruz", "Available for tasking": "Görev için hazırız. Elinizde ne var?",
    "request tasking": "Görev istiyorum.", "no tasking available": "Görev yok.",
    "no further tasking available": "Başka görev yok.", "You may depart": "Ayrılabilirsiniz.",
    "you may depart": "Ayrılabilirsiniz.", "type 1": "Tip bir yürürlükte. Dokuz satır için hazır olunca bildirin.",
    "type 2": "Tip iki yürürlükte. Dokuz satır için hazır olunca bildirin.",
    "type 3": "Tip üç yürürlükte. Dokuz satır için hazır olunca bildirin.",
    "ready to copy": "Yazmaya hazırım.", "ready to copy remarks": "Notları yazmaya hazırım.",
    "are you ready to copy": "Yazmaya hazır mısınız?", "line is as follows": "satırlar şöyle",
    "advise when ready for remarks and further talk-on": "Notlar ve ek tarif için hazır olunca bildirin.",
    "readback correct": "Tekrar doğru.", "mission number": "görev numarası", "of IP": "giriş noktasından",
    "IP INBOUND": "Giriş noktasından içeri.", "report IP INBOUND": "Giriş noktasından içeri girince bildirin.",
    "IN": "Taarruza giriyorum.", "in": "giriyorum", "RUNNING IN": "Taarruza giriyorum.",
    "CLEARED HOT": "Atışa serbest.", "CLEARED TO ENGAGE": "Angajmana serbest.", "CONTINUE": "Devam.",
    "ABORT": "İptal, iptal, iptal.", "Re-attack is authorized": "tekrar taarruz serbest",
    "Final attack heading": "son taarruz istikameti", "final attack heading": "son taarruz istikameti",
    "make your attack heading": "taarruz istikametiniz", "Egress": "çıkış", "Play time is": "kalış süresi",
    "Time on station is": "bölgede kalış süresi", "TOT": "hedefte olma zamanı", "TTT": "hedefe kalan süre",
    "ONE MINIUTE": "Bir dakika.", "TEN SECONDS": "On saniye.", "HACK": "Hazır, hazır, şimdi.",
    "your target is": "Hedefiniz", "that is your target": "Hedefiniz o.",
    "that is not your target": "O sizin hedefiniz değil.", "that is friendly": "O dost.",
    "You are attacking a wrong target": "Yanlış hedefe saldırıyorsunuz.",
    "You have no permission": "İzniniz yok.", "what is my target": "Hedefim ne?",
    "request permission to attack": "Saldırı izni istiyorum.", "troops in contact": "dost birlikler temasta",
    "target is engaged by our": "hedef, dost birlikle çatışmada,", "target is fighting with our": "hedef, dost birlikle çarpışıyor,",
    "target is firing on our": "hedef, dost birliğe ateş ediyor,", "target is taking fire from our": "hedef, dost ateşi altında,",
    "on a road": "yol üzerinde", "of the burning vehicle": "yanan aracın", "of the burning vehicles": "yanan araçların",
    "of grid line": "grid hattının", "No mark": "İşaret yok.", "Marked by IR": "kızılötesiyle işaretli",
    "Marked by laser": "lazerle işaretli", "Marked by WP": "fosforla işaretli",
    "Marked by WP and laser": "fosfor ve lazerle işaretli", "from the mark": "işaretten",
    "do you see the mark": "İşareti görüyor musunuz?", "mark is on the deck": "İşaret yerde.",
    "CONTACT the mark": "İşaret görüldü.", "CONTACT SPARKLE": "Kızılötesi işareti görüyorum.",
    "SPARKLE": "Kızılötesi işaretle.", "SNAKE": "İşareti salla.", "PULSE": "Darbeli işaret.",
    "STEADY": "Sabit işaret.", "ROPE": "Lazerle daire çiz.", "STOP": "Dur.", "TERMINATE": "Sonlandır.",
    "SHIFT": "Kaydır.", "LASER ON": "Lazeri aç.", "LASING": "Lazerliyorum.", "SPOT": "Lazer noktası görüldü.",
    "LTL": "lazer-hedef hattı", "GTL": "silah-hedef hattı", "Request CSAR": "Arama kurtarma istiyorum.",
    "Advise when ready to copy BDA": "Hasar raporu için hazır olunca bildirin.",
    "request BDA": "Hasar raporu istiyorum.", "INFLIGHTREP": "Uçuş içi rapor.",
    "ATTACK COMPLETE at time": "Taarruz tamamlandı, saat", "Report when attack complete": "Taarruz bitince bildirin.",
    "target destroyed": "Hedef imha edildi.", "target hit": "Hedef vuruldu.",
    "target not destroyed": "Hedef imha edilmedi, tekrar taarruza serbest.", "destroyed": "imha edildi",
    "good hits on target": "hedefte iyi isabet", "rounds on target": "mermiler hedefte", "shack": "Tam isabet.",
    "released": "bırakıldı", "fired": "atıldı", "Armed with": "silahı", "air defence target": "hava savunma hedefi",
    "armor target": "zırhlı hedef", "artillery": "topçu", "kansas": "kansas", "BLUE ON BLUE BLUE ON BLUE": "Dost ateşi, dost ateşi.",
    "at my SPI": "işaret noktamda", "rolling": "Dalıyorum.", "roll": "dalış",
    # --- oyuncu -> kanat adamı ---
    "engage my target": "Hedefime saldır.", "engage bandits": "Düşman uçaklarına saldır.",
    "engage targets of opportunity": "Fırsat hedeflerine saldır.", "engage armor": "Zırhlılara saldır.",
    "engage artillery": "Topçuya saldır.", "engage air defence": "Hava savunmasına saldır.",
    "engage utility vehicles": "Destek araçlarına saldır.", "engage infantry": "Piyadeye saldır.",
    "engage ships": "Gemilere saldır.", "engage datalink target": "Veri bağı hedefine saldır.",
    "engage datalink target group": "Veri bağı hedef grubuna saldır.",
    "attack primary target and rejoin": "Ana hedefe saldır ve katıl.",
    "attack primary target and RTB": "Ana hedefe saldır ve üsse dön.", "ray target": "Hedefe kilitlen.",
    "attack my enemy": "Düşmanıma saldır.", "cover me": "Beni koru.", "flight check": "Kol kontrolü.",
    "pincer right": "Sağdan kıskaç.", "pincer left": "Soldan kıskaç.", "pincer high": "Yukarıdan kıskaç.",
    "pincer low": "Aşağıdan kıskaç.", "break right": "Sağa kır.", "break left": "Sola kır.",
    "break high": "Yukarı kır.", "break low": "Aşağı kır.", "clear right": "Sağ temiz.", "clear left": "Sol temiz.",
    "pump": "Geri çekil.", "anchor here": "Burada bekle.", "anchor steerpoint": "Rota noktasında bekle.",
    "anchor at my SPI": "İşaret noktamda bekle.", "follow to datalink point": "Veri bağı noktasına git.",
    "RTB": "Üsse dön.", "join up": "Katıl.", "rejoin": "Katıl.", "continue route": "Rotaya devam.",
    "recce to": "Keşfe git.", "recce to datalink point": "Veri bağı noktasına keşfe git.",
    "radar on": "Radarı aç.", "radar off": "Radarı kapat.", "music on": "Karıştırıcıyı aç.",
    "music off": "Karıştırıcıyı kapat.", "smoke on": "Dumanı aç.", "smoke off": "Dumanı kapat.",
    "jettison weapons": "Silahları at.", "fence In": "Harekât bölgesine giriyorum.",
    "fence Out": "Harekât bölgesinden çıkıyorum.", "OUT": "Tamam.", "go line abreast": "Yan yana kol.",
    "go trail": "Arka arkaya kol.", "go wedge": "Kama kolu.", "go echelon left": "Sol kademe.",
    "go echelon right": "Sağ kademe.", "go finger four": "Dört parmak kolu.", "go spread four": "Açık dörtlü kol.",
    "close formation": "Sıkı kol.", "open formation": "Açık kol.", "close group formation": "Sıkı grup kolu.",
    "go heavy formation": "Ağır kol.", "go echelon formation": "Kademe kolu.", "go spread formation": "Açık kol.",
    "go trail formation": "Arka arkaya kol.", "perform overwatch": "Gözetleme yap.", "go left formation": "Sol kol.",
    "go right formation": "Sağ kol.", "go tight formation": "Sıkı kol.", "go cruise formation": "Seyir kolu.",
    "go combat formation": "Muharebe kolu.", "Widen": "Açıl.", "Close Up": "Yaklaş.", "Bomb after me": "Benden sonra bombala.",
    "Heading N(000)": "İstikamet kuzey, sıfır sıfır sıfır.", "Heading NE(045)": "İstikamet kuzeydoğu, sıfır dört beş.",
    "Heading E(090)": "İstikamet doğu, sıfır dokuz sıfır.", "Heading SE(135)": "İstikamet güneydoğu, bir üç beş.",
    "Heading S(180)": "İstikamet güney, bir sekiz sıfır.", "Heading SW(225)": "İstikamet güneybatı, iki iki beş.",
    "Heading W(270)": "İstikamet batı, iki yedi sıfır.", "Heading NW(315)": "İstikamet kuzeybatı, üç bir beş.",
    "30 left go": "Otuz sola, şimdi.", "30 right go": "Otuz sağa, şimdi.", "45 left go": "Kırk beş sola, şimdi.",
    "45 right go": "Kırk beş sağa, şimdi.", "60 left go": "Altmış sola, şimdi.", "60 right go": "Altmış sağa, şimdi.",
    "90 left go": "Doksan sola, şimdi.", "90 right go": "Doksan sağa, şimdi.",
    "turnabout left go": "Sola geri dönüş, şimdi.", "turnabout right go": "Sağa geri dönüş, şimdi.",
    "rotate go": "Rotasyon, şimdi.", "shackle go": "Çapraz, şimdi.", "abort rejoin": "Katılma iptal.",
    "request rejoin": "Katılma isteği.", "Hey What are you doing": "Hey, ne yapıyorsun?",
    "where are you going": "Nereye gidiyorsun?", "check six": "Arkanı kontrol et.",
    # --- kanat adamı / uçuş üyeleri raporları ---
    "engaging bandit": "Düşmanla çatışıyorum.", "engaging target": "Hedefe saldırıyorum.",
    "engaging air defences": "Hava savunmasıyla çatışıyorum.", "engaging primary": "Ana hedefe saldırıyorum.",
    "engaging": "Çatışıyorum.", "engaged defensive": "Angaje, savunmadayım.", "defending": "Savunmadayım.",
    "tally": "Hedef gözümde.", "tally bandit": "Düşman gözümde.", "NO JOY": "Görsel temas yok.",
    "splash bandit": "Düşman düşürüldü.", "splash my bandit": "Düşmanımı düşür.", "splash one": "Bir düşürüldü.",
    "kill": "İmha.", "bombs away": "Bombalar bırakıldı.", "rockets away": "Roketler atıldı.",
    "missile away": "Füze atıldı.", "missile away from": "Füze atıldı,", "RIFLE": "Hava-yer füzesi atıldı.",
    "guns": "Top, top, top.", "FOX 1": "Foks bir.", "FOX 2": "Foks iki.", "FOX 3": "Foks üç.",
    "missile launch": "Füze atışı.", "SAM launch": "Sam atışı.", "SPIKE": "Radar kilidi.",
    "MUD SPIKE": "Yer radarı kilidi.", "NAILS": "Arama radarı.", "MERGED": "Kesiştik.", "breakaway": "Ayrıl, ayrıl.",
    "bug out": "Çekiliyorum.", "winchester": "Mühimmat bitti.", "bingo fuel": "Dönüş yakıtı.",
    "I am hit": "Vuruldum.", "ejecting": "Atlıyorum.", "bail out": "Atla.",
    "member down": "İmdat, imdat, imdat. Kol üyesi düştü.", "is RTB": "üsse dönüyor",
    "in position behind": "Arkada pozisyondayım.", "in position to the left": "Solda pozisyondayım.",
    "in position to the right": "Sağda pozisyondayım.", "airborne": "Havadayız.", "wheels up": "Tekerler yukarı.",
    "passing waypoint": "Rota noktasını geçiyoruz.", "pushing from waypoint": "Rota noktasından ilerliyoruz.",
    "on station": "Görev bölgesindeyim.", "at destination": "Varış noktasındayız.",
    "recce complete": "Keşif tamamlandı.", "recce complete no targets": "Keşif tamamlandı, hedef yok.",
    "proceeding in recon scan mode": "Keşif tarama modunda ilerliyorum.",
    "under attack and aborting recce": "Saldırı altındayım, keşfi bırakıyorum.",
    "music is on": "Karıştırıcı açık.", "music is off": "Karıştırıcı kapalı.", "OFF": "kapalı",
    "start": "Başla.", "break turn": "Kır.", "turn left": "Sola dön.", "turn right": "Sağa dön.",
    "clear": "Temiz.", "rolling_taxi": "Taksiye başlıyorum.",
    # --- yer ekibi ---
    "request rearming": "Silahlanma istiyorum.", "repair": "Onarım istiyorum.",
    "rearming complete": "Silahlanma tamamlandı.", "refueling complete": "Yakıt ikmali tamamlandı.",
    "HMS installed": "Kask nişangâhı takıldı.", "NVG installed": "Gece görüş gözlüğü takıldı.",
    "ground power is now on": "Yer gücü verildi.", "ground power is now off": "Yer gücü kesildi.",
    "wheel chocks are now placed": "Takozlar kondu.", "wheel chocks are now removed": "Takozlar alındı.",
    "open canopy": "Kanopi açılıyor.", "close canopy": "Kanopi kapanıyor.",
    "ground air supply is now connected": "Yer hava beslemesi bağlandı.",
    "ground air supply is now disconnected": "Yer hava beslemesi söküldü.", "air is now applied": "Hava verildi.",
    "turbo gear is now on": "Turbo dişli açık.", "turbo gear is now off": "Turbo dişli kapalı.",
    "EPPU is now on": "E pe pe u açık.", "EPPU is now off": "E pe pe u kapalı.",
    "open the canopy": "Kanopiyi açın.", "close the canopy": "Kanopiyi kapatın.",
    "request to turn on ground power": "Yer gücü verin.", "request to turn off ground power": "Yer gücünü kesin.",
    "request to place the wheel chocks": "Takozları koyun.", "request to remove wheel chocks": "Takozları alın.",
    "request to place the exhaust screen": "Egzoz kalkanını yerleştirin.",
    "request to remove exhaust screen": "Egzoz kalkanını kaldırın.",
    "request to connect ground air supply": "Yer hava beslemesini bağlayın.",
    "request to disconnect ground air supply": "Yer hava beslemesini sökün.", "request to apply air": "Hava verin.",
    "request to turn on EPPU": "E pe pe u açın.", "request to turn off EPPU": "E pe pe u kapatın.",
    "request to stow boarding ladder": "Merdiveni toplayın.", "request HMD installation": "Kask nişangâhını takın.",
    "request NVG installation": "Gece görüş gözlüğünü takın.", "request to turn on turbo-gear": "Turbo dişliyi açın.",
    "request to turn off turbo-gear": "Turbo dişliyi kapatın.", "CR": "Teçhizat değişikliği istiyorum.",
    "Run the starter": "Marşı çalıştırın.",
    # --- hedef ve silah türleri ---
    "AAA": "uçaksavar topu", "bunker": "sığınak", "ground targets": "yer hedefleri", "infantry": "piyade",
    "radar": "radar", "SAM": "sam", "vehicles": "araçlar", "bombs": "bombalar", "rockets": "roketler",
    "cannon": "top", "gun": "top", "with guided bombs": "güdümlü bombalarla", "with guns": "topla",
    "with markers": "işaretleyicilerle", "with missiles": "füzelerle", "with rockets": "roketlerle",
    "with unguided bombs": "güdümsüz bombalarla", "TGP": "hedefleme podu", "HARM": "harm", "JSOW": "cey sov",
    "Laser Hellfire": "lazer helfayr", "Radar Hellfire": "radar helfayr", "Sea Eagle": "si igıl", "Shrike": "şrayk",
    "Shturm": "ştorm", "Sidearm": "saydarm", "Vikhr": "vihr", "Kormoran": "kormoran", "Alarm": "alarm",
    "Zuni": "zuni", "Mk-82 Snakeye": "mark seksen iki sneykay", "Mk-82 Air": "mark seksen iki eyr",
    "Mk-83 Air": "mark seksen üç eyr", "MANPADS": "omuzdan atılan füze", "Avenger": "avencır",
    "Chaparral": "çaparel", "Gepard": "gepard", "Hawk": "hok", "Linebacker": "laynbeker", "Patriot": "petriyot",
    "Rapier": "reypiyır", "Roland": "roland", "Vulcan": "vulkan", "Zeus": "zeus",
    "BIN-200": "be ı ne iki yüz", "LS-6-100": "le se altı, yüz", "LS-6-250": "le se altı, iki yüz elli",
    "LS-6-500": "le se altı, beş yüz", "Type-200": "tayp iki yüz",
    "checking-out": "Görev süremiz doldu, ayrılıyoruz. Kolay gelsin.",
}

ALFABE = {"Alpha": "Alfa", "Bravo": "Bravo", "Charlie": "Çarli", "Delta": "Delta", "Echo": "Eko",
          "Foxtrot": "Fokstrot", "Golf": "Golf", "Hotel": "Hotel", "India": "İndiya", "Juliett": "Culiyet",
          "Kilo": "Kilo", "Lima": "Lima", "Mike": "Mayk", "November": "Novembır", "Oscar": "Oskar",
          "Papa": "Papa", "Quebec": "Kebek", "Romeo": "Romeo", "Sierra": "Siyera", "Tango": "Tango",
          "Uniform": "Yuniform", "Victor": "Viktır", "Whiskey": "Viski", "X-ray": "Eksrey",
          "Yankee": "Yenki", "Zulu": "Zulu"}

# AWACS, tanker ve JTAC çağrı adları (DCS veritabanı derlenmiş; bilinen Batı listesi)
CAGRI_EK = {"Overlord": "Ovırlord", "Magic": "Meycik", "Wizard": "Vizırd", "Focus": "Fokus",
            "Darkstar": "Darkstar", "Texaco": "Teksako", "Arco": "Arko", "Shell": "Şel",
            "Axeman": "Eksmen", "Darknight": "Darknayt", "Warrior": "Voriyır", "Pointer": "Poyntır",
            "Eyeball": "Aybol", "Moonbeam": "Munbim", "Whiplash": "Viplaş", "Finger": "Fingır",
            "Pinpoint": "Pinpoynt", "Ferret": "Ferit", "Shaba": "Şaba", "Playboy": "Pleyboy",
            "Hammer": "Hemır", "Jaguar": "Jaguar", "Deathstar": "Destar", "Anvil": "Envil",
            "Firefly": "Fayırflay", "Mantis": "Mentis", "Badger": "Becır"}


# İngilizce adıyla anılan silah ve sistemler: Türkçe fonetik yazım (TTS'in doğru okuması için).
SILAH_FONETIK = {
    "HARM": "Harm", "JSOW": "Ceysov", "Laser Hellfire": "Lazer Helfayr", "Radar Hellfire": "Radar Helfayr",
    "Sea Eagle": "Si İgıl", "Shrike": "Şrayk", "Sidearm": "Saydarm", "Shturm": "Şturm", "Vikhr": "Vikır",
    "Kormoran": "Kormoran", "Alarm": "Alarm", "Zuni": "Zuni", "Mk-82 Snakeye": "Mark seksen iki Sneykay",
    "Mk-82 Air": "Mark seksen iki Eyr", "Mk-83 Air": "Mark seksen üç Eyr", "Avenger": "Avencır",
    "Chaparral": "Çaparel", "Gepard": "Gepard", "Hawk": "Hok", "Linebacker": "Laynbekır",
    "Patriot": "Petriyot", "Rapier": "Reypiyır", "Roland": "Roland", "Vulcan": "Valkın", "Zeus": "Zeus",
    "Type-200": "Tayp iki yüz", "TYPE-200": "Tayp iki yüz",
}
# AGM ailesi: numara -> ad (harf varyantı Türkçe harf okunuşuyla eklenir: AGM-65K -> "Maverik ke")
AGM_AD = {"65": "Maverik", "88": "Harm", "154": "Ceysov", "62": "Volay", "12": "Bulpap", "45": "Şrayk",
          "114": "Helfayr", "122": "Saydarm"}
AGM_84 = {"A": "Harpun", "D": "Harpun", "E": "Slem", "H": "Slem-ER"}


def silah_fonetik(dosya):
    """Adıyla anılan silah ise fonetik okunuş, değilse None."""
    if dosya in SILAH_FONETIK:
        return SILAH_FONETIK[dosya]
    m = re.fullmatch(r"AGM-(\d+)([A-Z]?)", dosya)
    if m:
        no, harf = m.groups()
        if no == "84" and harf in AGM_84:
            return AGM_84[harf]
        if no in AGM_AD:
            return AGM_AD[no] + (" " + KOD_OZEL.get(harf, harf.lower()) if harf else "")
    return None


def kod_mu(dosya):
    """Sözlükte karşılığı olmayan, harf harf okunan kod ya da fonetik silah adı mı? (altyazıda İngilizce kalır)"""
    return silah_fonetik(dosya) is not None or (dosya not in TR and dosya not in ALFABE and dosya not in CAGRI_EK)


def cevir(dosya):
    """Dosya adı için Türkçe okunuş: fonetik silah adı > sözlük > kod_oku."""
    f = silah_fonetik(dosya)
    if f:
        return f
    if dosya in TR:
        return TR[dosya]
    return kod_oku(dosya)
