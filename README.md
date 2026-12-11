# Türkçe Ses Modu v1.0 (DCS World)

## ⬇️ İndir: [TurkceSesModu_v1.0.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest)

En güncel sürüm: **https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest** → `TurkceSesModu_v1.0.zip`

DCS World'deki telsiz konuşmalarını Türkçe yapar. Kapsam: kule (ATC), pilotun telsiz çağrıları, kanat adamı ve uçuş üyeleri, AWACS, tanker, JTAC, yer ekibi ve F-16C sesli uyarıları (Betty). İsteğe bağlı olarak oyun içi telsiz menüsünü (F1–F10) ve telsiz altyazılarını da Türkçe yapar.

> **Bu mod ve içerdiği sesler ücretsizdir; ticari olarak kullanılamaz, satılamaz, bağış veya reklam geliriyle ilişkilendirilemez.**

> **Ses kaynakları:**
> - **Oyuncu pilotu:** kaynak metin okuma **Microsoft Edge TTS** (`edge-tts`), ses dönüşümü **RVC** (Retrieval-based Voice Conversion, geliştiricinin kendi sesiyle eğitilmiş model). Türkçe cümleler önce edge-tts ile okundu, sonra RVC ile geliştiricinin sesine dönüştürüldü.
> - **Kule (ATC) ve AWACS:** **Microsoft Edge TTS** (`edge-tts`; `tr-TR-AhmetNeural`, `tr-TR-EmelNeural`). Dönüşüm yok.
> - **Diğer roller ve Betty** (kanat adamları, uçuş üyeleri, tanker, JTAC, yer ekibi, F-16C sesli uyarıları): **Coqui XTTS-v2**'nin hazır (yerleşik) konuşmacıları, `language="tr"`. **Hiç kimsenin gerçek sesi klonlanmadı.** XTTS-v2 sesleri **Coqui Public Model License (CPML)** kapsamındadır: yalnızca **ticari olmayan** kullanım.
> - Hiçbir seste ton/perde değişikliği yapılmadı. Betty dışındaki seslere telsiz efekti eklendi. Ses seviyesi -11 LUFS'e (tepe -1 dBTP) ayarlandı.
> - Her XTTS kaydı Whisper large-v3 ile yazıya dökülüp hedef metinle karşılaştırıldı (özel isimlerde fonetik eşleştirmeyle). Geçemeyen kayıt farklı seed ile, gerekirse sadeleştirilmiş okunuşla yeniden üretildi. Hiçbir kayıt başka bir sese geçmez: yine geçemeyen kayıtta aynı konuşmacının en iyi denemesi kullanıldı.
> - **Stres tonu (v0.6):** Acil telsiz çağrıları (vuruldum, savunmadayım, füze atışı, çekiliyorum, dönüş yakıtı, dost ateşi, iptal…) aynı konuşmacıyla daha hızlı ve daha gergin bir tonla, ünlemle üretildi. Birkaç deneme arasından en enerjik olanı (ses enerjisi, perde değişkenliği, tempo) seçildi. Kule ve AWACS'ta yalnızca konuşma hızı hafifçe artırıldı. Betty sakin kaldı; oyuncu pilotunun (RVC) sesi değişmedi.
> - **Tekrar hissi (v0.6):** Oyun bazı çağrılarda birkaç dosya arasından kendisi rastgele seçer ("copy"/"roger", AWACS "hot" 1–4, "cannon"/"gun"). Bu dosyalar artık farklı Türkçe ifadelerle seslendirildi ("Anlaşıldı" / "Tamamdır", "sıcak" / "sıcak geliyor" / "burnu size dönük" / "üstünüze geliyor"). Başka dosyalara rastgele varyasyon eklenemez; nedeni "Bilinen sınırlar"da.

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

**Test edilen DCS sürümü:** 2.9.33.31054.1 (Windows 11).

**Kaynak kodu:** https://github.com/Nakresss/dcs-turkce-ses-public

## Paket içeriği

