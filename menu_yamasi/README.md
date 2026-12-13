# TurkceMenuYamasi

DCS World'ün telsiz menüsünü (F1–F10) ve telsiz altyazılarını Türkçe yapan araç. Kaynak kodu: `yamala.py`. Yalnızca Python standart kütüphanesini kullanır.

| Dosya | İş |
|---|---|
| `yamala.py` | Aracın kendisi (arayüz + komut satırı) |
| `telsiz_tr.csv` | Çeviriler (exe'ye gömülür) |
| `test_yamala.py` | Testler (geçici sahte DCS klasöründe çalışır, oyuna dokunmaz) |
| `telsiz_tr_uret.py` | `telsiz_tr.csv`'yi üretir |
| `surum_bilgisi.txt` | exe sürüm bilgisi kaynağı (PyInstaller `--version-file`) |
| `ikon.ico`, `ikon_uret.py` | exe ikonu ve onu üreten betik |
| `requirements-derle.txt` | Derleme ortamı |

## Kaynaktan çalıştırma (exe olmadan)

Python 3.11 yeterlidir; ek paket gerekmez. Oyun dosyalarını değiştirdiği için **yönetici olarak açılmış** bir komut isteminden çalıştırın:

```
cd menu_yamasi
python yamala.py
```

Komut satırı seçenekleri için: `python yamala.py --help` (`--durum`, `--yukle`, `--geri-al`, `--otomatik-ac`, `--otomatik-kapat` …).

## Exe'yi kaynaktan derleme

Yayımlanan exe aşağıdaki komutla derlendi (PyInstaller 6.22.3, UPX kapalı). `menu_yamasi/` klasöründe çalıştırın:

```
python -m venv .venv_derle
.venv_derle\Scripts\python -m pip install -r requirements-derle.txt
.venv_derle\Scripts\python -m PyInstaller --noconfirm --clean --onefile --noconsole --uac-admin --noupx ^
  --name TurkceMenuYamasi ^
  --icon ikon.ico ^
  --version-file surum_bilgisi.txt ^
  --add-data "telsiz_tr.csv;." ^
  yamala.py
```

Çıktı: `dist\TurkceMenuYamasi.exe`. Kendi derlediğiniz exe'nin SHA-256 değeri yayımlanan exe ile aynı çıkmayabilir; PyInstaller her derlemede zaman damgası gibi farklı baytlar yazar.

SHA-256 değerine bakmak için: `Get-FileHash .\dist\TurkceMenuYamasi.exe -Algorithm SHA256`
