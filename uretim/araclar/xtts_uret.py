"""v0.4: oyuncu dışındaki tüm rol seslerini üretir (.venv_xtts içinde çalışır).

- edge rolleri (Kule=Ahmet, AWACS=Emel): edge-tts -> son işleme.
- xtts rolleri: XTTS-v2 hazır konuşmacı, language="tr". Her dosya Whisper large-v3 (tr) ile yazıya dökülüp
  hedef metinle karşılaştırılır (Whisper'a hedef metin initial_prompt olarak verilir). Özel isimlerde
  (çağrı adı/meydan, silah, hava savunma, alfabe klasörleri) metin benzerliğine ek olarak fonetik bulanık
  eşleştirme (metin ve fonetik benzerliğin ortalaması) kullanılır ve eşik ESIK_OZEL'dir. Geçemeyen metin farklı seed ile yeniden üretilir (5 deneme);
  satirlar/sade_okunus.csv'de o konuşmacı için sadeleştirilmiş okunuşu varsa onunla 5 deneme daha yapılır. Sondaki fazladan
  ses Whisper kelime zamanlarına göre kırpılır. Tek kelimelik metinler noktalamayla desteklenir ("Bir.").
  Hiçbir metin başka bir konuşmacıya düşmez: yine geçemeyen metinde aynı konuşmacının en yüksek puanlı
  denemesi kullanılır ve kayda "dusuk_puan" olarak geçer.
- Son işleme: telsiz filtresi (Betty hariç), -11 LUFS, tepe <= -1 dBTP; hedefin 1,5 dB'den fazla altında
  kalan kısa kliplerde sınırlayıcıdan önce hafif kompresör; süre orijinalin 1,5 katını aşarsa perde
  değişmeden atempo (en çok 1,35).
Çıktı: cikti/_onbellek_v04/<anahtar>.ogg ve _olcum.json (kaldığı yerden devam eder).
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v04_ortak as o  # noqa: E402
import dcs_tr_ses as d  # noqa: E402

ESIK = 0.85
ESIK_OZEL = 0.75  # özel isimler, fonetik eşleştirmeyle
DENEME = 5
OZEL_KLASORLER = {"Callsign", "Weapon", "AirDefence", "Alphabet"}
SADE_CSV = o.KOK.parent / "satirlar" / "sade_okunus.csv"
# Acil (stres) tonu: daha yüksek temperature, biraz daha hızlı tempo; birkaç geçen deneme arasından en enerjik
ACIL_XTTS = {"temperature": 0.9, "speed": 1.1}
ACIL_EDGE_HIZ = "+15%"
ACIL_DENEME = 8
ACIL_ADAY = 3
ENERJI_OLCULERI = ("rms_db", "f0_std_yarim_ton", "hece_hizi", "b")


def enerji_olc(wav, metin, sure_sn):
    """Ham XTTS çıktısında enerji ölçüleri: RMS (dBFS, sesli bölüm), perde değişkenliği (yarım ton std),
    tempo (hece/sn, nihai süreye göre). Yükseklik son işlemde eşitlendiği için RMS ham sesten ölçülür."""
    import numpy as np
    import librosa
    import xtts_ortak as x
    y = np.asarray(wav, dtype=np.float32)
    kare = y[np.abs(y) > 0.02] ** 2
    rms_db = float(10 * np.log10(kare.mean() + 1e-12)) if len(kare) else -99.0
    y16 = librosa.resample(y, orig_sr=x.XTTS_SR, target_sr=16000)
    f0, voiced, _ = librosa.pyin(y16, fmin=60, fmax=500, sr=16000)
    f0 = f0[voiced & ~np.isnan(f0)]
    f0_std = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 3 else 0.0
    hece = len(re.findall(r"[aeıioöuüâîû]", x.normalize(metin)))
    return {"rms_db": round(rms_db, 2), "f0_std_yarim_ton": round(f0_std, 2),
            "hece_hizi": round(hece / max(sure_sn, 0.1), 2)}


def en_enerjik(adaylar):
    """Her ölçüde (RMS, perde değişkenliği, tempo) adaylar sıralanır; sıra toplamı en yüksek olan seçilir,
    eşitlikte kalite puanı yüksek olan."""
    toplam = [0] * len(adaylar)
    for olcu in ("rms_db", "f0_std_yarim_ton", "hece_hizi"):
        for r, i in enumerate(sorted(range(len(adaylar)), key=lambda i: adaylar[i][olcu])):
            toplam[i] += r
    return adaylar[max(range(len(adaylar)), key=lambda i: (toplam[i], adaylar[i]["b"]))]
LUFS, TAVAN = -11.0, -1.3
ESKI_ING = o.KOK / "cikti" / "_onbellek" / "_ing"


def dcs_sure_tahmini(ingilizce):
    """phrase.lua getTextDuration'ın Python karşılığı (toplu_uret ile aynı)."""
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
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-stream_loop", "19", "-i", str(yol), "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    tp = re.findall(r"Peak:\s*(-?[\d.]+|-inf) dBFS", r.stderr)
    lu = re.findall(r"^\s*I:\s*(-?[\d.]+) LUFS", r.stderr, re.M)
    return float(tp[-1]), float(lu[-1])


