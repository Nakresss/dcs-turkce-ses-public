# Sürümler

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