| Klasör | Ne |
|---|---|
| `1_Sesler/` | 7 ses modu. Her biri ayrı klasörde ve OvGME/JSGME uyumlu. |
| `2_TelsizMenusu_Istege_Bagli/` | `TurkceMenuYamasi.exe` ve `telsiz_tr.csv` (yalnızca bu modun çevirileri) |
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

## Kurulum

**⬇️ İndir:** [TurkceSesModu_v1.0.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest)

### 1. Sesler (oyun dosyalarına dokunmaz)

**Elle kurulum:**
1. `1_Sesler` içindeki her mod klasörünü açın. İçinde `Mods` adlı bir klasör var.
2. Bu `Mods` klasörünü `%USERPROFILE%\Saved Games\DCS\` içine kopyalayın; mevcut `Mods` klasörüyle birleşsin.
3. Sonuç şöyle görünmeli: `Saved Games\DCS\Mods\resource\TurkceSesModu_ATC\entry.lua` …

**OvGME / JSGME ile:**
1. Mod klasörlerini (ör. `TurkceSesModu_ATC`) OvGME'nin mod klasörüne kopyalayın.
2. Hedef klasör `Saved Games\DCS` olsun.
3. Modu etkinleştirin.

Kurulumu doğrulamak için DCS'i açın. `Saved Games\DCS\Logs\dcs.log` içinde `Added sound path: ...TurkceSesModu_...` satırları görünmeli.

### 2. Telsiz menüsü ve altyazılar (isteğe bağlı, oyun dosyalarını değiştirir)

1. DCS'i kapatın.
2. `2_TelsizMenusu_Istege_Bagli\TurkceMenuYamasi.exe` dosyasını çalıştırın. Yönetici izni ister.
3. Araç DCS klasörünü otomatik bulur. Bulamazsa **DCS klasörü seç…** ile `bin\DCS.exe` dosyasını içeren klasörü seçin.
4. **Yükle**'ye basın.

**Araç ne yapar?**
- Oyunun dil dosyalarında (`l10n\<dil>\LC_MESSAGES\dcs.mo`, `speeches.mo` ve `Mods\aircraft\F-16C\l10n\<dil>\...\messages.mo`) **yalnızca** `telsiz_tr.csv` içindeki metinleri Türkçe yapar. Diğer her şey olduğu gibi kalır.
- Orijinal dosyaları önce `C:\ProgramData\TurkceMenuYamasi\` altına yedekler.
- Ana menü, ayarlar ve görev editörü İngilizce kalır. Bu ekranlarda da geçen genel kelimeler (On/Off, Formation, Wingman…) ortak dosyada çevrilmez. F-16C'nin telsiz menüsü kendi dosyasından okunduğu için F-16C'de menünün tamamına yakını Türkçedir. Diğer uçaklarda bu genel kelimeler İngilizce kalabilir.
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
1. Yamalı 3 dil dosyasının SHA-256 özetini kurulumdaki kayıtla karşılaştırır.
2. Dosyalar yamalıysa hiçbir şey yapmaz.
3. DCS güncellemesi dosyayı değiştirmişse yeni dosyayı **yeni orijinal olarak yedekler** ve yeniden yamalar.
4. **DCS açıksa** (DCS.exe çalışıyorsa) dosyalara dokunmaz. Oyunun kapanmasını en çok 50 dakika bekler; kapanmazsa bir sonraki saatte yeniden dener.

Her işlem `C:\ProgramData\TurkceMenuYamasi\otomatik.log` dosyasına kaydedilir.

**Kapatmak için:**
- Aracı açıp **Otomatik yama: Kapat**'a basın. Görev ve program kopyası silinir.
- **Geri al** da görevi siler.
- Elle silmek için: Görev Zamanlayıcısı → `TurkceMenuYamasi_Otomatik` → Sil.

## Antivirüs uyarısı

`TurkceMenuYamasi.exe` PyInstaller ile paketlendiği, yönetici izni istediği ve oyun dosyalarını değiştirdiği için bazı yapay zekâ tabanlı antivirüs motorları yanlış alarm verebilir.

- Kaynak kodu açıktır: [`menu_yamasi/yamala.py`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/yamala.py).
- İsteyen exe'yi kaynaktan kendisi derleyebilir ([`menu_yamasi/README.md`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/README.md)) ya da exe yerine Python ile çalıştırabilir: `python yamala.py`.
- Bu sürümdeki exe'nin SHA-256 değeri:
  `40593c0ef38540a9a9c2980444ec9db53ca48d982316d814412afe975bd6d350`
  VirusTotal taraması: https://www.virustotal.com/gui/file/40593c0ef38540a9a9c2980444ec9db53ca48d982316d814412afe975bd6d350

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

Aynı tablo `telsiz_tr.csv` ile birlikte kaynak depoda [`satirlar/cagri_adlari.csv`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/satirlar/cagri_adlari.csv) olarak durur.

## Bilinen sınırlar

- Rol modları yalnızca İngilizce (ENG) konuşma setini ve USA aksanlı uçuş üyelerini kapsar.
- Silah ve sistem kodları Türkçe harflerle okunur (GBU-12 → "ge be u on iki"). Adıyla anılanlar fonetik yazılır (Maverik, Harm, Harpun, Ceysov…).
- AWACS, tanker ve JTAC çağrı adlarının listesi bilinen adlardan derlendi. Oyunda İngilizce kalan bir ad duyarsanız `dcs.log` içinde `can't load wave` satırı eksik dosyayı gösterir.
- "Final attack heading" dosyası iki farklı harf büyüklüğüyle iki kez tanımlı; Windows'ta tek dosyadır, içerik aynıdır.
- **Aynı mesaja rastgele varyasyon eklenemez:**
  - `.sdef` dosyaları rastgele örnek seçmeyi destekler (`wave = {"a", "b", "c"}`, `Doc\Sounds\example.sdef`).
  - Ancak telsiz konuşmaları `.sdef` üzerinden çalınmaz. `Scripts\Speech\common.lua` dosya yolunu doğrudan üretir (`result.directory = 'Speech/'` + dil/rol/ses klasörü) ve oyun bu dosyaları sırayla çalar.
  - Bu yüzden yeni varyasyon eklemek oyunun Lua dosyalarını değiştirmeyi gerektirir; bu mod oyun dosyası değiştirmez.
  - Oyunun Lua'da kendisi rastgele seçtiği yerler (`PhraseRandom`) farklı ifadelerle seslendirildi.