async def edge(metin, ses, yol, hiz="+5%"):
    import edge_tts
    for i in range(4):
        try:
            await edge_tts.Communicate(metin, ses, rate=hiz).save(str(yol))
            if Path(yol).stat().st_size > 0:
                return
        except Exception as e:  # ağ hatasında yeniden dene, 4. denemede yükselt
            if i == 3:
                raise RuntimeError(f"edge-tts başarısız: {metin!r}: {e}") from e
        await asyncio.sleep(2 * (i + 1))


def orijinal_sure(ingilizceler, gecici):
    ing = max(ingilizceler, key=len)
    yol = ESKI_ING / f"{hashlib.sha1(ing.encode()).hexdigest()[:16]}.mp3"
    if not yol.is_file():
        yol.parent.mkdir(parents=True, exist_ok=True)
        asyncio.run(edge(ing, "en-US-GuyNeural", yol, "+0%"))
    return max(max(dcs_sure_tahmini(x) for x in ingilizceler), sure(yol) * 0.85, 0.45)


def sade_okunuslar():
    import csv
    if not SADE_CSV.is_file():
        return {}
    with open(SADE_CSV, encoding="utf-8-sig", newline="") as f:
        return {(r["ses"].strip(), r["okunus"].strip()): r["sade"].strip()
                for r in csv.DictReader(f, delimiter=";") if r.get("sade")}


def puan(ozel, hedef, duyulan):
    """Kalite puanı. Özel isimde metin ve fonetik benzerliğin ortalaması: yalnız fonetik anahtar kısa adlarda
    fazla bağışlayıcı (Ayışığı ~ "Ayşe"), yalnız metin ise yazım farkını cezalandırır."""
    import xtts_ortak as x
    b = x.benzerlik(hedef, duyulan)
    return max(b, (b + x.fonetik_benzerlik(hedef, duyulan)) / 2) if ozel else b


def sonislem(src, hedef, telsiz, orijinal):
    ara = hedef.with_name(hedef.stem + "_son.ogg")
    tempo, tavan, komp = 1.0, TAVAN, False
    for _ in range(5):
        d.son_isleme(src, ara, telsiz, 0.0, LUFS, tempo=tempo, tavan_db=tavan, kompresor=komp)
        s = sure(ara)
        tp, lu = tepe_olc(ara)
        if s > 1.5 * orijinal and tempo < 1.35:
            tempo = min(1.35, tempo * s / (1.5 * orijinal))
            continue
        if tp > -1.0:
            tavan -= 0.5
            continue
        if lu < LUFS - 1.5 and not komp:  # kısa klip sınırlayıcıda kısık kaldı: kompresörle yeniden
            komp = True
            continue
        break
    shutil.move(str(ara), hedef)
    return {"sure": round(s, 3), "orijinal_tahmin": round(orijinal, 3), "oran": round(s / orijinal, 2),
            "tempo": round(tempo, 3), "lufs": lu, "tepe_dbtp": tp, "kompresor": komp}


