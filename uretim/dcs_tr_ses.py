"""
DCS World Türkçe ses modu üretici
Metin (CSV) -> edge-tts (ya da kendi kaydın) -> RVC (kendi sesin) -> ffmpeg işleme -> DCS mod klasörü + zip

rvc_zero_ui-main ortamında çalıştır (infer_rvc_python ve edge_tts orada kurulu).
ffmpeg PATH'te olmalı ya da config.json'da "ffmpeg_dir" verilmeli.

Örnek:
  python dcs_tr_ses.py --csv satirlar/f16c_vms.csv                 (model/index config.json'dan)
  python dcs_tr_ses.py --csv satirlar/f16c_vms.csv --sadece-tts    (RVC'siz hızlı deneme)
  python dcs_tr_ses.py --csv satirlar/f16c_vms.csv --kaynak-klasor kayitlar   (TTS yerine kendi kaydın)
"""
import argparse
import asyncio
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

# DCS'in resmi ses modu örneği (Doc/Sounds/SoundModExample) ile aynı biçim:
# Saved Games/DCS/Mods/resource/<mod>/ altındaki Sounds klasörü otomatik bağlanır.
ENTRY_LUA_RESOURCE = """declare_plugin("{ad}", {{
\tdisplayName   = "{gorunen}",
\tshortName     = "{ad}",
\tversion       = "{surum}",
\tstate         = "installed",
\tdeveloperName = "{gelistirici}",
\tinfo          = "{bilgi}",
}})
plugin_done()
"""

# Mods/tech altına kurulursa Sounds klasörünü elle bağlamak gerekir (yedek yöntem).
ENTRY_LUA_TECH = """declare_plugin("{ad}", {{
\tinstalled     = true,
\tdirName       = current_mod_path,
\tdisplayName   = "{gorunen}",
\tshortName     = "{ad}",
\tversion       = "{surum}",
\tstate         = "installed",
\tdeveloperName = "{gelistirici}",
\tinfo          = "{bilgi}",
}})
mount_vfs_sound_path(current_mod_path.."/Sounds")
plugin_done()
"""


# Paralel üretimde ffmpeg, XTTS'in işlemci payını yemesin (Windows: normalin altında öncelik)
ONCELIK = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


def ffmpeg(*args):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args[:-1], "-threads", "1", args[-1]]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       creationflags=ONCELIK)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg hatası: {' '.join(cmd)}\n{r.stderr}")


async def tts_uret(metin, ses, hiz, cikti_mp3):
    import edge_tts
    await edge_tts.Communicate(metin, ses, rate=hiz).save(str(cikti_mp3))


def bosluk_ekle(giris, cikti, sn=0.3):
    # RVC çok kısa seslerde bozulabiliyor: başa/sona sessizlik ekle, mono 44.1 kHz wav yap
    ms = int(sn * 1000)
    ffmpeg("-i", str(giris), "-af", f"adelay={ms},apad=pad_dur={sn}",
           "-ac", "1", "-ar", "44100", str(cikti))


def rvc_donustur(wavlar, model, index, ayar):
    # Çağrı biçimi rvc_zero_ui-main/convert.py ile aynı (bu makinede çalıştığı doğrulandı)
    from huggingface_hub import hf_hub_download
    from infer_rvc_python import BaseLoader
    rmvpe = hf_hub_download(repo_id="r3gm/sonitranslate_voice_models", filename="rmvpe.pt")
    conv = BaseLoader(only_cpu=ayar.cpu, hubert_path="r3gm/hubert_base",
                      rmvpe_path=rmvpe, preload_models=True)
    conv.apply_conf(
        tag="dcs_tr",
        file_model=str(model),
        pitch_algo=ayar.pitch_algo,
        pitch_lvl=ayar.pitch,
        file_index=str(index) if index else None,
        index_influence=ayar.index_rate,
        respiration_median_filtering=3,
        envelope_ratio=0.25,
        consonant_breath_protection=ayar.protect,
        resample_sr=0,
    )
    sonuc = conv([str(w) for w in wavlar], "dcs_tr", overwrite=False,
                 parallel_workers=4, type_output="wav", show_progress=True)
    if not isinstance(sonuc, (list, tuple)) or len(sonuc) != len(wavlar):
        raise RuntimeError(f"RVC beklenmeyen çıktı döndürdü: {sonuc!r}")
    # parallel_workers > 1 iken sonuç listesi bitiş sırasıyla gelir, giriş sırasıyla değil.
    # Her çıktıyı girişine dosya adından eşle (<giris_adi>_edited.wav).
    cikis = {Path(p).name: Path(p) for p in sonuc}
    yollar = []
    for w in wavlar:
        ad = f"{Path(w).stem}_edited.wav"
        if ad not in cikis or not cikis[ad].is_file():
            raise RuntimeError(f"RVC çıktısı bulunamadı: {ad} (dönen: {sorted(cikis)})")
        yollar.append(cikis[ad])
    return yollar


