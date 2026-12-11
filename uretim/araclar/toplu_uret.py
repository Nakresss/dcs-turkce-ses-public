"""Toplu, kaldığı yerden devam eden Türkçe ses üretimi (TTS -> RVC -> telsiz filtresi -> -11 LUFS).

Kullanım:
  python araclar/toplu_uret.py --mod TurkceSesModu_ATC --csv satirlar/atc_ceviri.csv [--csv ...]
         [--gorunen-ad "..."] [--kur]

- Aynı 'okunus' metni bir kez üretilir (önbellek: cikti/_onbellek/<anahtar>.ogg); tekrar
  çalıştırıldığında hazır olanlar atlanır, yani kesilirse kaldığı yerden devam eder.
- İlerleme yüzde olarak basılır.
- Süre denetimi: orijinal İngilizce kayıtlar şifreli Sounds.edce içinde olduğundan ölçülemiyor;
  yerine DCS'in kendi süre tahmini (Scripts/Speech/phrase.lua getTextDuration: ünlü başına
  0,28 s, ayraç başına 0,13 s) ve İngilizce TTS süresinden büyük olanı 'orijinal' sayılır.
  Türkçe parça bunun 1,5 katını aşarsa atempo ile (en çok 1,35x) hızlandırılır.
- Gerçek tepe (dBTP) ölçülür; -1 dBTP'yi aşarsa daha düşük tavanla yeniden işlenir.
- --kur: mod klasörünü Saved Games\\DCS\\Mods\\resource\\<mod> olarak (yeniden) kurar.
"""
import argparse
import asyncio
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
import dcs_tr_ses as d  # noqa: E402

AYAR = dict(ses="tr-TR-AhmetNeural", hiz="+5%", ing_ses="en-US-GuyNeural", pitch=0, pitch_algo="rmvpe+",
            index_rate=0.66, protect=0.33, telsiz=True, lufs=-11.0, tavan_db=-1.3)  # vorbis kodlaması tepeyi ~0,2 dB oynatır
SURUM_ANAHTARI = "v3"  # v3: kısa kliplerde döngülü LUFS ölçümü  # ayar değişirse önbelleği geçersiz kılmak için