def metin_varyanti(metin, i, acil=False):
    """Metni noktalamayla destekler; tek kelimede sonraki denemelerde noktalamayı çeşitlendirir.
    Acil metinde ünlem korunur."""
    m = metin.strip()
    if acil and m.endswith("!"):
        return m
    if len(m.split()) == 1:
        kok = m.rstrip(".!?,")
        return kok + [".", ".", "!", "...", "."][i]
    return m if re.search(r"[.!?]$", m) else m.rstrip(",;:") + "."


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--rol", action="append", help="yalnızca bu ses anahtarları (ör. BETTY)")
    p.add_argument("--sinir", type=int, default=0, help="test için rol başına en çok N metin")
    p.add_argument("--deneme", type=int, default=DENEME, help="okunuş başına deneme sayısı (varsayılan 5)")
    p.add_argument("--anahtarlar", help="yalnızca bu dosyadaki (satır başına bir) önbellek anahtarlarını "
                                        "yeniden üret")
    p.add_argument("--yeniden", choices=["yedek", "dusuk"],
                   help="yedek: eski sürümde başka sese düşmüş metinleri; dusuk: düşük puanlı metinleri "
                        "yeniden üret")
    p.add_argument("--ucak", action="store_true", help="v1.0 rolleri yerine uçak modları (ucak_ortak.py)")
    a = p.parse_args()
    if a.ucak:
        import ucak_ortak
        globals()["o"] = ucak_ortak
    cfg = json.loads((o.KOK / "config.json").read_text(encoding="utf-8"))
    os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ["PATH"]
    sesler = o.sesler()
    o.ONBELLEK.mkdir(parents=True, exist_ok=True)
    gecici = o.ONBELLEK / "_gecici"
    shutil.rmtree(gecici, ignore_errors=True)
    gecici.mkdir()
    olcum_yol = o.ONBELLEK / "_olcum.json"
    olcum = json.loads(olcum_yol.read_text(encoding="utf-8")) if olcum_yol.is_file() else {}

    # benzersiz (ses, metin) işleri
    isler = {}
    for mod, rs in o.tum_satirlar().items():
        for r in rs:
            if r["ses"] == "PLAYER" or (a.rol and r["ses"] not in a.rol):
                continue
            tanim = o.ses_tanimi(sesler, r)
            k = o.anahtar(tanim, r["okunus"])
            i = isler.setdefault(k, {"ses": r["ses"], "tanim": tanim, "okunus": r["okunus"], "ingilizce": set(),
                                     "ozel": False})
            i["ingilizce"].add(r["ingilizce"])
            i["ozel"] |= r["dcs_yolu"].split("/")[-2] in OZEL_KLASORLER
    if a.sinir:
        say = {}
        isler = {k: v for k, v in isler.items() if (say.__setitem__(v["ses"], say.get(v["ses"], 0) + 1)
                                                    or say[v["ses"]] <= a.sinir)}
    sade = sade_okunuslar()
    if a.yeniden:
        eski = o.ONBELLEK / f"_eski_{a.yeniden}"
        eski.mkdir(exist_ok=True)
        for k in isler:
            v = olcum.get(k, {})
            if (v.get("yedek") if a.yeniden == "yedek"
                    else v.get("dusuk_puan")):
                if (o.ONBELLEK / f"{k}.ogg").is_file():
                    shutil.move(str(o.ONBELLEK / f"{k}.ogg"), eski / f"{k}.ogg")
                olcum[k].setdefault("onceki", {x: v.get(x) for x in ("kaynak", "benzerlik", "deneme_sayisi")})
    if a.anahtarlar:
        eski = o.ONBELLEK / "_eski_anahtar"
        eski.mkdir(exist_ok=True)
        for k in Path(a.anahtarlar).read_text(encoding="utf-8").split():
            if k not in isler:
                raise SystemExit(f"bilinmeyen anahtar: {k}")
            if (o.ONBELLEK / f"{k}.ogg").is_file():
                shutil.move(str(o.ONBELLEK / f"{k}.ogg"), eski / f"{k}.ogg")
            v = olcum.get(k, {})
            olcum.setdefault(k, {}).setdefault("onceki", {x: v.get(x) for x in ("kaynak", "benzerlik", "deneme_sayisi")})
    eksik = [k for k in isler if not (o.ONBELLEK / f"{k}.ogg").is_file()]
    print(f"{len(isler)} benzersiz metin; üretilecek {len(eksik)}", flush=True)
    eksik.sort(key=lambda k: (isler[k]["tanim"]["tip"], isler[k]["ses"]))

    # özgün sürelerin referans seslerini önceden ve paralel indir (önbellekte olanlar atlanır)
    with ThreadPoolExecutor(8) as havuz:
        list(havuz.map(lambda k: orijinal_sure(isler[k]["ingilizce"], gecici),
                       {max(isler[k]["ingilizce"], key=len): k for k in eksik}.values()))
    print("süre referansları hazır", flush=True)
    xt = wh = None
    bas = time.time()
    for n, k in enumerate(eksik, 1):
        it = isler[k]
        t = it["tanim"]
        orijinal = orijinal_sure(it["ingilizce"], gecici)
        kayit = {"ses": it["ses"], "okunus": it["okunus"], "ingilizce": sorted(it["ingilizce"])}
        hedef = o.ONBELLEK / f"{k}.ogg"
        if t["tip"] == "edge":
            mp3 = gecici / f"{k}.mp3"
            # acil mesaj (Kule/AWACS): yalnız edge-tts hızı hafifçe artar, ses aynı
            asyncio.run(edge(it["okunus"], t["ses"], mp3, ACIL_EDGE_HIZ if t.get("ton") == "acil" else "+5%"))
            kayit.update({"kaynak": t["ses"], **sonislem(mp3, hedef, t["telsiz"], orijinal)})
        else:
            import numpy as np
            import xtts_ortak as x
            if xt is None:
                xt, wh = x.Xtts(), x.Whisper()
            ozel = it["ozel"]
            esik = ESIK_OZEL if ozel else ESIK

            def olcut(h, duyulan):
                return puan(ozel, h, duyulan)

            hedefler = [it["okunus"]] + sorted(it["ingilizce"])  # fonetik terimler İngilizce de yazılabilir
            acil = t.get("ton") == "acil"
            deneme = max(a.deneme, ACIL_DENEME) if acil else a.deneme
            plan = [(it["okunus"], 1000 + i, i % 5) for i in range(deneme)]
            sd = sade.get((it["ses"], it["okunus"]))
            if sd:  # bu konuşmacı için sadeleştirilmiş okunuşla 5 deneme daha
                # önce sade_ara'nın yazımı seçtiği seed'ler (3000, 3001), sonra yenileri
                seedler = [3000, 3001] + [2000 + i for i in range(max(deneme - 2, 0))]
                plan += [(sd, seed, i % 5) for i, seed in enumerate(seedler)]
                hedefler.append(sd)
            ipucu = it["okunus"].rstrip(".,!?")
            denemeler, en_iyi, gecenler = [], None, []
            for okunus, seed, i in plan:
                metin = metin_varyanti(okunus, i, acil)
                w = xt.uret(metin, t["konusmaci"], seed=seed, enable_text_splitting=len(metin) > 180,
                            **(ACIL_XTTS if acil else {}))
                ham = len(w) / x.XTTS_SR
                if ham > 4 * orijinal + 4:  # kontrolden çıkmış üretim
                    denemeler.append({"seed": seed, "metin": metin, "benzerlik": 0.0, "not": "aşırı uzun"})
                    continue
                _, kelimeler = wh.yaz(w, x.XTTS_SR, kelime_zamani=True, ipucu=ipucu)
                _, onek, son = x.en_iyi_onek(hedefler, kelimeler, olcut)
                adaylar = []
                for pay in (0.08, 0.2):  # sondaki fazladan sesi kırpılmış hâller (dar ve geniş pay)
                    if son is not None and son + pay < ham:
                        adaylar.append(w[: int((son + pay) * x.XTTS_SR)])
                adaylar.append(w)  # kırpılmamış hâl (kısa sözcüklerde Whisper'ın bitiş zamanı erken olabilir)
                # Puan, son işlemden (kırpma, telsiz filtresi, yükseklik) geçmiş NİHAİ dosyada ölçülür;
                # kısa klipler için başa/sona 0,5 sn sessizlik eklenerek Whisper'a verilir.
                b, duyulan, dosya, meta, secilen, ham_sec = -1.0, "", None, None, None, None
                for j, aday in enumerate(adaylar):
                    wav = gecici / f"{k}_{len(denemeler)}_{j}.wav"
                    x.wav_yaz(wav, np.concatenate([np.zeros(int(0.05 * x.XTTS_SR), np.float32), aday]), x.XTTS_SR)
                    ogg = wav.with_suffix(".ogg")
                    m = sonislem(wav, ogg, t["telsiz"], orijinal)
                    d_ = wh.dosya_yaz(ogg, ipucu=ipucu)
                    bj = max(olcut(h, d_) for h in hedefler)
                    if bj > b + 1e-9:  # eşitlikte kırpılmış hâl (önce gelen) kalır
                        b, duyulan, dosya, meta, secilen, ham_sec = bj, d_, ogg, m, j, aday
                    if b >= 1.0 - 1e-9:  # tam puan: eşitlikte önce gelen kazandığı için kalan adaylar sonucu değiştirmez
                        break
                denemeler.append({"seed": seed, "metin": metin, "duyulan": duyulan, "benzerlik": round(b, 3),
                                  "kirpildi": secilen is not None and secilen < len(adaylar) - 1})
                if en_iyi is None or b > en_iyi[0]:
                    en_iyi = (b, dosya, metin, meta)
                if b >= esik:
                    if not acil:
                        break
                    # acil: kontrolden geçen birkaç deneme toplanır, en enerjik olanı seçilir
                    gecenler.append({"b": round(b, 3), "dosya": dosya, "metin": metin, "meta": meta,
                                     **enerji_olc(ham_sec, it["okunus"], meta["sure"])})
                    if len(gecenler) >= ACIL_ADAY:
                        break
            enerji = None
            if acil and gecenler:
                sec = en_enerjik(gecenler)
                en_iyi = (sec["b"], sec["dosya"], sec["metin"], sec["meta"])
                enerji = {"aday_sayisi": len(gecenler), "secilen": {x: sec[x] for x in ENERJI_OLCULERI},
                          "adaylar": [{x: g[x] for x in ENERJI_OLCULERI} for g in gecenler]}
            if en_iyi is None:
                raise RuntimeError(f"{it['ses']}: {it['okunus']!r} için hiçbir deneme kullanılabilir değil")
            kayit["denemeler"] = denemeler
            shutil.move(str(en_iyi[1]), hedef)
            kayit.update({"kaynak": f"xtts:{t['konusmaci']}", "benzerlik": round(en_iyi[0], 3), "esik": esik,
                          "ozel_isim": ozel, "kullanilan_metin": en_iyi[2], "deneme_sayisi": len(denemeler),
                          "yeniden_uretildi": len(denemeler) > 1, "yedek": False, "nihai_dosyada_olculdu": True,
                          "dusuk_puan": en_iyi[0] < esik, "acil": acil, **en_iyi[3]})
            if enerji:
                kayit["enerji"] = enerji
            if k in olcum and "onceki" in olcum[k]:
                kayit["onceki"] = olcum[k]["onceki"]
        olcum[k] = kayit
        for f in gecici.glob(f"{k}*"):
            f.unlink()
        if n % 25 == 0 or n == len(eksik):
            olcum_yol.write_text(json.dumps(olcum, ensure_ascii=False, indent=1), encoding="utf-8")
            g = time.time() - bas
            print(f"   {n}/{len(eksik)}  kalan ~{g / n * (len(eksik) - n) / 60:.0f} dk", flush=True)
    olcum_yol.write_text(json.dumps(olcum, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(gecici, ignore_errors=True)
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
