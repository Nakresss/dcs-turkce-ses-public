# Türkçe Ses Modu v1.1.0-beta2 (DCS World)

## ⬇️ İndir: [TurkceSesModu_v1.1.0-beta2.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/tag/v1.1.0-beta2) (beta: uçak, gemi ve tank sesleri)

Kararlı sürüm (uçak sesleri olmadan): [TurkceSesModu_v1.0.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest)

DCS World'deki telsiz konuşmalarını Türkçe yapar. Kapsam: kule (ATC), pilotun telsiz çağrıları, kanat adamı ve uçuş üyeleri, AWACS, tanker, JTAC, yer ekibi ve F-16C sesli uyarıları (Betty). **v1.1.0-beta ile 20 uçağın kokpit uyarıları ve bazı uçakların mürettebatı eklendi** ([liste](#desteklenen-modüller)); **v1.1.0-beta2 ile Supercarrier ve Combined Arms** eklendi. İsteğe bağlı olarak oyun içi telsiz menüsünü (F1–F10) ve telsiz altyazılarını da Türkçe yapar.

> **Bu mod ve içerdiği sesler ücretsizdir; ticari olarak kullanılamaz, satılamaz, bağış veya reklam geliriyle ilişkilendirilemez.**

> **Ses kaynakları:**
> - **Oyuncu pilotu:** kaynak metin okuma **Microsoft Edge TTS** (`edge-tts`), ses dönüşümü **RVC** (Retrieval-based Voice Conversion, geliştiricinin kendi sesiyle eğitilmiş model). Türkçe cümleler önce edge-tts ile okundu, sonra RVC ile geliştiricinin sesine dönüştürüldü.
> - **Kule (ATC) ve AWACS:** **Microsoft Edge TTS** (`edge-tts`; `tr-TR-AhmetNeural`, `tr-TR-EmelNeural`). Dönüşüm yok.
> - **Diğer roller ve Betty** (kanat adamları, uçuş üyeleri, tanker, JTAC, yer ekibi, bütün uçakların sesli uyarıları ve mürettebatı): **Coqui XTTS-v2**'nin hazır (yerleşik) konuşmacıları, `language="tr"`. **Hiç kimsenin gerçek sesi klonlanmadı.** XTTS-v2 sesleri **Coqui Public Model License (CPML)** kapsamındadır: yalnızca **ticari olmayan** kullanım.
> - Hiçbir seste ton/perde değişikliği yapılmadı. Telsizdeki seslere telsiz efekti eklendi; kokpit uyarılarında efekt yok, mürettebatta hafif interkom filtresi var. Bütün sesler v1.1.0-beta'da bozulma olmadan çıkılabilen en yüksek seviyeye yükseltildi: hafif kompresör ve true-peak sınırlayıcı, ortalama -8,1 LUFS (v1.0: -11), tepe en çok -0,5 dBTP.
> - Her XTTS kaydı Whisper large-v3 ile yazıya dökülüp hedef metinle karşılaştırıldı (özel isimlerde fonetik eşleştirmeyle). Geçemeyen kayıt farklı seed ile, gerekirse sadeleştirilmiş okunuşla yeniden üretildi. Hiçbir kayıt başka bir sese geçmez: yine geçemeyen kayıtta aynı konuşmacının en iyi denemesi kullanıldı.
> - **Stres tonu:** Acil telsiz çağrıları (vuruldum, savunmadayım, füze atışı, çekiliyorum, dönüş yakıtı, dost ateşi, iptal…) aynı konuşmacıyla daha hızlı ve daha gergin bir tonla, ünlemle üretildi. Birkaç deneme arasından en enerjik olanı (ses enerjisi, perde değişkenliği, tempo) seçildi. Kule ve AWACS'ta yalnızca konuşma hızı hafifçe artırıldı. Betty sakin, oyuncu pilotunun (RVC) sesi her durumda aynı tondadır.
> - **Daha az tekrar:** Oyun bazı çağrılarda birkaç dosya arasından kendisi rastgele seçer ("copy"/"roger", AWACS "hot" 1–4, "cannon"/"gun"). Bu dosyalar farklı Türkçe ifadelerle seslendirildi ("Anlaşıldı" / "Tamamdır", "sıcak" / "sıcak geliyor" / "burnu size dönük" / "üstünüze geliyor"). Başka dosyalara rastgele varyasyon eklenemez; nedeni "Bilinen sınırlar"da.