def anahtar(metin):
    h = hashlib.sha1(json.dumps([SURUM_ANAHTARI, metin, AYAR], sort_keys=True,
                                ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
    return h


def dcs_sure_tahmini(ingilizce):
    """phrase.lua getTextDuration'ın Python karşılığı."""
    rakam = {"0": "ZERO", "1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR", "5": "FIVE",
             "6": "SIX", "7": "SEVEN", "8": "EIGHT", "9": "NINE"}
    t = re.sub(r"<[^>]*>|\(.*?\)", "", ingilizce).upper()
    s = 0.0
    for c in t:
        if c in "AEIOUY&+":
            s += 0.28
        elif c in "-;,.":
            s += 0.13
        elif c == "\n":
            s += 0.26
        elif c in rakam:
            s += sum(0.28 for x in rakam[c] if x in "AEIOUY")
    return s


def sure(yol):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(yol)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def tepe_olc(yol):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-stream_loop", "19", "-i", str(yol), "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    tp = re.findall(r"Peak:\s*(-?[\d.]+|-inf) dBFS", r.stderr)
    lu = re.findall(r"^\s*I:\s*(-?[\d.]+|-inf) LUFS", r.stderr, re.M)
    return (float(tp[-1]) if tp and tp[-1] != "-inf" else -99.0,
            float(lu[-1]) if lu and lu[-1] != "-inf" else -99.0)


async def tts_hepsi(isler, ses, hiz, es_zamanli=6):
    import edge_tts
    sem = asyncio.Semaphore(es_zamanli)

    async def bir(metin, yol):
        async with sem:
            for deneme in range(4):
                try:
                    await edge_tts.Communicate(metin, ses, rate=hiz).save(str(yol))
                    if yol.stat().st_size > 0:
                        return
                except Exception as e:  # ağ hatası: tekrar dene, sonra yükselt
                    if deneme == 3:
                        raise RuntimeError(f"TTS başarısız: {metin!r}: {e}")
                await asyncio.sleep(2 * (deneme + 1))
    await asyncio.gather(*(bir(m, y) for m, y in isler))


class Rvc:
    def __init__(self, model, index):
        from huggingface_hub import hf_hub_download
        from infer_rvc_python import BaseLoader
        rmvpe = hf_hub_download(repo_id="r3gm/sonitranslate_voice_models", filename="rmvpe.pt")
        self.conv = BaseLoader(only_cpu=False, hubert_path="r3gm/hubert_base", rmvpe_path=rmvpe,
                               preload_models=True)
        self.conv.apply_conf(tag="dcs_tr", file_model=str(model), pitch_algo=AYAR["pitch_algo"],
                             pitch_lvl=AYAR["pitch"], file_index=str(index), index_influence=AYAR["index_rate"],
                             respiration_median_filtering=3, envelope_ratio=0.25,
                             consonant_breath_protection=AYAR["protect"], resample_sr=0)

    def donustur(self, wavlar):
        sonuc = self.conv([str(w) for w in wavlar], "dcs_tr", overwrite=False, parallel_workers=4,
                          type_output="wav", show_progress=False)
        cikis = {Path(p).name: Path(p) for p in sonuc}
        yollar = []
        for w in wavlar:
            ad = f"{Path(w).stem}_edited.wav"
            if ad not in cikis or not cikis[ad].is_file():
                raise RuntimeError(f"RVC çıktısı yok: {ad}")
            yollar.append(cikis[ad])
        return yollar


def satirlari_oku(csvler):
    satirlar = []
    for c in csvler:
        with open(c, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f, delimiter=";"):
                yol = (r.get("dcs_yolu") or "").strip()
                okunus = (r.get("okunus") or r.get("turkce") or r.get("metin") or "").strip()
                if yol and okunus:
                    satirlar.append({"dcs_yolu": yol, "okunus": okunus,
                                     "ingilizce": (r.get("ingilizce") or Path(yol).stem).strip()})
    return satirlar


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mod", required=True)
    p.add_argument("--csv", action="append", required=True)
    p.add_argument("--gorunen-ad", default=None)
    p.add_argument("--surum", default="0.2")
    p.add_argument("--kur", action="store_true")
    p.add_argument("--parti", type=int, default=48)
    p.add_argument("--telsiz-yok", action="store_true", help="telsiz filtresi uygulama (kokpit sesleri, ör. Betty)")
    p.add_argument("--hizlandirma-yok", action="store_true", help="süre denetimiyle hızlandırma yapma")
    a = p.parse_args()
    if a.telsiz_yok:
        AYAR["telsiz"] = False  # anahtar() AYAR'ı içerdiği için önbellek ayrı tutulur

    cfg = json.loads((KOK / "config.json").read_text(encoding="utf-8"))
    os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ["PATH"]
    cikti = KOK / "cikti"
    onbellek = cikti / "_onbellek"
    gecici = cikti / "_gecici_toplu"
    onbellek.mkdir(parents=True, exist_ok=True)
    gecici.mkdir(parents=True, exist_ok=True)

    satirlar = satirlari_oku(a.csv)
    # benzersiz okunuşlar; her biri için 'orijinal' süre = ilgili İngilizce metinlerin en uzunu
    tekil = {}
    for r in satirlar:
        k = anahtar(r["okunus"])
        r["anahtar"] = k
        t = tekil.setdefault(k, {"okunus": r["okunus"], "ingilizce": set()})
        t["ingilizce"].add(r["ingilizce"])
    eksik = [k for k in tekil if not (onbellek / f"{k}.ogg").is_file()]
    print(f"[{a.mod}] {len(satirlar)} dosya, {len(tekil)} benzersiz metin; üretilecek {len(eksik)}, "
          f"hazır (atlanan) {len(tekil) - len(eksik)}", flush=True)

    rapor_yol = onbellek / "_olcum.json"
    olcum = json.loads(rapor_yol.read_text(encoding="utf-8")) if rapor_yol.is_file() else {}

    rvc = None
    bas = time.time()
    for i in range(0, len(eksik), a.parti):
        parti = eksik[i:i + a.parti]
        if rvc is None:
            print("   RVC modeli yükleniyor...", flush=True)
            rvc = Rvc(cfg["model"], cfg["index"])
        for f in gecici.glob("*"):
            f.unlink()
        # 1) TTS (Türkçe + İngilizce süre karşılaştırması için)
        isler, ing_isler = [], []
        for k in parti:
            isler.append((tekil[k]["okunus"], gecici / f"{k}.mp3"))
            ing = max(tekil[k]["ingilizce"], key=len)
            ing_yol = onbellek / "_ing" / f"{hashlib.sha1(ing.encode()).hexdigest()[:16]}.mp3"
            ing_yol.parent.mkdir(exist_ok=True)
            tekil[k]["ing_yol"] = ing_yol
            if not ing_yol.is_file():
                ing_isler.append((ing, ing_yol))
        asyncio.run(tts_hepsi(isler, AYAR["ses"], AYAR["hiz"]))
        if ing_isler:
            asyncio.run(tts_hepsi(ing_isler, AYAR["ing_ses"], "+0%"))
        wavlar = []
        for k in parti:
            w = gecici / f"{k}_pad.wav"
            d.bosluk_ekle(gecici / f"{k}.mp3", w)
            wavlar.append(w)
        # 2) RVC
        donusmus = rvc.donustur(wavlar)
        # 3) son işleme + süre + tepe denetimi
        for k, src in zip(parti, donusmus):
            hedef = onbellek / f"{k}.ogg"
            ara = gecici / f"{k}_son.ogg"
            ing_max = max(dcs_sure_tahmini(x) for x in tekil[k]["ingilizce"])
            ing_tts = sure(tekil[k]["ing_yol"])
            orijinal = max(ing_max, ing_tts * 0.85, 0.45)
            tempo, tavan = 1.0, AYAR["tavan_db"]
            for _ in range(3):
                d.son_isleme(src, ara, AYAR["telsiz"], 0.0, AYAR["lufs"], tempo=tempo, tavan_db=tavan)
                s = sure(ara)
                tp, lu = tepe_olc(ara)
                if not a.hizlandirma_yok and s > 1.5 * orijinal and tempo < 1.35:
                    tempo = min(1.35, tempo * s / (1.5 * orijinal))
                    continue
                if tp > -1.0:
                    tavan -= 0.5
                    continue
                break
            shutil.move(str(ara), hedef)
            olcum[k] = {"okunus": tekil[k]["okunus"], "ingilizce": sorted(tekil[k]["ingilizce"]),
                        "sure": round(s, 3), "orijinal_tahmin": round(orijinal, 3), "tempo": round(tempo, 3),
                        "lufs": lu, "tepe_dbtp": tp, "oran": round(s / orijinal, 2)}
        rapor_yol.write_text(json.dumps(olcum, ensure_ascii=False, indent=1), encoding="utf-8")
        bitti = min(i + a.parti, len(eksik))
        gecen = time.time() - bas
        kalan = gecen / bitti * (len(eksik) - bitti)
        print(f"   %{100 * bitti / len(eksik):5.1f}  ({bitti}/{len(eksik)})  kalan ~{kalan / 60:.1f} dk", flush=True)
    shutil.rmtree(gecici, ignore_errors=True)

    # 4) mod klasörünü kur
    mod_kok = cikti / "modlar" / a.mod
    shutil.rmtree(mod_kok, ignore_errors=True)
    for r in satirlar:
        rel = Path(r["dcs_yolu"].replace("\\", "/"))
        if rel.parts[0].lower() == "sounds":
            rel = Path(*rel.parts[1:])
        if rel.suffix.lower() != ".ogg":
            rel = rel.with_name(rel.name + ".ogg")
        h = mod_kok / "Sounds" / rel
        h.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(onbellek / f"{r['anahtar']}.ogg", h)
    (mod_kok / "entry.lua").write_text(d.ENTRY_LUA_RESOURCE.format(
        ad=a.mod, gorunen=a.gorunen_ad or a.mod.replace("_", " "), surum=a.surum,
        gelistirici="dcs-turkce-ses", bilgi="Türkçe ses modu - RVC ile üretildi"), encoding="utf-8")
    n = sum(1 for _ in (mod_kok / "Sounds").rglob("*.ogg"))
    oranlar = [olcum[r["anahtar"]]["oran"] for r in satirlar if r["anahtar"] in olcum]
    asan = sorted({r["anahtar"] for r in satirlar if olcum.get(r["anahtar"], {}).get("oran", 0) > 1.5})
    print(f"[{a.mod}] {n} .ogg yazıldı: {mod_kok}")
    print(f"   süre oranı (Türkçe/orijinal tahmin): en çok {max(oranlar):.2f}; 1,5'i aşan benzersiz metin: {len(asan)}")
    for k in asan[:30]:
        o = olcum[k]
        print(f"     {o['oran']:.2f}x tempo {o['tempo']}  {o['okunus']}")
    if a.kur:
        sg = Path(cfg["saved_games"]) / "Mods" / "resource" / a.mod
        if sg.exists():
            shutil.rmtree(sg)
        shutil.copytree(mod_kok, sg)
        print(f"   Kuruldu: {sg}")


if __name__ == "__main__":
    main()
