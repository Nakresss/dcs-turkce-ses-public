"""Kurulu ses modlarını denetler (salt okunur).

Her mod için: CSV satırı, benzersiz kayıt, kurulu dosya; eksik, boş (0 bayt), bozuk/sıfır süreli,
içeriği önbellekteki kaynağıyla uyuşmayan ve yalnızca harf büyüklüğüyle çakışan dosyalar.
Ayrıca benzersiz kayıtların hangi modlarda paylaşıldığını sayar.
Kullanım: python araclar/denetle.py
"""
import collections
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toplu_uret as t  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
MODLAR = Path(os.environ["USERPROFILE"]) / "Saved Games/DCS/Mods/resource"
CSVLER = {"TurkceSesModu_ATC": [KOK.parent / "satirlar/atc_ceviri.csv"]}
for c in sorted((KOK.parent / "satirlar/roller").glob("TurkceSesModu_*.csv")):
    CSVLER[c.stem] = [c]


def sha(p):
    return hashlib.sha1(p.read_bytes()).hexdigest()


def sure(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def main():
    cfg = json.loads((KOK / "config.json").read_text(encoding="utf-8"))
    os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ["PATH"]
    onb = KOK / "cikti/_onbellek"

    kullanan = collections.defaultdict(set)
    satirlar_mod = {}
    for mod, csvler in CSVLER.items():
        s = t.satirlari_oku([str(c) for c in csvler])
        for r in s:
            r["anahtar"] = t.anahtar(r["okunus"])
            kullanan[r["anahtar"]].add(mod)
        satirlar_mod[mod] = s

    # benzersiz kayıtlar: süre ve bütünlük
    kaynak_hash, kaynak_sure = {}, {}
    for k in kullanan:
        p = onb / f"{k}.ogg"
        if p.is_file():
            kaynak_hash[k] = sha(p)
            kaynak_sure[k] = sure(p)
    bozuk_kaynak = [k for k in kullanan if kaynak_sure.get(k, 0) <= 0.05]

    print("| Mod | CSV satırı | Benzersiz kayıt | Yalnız bu modda | Kurulu .ogg | Eksik | Boş (0 B) | "
          "Sıfır süre/bozuk | İçerik uyuşmazlığı | Harf çakışması |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    top = collections.Counter()
    for mod, s in satirlar_mod.items():
        kok = MODLAR / mod / "Sounds"
        anah = {r["anahtar"] for r in s}
        yalniz = sum(1 for k in anah if kullanan[k] == {mod})
        kurulu = list(kok.rglob("*.ogg")) if kok.is_dir() else []
        harf = collections.Counter(r["dcs_yolu"].lower() for r in s)
        cakisma = sum(n - 1 for n in harf.values() if n > 1)
        eksik = bos = sifir = uyusmaz = 0
        gorulen = set()
        for r in s:
            yol = kok / r["dcs_yolu"]
            if r["dcs_yolu"].lower() in gorulen:
                continue
            gorulen.add(r["dcs_yolu"].lower())
            if not yol.is_file():
                eksik += 1
                continue
            if yol.stat().st_size == 0:
                bos += 1
                continue
            if kaynak_sure.get(r["anahtar"], 0) <= 0.05:
                sifir += 1
            if sha(yol) != kaynak_hash.get(r["anahtar"]):
                uyusmaz += 1
        satir = [mod, len(s), len(anah), yalniz, len(kurulu), eksik, bos, sifir, uyusmaz, cakisma]
        print("| " + " | ".join(str(x) for x in satir) + " |")
        top.update(dict(zip(["csv", "kurulu"], [len(s), len(kurulu)])))

    paylasim = collections.Counter(len(m) for m in kullanan.values())
    sureler = sorted(kaynak_sure.values())
    print(f"\nToplam CSV satırı {top['csv']}, kurulu dosya {top['kurulu']}, benzersiz kayıt {len(kullanan)}"
          f" (önbellekte {len(kaynak_hash)}), bozuk/sıfır süreli kaynak {len(bozuk_kaynak)}")
    print("Bir kaydın kaç modda kullanıldığı:", dict(sorted(paylasim.items())))
    print(f"Kayıt süreleri: en kısa {sureler[0]:.2f} s, ortanca {sureler[len(sureler) // 2]:.2f} s, "
          f"en uzun {sureler[-1]:.2f} s")
    tekrar_kullanim = top["csv"] / max(1, len(kullanan))
    print(f"Ortalama: bir kayıt {tekrar_kullanim:.1f} dosyaya kopyalanmış")


if __name__ == "__main__":
    main()
