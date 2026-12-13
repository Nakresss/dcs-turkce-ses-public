# Sürümler

## v1.1.0
Bütün modlar DCS 2.9.33.31054.1'de oyunda test edildi. v1.0'a göre yenilikler:
- **20 uçağın sesleri:** F/A-18C, AH-64D (uyarılar ve George), MiG-29A, FC uçakları (F-15C, Su-25, Su-25T, Su-27, Su-33, MiG-29), A-10A/C/C II, Ka-50/Ka-50 III, Mi-8 (uyarılar ve mürettebat), Mi-24P, CH-47F, OH-58D (uyarılar ve yardımcı pilot), C-130J, F-15E.
- **Supercarrier:** Marşal, Yaklaşma ve Kule, Kalkış, LSO ve pilotun gemi çağrıları (428 dosya), 5 ayrı ses.
- **Combined Arms:** tank komutanı, nişancı ve doldurucu (94 dosya).
- **Yükseltilmiş ses seviyesi:** bütün sesler bozulma olmadan çıkılabilen en yüksek seviyede; ortalama -8,1 LUFS (v1.0: -11), tepe en çok -0,5 dBTP.
- **Menü yaması 1.1.1:** F/A-18C, AH-64D, MiG-29A, Su-25T ve TF-51D menüleri, gemi menüsü ve altyazıları; diğer uçaklarda ortak menü metinleri.
- **Telsiz Rusça kalıyorsa:** DCS telsiz dilini ülkeye göre seçer. Görev editöründe uçağın ülkesini "Combined Joint Task Forces" yapın.
- **Beta'dan geçenler:** `4_Ucaklar_Deneysel` klasörü ve `_DENEYSEL` eki kaldırıldı. Eski `_DENEYSEL` klasörlerini `Saved Games\DCS\Mods\resource\` içinden silin.

## v1.1.0-beta2 (ön sürüm)
- **Supercarrier:** Marşal, Yaklaşma ve Kule, Kalkış, LSO ve pilotun gemi çağrıları (428 dosya), 5 ayrı ses, gemi çağrı adları ve altyazılar. Oyunda henüz test edilmedi.
- **Combined Arms:** tank komutanı, nişancı ve doldurucu (94 dosya), interkom filtresi. Oyunda henüz test edilmedi.
- **Anlaşılırlık:** ses yükseltmesinden sonra Whisper puanı düşen 752 ses daha hafif yükseltmeyle yeniden işlendi.
- **Yama aracı 1.1.1:** 198 gemi altyazısı eklendi.
- **Üretim hattı:** Whisper large-v3-turbo, XTTS/Whisper/ffmpeg paralel, yarım kalan denemeden devam (50 dosyalık testte dosya başına 5,3 sn yerine 2,0 sn; kabul kararını yine large-v3 verir).

## v1.1.0-beta (ön sürüm)
- **20 yeni uçağın sesleri**, 15 ayrı mod: F/A-18C, AH-64D (uyarılar ve George), MiG-29A, FC uçakları (F-15C, Su-25, Su-25T, Su-27, Su-33, MiG-29), A-10A/C/C II, Ka-50/Ka-50 III, Mi-8 (uyarılar ve mürettebat). Deneysel: Mi-24P, CH-47F, OH-58D, C-130J, F-15E. Oyunda henüz test edilmedi.
- **Daha yüksek ses:** bütün sesler (v1.0 modları dahil) bozulma olmadan çıkılabilen en yüksek seviyeye yükseltildi; ortalama -7,8 LUFS (önceki -11), tepe en çok -0,5 dBTP. v1.0 sesleri yeniden üretilmedi, sözleri aynı.
- **Telsiz menüsü:** F/A-18C, AH-64D, MiG-29A, Su-25T ve TF-51D menüleri çevrildi. Yama aracı (1.1.0) bilgisayardaki diğer uçakların dil dosyalarına ortak menü metinlerini uygular, dosyası olmayan uçağı atlar.
- Test rehberi (`test_ucaklar.md`) ve uçak test raporu şablonu eklendi.

## v1.0
- Yedi ses modu ve Türkçe telsiz menüsü yaması (`TurkceMenuYamasi.exe` 1.0).
- Çok oyunculu: sesler ve menü yaması çevrimiçi bir sunucuda test edildi (DCS 2.9.33.31054.1).
- Stres tonu: acil çağrılar aynı konuşmacıyla daha gergin bir tonla seslendirildi.
- Oyunun rastgele seçtiği çağrılar ("copy"/"roger", AWACS "hot" 1–4, "cannon"/"gun") farklı Türkçe ifadelerle seslendirildi.
- Menü yaması: isteğe bağlı otomatik yeniden yama (Görev Zamanlayıcısı).
- Lisans parçalı hâle getirildi (CC BY-NC-SA 4.0 / CPML 1.0.0 / Microsoft hizmet şartları / MIT); `LICENSE_CPML.txt` eklendi.

### v1.0 güncellemesi (yayın hazırlığı)
- `TurkceMenuYamasi.exe` yeniden derlendi: PyInstaller 6.22.3, UPX kapalı, sürüm bilgisi (1.0.0) ve ikon eklendi. Kod değişmedi. SHA-256 değeri README'de.
- README: indirme bağlantısı, antivirüs uyarısı, örnek sesler bölümü eklendi.
- Depoya eklenenler:
  - `satirlar/`: çeviri CSV'leri;
  - `uretim/`: üretim hattı kodu, `config.ornek.json`, ortam başına requirements dosyaları;
  - `menu_yamasi/README.md`: derleme komutu ve kaynaktan çalıştırma;
  - `docs/ornekler/`: rol başına bir örnek ses.

Hazır paket (`TurkceSesModu_v1.0.zip`) bu depoda tutulmaz; release eki olarak dağıtılır.