def son_isleme(giris, cikti, telsiz, kazanc_db, lufs=-16.0, tempo=1.0, tavan_db=-1.5, kompresor=False,
               kirp=True):
    """kompresor: kısa kliplerde sınırlayıcıdan önce hafif kompresör (tepe/RMS oranını düşürür, böylece
    -1 dBTP tavanında hedef yüksekliğe yaklaşılır). kirp=False: baş/son sessizliğe dokunma."""
    filtreler = [
        # baş ve sondaki sessizliği kırp
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02",
        "areverse",
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05",
        "areverse",
    ] if kirp else []
    if abs(tempo - 1.0) > 1e-3:
        # perdeyi bozmadan hızlandır (süre sınırını aşan parçalar için)
        filtreler.append(f"atempo={tempo:.3f}")
    if telsiz == "interkom":  # kokpit interkomu: hafif bant sınırlama, cızırtı/ağır kompresör yok
        filtreler += ["highpass=f=180", "lowpass=f=5500"]
    elif telsiz:
        filtreler += ["highpass=f=300", "lowpass=f=3400",
                      "acompressor=threshold=-18dB:ratio=4:attack=5:release=50"]
    if kompresor:
        filtreler.append("acompressor=threshold=-24dB:ratio=3:attack=2:release=60:knee=4")
    if not filtreler:
        filtreler = ["anull"]
    # 1. geçiş: kırpma + filtre -> ara dosya
    ara = cikti.with_name(cikti.stem + "__ara.wav")
    ffmpeg("-i", str(giris), "-af", ",".join(filtreler), "-ac", "1", "-ar", "44100", str(ara))
    # 2. geçiş: yüksekliği ölç, gereken kazancı uygula, tepeyi tavan_db'de sınırla.
    # (loudnorm tek geçişte ~1 sn'lik kliplerde hedefi tutturamıyor: -11 yerine -13.7 ölçüldü)
    # Sınırlayıcı tepeleri bastırdığı için tek kazanç hedefin 1-2 dB altında kalır: sonucu ölçüp
    # kalan farkı en çok 3 turda tekrar uygula.
    limit = 10 ** (tavan_db / 20)
    zincir = []
    olculen = lufs_olc(ara)
    for _ in range(3):
        fark = lufs - olculen + kazanc_db
        if zincir and abs(fark) < 0.4:
            break
        zincir.append(f"volume={fark:.2f}dB,alimiter=limit={limit:.3f}:attack=1:release=20:level=0")
        deneme = cikti.with_name(cikti.stem + "__deneme.wav")
        ffmpeg("-i", str(ara), "-af", ",".join(zincir), "-ac", "1", "-ar", "44100", str(deneme))
        olculen = lufs_olc(deneme)
        deneme.unlink()
    args = ["-i", str(ara), "-af", ",".join(zincir), "-ac", "1", "-ar", "44100"]
    if cikti.suffix.lower() == ".ogg":
        args += ["-c:a", "libvorbis", "-q:a", "6"]
    ffmpeg(*args, str(cikti))
    ara.unlink()