- Acil ton yalnızca XTTS rollerinde (kanat adamı, uçuş üyeleri, tanker, JTAC, yer ekibi) yeniden üretildi. Kule ve AWACS'ta yalnızca konuşma hızı artar. Oyuncu pilotu ve Betty değişmedi.

## Lisans

Bu mod ve içerdiği sesler ücretsizdir; ticari olarak kullanılamaz, satılamaz, bağış veya reklam geliriyle ilişkilendirilemez.

Lisans parçalıdır; ayrıntılar `LICENSE` dosyasında:

| Bileşen | Lisans |
|---|---|
| Çeviriler, CSV'ler, belgeler, oyuncu pilotunun RVC sesi | CC BY-NC-SA 4.0 |
| XTTS-v2 sesleri (Betty, kanat adamları, uçuş üyeleri, tanker, JTAC, yer ekibi) | Coqui Public Model License 1.0.0, yalnızca ticari olmayan kullanım; başka lisansla yeniden lisanslanmaz. Tam metin: `LICENSE_CPML.txt` |
| Microsoft Edge TTS sesleri (kule, AWACS) ve oyuncu sesinin kaynak okuması | Microsoft'un hizmet şartları; bu paket ayrı bir lisans vermez |
| TurkceMenuYamasi (kaynak kod ve exe) | MIT |

DCS World, Eagle Dynamics SA'nın ticari markasıdır. Bu mod Eagle Dynamics ile bağlantılı değildir ve ED'ye ait dosya içermez.
