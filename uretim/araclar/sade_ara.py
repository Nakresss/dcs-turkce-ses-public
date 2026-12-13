"""Düşük puanlı XTTS metinleri için konuşmacıya özel sadeleştirilmiş okunuş arar (.venv_xtts içinde).

Her (konuşmacı, okunuş) için aday yazımlar (elle yazılmış ADAYLAR + genel varyantlar) 2 seed ile
üretilir; Whisper (hedef metin ipucuyla) ve xtts_uret.puan ile ORİJİNAL okunuşa göre puanlanır.
Mevcut en iyi puanı geçen en iyi aday satirlar/sade_okunus.csv'ye yazılır; xtts_uret --yeniden dusuk
bu adayla en çok 3 deneme daha yapar. Aday ses dosyası kaydedilmez (yalnız yazım seçilir).
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v04_ortak as o  # noqa: E402
import xtts_uret as u  # noqa: E402

# Okunuşun anlamını değiştirmeyen, XTTS'nin daha net söylediği yazımlar.
ADAYLAR = {
    "Örs": ["Örrs", "Öörs", "Örs!", "Ö-rs"],
    "Gudauta": ["Gudavuta", "Guda-uta", "Gu da u ta", "Gudaa uta"],
    "Ayışığı": ["Ay ışığı", "Ay, ışığı", "Ayı şığı"],
    "Et Tanf": ["Et Tanef", "Ettanf", "Et, Tanf"],
    "Tabka": ["Tab ka", "Taabka", "Tabkaa"],
    "ka elli": ["Ka, elli", "Kaa elli", "Ka elli."],
    "mark bir": ["Mark, bir", "Mark biir", "Mark bir."],
    "bulls'a göre": ["Bulsa göre", "Bulls'a göre.", "Bul sa göre"],
    "pist": ["Pisst", "Piist", "Pist!"],
    "İğne": ["İine", "İ-ne", "İğne!"],
    "Engerek": ["Engeerek", "En gerek", "Engerrek"],
    "güney": ["Güneey", "Gü ney", "Güney!"],
    "doğu": ["Doou", "Doğuu", "Doğu!"],
    "le de on": ["Le, de, on", "Lede on", "Le de, on."],
    "Romeo": ["Ro meo", "Romio", "Romeyo"],
    "Hariri": ["Harriri", "Ha riri", "Hariiri"],
    "mi yirmi dört": ["Mii yirmi dört", "Mi, yirmi dört"],
    "mi sekiz": ["Mii sekiz", "Mi, sekiz"],
    "u te se": ["U, te, se", "Uu te se"],
    "Ceysov a": ["Ceysov, a", "Ceysof a", "Cey sov a"],
    "on beş": ["Onbeş", "On, beş", "On beeş"],
    "on iki": ["Oniki", "On, iki", "On ikii"],
    "on bir": ["Onbir", "On, bir"],
    "on dört": ["Ondört", "On, dört"],
    "on dokuz": ["Ondokuz", "On, dokuz"],
    "on sekiz": ["Onsekiz", "On, sekiz"],
    "iki bin": ["İkibin", "İki, bin", "İki biin"],
    "üç bin": ["Üçbin", "Üç, bin", "Üç biin"],
    "bin": ["Biin", "Bin!"],
    "kırk": ["Kırrk", "Kırk!"],
    "Tılsım": ["Tıl sım", "Tılsımm", "Tıl-sım"],
    "Minvodı": ["Min vodı", "Minvodı!", "Min, vodı"],
    "bir": ["Biir", "Bir!"],
    "Kırımsk": ["Kırım sk", "Kırımısk", "Kı rımsk"],
    "Kolhi": ["Kol hi", "Kolhii"],
    "altı yüz": ["Altıyüz", "Altı, yüz"],
    "dalış": ["Dalışş", "Da lış"],
    "mi sekiz": ["Mii sekiz", "Mi, sekiz", "Mi sekiz!"],
    "Şrayk a": ["Şrayk, a", "Şirayk a"],
    "fab yüz": ["Fab, yüz", "Faab yüz"],
    "Tılsım": ["Tıl sım", "Tılsımm"],
    "u ge": ["U, ge", "Uu ge"],
    "bulsay'e göre": ["Bulsaye göre", "Bul sa ye göre"],
    "Foks iki": ["Foks, iki", "Fooks iki"],
    "Foks üç": ["Foks, üç", "Fooks üç"],
    "üç yüz": ["Üçyüz", "Üç, yüz", "Üç yüüz"],
    "on altı": ["Onaltı", "On, altı", "On altıı"],
    "mil": ["Miil", "Mill", "Mil!"],
    "tek uçak": ["Tek, uçak", "Teek uçak", "Tekuçak"],
    "Deldi": ["Delldi", "Del di", "Deeldi"],
    "Gemide görüş altı mil": ["Gemide görüş, altı mil", "Gemide görüş altı, mil", "Gemide görüş: altı mil."],
    "Tomket, top": ["Tom ket, top", "Tomkeet, top"],
    "Üsse dön": ["Üsse, dön", "Üsse dönn"],
}


def adaylar(okunus):
    kok = okunus.rstrip(".,!?")
    son = okunus[len(kok):]
    liste = list(ADAYLAR.get(kok, []))
    if not liste:  # genel: sözcükleri virgülle ayır, ilk harfi büyüt
        k = kok[:1].upper() + kok[1:]
        liste = [k, ", ".join(k.split())] if " " in k else [k + "!", k + "..."]
    liste = [a if a[-1:] in ".,!?" else a + (son or ".") for a in liste]
    return [a for a in dict.fromkeys(liste) if a != okunus]


def main():
    import os
    import xtts_ortak as x
    cfg = json.loads((o.KOK / "config.json").read_text(encoding="utf-8"))
    os.environ["PATH"] = cfg["ffmpeg_dir"] + os.pathsep + os.environ["PATH"]
    import ucak_ortak
    sesler = {**ucak_ortak.sesler(), **o.sesler()}
    olcum = json.loads((o.ONBELLEK / "_olcum.json").read_text(encoding="utf-8"))
    isler = {}
    for v in olcum.values():
        if v.get("dusuk_puan"):
            isler[(v["ses"], v["okunus"])] = v
    mevcut = u.sade_okunuslar()
    print(f"{len(isler)} düşük puanlı (konuşmacı, okunuş)", flush=True)
    xt, wh = x.Xtts(), x.Whisper()
    secim = dict(mevcut)
    for (ses, okunus), v in sorted(isler.items()):
        t = sesler[ses]
        hedefler = [okunus] + v["ingilizce"]
        ipucu = okunus.rstrip(".,!?")
        en = (v["benzerlik"], None)
        for aday in adaylar(okunus):
            for seed in (3000, 3001):
                wav = xt.uret(aday, t["konusmaci"], seed=seed)
                duyulan, _ = wh.yaz(wav, x.XTTS_SR, ipucu=ipucu)
                b = max(u.puan(v["ozel_isim"], h, duyulan) for h in hedefler)
                if b > en[0] + 1e-9:
                    en = (b, aday)
        print(f"  {ses:6} {okunus!r:22} {v['benzerlik']:.2f} -> {en[0]:.2f} {en[1]!r}", flush=True)
        if en[1]:
            secim[(ses, okunus)] = en[1]
    with open(u.SADE_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ses", "okunus", "sade"])
        for (ses, okunus), sd in sorted(secim.items()):
            w.writerow([ses, okunus, sd])
    print(f"{len(secim)} sadeleştirme yazıldı: {u.SADE_CSV}", flush=True)


if __name__ == "__main__":
    main()
