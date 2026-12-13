# Üretim hattı

Bu klasör `TurkceSesModu` seslerini üreten kodu içerir. Hazır modu kullanmak için bu koda gerek yoktur; [release](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest) zip'ini indirin.

Depoda model dosyası (`.pth`, `.index`), `config.json`, ses önbelleği ve DCS'e ait dosya **yoktur**.

## Akış

```
satirlar/*.csv (Türkçe okunuşlar)
 ├─ oyuncu pilotu : edge-tts (Türkçe) ──► RVC (kendi .pth modeliniz) ──► telsiz filtresi + -11 LUFS
 ├─ kule, AWACS   : edge-tts (Ahmet / Emel) ─────────────────────────► telsiz filtresi + -11 LUFS
 └─ diğer roller  : XTTS-v2 hazır konuşmacı ──► Whisper large-v3 kalite kontrolü ──► telsiz filtresi + -11 LUFS
                                                     (geçemeyen: başka seed / sadeleştirilmiş okunuş,
                                                      asla başka ses yok)
 ──► cikti/modlar/<Mod>/ (Saved Games\DCS\Mods\resource biçimi) ──► paketle_dagitim.py ──► TurkceSesModu_v<sürüm>.zip
```

## Ortamlar

| Ortam | Dosya | İş |
|---|---|---|
| RVC | `requirements-rvc.txt` | `dcs_tr_ses.py`, `araclar/toplu_uret.py` (oyuncu pilotu) |
| XTTS | `requirements-xtts.txt` | `araclar/xtts_*.py`, `sade_ara.py`, `birlestir_v04.py` (diğer roller, kule/AWACS, kalite kontrol) |
| Derleme | `../menu_yamasi/requirements-derle.txt` | `TurkceMenuYamasi.exe` |

İkisinde de Python 3.11 ve PATH'te `ffmpeg` gerekir. PyTorch'u kendi CUDA sürümünüze göre ayrıca kurun.

## Ayarlar

`config.ornek.json` dosyasını `config.json` adıyla kopyalayıp doldurun:

| Anahtar | Anlamı |
|---|---|
| `model`, `index` | Oyuncu pilotu için RVC modeliniz (kendi sesiniz ya da hakkına sahip olduğunuz bir ses) |
| `ffmpeg_dir` | ffmpeg PATH'te değilse klasörü |
| `dcs_kurulum` | DCS kurulum klasörü (yalnızca okunur) |
| `saved_games` | `Saved Games\DCS` klasörü (`--kur` ile modların kopyalanacağı yer) |

Rol → ses eşlemesi `seslerim.json` dosyasındadır.

## Adımlar

Komutlar `uretim/` klasöründen çalıştırılır; CSV'ler depo kökündeki `../satirlar/` altındadır.

1. **Metinler** (isteğe bağlı, hazır CSV'ler depoda):
   - `araclar/lua_cikar.py`: kendi DCS kurulumunuzdaki `Scripts/Speech/*.lua` dosyalarından rol parçalarını çıkarır (`satirlar/roller/_ham.csv`, depoda yok).
   - `araclar/rol_sozluk.py` + `araclar/rol_csv_uret.py`: rol CSV'lerini üretir.
   - `araclar/acil_sinifla.py`: `acil_mesajlar.csv`'yi (stres tonu) üretir.
2. **Oyuncu pilotu (RVC ortamı):**
   - `python araclar/birlestir_v04.py --oyuncu-csv` → oyuncu satırları.
   - `sh araclar/hepsini_uret.sh` ya da `python araclar/toplu_uret.py ...` (edge-tts → RVC). Kesilirse kaldığı yerden devam eder.
3. **Diğer roller (XTTS ortamı):**
   - `python araclar/xtts_uret.py`: kule/AWACS (edge-tts) ve XTTS rolleri, Whisper + fonetik kalite kontrolü, acil mesajlarda en enerjik deneme seçimi.
   - Hat paraleldir: XTTS ve Whisper GPU'da (Whisper ayrı süreçte; kelime zamanları large-v3-turbo, kabul kararı large-v3), ffmpeg işlemci çekirdeği kadar işçide çalışır. Aynı metin ve konuşmacı bir kez üretilir, okunuş başına en çok 3 deneme yapılır. Kesilirse aynı denemeden sürer (`cikti/` altındaki önbelleğin `_ara` klasörü). En çok yaklaşık 7,2 GB VRAM kullanır (masaüstü dahil).
   - Düşük puanlılar için: `python araclar/sade_ara.py`, sonra `python araclar/xtts_uret.py --yeniden dusuk`.
   - `python araclar/xtts_sec.py`: konuşmacıları baştan seçmek isterseniz (`seslerim.json`'u yeniden yazar).
4. **Birleştirme:** `python araclar/birlestir_v04.py --surum 1.0 [--kur]` → `cikti/modlar/`.
5. **Uçak modları (XTTS ortamı):**
   - `python araclar/ucak_csv_uret.py`: `satirlar/ucaklar/*.csv` (kendi DCS kurulumunuzu okur; hazır CSV'ler depoda).
   - `python araclar/gemi_csv_uret.py`: Supercarrier ve Combined Arms satırları.
   - `python araclar/xtts_uret.py --ucak`: `sesler_ucak.json` içindeki konuşmacılarla üretir. Konuşmacıları baştan seçmek için `araclar/ucak_ses_sec.py`.
   - `python araclar/ucak_birlestir.py [--kur]` → `cikti/modlar_ucak/` (azami seviye ve anlaşılırlık adımları dahil). Tek mod için `--mod <ad>`.
6. **Azami seviye (v1.0 modları):** `cikti/modlar` klasörünü `cikti/modlar_ham` olarak kopyalayın, sonra `python araclar/yukseklik_azami.py cikti/modlar_ham cikti/modlar`. Aynı dosya iki kez işlenmemeli. Sonra `python araclar/seviye_uyarla.py cikti/modlar_ham cikti/modlar <olcum.json>`: yükseltmenin anlaşılırlığını düşürdüğü sesleri daha hafif sınırlama ile yeniden işler (Whisper gerekir; `<olcum.json>` önceki adımın `--olcum` çıktısıdır). Son olarak `python araclar/anlasilir_duzelt.py cikti/modlar_ham cikti/modlar <olcum.json> <puan.json>`: hâlâ düşük kalanların kazancını adım adım azaltır.
7. **Denetim:** `python araclar/denetle.py`, `python araclar/yukseklik_duzelt.py`.
8. **Paket:** `python araclar/paketle_dagitim.py 1.1.0-beta2` → `cikti/TurkceSesModu_v1.1.0-beta2.zip`. Betik zip içeriğini listeler; yasaklı dosya ya da kişisel iz bulursa hata verir.

Telsiz menüsü çevirileri: `araclar/telsiz_menu.py` (menü metinleri) ve `../menu_yamasi/telsiz_tr_uret.py` (`telsiz_tr.csv`).

## Lisans

Kod MIT, CSV'ler CC BY-NC-SA 4.0 (bkz. `../LICENSE`). XTTS-v2 ile ürettiğiniz sesler CPML'e tabidir (`../LICENSE_CPML.txt`). edge-tts sesleri Microsoft'un hizmet şartlarına tabidir.