### Kim konuşuyor?

| Rol | Ses |
|---|---|
| Oyuncu pilotu | RVC (geliştiricinin sesi) |
| Kule (ATC) | edge-tts Ahmet |
| AWACS | edge-tts Emel |
| Betty (F-16C uyarıları, kokpit sesi, telsiz efekti yok) | XTTS-v2 "Suad Qasim" (kadın) |
| Tanker | XTTS-v2 "Damien Black" (erkek) |
| JTAC | XTTS-v2 "Eugenio Mataracı" (erkek) |
| Kanat adamı 1 / 2 / 3 | XTTS-v2 "Kumar Dahl" (erkek) / "Daisy Studious" (kadın) / "Luis Moray" (erkek) |
| Uçuş üyesi 1 / 2 / 3 | XTTS-v2 "Ferran Simen" (erkek) / "Henriette Usha" (kadın) / "Zacharie Aimilios" (erkek) |
| Yer ekibi | XTTS-v2 "Torcull Diarmuid" (erkek) |
| Uçak mürettebatı (George, Mi-8, OH-58D) | XTTS-v2 "Filip Traverse" (erkek), interkom filtresi |
| Gemi: Marşal / LSO (Paddles) | XTTS-v2 "Ludvig Milivoj" / "Adde Michal" (erkek) |
| Gemi: Yaklaşma ve Kule / Kalkış | XTTS-v2 "Gitta Nikolina" / "Narelle Moon" (kadın) |
| Gemiyle konuşan oyuncu pilotu | XTTS-v2 "Ige Behringer" (RVC sesi değil) |
| Tank komutanı 1 / 2, nişancı, doldurucu | XTTS-v2 "Aaron Dreschner" / "Royston Min", "Xavier Hayasaka", "Marcos Rudaski"; interkom filtresi |
| Uçak uyarıları | Her uçak ailesinde ayrı bir XTTS-v2 kadın sesi; "Desteklenen modüller" tablosunda |

**Test edilen DCS sürümü:** 2.9.33.31054.1 (Windows 11). Bu test v1.0 modlarını kapsar; yeni uçak sesleri oyunda henüz denenmedi.

**Kaynak kodu:** https://github.com/Nakresss/dcs-turkce-ses-public

## Paket içeriği

| Klasör | Ne |
|---|---|
| `1_Sesler/` | 7 ses modu. Her biri ayrı klasörde ve OvGME/JSGME uyumlu. |
| `2_TelsizMenusu_Istege_Bagli/` | `TurkceMenuYamasi.exe` ve `telsiz_tr.csv` (yalnızca bu modun çevirileri) |
| `3_Ucaklar/` | Metni oyun dosyalarından ya da kılavuzdan alınan uçakların ve modüllerin (Supercarrier, Combined Arms) sesleri (11 mod) |
| `4_Ucaklar_Deneysel/` | Metni yalnızca dosya adından çevrilen uçaklar (6 mod, adı `_DENEYSEL` ile biter) |
| `test_ucaklar.md` | Test rehberi: hangi uyarı nasıl tetiklenir |
| `LICENSE`, `LICENSE_CPML.txt` | Parçalı lisans ve Coqui Public Model License 1.0.0 tam metni |

Ses modları:

| Mod | İçerik |
|---|---|
| `TurkceSesModu` | F-16C sesli uyarıları (Betty) |
| `TurkceSesModu_ATC` | Kule ve pilotun kule çağrıları |
| `TurkceSesModu_Wingman` | Kanat adamı, uçuş üyeleri, pilot komutları |
| `TurkceSesModu_AWACS` | AWACS |
| `TurkceSesModu_Tanker` | Tanker |
| `TurkceSesModu_JTAC` | JTAC |
| `TurkceSesModu_GroundCrew` | Yer ekibi |

Her mod tek başına çalışır; istediğinizi kurabilirsiniz.

## Desteklenen modüller

Telsiz konuşmaları (kule, AWACS, kanat adamı…) bütün uçaklarda Türkçedir. Aşağıdaki tablo uçağın **kendi** seslerini gösterir. Sayılar dosya sayısıdır.