def lufs_olc(yol):
    """ffmpeg ebur128 ile tümleşik yüksekliği (LUFS) ölçer.

    EBU R128 400 ms'lik bloklarla ölçer; daha kısa kliplerde -70 LUFS (geçersiz) döner ve
    kazanç hesabını bozar (+59 dB). Bu yüzden klip 20 kez art arda çalınarak ölçülür: tekrarlanan
    sinyalin tümleşik yüksekliği tek kopyanınkine eşittir.
    """
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-stream_loop", "19", "-i", str(yol),
           "-af", "ebur128", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       creationflags=ONCELIK)
    olcum = re.findall(r"^\s*I:\s*(-?[\d.]+|-inf) LUFS", r.stderr, re.M)
    if r.returncode != 0 or not olcum or olcum[-1] == "-inf" or float(olcum[-1]) <= -69.9:
        raise RuntimeError(f"LUFS ölçülemedi: {yol}\n{r.stderr[-500:]}")
    return float(olcum[-1])


def config_oku(yol):
    if not yol or not Path(yol).is_file():
        return {}
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def main():
    p = argparse.ArgumentParser(description="DCS Türkçe ses modu üretici")
    p.add_argument("--csv", required=True, help="dcs_yolu;metin sütunlu CSV (ayraç ;)")
    p.add_argument("--config", default=str(Path(__file__).with_name("config.json")),
                   help="yerel yollar (model, index, ffmpeg_dir)")
    p.add_argument("--model", help="RVC .pth dosyası (yoksa config.json)")
    p.add_argument("--index", help="RVC .index dosyası (yoksa config.json)")
    p.add_argument("--sadece-tts", action="store_true", help="RVC'yi atla (test)")
    p.add_argument("--kaynak-klasor", help="TTS yerine kendi kayıtların: 001.wav, 002.wav ... (CSV sırası)")
    p.add_argument("--ses", default="tr-TR-AhmetNeural", help="edge-tts sesi")
    p.add_argument("--hiz", default="+5%", help="konuşma hızı, örn. +10%%")
    p.add_argument("--pitch", type=int, default=0)
    p.add_argument("--pitch-algo", default="rmvpe+",
                   choices=["pm", "harvest", "crepe", "rmvpe", "rmvpe+"])
    p.add_argument("--index-rate", type=float, default=0.66)
    p.add_argument("--protect", type=float, default=0.33)
    p.add_argument("--cpu", action="store_true", help="RVC'yi CPU'da çalıştır")
    p.add_argument("--telsiz", action="store_true", help="kokpit/telsiz filtresi uygula")
    p.add_argument("--kazanc", type=float, default=0.0, help="son ses ayarı (dB)")
    p.add_argument("--lufs", type=float, default=-16.0, help="hedef yüksekliği (LUFS), örn. -11")
    p.add_argument("--mod-adi", default="TurkceSesModu")
    p.add_argument("--gorunen-ad", default="Türkçe Ses Modu (F-16C VMS)", help="modüller listesinde görünen ad")
    p.add_argument("--surum", default="0.1")
    p.add_argument("--kurulum-turu", default="resource", choices=["resource", "tech"],
                   help="entry.lua biçimi: Mods/resource (varsayılan) ya da Mods/tech")
    p.add_argument("--cikti", default="cikti")
    p.add_argument("--zip-yok", action="store_true", help="zip üretme (deneme varyasyonları için)")
    a = p.parse_args()

    cfg = config_oku(a.config)
    a.model = a.model or cfg.get("model")
    a.index = a.index or cfg.get("index")
    if cfg.get("ffmpeg_dir"):
        os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ.get("PATH", "")

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg bulunamadı. PATH'e ekle ya da config.json'da ffmpeg_dir ver.")
    if not a.sadece_tts:
        if not a.model:
            sys.exit("--model gerekli (ya da config.json, ya da test için --sadece-tts).")
        for f in [a.model] + ([a.index] if a.index else []):
            if not Path(f).is_file():
                sys.exit(f"Bulunamadı: {f}")

    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        satirlar = []
        for r in csv.DictReader(f, delimiter=";"):
            # atc_ceviri.csv biçimi: TTS'e 'okunus' gider; eski biçim: 'metin'
            r["metin"] = (r.get("okunus") or r.get("metin") or "").strip()
            if (r.get("dcs_yolu") or "").strip() and r["metin"]:
                satirlar.append(r)
    if not satirlar:
        sys.exit("CSV boş ya da 'dcs_yolu;metin' (veya 'dcs_yolu;...;okunus') başlıkları yok.")

    cikti = Path(a.cikti)
    gecici = cikti / "_gecici"
    mod_kok = cikti / a.mod_adi
    for d in (gecici, mod_kok):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)

    hazir = []
    if a.kaynak_klasor:
        kaynak = Path(a.kaynak_klasor)
        print(f"[1/4] Kaynak: kendi kayıtların ({kaynak})")
        for i, r in enumerate(satirlar, start=1):
            src = kaynak / f"{i:03d}.wav"
            if not src.is_file():
                sys.exit(f"Kayıt eksik: {src}  (satır {i}: {r['metin'].strip()})")
            wav = gecici / f"{i:03d}_pad.wav"
            bosluk_ekle(src, wav)
            hazir.append(wav)
            print(f"   {r['dcs_yolu']}  <-  {src.name}")
    else:
        print(f"[1/4] TTS: {len(satirlar)} satır ({a.ses}, hız {a.hiz})")
        for i, r in enumerate(satirlar):
            mp3 = gecici / f"{i:03d}.mp3"
            wav = gecici / f"{i:03d}_pad.wav"
            asyncio.run(tts_uret(r["metin"].strip(), a.ses, a.hiz, mp3))
            bosluk_ekle(mp3, wav)
            hazir.append(wav)
            print(f"   {r['dcs_yolu']}  <-  {r['metin'].strip()}")

    if a.sadece_tts:
        donusmus = hazir
        print("[2/4] RVC atlandı (--sadece-tts)")
    else:
        print(f"[2/4] RVC dönüşümü ({'CPU' if a.cpu else 'GPU varsa GPU'})")
        donusmus = rvc_donustur(hazir, a.model, a.index, a)

    print("[3/4] İşleme ve DCS klasör yapısı")
    for r, src in zip(satirlar, donusmus):
        rel = Path(r["dcs_yolu"].strip().replace("\\", "/"))
        if rel.parts and rel.parts[0].lower() == "sounds":
            rel = Path(*rel.parts[1:])
        if rel.suffix.lower() not in (".ogg", ".wav"):
            rel = rel.with_name(rel.name + ".ogg")
        hedef = mod_kok / "Sounds" / rel
        hedef.parent.mkdir(parents=True, exist_ok=True)
        son_isleme(src, hedef, a.telsiz, a.kazanc, a.lufs)

    sablon = ENTRY_LUA_RESOURCE if a.kurulum_turu == "resource" else ENTRY_LUA_TECH
    (mod_kok / "entry.lua").write_text(sablon.format(
        ad=a.mod_adi, gorunen=a.gorunen_ad, surum=a.surum,
        gelistirici="dcs-turkce-ses",
        bilgi="Türkçe ses modu - RVC ile üretildi"), encoding="utf-8")

    shutil.rmtree(gecici, ignore_errors=True)
    if a.zip_yok:
        print(f"\nBitti: {mod_kok}")
        return

    print("[4/4] Zip")
    zip_yol = cikti / f"{a.mod_adi}_v{a.surum}.zip"
    with zipfile.ZipFile(zip_yol, "w", zipfile.ZIP_DEFLATED) as z:
        for f in mod_kok.rglob("*"):
            z.write(f, f.relative_to(cikti))

    print(f"\nBitti: {zip_yol}")
    print(f"Kurulum: '{a.mod_adi}' klasörünü  %USERPROFILE%\\Saved Games\\DCS\\Mods\\{a.kurulum_turu}\\  içine kopyala.")


if __name__ == "__main__":
    main()
