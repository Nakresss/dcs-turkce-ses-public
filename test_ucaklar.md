# Test rehberi: uçak sesleri / Aircraft voice test guide

Uçaklara özel sesler v1.1.0-beta ile geldi ve **çoğu oyunda henüz denenmedi**. Bu rehber her uçakta uyarıların nasıl tetikleneceğini anlatır. Sonucu [uçak test raporu](https://github.com/Nakresss/dcs-turkce-ses-public/issues/new?template=ucak_test_raporu.yml) ile bildirin.

*English: each section lists how to trigger the warnings. Use the [report form](https://github.com/Nakresss/dcs-turkce-ses-public/issues/new?template=ucak_test_raporu.yml); you can write in English.*

## Her testten önce

1. Uçağın modunu kurun ve DCS'i yeniden başlatın.
2. `Saved Games\DCS\Logs\dcs.log` içinde `Added sound path: ...TurkceSesModu_...` satırını arayın. Yoksa mod yüklenmemiştir.
3. Görev editöründe tek uçaklı, havada başlayan basit bir görev kurun. Sınırsız yakıt ve hasarsızlık seçenekleri **kapalı** olsun.
4. Uyarıyı tetikleyin ve dört sonuçtan birini not edin: **Türkçe / İngilizce (ya da başka dil) / sessiz / yanlış cümle**.
5. İngilizce ya da sessizse `dcs.log` içinde `can't load wave` arayın; o satırlar eksik dosyanın adını gösterir.

Uyarıyı doğrudan tetikleyemiyorsanız görev editöründeki **arıza (Failures)** sekmesi motor yangını, hidrolik ve jeneratör gibi arızaları belirli bir saatte başlatabilir.

## FC uçakları: F-15C, Su-25, Su-25T, Su-27, Su-33, MiG-29 — `TurkceSesModu_FC_Ortak`

Bu uçakların ortak 43 uyarısı vardır; her uçak bunların hepsini kullanmaz.

| Uyarı | Nasıl tetiklenir |
|---|---|
| "Burnu kaldır!" | Alçakta yere doğru dalın |
| "Azami hız!" / "Asgari hız!" | Hız sınırını aşın / hızı iyice düşürün |
| "Azami hücum açısı!" / "Azami G!" | Sert dönüşte lövyeyi sonuna kadar çekin |
| "İniş takımı aç!" / "topla!" | Takım kapalı yaklaşın / takım açıkken hızlanın |
| "Yakıt kritik!", "Yakıt sekiz yüz." | Az yakıtla başlayıp tüketin |
| "Füze, saat üç, alçakta!" | Füze ikazı olan uçakta size füze atan bir birlik koyun |
| "Atış serbest.", "Ateş! Ateş!" | Füze menziline giren hedefi kilitleyin |
| Motor yangını, radar, hidrolik arızası | Arıza sekmesi ya da hasar alma |

Rus uçaklarında **kokpit dili** seçeneği yerel dil iken oyun Rusça klasörü kullanır. Mod bu klasöre de Türkçe ses koyar; iki ayarla da deneyin.

## A-10A, A-10C, A-10C II — `TurkceSesModu_A10`

| Uyarı | Nasıl tetiklenir |
|---|---|
| "Burnu kaldır! Burnu kaldır!" | Yere doğru dalın |
| "İrtifa! İrtifa!" / "Tavan irtifası!" | Ayarlanmış alt / üst irtifa uyarı sınırını geçin |
| "Engel!" | Alçakta bir tepeye doğru uçun |
| "Uyarı, otomatik pilot!" | Otomatik pilot açıkken devreden çıkarın |
| "Hava freni! Hava freni!" | Hava freni açıkken gazı açın ya da takım kapalı yaklaşın |
| "IFF!" | Mod 4 uyarısı gerektirir; tetiklemek zordur |

## Ka-50 ve Ka-50 III — `TurkceSesModu_Ka50`

| Uyarı | Nasıl tetiklenir |
|---|---|
| "Sesli ikaz sistemi hazır." | Sesli ikaz (ALMAZ) test düğmesi |
| "Ekrana bak." | EKRAN panelinde yeni arıza yazısı çıkınca |
| "İniş takımı aç!" | Takım kapalıyken alçalıp yavaşlayın |
| "Yakıt az!" | Az yakıtla başlayıp tüketin |
| Yangın, jeneratör, hidrolik | Arıza sekmesi ya da jeneratörleri kapatma |

## MiG-29A Fulcrum — `TurkceSesModu_MiG29A`

| Uyarı | Nasıl tetiklenir |
|---|---|
| "Sesli ikaz çalışıyor." | Sesli ikaz testi |
| "İrtifa! İrtifa!" | Radyo altimetre sınırının altına inin |
| "İniş takımını kontrol et!" | Takım kapalı, alçak ve yavaş uçun |
| "Beş yüz elli kilo kaldı." / "Yakıt kritik!" | Yakıtı tüketin |
| "Kanopi! Kanopi!" | Kanopi açıkken gaz verin |
| "Atış serbest!" | Kilitli hedef menzile girince |
| "Borda" + sayı + uyarı | Arıza bildirimi sırasında uçağın borda numarası okunur |

## F/A-18C — `TurkceSesModu_FA18C`

| Uyarı | Nasıl tetiklenir |
|---|---|
| "Yakıt kritik!" | IFEI'de BINGO değerini mevcut yakıtın üstüne çıkarın |
| "İrtifa! İrtifa!" | Radar altimetre alt sınırını ayarlayıp altına inin |
| "Sol / sağ motor yangını!", "APU yangını!", "Sol / sağ hava tahliye!" | FIRE & BLEED AIR TEST anahtarı (yerde): bu uyarıları sırayla okur |
| "Uçuş kumandaları!" | FCS arızası |
| "Burnu kaldır!", "Güç!", "Sola yat!", "Sağa yat!" | Araziye yaklaşma uyarısı (GPWS): dalın, alçakta yatışla alçalın |
| "İniş takımını kontrol et!" | Takım kapalı, alçak ve yavaş uçun |

## AH-64D uyarıları — `TurkceSesModu_AH64D`

| Uyarı | Nasıl tetiklenir |
|---|---|
| "Birinci motor yangını!", "APU yangını!", "Arka bölme yangını!" | Yerde yangın algılama TEST düğmesi, konum 1 ve 2 |
| "İrtifa düşük!" | Radar altimetre LO sınırını ayarlayıp altına inin |
| "Rotor devri düşük!" / "Birinci motor durdu!" | Uçuşta bir motorun gücünü IDLE/OFF'a çekin |
| "SA-8" + "Saat bir, arama." | Radarlı hava savunmasına yaklaşın (RLWR, NORM kipi) |
| "Radar arıyor." | Aynı durum, RLWR TERSE kipi |
| "Lazer mesafe ölçümü." | Lazerli tank ya da zırhlı araç size nişan alsın |
| "Füze! Füze!" + yön | Size ısı güdümlü füze atılsın (CMWS açık) |

## AH-64D George — `TurkceSesModu_AH64D_George`

| Konuşma | Nasıl tetiklenir |
|---|---|
| "Hedef arıyorum.", "Yer hedefi tespit edildi." | Pilot koltuğunda George menüsünden hedef arattırın |
| "Hellfire seçili.", "Roket seçili.", "Top seçili." | George menüsünden silah değiştirin |
| "Hedef menzilde.", "Angaje oluyorum.", "Hedef imha edildi." | George'a ateş izni verin |
| "Sola kayıyorum.", "İrtifa artırıyorum.", "İstenen hızdayım." | Nişancı koltuğunda George'u pilot olarak yönetin |
| "Akü açık.", "Birinci motoru çalıştırıyorum." | George'a çalıştırma prosedürü yaptırın |
| "Füze geliyor!", "Ateş altındayız!" | Tehdit bölgesine girin |

## Mi-8MTV2 — `TurkceSesModu_Mi8`, `TurkceSesModu_Mi8_Murettebat`

| Konuşma | Nasıl tetiklenir |
|---|---|
| "Sesli ikaz cihazı çalışıyor." | RI-65 test düğmesi |
| "Ana hidrolik arızası!", "Sol motor yangını!" | Arıza sekmesi |
| "Mürettebat, APU çalıştırma öncesi listeyi okuyorum." | Mürettebat kontrol listesini başlatın |
| "Sola doğru", "Beş", "Yük bağlandı." | Dış yük alırken yönlendirme (bu 41 dosya diğer helikopterlerde de ortaktır) |

## Supercarrier — `TurkceSesModu_Supercarrier`

Görev: 25 mil uzakta, havada başlayan bir F/A-18C (ya da F-14) ve Supercarrier gemisi (CVN-71…75). Geminin telsiz frekansını ayarlayın. Bütün gemi rolleri aynı frekansı kullanır. CASE I için açık hava ve gündüz; CASE III için gece ya da alçak bulut seçin.

| Adım | Ne yapın | Ne duymalısınız |
|---|---|---|
| 1. Marşal'a giriş | Gemiye 50 milden yakınken telsiz menüsü → Kule → gemi → **Gemiye Yaklaşıyorum** | Siz: "Marşal, … Gemiye göre yerim…". Marşal: "Gemide görüş on milden fazla… Birinci usul iniş, beklenen gemi rotası…" |
| 2. Gemiyi görme (CASE I) | 10 mil içinde **Saat 10'da Görüşürüz** | Siz: "On milde gemi görüldü." Marşal: "Yakıtını bildir, Kule'ye geç." |
| 3. Gemi üstü | 3 mil içine, 800 feet'te girin (çağrı otomatiktir) | Kule: "Kule, anlaşıldı." … "İşaret Çarli, inişe gel." |
| 4. Ayrılış | **Kol Ayrılışı** | "Koldan ayrıl." |
| 5. Yaklaşma (CASE II/III) | **YERLEŞTİM**, **BAŞLIYORUM**, **GİRİŞ BİLDİR**, **Platform** | Marşal: "Anlaşıldı, yakıt…", "Yaklaşma'ya geç." Yaklaşma: "son yaklaşma yönü…", "Otomatik iniş kilidi…", "Topu bildir." |
| 6. LSO | 3/4 milde **Hornet, Top** | "Top tamam, yirmi beş not." |
| 7. LSO düzeltmeleri | Bilerek alçak, yüksek, sağda, solda ve hızlı uçun | "Güç!", "Alçaksın!", "Hizaya sağ!", "Hizaya sol!", "Hızlısın!" |
| 8. Pas geçme | Takım kapalı yaklaşın; başka bir denemede iniş alanına uçak koyun | "Pas geç, iniş takımı!", "Pas geç! Güverte dolu!" |
| 9. Bolter | Kancayı indirmeden güverteye değin | "Tutmadı! Tam güç!" |
| 10. Kalkış | Katapulttan kalkıp CASE III düzeninde uzaklaşın | Siz: "havalandım.", "iki bin beş yüz feet geçiliyor, Kilo." Kalkış: "Radar teması…", "Frekans değiştirebilirsin." |

Güverte ekibi konuşmaz; yalnızca el işaretleri vardır. Altyazılar yalnızca menü yaması 1.1.1 kuruluysa Türkçe olur. Altyazının Türkçe görünüp görünmediğini de yazın: bu metinler oyunun dil dosyasında hiç yoktu, yama onları yeni ekler.

## Combined Arms — `TurkceSesModu_CombinedArms`

| Konuşma | Nasıl tetiklenir |
|---|---|
| "Nişancı, zırh delici, tank!" | Bir M1A2'yi yönetirken farklı hedefler seçip mühimmat değiştirin |
| "Hazır!" / "Top hazır!" | Atıştan sonra yeniden doldurmayı bekleyin |
| "İsabet, tekrar ateş!", "Hedef imha, ateş kes!" | Hedefi vurun / yok edin |
| "Zırh delindi!", "Delmedi!", "Vurulduk!" | Bir Rus tankıyla (T-72B, T-90) atış yapın ve isabet alın |

## Deneysel uçaklar (`4_Ucaklar_Deneysel`)

Bu uçakların metni dosya adlarından çevrildi; dosya yolu ya da anlam yanlış olabilir. **En çok bu uçaklarda rapora ihtiyaç var.**

| Uçak | Mod | Denenecekler |
|---|---|---|
| Mi-24P | `TurkceSesModu_Mi24P_DENEYSEL` | RI-65 testi, motor yangını, jeneratör ve hidrolik arızası |
| CH-47F | `TurkceSesModu_CH47F_DENEYSEL` | Radarlı hava savunmasına yaklaşma, füze ikazı |
| OH-58D | `TurkceSesModu_OH58D_DENEYSEL` | APR-39 öz sınaması, radar ve füze ikazı |
| OH-58D yardımcı pilot | `TurkceSesModu_OH58D_Murettebat_DENEYSEL` | Yapay zekâ pilota baş, hız, irtifa ve kalkış komutu verme |
| C-130J | `TurkceSesModu_C130J_DENEYSEL` | Araziye yaklaşma, takımsız iniş, aşırı yatış, perdövites |
| F-15E | `TurkceSesModu_F15E_DENEYSEL` | Bingo yakıt, alçak irtifa, aşırı G, motor yangını |