| Uçak | Uyarılar | Mürettebat | Menü | Durum | Mod ve ses |
|---|---|---|---|---|---|
| F-16C | 13 | – | ✔ | ✅ v1.0'da oyunda test edildi | `TurkceSesModu`, "Suad Qasim" |
| F/A-18C | 24 (10 kesin) | – | ✔ | 🟡 test bekliyor | `TurkceSesModu_FA18C`, "Camilla Holmström" |
| AH-64D | 177 | George: 490 | ✔ | 🟡 test bekliyor | `TurkceSesModu_AH64D`, "Nova Hogarth"; `TurkceSesModu_AH64D_George` |
| MiG-29A Fulcrum | 104 | – | ✔ | 🟡 test bekliyor | `TurkceSesModu_MiG29A`, "Asya Anara" |
| F-15C, Su-25, Su-25T, Su-27, Su-33, MiG-29 (FC) | 43, ortak | – | Su-25T ✔, diğerleri ortak metinler | 🟡 test bekliyor | `TurkceSesModu_FC_Ortak`, "Gracie Wise" |
| A-10A, A-10C, A-10C II | 8'er | – | ortak metinler | 🟡 test bekliyor | `TurkceSesModu_A10`, "Badr Odhiambo" |
| Ka-50, Ka-50 III | 45'er | – | ortak metinler | 🟡 test bekliyor | `TurkceSesModu_Ka50`, "Vjollca Johnnie" |
| Mi-8MTV2 | 38 | 282 (kontrol listesi, işlemler, dış yük) | ortak metinler | 🟡 test bekliyor | `TurkceSesModu_Mi8`, "Tanja Adelina"; `TurkceSesModu_Mi8_Murettebat` |
| Mi-24P | 34 | yok (Petrovich'in konuşması görünmüyor) | ortak metinler | 🧪 deneysel | `TurkceSesModu_Mi24P_DENEYSEL`, "Alexandra Hisakawa" |
| CH-47F | 74 | – | ortak metinler | 🧪 deneysel | `TurkceSesModu_CH47F_DENEYSEL`, "Alma María" |
| OH-58D | 58 | Yardımcı pilot: 107 | ortak metinler | 🧪 deneysel | `TurkceSesModu_OH58D_DENEYSEL`, "Barbora MacLean"; `TurkceSesModu_OH58D_Murettebat_DENEYSEL` |
| C-130J | 40 | – | ortak metinler | 🧪 deneysel | `TurkceSesModu_C130J_DENEYSEL`, "Rosemary Okafor" |
| F-15E | 15 | – | ortak metinler | 🧪 deneysel | `TurkceSesModu_F15E_DENEYSEL`, "Sofia Hellen" |

| Modül | Konuşmalar | Menü | Durum | Mod |
|---|---|---|---|---|
| Supercarrier | 428: Marşal, Yaklaşma ve Kule, Kalkış, LSO ve pilotun gemi çağrıları | ✔ menü ve altyazılar | 🟡 test bekliyor | `TurkceSesModu_Supercarrier` |
| Combined Arms | 94: tank komutanı, nişancı, doldurucu (İngilizce ve Rusça setler) | telsiz menüsü ✔ | 🟡 test bekliyor | `TurkceSesModu_CombinedArms` |

- **Supercarrier:** güverte ekibi oyunda yalnızca el işaretiyle anlaşır, konuşma dosyası yoktur. "Air Boss" için ayrı ses yoktur; kule konuşmalarını Yaklaşma/Kule rolü yapar.
- **Combined Arms:** ses metinleri betiklerde yazılı değil, dosya ve olay adlarından çevrildi. Modülün kendi dil dosyasındaki 7 metin (`AUTOMATIC TRANSMISSION`, `COMPUTE FIRING SOLUTION`, `Fixed compass scale`, `Fixed units body`, `Fixed units turret`, `PLATFORM SHAKE`, `TARGET INFO`) telsiz değil araç ve nişangâh ayarıdır; bilerek İngilizce bırakıldı. ROE, Formation, Column gibi görev editörüyle ortak sözcükler de İngilizce kalır.

- **Menü:** ✔ uçağın kendi telsiz menüsü çevrildi. "Ortak metinler": yama aracı, uçağın dil dosyası bilgisayarınızda varsa ortak menü metinlerini orada da Türkçe yapar; uçağa özel birkaç satır İngilizce kalabilir.
- **Metnin kaynağı:** her satırın güveni [`satirlar/ucaklar/`](https://github.com/Nakresss/dcs-turkce-ses-public/tree/main/satirlar/ucaklar) altındaki CSV'lerde yazılıdır.
  - `KESİN`: özgün metin oyun betiğinde ya da kılavuzda yazılı.
  - `KESİN-ANLAM`: oyun betiği dosyayı anlamı açık bir adla çağırıyor, ama özgün cümle görünmüyor. George'un bütün satırları böyledir.
  - `TAHMİN`: yalnızca dosya adından çevrildi.

> ⚠️ **Deneysel uçaklar:** `4_Ucaklar_Deneysel` içindeki uçaklar bende kurulu değil. Metinleri dosya adlarından çevrildi ve oyunda hiç denenmedi. Yanlış cümle, İngilizce kalan ya da hiç çalmayan ses olabilir. Sorun yaşarsanız ilgili mod klasörünü silmek yeter.

**Yardım edin:** uçağınızı deneyip [uçak test raporu](https://github.com/Nakresss/dcs-turkce-ses-public/issues/new?template=ucak_test_raporu.yml) gönderin. Uyarıların nasıl tetikleneceği: **[Test rehberi](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/test_ucaklar.md)**.

## Desteklenmeyen uçaklar

| Uçaklar | Neden |
|---|---|
| TF-51D, P-51D, P-47D, Spitfire, Mosquito, Bf 109K-4, Fw 190A-8, Fw 190D-9, F4U-1D, La-7, MiG-15bis, F-86F, F-5E (bu üçünün FC sürümleri de), L-39, UH-1H, Yak-52, F-104, Mirage F1 | Dosya listelerinde konuşma yok; yalnızca motor, düğme ve uyarı tonları var. |
| F-100D | Yalnızca 12 yer ekibi dosyası var ve adları (`crew_01`…) ne söylendiğini göstermiyor. |
| F-14, F-4E, AJS37 (Heatblur); M-2000C, AV-8B, MiG-19P (RAZBAM); MiG-21bis, Christen Eagle II (Magnitude 3); JF-17 (Deka); C-101 (AvioDev); SA342 (Polychop); MB-339 (IndiaFoxtEcho); I-16 (OctopusG); Hawk (VEAO) | Üçüncü parti modüller: kokpit sesleri oyunun ortak dosya listelerinde görünmüyor, modüller de bende kurulu değil. |

Bu uçaklarda da telsiz konuşmaları Türkçedir.

## Kurulum

**⬇️ İndir:** [TurkceSesModu_v1.1.0-beta2.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/tag/v1.1.0-beta2)

### 1. Sesler (oyun dosyalarına dokunmaz)

**Elle kurulum:**
1. `1_Sesler` içindeki her mod klasörünü açın. Uçağınızın modunu `3_Ucaklar` ya da `4_Ucaklar_Deneysel` içinden aynı yolla kurun. İçinde `Mods` adlı bir klasör var.
2. Bu `Mods` klasörünü `%USERPROFILE%\Saved Games\DCS\` içine kopyalayın; mevcut `Mods` klasörüyle birleşsin.
3. Sonuç şöyle görünmeli: `Saved Games\DCS\Mods\resource\TurkceSesModu_ATC\entry.lua` …

**OvGME / JSGME ile:**
1. Mod klasörlerini (ör. `TurkceSesModu_ATC`) OvGME'nin mod klasörüne kopyalayın.
2. Hedef klasör `Saved Games\DCS` olsun.
3. Modu etkinleştirin.

v1.0 kuruluysa aynı adlı klasörlerin üzerine yazın; `1_Sesler` modlarının sözleri aynıdır, yalnızca sesleri daha yüksektir.

> **Sesler hâlâ kısık gelirse** DCS → Seçenekler → Ses'ten Radio/Cockpit seviyesini artırın; F-16C'de AUDIO panelindeki COMM1/COMM2 düğmelerini açın.

Kurulumu doğrulamak için DCS'i açın. `Saved Games\DCS\Logs\dcs.log` içinde `Added sound path: ...TurkceSesModu_...` satırları görünmeli.

### 2. Telsiz menüsü ve altyazılar (isteğe bağlı, oyun dosyalarını değiştirir)

1. DCS'i kapatın.
2. `2_TelsizMenusu_Istege_Bagli\TurkceMenuYamasi.exe` dosyasını çalıştırın. Yönetici izni ister.
3. Araç DCS klasörünü otomatik bulur. Bulamazsa **DCS klasörü seç…** ile `bin\DCS.exe` dosyasını içeren klasörü seçin.
4. **Yükle**'ye basın.

**Araç ne yapar?**
- Oyunun dil dosyalarında (`l10n\<dil>\LC_MESSAGES\dcs.mo`, `speeches.mo` ve bilgisayarınızda kurulu uçakların `Mods\aircraft\<uçak>\l10n\<dil>\...\messages.mo` dosyaları) **yalnızca** `telsiz_tr.csv` içindeki metinleri Türkçe yapar. Diğer her şey olduğu gibi kalır.
- Orijinal dosyaları önce `C:\ProgramData\TurkceMenuYamasi\` altına yedekler.
- Ana menü, ayarlar ve görev editörü İngilizce kalır. Bu ekranlarda da geçen genel kelimeler (On/Off, Formation, Wingman…) ortak dosyada çevrilmez. Uçakların telsiz menüsü önce kendi dosyasından okunduğu için F-16C, F/A-18C, AH-64D, MiG-29A, Su-25T ve TF-51D'de menünün tamamına yakını Türkçedir. Diğer uçaklarda ortak menü metinleri çevrilir, uçağa özel birkaç satır İngilizce kalabilir.
- Bir uçağın dil dosyası yoksa o uçak atlanır; yeni dosya oluşturulmaz. Sonradan uçak kurarsanız yeniden **Yükle**'ye basın (otomatik yama bunu kendisi yapar).
- **Durum** düğmesi hangi dosyanın yamalı olduğunu gösterir.

**DCS güncellemesinden sonra:**
- DCS her güncellendiğinde ya da onarıldığında (Repair) dil dosyaları orijinale döner ve menü yeniden İngilizce olur.
- Aracı açıp **Durum**'a bakın ve yeniden **Yükle**'ye basın.
- Araç güncellenen dosyayı yeni orijinal olarak yedekler.
- Bunu kendiniz yapmak istemiyorsanız **Otomatik yama**'yı açın (aşağıda).

### Otomatik yama (isteğe bağlı, varsayılan: kapalı)

**Otomatik yama: Aç** düğmesi (önce **Yükle** yapılmış olmalı):
- Windows Görev Zamanlayıcısı'na `TurkceMenuYamasi_Otomatik` adlı bir görev kaydeder. Görev en yüksek ayrıcalıkla (yönetici) çalışır, çünkü dosyalar `Program Files` altındadır.
- Aracın bir kopyası ve `telsiz_tr.csv` `C:\ProgramData\TurkceMenuYamasi\program\` altına konur; indirdiğiniz exe'yi taşısanız da görev çalışır.
- Görev **oturum açılışında** (2 dk sonra) ve **saatte bir** sessizce çalışır; pencere açmaz.

Görev her çalıştığında:
1. Yamalı dil dosyalarının SHA-256 özetini kurulumdaki kayıtla karşılaştırır.
2. Dosyalar yamalıysa hiçbir şey yapmaz.
3. DCS güncellemesi dosyayı değiştirmişse yeni dosyayı **yeni orijinal olarak yedekler** ve yeniden yamalar.
4. **DCS açıksa** (DCS.exe çalışıyorsa) dosyalara dokunmaz. Oyunun kapanmasını en çok 50 dakika bekler; kapanmazsa bir sonraki saatte yeniden dener.

Her işlem `C:\ProgramData\TurkceMenuYamasi\otomatik.log` dosyasına kaydedilir.

**Kapatmak için:**
- Aracı açıp **Otomatik yama: Kapat**'a basın. Görev ve program kopyası silinir.
- **Geri al** da görevi siler.
- Elle silmek için: Görev Zamanlayıcısı → `TurkceMenuYamasi_Otomatik` → Sil.

## Telsiz Rusça veya başka dilde kalıyorsa

- DCS telsiz dilini birimin ülkesine göre seçer; bu mod İngilizce konuşma setini Türkçeleştirir.
- Rusya ve İngilizce kullanmayan diğer ülkelere ait uçaklarda (ör. Su-33, Su-25) telsiz orijinal dilde kalır.
- **Çözüm:** Görev editöründe uçağın ülkesini "Combined Joint Task Forces" (veya İngilizce kullanan başka bir ülke) yapın.

## Antivirüs uyarısı

`TurkceMenuYamasi.exe` PyInstaller ile paketlendiği, yönetici izni istediği ve oyun dosyalarını değiştirdiği için bazı yapay zekâ tabanlı antivirüs motorları yanlış alarm verebilir.

- Kaynak kodu açıktır: [`menu_yamasi/yamala.py`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/yamala.py).
- İsteyen exe'yi kaynaktan kendisi derleyebilir ([`menu_yamasi/README.md`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/README.md)) ya da exe yerine Python ile çalıştırabilir: `python yamala.py`.
- Bu sürümdeki exe'nin SHA-256 değeri:
  `d0dbe0bc1de5b6a14c127c8d0d2748b72b4d697681b1d0d478b97776cfea1570`
  (TurkceMenuYamasi 1.1.1. VirusTotal'de bu değeri aratabilir ya da exe'yi kendiniz yükleyip taratabilirsiniz.)

Windows'ta kontrol için: `Get-FileHash .\TurkceMenuYamasi.exe -Algorithm SHA256`

## Örnek sesler

| Rol | Metin | Dinle |
|---|---|---|
| Betty (F-16C uyarısı) | Burnu kaldır! Burnu kaldır! | [betty_burnu_kaldir.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/betty_burnu_kaldir.ogg) |
| Kule | İnişe izinlisiniz. | [kule_inise_izinlisiniz.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/kule_inise_izinlisiniz.ogg) |
| AWACS | Durum raporu. | [awacs_durum_raporu.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/awacs_durum_raporu.ogg) |
| Kanat adamı 1 (erkek) | Hedefe saldırıyorum. | [kanat_adami_erkek.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/kanat_adami_erkek.ogg) |
| Kanat adamı 2 (kadın) | Üsse dön. | [kanat_adami_kadin.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/kanat_adami_kadin.ogg) |
| Tanker | Temasa izin verildi. | [tanker_temasa_izin.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/tanker_temasa_izin.ogg) |
| JTAC | Atışa serbest. | [jtac_atisa_serbest.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/jtac_atisa_serbest.ogg) |
| Acil mesaj (kanat adamı 1) | Füze atışı! | [acil_fuze_atisi.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/acil_fuze_atisi.ogg) |
| F/A-18C uyarısı | Sol motor yangını! Sol motor yangını! | [fa18c_sol_motor_yangini.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/fa18c_sol_motor_yangini.ogg) |
| MiG-29A uyarısı | İrtifa! İrtifa! | [mig29a_irtifa.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/mig29a_irtifa.ogg) |
| AH-64D uyarısı | Birinci motor yangını! | [ah64d_motor_yangini.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/ah64d_motor_yangini.ogg) |
| AH-64D George | Yer hedefi tespit edildi. | [ah64d_george.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/ah64d_george.ogg) |
| Gemi: Marşal | On milde gemiyi görünce bildir. | [gemi_marsal.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/gemi_marsal.ogg) |
| Gemi: LSO | Hizaya sağ! | [gemi_lso_hizaya_sag.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/gemi_lso_hizaya_sag.ogg) |
| Tank komutanı | Nişancı, zırh delici, tank! | [tank_komutani.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/tank_komutani.ogg) |
| Oyuncu pilotu (RVC) | Kalkış izni istiyorum. | [oyuncu_kalkis_izni.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/oyuncu_kalkis_izni.ogg) |

<!-- Ekran görüntüsü: telsiz menüsünün Türkçe hâli buraya eklenecek. -->

## Kaldırma

- **Sesler:** `Saved Games\DCS\Mods\resource\` içindeki `TurkceSesModu*` klasörlerini silin ya da OvGME'de devre dışı bırakın.
- **Telsiz menüsü:** DCS kapalıyken `TurkceMenuYamasi.exe` → **Geri al**.
  - Orijinal dosyalar yedekten bayt bayt geri yüklenir ve yedek klasörü silinir.
  - Yedek kaybolduysa DCS Launcher → **Repair** de orijinal dosyaları geri getirir.

## Çok oyunculu (Integrity Check)

| Bileşen | Durum |
|---|---|
| Sesler | `Saved Games` altında ayrı mod olarak durur, oyun dosyası değiştirmez. Sesler yalnızca sizin bilgisayarınızda çalınır; diğer oyuncular kendi seslerini duyar. Çevrimiçi bir sunucuda **test edildi** (DCS 2.9.33.31054.1): sorunsuz çalıştı. |
| Telsiz menüsü yaması | Oyunun kendi dil dosyalarını **değiştirir**. Çevrimiçi bir sunucuda **test edildi** (DCS 2.9.33.31054.1): menü Türkçe göründü, bağlantı sorunu olmadı. Sunucuların IC ayarları farklı olabilir; bir sunucu bağlantıyı reddederse **Geri al** yapın, sonra yeniden **Yükle**'yi kullanın. |

## Türkçe çağrı adları

Seste bütün çağrı adları Türkçedir.

Telsiz menüsünde, altyazıda ve görev editöründe İngilizce adlar kalır. Bunun iki nedeni var:
- Bu adlar oyunun derlenmiş veritabanından geliyor, çeviri dosyalarından geçmiyor.
- Uçuş adları görev editörüyle ortak kayıtta. Menü yaması bu yüzden bu adları değiştirmez.

Görevde "Enfield" seçtiyseniz telsizde "Yıldırım" duyarsınız.

| Seste (Türkçe) | Editörde / menüde | Tür |
|---|---|---|
| Yıldırım | Enfield | Uçuş |
| Şahin | Springfield | Uçuş |
| Doğan | Uzi | Uçuş |
| Tay | Colt | Uçuş |
| Akbaba | Dodge | Uçuş |
| Bora | Ford | Uçuş |
| Çelik | Chevy | Uçuş |
| Pars | Pontiac | Uçuş |
| Balyoz | Hawg | Uçuş |
| Toros | Boar | Uçuş |
| Bodur | Pig | Uçuş |
| Hançer | Tusk | Uçuş |
| Engerek | Viper | Uçuş |
| Zehir | Venom | Uçuş |
| Sırtlan | Lobo | Uçuş |
| Akıncı | Cowboy | Uçuş |
| Ejder | Python | Uçuş |
| Çıngırak | Rattler | Uçuş |
| Panter | Panther | Uçuş |
| Kurt | Wolf | Uçuş |
| Gelincik | Weasel | Uçuş |
| Vahşi | Wild | Uçuş |
| Gölge | Ninja | Uçuş |
| Usta | Jedi | Uçuş |
| Arı | Hornet | Uçuş |
| Ahtapot | Squid | Uçuş |
| Öfke | Ragin | Uçuş |
| Lejyon | Roman | Uçuş |
| İğne | Sting | Uçuş |
| Divan | Jury | Uçuş |
| Şakacı | Jokey | Uçuş |
| Koç | Ram | Uçuş |
| Atmaca | Hawk | Uçuş |
| Şeytan | Devil | Uçuş |
| Damga | Check | Uçuş |
| Yılan | Snake | Uçuş |
| Barış Kartalı | Overlord | AWACS |
| Tılsım | Magic | AWACS |
| Sihirbaz | Wizard | AWACS |
| Odak | Focus | AWACS |
| Gecekuşu | Darkstar | AWACS |
| Pınar | Texaco | Tanker |
| Irmak | Arco | Tanker |
| Sarnıç | Shell | Tanker |
| Baltacı | Axeman | JTAC |
| Zifiri | Darknight | JTAC |
| Savaşçı | Warrior | JTAC |
| İşaretçi | Pointer | JTAC |
| Gözcü | Eyeball | JTAC |
| Ayışığı | Moonbeam | JTAC |
| Kamçı | Whiplash | JTAC |
| Parmak | Finger | JTAC |
| Nişangâh | Pinpoint | JTAC |
| Sansar | Ferret | JTAC |
| Şaba | Shaba | JTAC |
| Çapkın | Playboy | JTAC |
| Çekiç | Hammer | JTAC |
| Jaguar | Jaguar | JTAC |
| Azrail | Deathstar | JTAC |
| Örs | Anvil | JTAC |
| Ateşböceği | Firefly | JTAC |
| Avcı | Mantis | JTAC |
| Porsuk | Badger | JTAC |
| Deniz Kurdu | Old Salt | Gemi |
| Komutan | Ike | Gemi |
| Altın Pençe | Gold Eagle | Gemi |
| Yaman Süvari | Rough Rider | Gemi |
| Birlik | Union | Gemi |
| Cengâver | Warfighter | Gemi |
| Cesaret | Courage | Gemi |
| Yalnız Er | Lone Warrior | Gemi |
| Özgürlük | Freedom | Gemi |
| İntikam | Avenger | Gemi |
| Marşal | Marshal | Gemi rolü |
| Kule | Tower | Gemi rolü |
| Yaklaşma | Approach | Gemi rolü |
| Gemi | Mother | Gemi rolü |

Aynı tablo `telsiz_tr.csv` ile birlikte kaynak depoda [`satirlar/cagri_adlari.csv`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/satirlar/cagri_adlari.csv) olarak durur.

## Bilinen sınırlar

- Yeni uçak, gemi ve tank sesleri (v1.1.0-beta ve beta2) oyunda henüz test edilmedi. Oyunun bu sesleri `Saved Games` modundan okuduğu F-16C'de doğrulandı, diğer uçaklarda beklenen davranıştır.
- Rus uçaklarında ve Mi-8'de oyun, kokpit dili ya da ülke ayarına göre Rusça klasörü de kullanır. Uçak modları aynı Türkçe sesi bu klasörlere de koyar; bu yüzden mod kuruluyken yerel dil ayarında da Türkçe duyarsınız.
- Ses yükseltmesinden sonra otomatik kontrolde (Whisper) puanı düşen 752 farklı ses v1.1.0-beta2'de daha hafif yükseltmeyle yeniden işlendi; puanları yükseltme öncesindeki düzeye döndü. Bu sesler diğerlerinden biraz daha kısık olabilir.
- FC uçaklarının 43 ortak uyarısından hangisini hangi uçağın kullandığı oyun dosyalarında yazmıyor.
- Rol modları yalnızca İngilizce (ENG) konuşma setini ve USA aksanlı uçuş üyelerini kapsar.
- Silah ve sistem kodları Türkçe harflerle okunur (GBU-12 → "ge be u on iki"). Adıyla anılanlar fonetik yazılır (Maverik, Harm, Harpun, Ceysov…).
- AWACS, tanker ve JTAC çağrı adlarının listesi bilinen adlardan derlendi. Oyunda İngilizce kalan bir ad duyarsanız `dcs.log` içinde `can't load wave` satırı eksik dosyayı gösterir.
- "Final attack heading" dosyası iki farklı harf büyüklüğüyle iki kez tanımlı; Windows'ta tek dosyadır, içerik aynıdır.
- **Aynı mesaja rastgele varyasyon eklenemez:**
  - `.sdef` dosyaları rastgele örnek seçmeyi destekler (`wave = {"a", "b", "c"}`, `Doc\Sounds\example.sdef`).
  - Ancak telsiz konuşmaları `.sdef` üzerinden çalınmaz. `Scripts\Speech\common.lua` dosya yolunu doğrudan üretir (`result.directory = 'Speech/'` + dil/rol/ses klasörü) ve oyun bu dosyaları sırayla çalar.
  - Bu yüzden yeni varyasyon eklemek oyunun Lua dosyalarını değiştirmeyi gerektirir; bu mod oyun dosyası değiştirmez.
  - Oyunun Lua'da kendisi rastgele seçtiği yerler (`PhraseRandom`) farklı ifadelerle seslendirildi.
- Acil ton yalnızca XTTS rollerinde (kanat adamı, uçuş üyeleri, tanker, JTAC, yer ekibi) uygulanır. Kule ve AWACS'ta yalnızca konuşma hızı artar. Oyuncu pilotu ve Betty'de acil ton yoktur.
- Gemi ve kuledeki pilot çağrıları mesaj türüne göre çalınır; yapay zekâ pilotları da aynı sesleri kullanabilir.

## Lisans

Bu mod ve içerdiği sesler ücretsizdir; ticari olarak kullanılamaz, satılamaz, bağış veya reklam geliriyle ilişkilendirilemez.

Lisans parçalıdır; ayrıntılar `LICENSE` dosyasında:

| Bileşen | Lisans |
|---|---|
| Çeviriler, CSV'ler, belgeler, oyuncu pilotunun RVC sesi | CC BY-NC-SA 4.0 |
| XTTS-v2 sesleri (bütün uçak uyarıları ve mürettebat, kanat adamları, uçuş üyeleri, tanker, JTAC, yer ekibi) | Coqui Public Model License 1.0.0, yalnızca ticari olmayan kullanım; başka lisansla yeniden lisanslanmaz. Tam metin: `LICENSE_CPML.txt` |
| Microsoft Edge TTS sesleri (kule, AWACS) ve oyuncu sesinin kaynak okuması | Microsoft'un hizmet şartları; bu paket ayrı bir lisans vermez |
| TurkceMenuYamasi (kaynak kod ve exe) | MIT |

DCS World, Eagle Dynamics SA'nın ticari markasıdır. Bu mod Eagle Dynamics ile bağlantılı değildir ve ED'ye ait dosya içermez.
