"""TurkceMenuYamasi: DCS telsiz menüsü ve telsiz altyazılarını Türkçe yapar (isteğe bağlı).

Oyunun dil dosyalarında (gettext .mo) YALNIZCA telsiz_tr.csv içindeki msgid'lerin msgstr değerini
değiştirir; diğer tüm kayıtlar, başlık ve sıralama korunur, GNU hash tablosu yeniden kurulur.
Uçak modüllerinin dil dosyaları (Mods/aircraft/<uçak>/l10n) yalnızca bilgisayarda varsa yamalanır; yoksa
atlanır, yeni dosya oluşturulmaz. CSV'de kendi alanı olmayan uçak "ucak" alanındaki ortak menü metinlerini alır.
Orijinal dosyalar %ProgramData%\\TurkceMenuYamasi altına yedeklenir. "Geri al" bunları geri koyar.
DCS güncellemesi/onarımı dosyaları orijinale döndürür: güncellemeden sonra "Yükle" yeniden çalıştırılmalı
ya da "Otomatik yama" açılmalı.

Otomatik yama (isteğe bağlı): Windows Görev Zamanlayıcısı'na en yüksek ayrıcalıklı, gizli bir görev kaydeder
(oturum açılışında ve saatte bir). Görev yamalı .mo dosyalarının SHA-256 özetini denetler; DCS güncellemesi
dosyayı değiştirmişse yeni orijinali yedekleyip yeniden yamalar. DCS açıksa bekler, dosyalara dokunmaz.
Kayıt: %ProgramData%\\TurkceMenuYamasi\\otomatik.log. "Otomatik yama: Kapat" ve "Geri al" görevi siler.

Arayüz: pencere (Yükle / Geri al / Durum / Otomatik yama). Komut satırı:
  --yukle | --geri-al | --durum | --otomatik-ac | --otomatik-kapat | --otomatik  [--dcs YOL] [--log DOSYA]
"""
import argparse
import csv
import ctypes
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

SURUM = "1.1.0"
GOREV_ADI = "TurkceMenuYamasi_Otomatik"
BEKLE_ARALIK = int(os.environ.get("TURKCEMENUYAMASI_BEKLE_ARALIK", "60"))     # DCS açıkken denetim aralığı (sn)
BEKLE_SINIR = int(os.environ.get("TURKCEMENUYAMASI_BEKLE_SINIR", str(50 * 60)))  # en çok bekleme (sn)
ORTAK_UCAK = "ucak"  # CSV'de kendi alanı olmayan uçak modüllerinin kullandığı alan
ALANLAR = {  # alan -> DCS köküne göre .mo yolu ({dil} yerine dil kodu); uçaklar için bkz. hedefler()
    "dcs": "l10n/{dil}/LC_MESSAGES/dcs.mo",
    "speeches": "l10n/{dil}/LC_MESSAGES/speeches.mo",
}
GUNCELLEME_UYARISI = ("ÖNEMLİ: DCS her güncellendiğinde ya da onarıldığında dil dosyaları orijinale döner. "
                      "Güncellemeden sonra bu aracı açıp yeniden 'Yükle'ye basın.")


# ---------------------------------------------------------------- .mo okuma / yazma
def mo_oku(veri):
    """Ham .mo -> [(msgid_bayt, msgstr_bayt)] (dosyadaki sırayla)."""
    if len(veri) < 28:
        raise ValueError("geçersiz .mo (çok kısa)")
    sihir = struct.unpack("<I", veri[:4])[0]
    if sihir == 0x950412DE:
        e = "<"
    elif sihir == 0xDE120495:
        e = ">"
    else:
        raise ValueError("geçersiz .mo (sihirli sayı)")
    _, n, ko, vo = struct.unpack(e + "4I", veri[4:20])
    kayitlar = []
    for i in range(n):
        kl, kof = struct.unpack(e + "2I", veri[ko + 8 * i:ko + 8 * i + 8])
        vl, vof = struct.unpack(e + "2I", veri[vo + 8 * i:vo + 8 * i + 8])
        if kof + kl > len(veri) or vof + vl > len(veri):
            raise ValueError("geçersiz .mo (taşan kayıt)")
        kayitlar.append((veri[kof:kof + kl], veri[vof:vof + vl]))
    return kayitlar


def _hashpjw(b):
    h = 0
    for c in b:
        h = ((h << 4) + c) & 0xFFFFFFFF
        g = h & 0xF0000000
        if g:
            h ^= g >> 24
            h ^= g
    return h


def _asal_mi(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def _sonraki_asal(n):
    n = max(n, 3) | 1
    while not _asal_mi(n):
        n += 2
    return n


def hash_tablosu(anahtarlar):
    """GNU msgfmt ile aynı hash tablosu (dizin+1 değerleri)."""
    boyut = _sonraki_asal(len(anahtarlar) * 4 // 3)
    tablo = [0] * boyut
    for i, k in enumerate(anahtarlar):
        h = _hashpjw(k.split(b"\0", 1)[0])
        idx = h % boyut
        artis = 1 + (h % (boyut - 2))
        while tablo[idx]:
            idx = idx - (boyut - artis) if idx >= boyut - artis else idx + artis
        tablo[idx] = i + 1
    return tablo


def mo_yaz(kayitlar):
    """[(msgid, msgstr)] -> ham .mo (msgid'e göre sıralı, GNU hash tablolu)."""
    kayitlar = sorted(kayitlar, key=lambda x: x[0])
    n = len(kayitlar)
    tablo = hash_tablosu([k for k, _ in kayitlar])
    ko = 28
    vo = ko + 8 * n
    ho = vo + 8 * n
    veri_bas = ho + 4 * len(tablo)
    anahtar_alani, deger_alani = bytearray(), bytearray()
    kt, vt = [], []
    for k, _ in kayitlar:
        kt.append((len(k), veri_bas + len(anahtar_alani)))
        anahtar_alani += k + b"\0"
    deger_bas = veri_bas + len(anahtar_alani)
    for _, v in kayitlar:
        vt.append((len(v), deger_bas + len(deger_alani)))
        deger_alani += v + b"\0"
    out = bytearray(struct.pack("<7I", 0x950412DE, 0, n, ko, vo, len(tablo), ho))
    for l, o in kt:
        out += struct.pack("<2I", l, o)
    for l, o in vt:
        out += struct.pack("<2I", l, o)
    out += struct.pack(f"<{len(tablo)}I", *tablo)
    out += anahtar_alani + deger_alani
    return bytes(out)


def yamala(orijinal, ceviriler):
    """orijinal .mo baytları (ya da None) + {msgid: msgstr} -> yamalı .mo baytları."""
    if orijinal is None:
        kayitlar = [(b"", b"Content-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: 8bit\n")]
    else:
        kayitlar = mo_oku(orijinal)
        baslik = dict(kayitlar).get(b"", b"")
        if b"charset=" in baslik and b"charset=utf-8" not in baslik.lower().replace(b" ", b""):
            raise ValueError("dosya UTF-8 değil; yamalanmadı")
    sozluk = dict(kayitlar)
    for k, v in ceviriler.items():
        sozluk[k.encode("utf-8")] = v.encode("utf-8")
    return mo_yaz(list(sozluk.items()))


# ---------------------------------------------------------------- DCS ve ayarlar
def kayit_defteri(yol, ad, kok="HKCU"):
    try:
        import winreg
        h = {"HKCU": winreg.HKEY_CURRENT_USER, "HKLM": winreg.HKEY_LOCAL_MACHINE}[kok]
        with winreg.OpenKey(h, yol) as k:
            return winreg.QueryValueEx(k, ad)[0]
    except OSError:
        return None


def dcs_gecerli(yol):
    return bool(yol) and (Path(yol) / "bin" / "DCS.exe").is_file() and (Path(yol) / "l10n").is_dir()


def dcs_bul():
    adaylar = []
    for ad in ("DCS World", "DCS World OpenBeta", "DCS World Server"):
        for kok in ("HKCU", "HKLM"):
            adaylar.append(kayit_defteri(rf"Software\Eagle Dynamics\{ad}", "Path", kok))
    steam = kayit_defteri(r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath", "HKLM") or \
        kayit_defteri(r"Software\Valve\Steam", "SteamPath", "HKCU")
    if steam:
        kutuphaneler = [Path(steam)]
        vdf = Path(steam) / "steamapps" / "libraryfolders.vdf"
        if vdf.is_file():
            import re
            kutuphaneler += [Path(p.replace("\\\\", "\\")) for p in
                             re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(encoding="utf-8", errors="replace"))]
        adaylar += [k / "steamapps" / "common" / "DCSWorld" for k in kutuphaneler]
    for sur in ("C:", "D:", "E:", "F:"):
        for alt in (r"\Program Files\Eagle Dynamics\DCS World", r"\Program Files\Eagle Dynamics\DCS World OpenBeta",
                    r"\Eagle Dynamics\DCS World", r"\DCS World"):
            adaylar.append(sur + alt)
    for a in adaylar:
        if a and dcs_gecerli(a):
            return str(Path(a))
    return None


def kayitli_oyunlar():
    try:
        buf = ctypes.c_wchar_p()
        guid = ctypes.c_byte * 16
        # FOLDERID_SavedGames {4C5C32FF-BB9D-43b0-B5B4-2D72E54EAAA4}
        g = guid(*bytes.fromhex("FF325C4C9DBBB043B5B42D72E54EAAA4"))
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(buf)) == 0:
            p = Path(buf.value)
            ctypes.windll.ole32.CoTaskMemFree(buf)
            return p
    except Exception:  # noqa: BLE001 - Windows dışı ya da eski sürüm: varsayılana düş
        pass
    return Path(os.environ.get("USERPROFILE", "~")).expanduser() / "Saved Games"


def dil_kodu():
    for ad in ("DCS", "DCS.openbeta"):
        f = kayitli_oyunlar() / ad / "Config" / "lang.cfg"
        if f.is_file():
            d = f.read_text(encoding="utf-8", errors="replace").strip().lower()
            if d:
                return d, f
    return "en", None


def dcs_surumu(dcs):
    f = Path(dcs) / "autoupdate.cfg"
    if f.is_file():
        try:
            return json.loads(f.read_text(encoding="utf-8")).get("version", "?")
        except (ValueError, OSError):
            return "?"
    return "?"


def dcs_calisiyor_mu():
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq DCS.exe", "/NH"], capture_output=True, text=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return "DCS.exe" in r.stdout
    except OSError:
        return False


def yonetici_mi():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:  # noqa: BLE001
        return False


# ---------------------------------------------------------------- çeviri ve durum
def kaynak_klasor():
    return Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent


def ceviri_oku():
    """telsiz_tr.csv: exe'nin yanındaki dosya öncelikli; yoksa exe içine gömülü kopya."""
    adaylar = [kaynak_klasor() / "telsiz_tr.csv"]
    if getattr(sys, "_MEIPASS", None):
        adaylar.append(Path(sys._MEIPASS) / "telsiz_tr.csv")
    for f in adaylar:
        if f.is_file():
            c = {a: {} for a in (*ALANLAR, ORTAK_UCAK)}
            with open(f, encoding="utf-8-sig", newline="") as fh:
                for r in csv.DictReader(fh, delimiter=";"):
                    # dcs, speeches, ucak ya da uçak modülünün klasör adı (yalnızca eşleştirme için; yol üretmez)
                    if not r["alan"] or ".." in r["alan"] or any(x in r["alan"] for x in "/\\:"):
                        raise ValueError(f"telsiz_tr.csv: geçersiz alan {r['alan']!r}")
                    if r["msgid"] and r["msgstr"]:
                        c.setdefault(r["alan"], {})[r["msgid"]] = r["msgstr"]
            return c, f
    raise FileNotFoundError("telsiz_tr.csv bulunamadı")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def ana_klasor():
    """%ProgramData%\\TurkceMenuYamasi (testte TURKCEMENUYAMASI_KOK ile başka klasör verilebilir)."""
    k = os.environ.get("TURKCEMENUYAMASI_KOK")
    return Path(k) if k else Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "TurkceMenuYamasi"


def durum_klasoru(dcs):
    return ana_klasor() / hashlib.sha1(str(Path(dcs)).lower().encode()).hexdigest()[:12]


def durum_oku(dcs):
    f = durum_klasoru(dcs) / "durum.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {"dosyalar": {}}


def durum_yaz(dcs, d):
    k = durum_klasoru(dcs)
    k.mkdir(parents=True, exist_ok=True)
    (k / "durum.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def atomik_yaz(yol, veri):
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(yol.name + ".tmy_gecici")
    gecici.write_bytes(veri)
    os.replace(gecici, yol)


def ucak_dosyasi_mi(rel):
    return rel.startswith("Mods/aircraft/")


def hedefler(dcs, dil):
    """{ad: yol}: ortak dosyalar + bu bilgisayarda dil dosyası bulunan uçak modülleri (ad = klasör adı)."""
    h = {alan: Path(dcs) / sablon.format(dil=dil) for alan, sablon in ALANLAR.items()}
    for mo in sorted((Path(dcs) / "Mods" / "aircraft").glob(f"*/l10n/{dil}/LC_MESSAGES/messages.mo")):
        if not mo.parents[3].name.startswith("NS430"):  # uçak değil, GPS ek modülü: telsiz menüsü yok
            h[mo.parents[3].name] = mo
    return h


# ---------------------------------------------------------------- işlemler
def yukle(dcs, yaz):
    if dcs_calisiyor_mu():
        raise RuntimeError("DCS açık. Önce oyunu kapatın.")
    ceviri, kaynak = ceviri_oku()
    dil, _ = dil_kodu()
    d = durum_oku(dcs)
    d.update(dcs=str(dcs), surum=SURUM, dil=dil, dcs_surumu=dcs_surumu(dcs), tarih=time.strftime("%Y-%m-%d %H:%M"))
    yedek_kok = durum_klasoru(dcs) / "yedek"
    yaz(f"DCS: {dcs} (sürüm {d['dcs_surumu']}), dil: {dil}, çeviri: {kaynak.name}")
    for alan, yol in hedefler(dcs, dil).items():
        rel = str(yol.relative_to(dcs)).replace("\\", "/")
        metinler = ceviri.get(alan) or (ceviri[ORTAK_UCAK] if ucak_dosyasi_mi(rel) else {})
        if not metinler:
            yaz(f"  Atlandı (CSV'de çevirisi yok): {rel}")
            continue
        kayit = d["dosyalar"].get(rel)
        mevcut = yol.read_bytes() if yol.is_file() else None
        yedek = yedek_kok / rel
        if kayit and mevcut is not None and sha(mevcut) == kayit["yamali_sha"]:
            orijinal = None if kayit["yoktu"] else yedek.read_bytes()  # zaten yamalı: yedekten yeniden yamala
            if orijinal is not None and sha(orijinal) != kayit["orijinal_sha"]:
                raise RuntimeError(f"{rel}: yedek bozulmuş; işlem durduruldu")
        else:
            orijinal = mevcut  # ilk kurulum ya da DCS güncellemesi dosyayı yeniledi
            if orijinal is not None:
                atomik_yaz(yedek, orijinal)
            kayit = {"yoktu": orijinal is None, "orijinal_sha": sha(orijinal) if orijinal else None}
        yeni = yamala(orijinal, metinler)
        kontrol = dict(mo_oku(yeni))  # yazmadan önce geri okuyarak doğrula
        for k, v in metinler.items():
            if kontrol.get(k.encode("utf-8")) != v.encode("utf-8"):
                raise RuntimeError(f"{rel}: doğrulama başarısız ({k!r})")
        atomik_yaz(yol, yeni)
        kayit["yamali_sha"] = sha(yeni)
        d["dosyalar"][rel] = kayit
        durum_yaz(dcs, d)
        yaz(f"  Yamalandı: {rel}  ({len(metinler)} Türkçe metin{', yeni dosya' if kayit['yoktu'] else ''})")
    if gorev_var_mi():  # önceki sürümle açılmış otomatik yama da bu sürümü ve çeviriyi kullansın
        program_kopyasi()
    yaz("Tamam. " + GUNCELLEME_UYARISI)


def geri_al(dcs, yaz):
    if dcs_calisiyor_mu():
        raise RuntimeError("DCS açık. Önce oyunu kapatın.")
    if gorev_var_mi():
        otomatik_kapat(dcs, yaz)
    d = durum_oku(dcs)
    if not d["dosyalar"]:
        yaz("Kurulu yama kaydı yok; değiştirilecek bir şey yok.")
        return
    yedek_kok = durum_klasoru(dcs) / "yedek"
    sorun = False
    for rel, kayit in d["dosyalar"].items():
        yol = Path(dcs) / rel
        mevcut = yol.read_bytes() if yol.is_file() else None
        if mevcut is not None and sha(mevcut) == kayit["yamali_sha"]:
            if kayit["yoktu"]:
                yol.unlink()
                yaz(f"  Silindi (yama oluşturmuştu): {rel}")
            else:
                orijinal = (yedek_kok / rel).read_bytes()
                if sha(orijinal) != kayit["orijinal_sha"]:
                    yaz(f"  HATA: {rel} yedeği bozuk; dokunulmadı. DCS onarımı (Repair) ile düzeltin.")
                    sorun = True
                    continue
                atomik_yaz(yol, orijinal)
                yaz(f"  Geri yüklendi: {rel}")
        else:
            yaz(f"  Zaten orijinal ya da DCS tarafından güncellenmiş, dokunulmadı: {rel}")
    if sorun:
        yaz("Bazı dosyalar geri alınamadı; yedekler silinmedi.")
        return
    shutil.rmtree(durum_klasoru(dcs), ignore_errors=True)
    yaz("Geri alma tamam. Telsiz menüsü yeniden İngilizce.")


def durum(dcs, yaz):
    dil, cfg = dil_kodu()
    d = durum_oku(dcs)
    yaz(f"DCS: {dcs}\nDCS sürümü: {dcs_surumu(dcs)}   dil (lang.cfg): {dil}{'' if cfg else ' (varsayılan)'}")
    yaz(f"Yama sürümü: {SURUM}   yönetici: {'evet' if yonetici_mi() else 'hayır'}   "
        f"DCS açık: {'evet' if dcs_calisiyor_mu() else 'hayır'}")
    if d.get("dil") and d["dil"] != dil:
        yaz(f"UYARI: yama '{d['dil']}' dili için kurulmuş, şimdiki dil '{dil}'. 'Geri al' sonra 'Yükle' yapın.")
    gerekli = False
    for alan, yol in hedefler(dcs, d.get("dil") or dil).items():
        rel = str(yol.relative_to(dcs)).replace("\\", "/")
        kayit = d["dosyalar"].get(rel)
        mevcut = yol.read_bytes() if yol.is_file() else None
        if not kayit:
            yaz(f"  {alan:16s} İngilizce (yama yok)")
        elif mevcut is not None and sha(mevcut) == kayit["yamali_sha"]:
            yaz(f"  {alan:16s} TÜRKÇE (yamalı)")
        else:
            gerekli = True
            yaz(f"  {alan:16s} DCS güncellemesi dosyayı değiştirmiş -> 'Yükle'yi yeniden çalıştırın")
    yaz(f"Otomatik yama: {'AÇIK (oturum açılışında ve saatte bir denetler)' if gorev_var_mi() else 'kapalı'}")
    if gerekli:
        yaz(GUNCELLEME_UYARISI)


# ---------------------------------------------------------------- otomatik yeniden yama
def _gizli():
    return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}


def schtasks(*args):
    return subprocess.run(["schtasks", *args], capture_output=True, text=True, errors="replace", **_gizli())


def gorev_var_mi(ad=GOREV_ADI):
    return schtasks("/Query", "/TN", ad).returncode == 0


def log_yolu():
    return ana_klasor() / "otomatik.log"


def log_yaz(m):
    f = log_yolu()
    f.parent.mkdir(parents=True, exist_ok=True)
    if f.is_file() and f.stat().st_size > 1_000_000:  # 1 MB'ı geçince bir önceki kayıt dosyasına taşı
        os.replace(f, f.with_suffix(".log.1"))
    with open(f, "a", encoding="utf-8") as fh:
        fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {m}\n")


def _xml_kacis(m):
    return (str(m).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def gorev_xml(komut, argumanlar, kullanici, en_yuksek=True):
    """Görev Zamanlayıcısı tanımı: oturum açılışında + saatte bir, gizli, tek örnek, en çok 1 saat."""
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Türkçe telsiz menüsü yaması: DCS güncellemesinden sonra yeniden yamalar.</Description></RegistrationInfo>
  <Triggers>
    <LogonTrigger><Enabled>true</Enabled><UserId>{_xml_kacis(kullanici)}</UserId><Delay>PT2M</Delay></LogonTrigger>
    <TimeTrigger><Enabled>true</Enabled><StartBoundary>2026-01-01T00:00:00</StartBoundary>
      <Repetition><Interval>PT1H</Interval><StopAtDurationEnd>false</StopAtDurationEnd></Repetition></TimeTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author"><UserId>{_xml_kacis(kullanici)}</UserId><LogonType>InteractiveToken</LogonType>
      <RunLevel>{'HighestAvailable' if en_yuksek else 'LeastPrivilege'}</RunLevel></Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <Hidden>true</Hidden>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec><Command>{_xml_kacis(komut)}</Command><Arguments>{_xml_kacis(argumanlar)}</Arguments></Exec>
  </Actions>
</Task>
"""


def program_kopyasi():
    """Görevin çalıştıracağı kalıcı kopya: exe (ve telsiz_tr.csv) ProgramData altına kopyalanır; böylece
    kullanıcı indirdiği dosyayı taşısa ya da silse de görev çalışır. -> (komut, ön argümanlar)"""
    hedef = ana_klasor() / "program"
    hedef.mkdir(parents=True, exist_ok=True)
    _, csv_yolu = ceviri_oku()
    if Path(csv_yolu).resolve() != (hedef / "telsiz_tr.csv").resolve():
        shutil.copy2(csv_yolu, hedef / "telsiz_tr.csv")
    if getattr(sys, "frozen", False):
        exe = hedef / "TurkceMenuYamasi.exe"
        if Path(sys.executable).resolve() != exe.resolve():
            shutil.copy2(sys.executable, exe)
        return str(exe), ""
    # geliştirme/test: penceresiz Python ile betik kopyası
    shutil.copy2(__file__, hedef / "yamala.py")
    pyw = Path(sys.executable).with_name("pythonw.exe")
    return str(pyw if pyw.is_file() else sys.executable), f'"{hedef / "yamala.py"}"'


def otomatik_ac(dcs, yaz, gorev_adi=GOREV_ADI, en_yuksek=True):
    if not durum_oku(dcs)["dosyalar"]:
        raise RuntimeError("Önce 'Yükle' ile yamayı kurun; otomatik yama kurulu yamayı korur.")
    komut, on = program_kopyasi()
    kullanici = f"{os.environ.get('USERDOMAIN', '')}\\{os.environ.get('USERNAME', '')}".lstrip("\\")
    arg = f'{on} --otomatik --dcs "{dcs}"'.strip()
    if os.environ.get("TURKCEMENUYAMASI_KOK"):  # test: görev de aynı (test) klasörünü kullansın
        arg += f' --kok "{ana_klasor()}"'
    xml = ana_klasor() / "gorev.xml"
    xml.write_text(gorev_xml(komut, arg, kullanici, en_yuksek), encoding="utf-16")
    r = schtasks("/Create", "/TN", gorev_adi, "/XML", str(xml), "/F")
    xml.unlink()
    if r.returncode != 0:
        raise RuntimeError(f"Görev oluşturulamadı: {(r.stderr or r.stdout).strip()}")
    log_yaz(f"Otomatik yama açıldı ({gorev_adi}): {komut} {arg}")
    yaz("Otomatik yama AÇIK: oturum açılışında ve saatte bir yamalı dosyalar denetlenir; DCS güncellemesi "
        "dosyaları değiştirmişse yeniden yamalanır (DCS açıkken beklenir).")
    yaz(f"Kayıt dosyası: {log_yolu()}")


def otomatik_kapat(dcs, yaz, gorev_adi=GOREV_ADI):
    if gorev_var_mi(gorev_adi):
        r = schtasks("/Delete", "/TN", gorev_adi, "/F")
        if r.returncode != 0:
            raise RuntimeError(f"Görev silinemedi: {(r.stderr or r.stdout).strip()}")
        log_yaz(f"Otomatik yama kapatıldı ({gorev_adi})")
        yaz("Otomatik yama KAPALI: zamanlanmış görev silindi.")
    else:
        yaz("Otomatik yama zaten kapalı.")
    if gorev_adi == GOREV_ADI:
        shutil.rmtree(ana_klasor() / "program", ignore_errors=True)


def otomatik(dcs, yaz):
    """Görevin çalıştırdığı sessiz denetim."""
    def kaydet(m):
        log_yaz(m)
        yaz(m)

    d = durum_oku(dcs)
    if not d["dosyalar"]:
        kaydet(f"Yama kaydı yok ({dcs}); yapılacak bir şey yok.")
        return
    bekle = 0
    while dcs_calisiyor_mu():
        if bekle >= BEKLE_SINIR:
            kaydet("DCS hâlâ açık; dosyalara dokunulmadı, sonraki denetimde yeniden denenecek.")
            return
        if bekle == 0:
            kaydet("DCS açık; kapanması bekleniyor (dosyalara dokunulmuyor).")
        time.sleep(BEKLE_ARALIK)
        bekle += BEKLE_ARALIK
    degisen = []
    for rel, kayit in d["dosyalar"].items():
        yol = Path(dcs) / rel
        mevcut = yol.read_bytes() if yol.is_file() else None
        if mevcut is None and ucak_dosyasi_mi(rel):
            continue  # uçak modülü kaldırılmış: yeniden oluşturulmaz
        if mevcut is None or sha(mevcut) != kayit["yamali_sha"]:
            degisen.append(rel)
    # sonradan kurulan uçak modülleri
    ceviri, _ = ceviri_oku()
    for ad, yol in hedefler(dcs, d.get("dil") or dil_kodu()[0]).items():
        rel = str(yol.relative_to(dcs)).replace("\\", "/")
        if ucak_dosyasi_mi(rel) and rel not in d["dosyalar"] and (ceviri.get(ad) or ceviri[ORTAK_UCAK]):
            degisen.append(rel)
    if not degisen:
        kaydet(f"Denetim: yama yerinde ({len(d['dosyalar'])} dosya), DCS {dcs_surumu(dcs)}.")
        return
    kaydet(f"DCS güncellemesi ya da yeni uçak modülü algılandı (DCS {dcs_surumu(dcs)}); değişen: {', '.join(degisen)}. Yeniden yamalanıyor.")
    yukle(dcs, kaydet)


# ---------------------------------------------------------------- arayüz
def pencere(dcs):
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext

    kok = tk.Tk()
    kok.title(f"Türkçe Telsiz Menüsü Yaması {SURUM}")
    kok.geometry("760x480")
    durum_dcs = {"yol": dcs}

    tk.Label(kok, text="DCS World telsiz menüsü (F1-F10) ve telsiz altyazıları için Türkçe yama",
             font=("Segoe UI", 11, "bold")).pack(pady=(10, 2))
    tk.Label(kok, text=GUNCELLEME_UYARISI, fg="#a33", wraplength=720, justify="left").pack(padx=12)
    yol_etiket = tk.Label(kok, text="", fg="#333")
    yol_etiket.pack(pady=4)
    kutu = scrolledtext.ScrolledText(kok, height=16, font=("Consolas", 9))
    kutu.pack(fill="both", expand=True, padx=12)

    def yaz(m):
        kutu.insert("end", m + "\n")
        kutu.see("end")
        kok.update_idletasks()

    def yol_guncelle():
        yol_etiket.config(text=f"DCS klasörü: {durum_dcs['yol'] or 'BULUNAMADI'}")

    def klasor_sec():
        p = filedialog.askdirectory(title="DCS World kurulum klasörünü seçin (içinde bin\\DCS.exe olan)")
        if p:
            if dcs_gecerli(p):
                durum_dcs["yol"] = str(Path(p))
                yol_guncelle()
            else:
                messagebox.showerror("Geçersiz klasör", "Bu klasörde bin\\DCS.exe ve l10n bulunamadı.")

    def calistir(islem):
        if not durum_dcs["yol"]:
            klasor_sec()
            if not durum_dcs["yol"]:
                return
        kutu.delete("1.0", "end")
        try:
            islem(durum_dcs["yol"], yaz)
        except Exception as e:  # noqa: BLE001 - kullanıcıya göster, gizleme
            yaz(f"HATA: {e}")
            messagebox.showerror("Hata", str(e))

    cubuk = tk.Frame(kok)
    cubuk.pack(pady=10)
    oto = tk.Button(cubuk, width=22)

    def oto_guncelle():
        oto.config(text="Otomatik yama: Kapat" if gorev_var_mi() else "Otomatik yama: Aç")

    def oto_degistir():
        calistir(otomatik_kapat if gorev_var_mi() else otomatik_ac)
        oto_guncelle()

    for metin, islem in (("Yükle", yukle), ("Geri al", geri_al), ("Durum", durum)):
        tk.Button(cubuk, text=metin, width=12,
                  command=lambda i=islem: (calistir(i), oto_guncelle())).pack(side="left", padx=5)
    oto.config(command=oto_degistir)
    oto.pack(side="left", padx=5)
    tk.Button(cubuk, text="DCS klasörü seç...", width=16, command=klasor_sec).pack(side="left", padx=5)
    oto_guncelle()
    yol_guncelle()
    if not yonetici_mi():
        yaz("UYARI: Yönetici olarak çalışmıyor; dosyalar yazılamayabilir. Sağ tık > Yönetici olarak çalıştır.")
    if durum_dcs["yol"]:
        calistir(durum)
    else:
        yaz("DCS klasörü otomatik bulunamadı. 'DCS klasörü seç...' ile seçin.")
    kok.mainloop()


def main():
    p = argparse.ArgumentParser(description="DCS Türkçe telsiz menüsü yaması")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--yukle", action="store_true")
    g.add_argument("--geri-al", action="store_true")
    g.add_argument("--durum", action="store_true")
    g.add_argument("--otomatik-ac", action="store_true", help="otomatik yeniden yama görevini kaydet")
    g.add_argument("--otomatik-kapat", action="store_true", help="otomatik yeniden yama görevini sil")
    g.add_argument("--otomatik", action="store_true", help="(görevin çalıştırdığı) sessiz denetim")
    p.add_argument("--dcs", help="DCS World kurulum klasörü (verilmezse otomatik bulunur)")
    p.add_argument("--log", help="komut satırı çıktısını bu dosyaya da yaz")
    p.add_argument("--kok", help=argparse.SUPPRESS)  # test: ProgramData yerine başka durum klasörü
    a = p.parse_args()
    if a.kok:
        os.environ["TURKCEMENUYAMASI_KOK"] = a.kok
    dcs = a.dcs or dcs_bul()
    islemler = {"yukle": yukle, "geri_al": geri_al, "durum": durum, "otomatik_ac": otomatik_ac,
                "otomatik_kapat": otomatik_kapat, "otomatik": otomatik}
    secilen = [i for ad, i in islemler.items() if getattr(a, ad)]
    if not secilen:
        pencere(dcs)
        return 0
    satirlar = []

    def yaz(m):
        satirlar.append(m)
        try:
            print(m, flush=True)
        except (OSError, ValueError, AttributeError):
            pass  # pencereli exe: konsol yok; --log dosyası kullanılır
        if a.log:
            Path(a.log).write_text("\n".join(satirlar) + "\n", encoding="utf-8")

    try:
        if not dcs or not dcs_gecerli(dcs):
            raise RuntimeError(f"DCS klasörü bulunamadı ya da geçersiz: {dcs}")
        secilen[0](dcs, yaz)
        return 0
    except Exception as e:  # noqa: BLE001
        yaz(f"HATA: {e}")
        if a.otomatik:
            log_yaz(f"HATA: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
