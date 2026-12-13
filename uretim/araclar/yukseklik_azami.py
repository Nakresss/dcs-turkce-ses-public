"""Hazır .ogg dosyalarını yeniden üretmeden en yüksek temiz seviyeye çıkarır (.venv_xtts: numpy, scipy, soundfile).

Zincir: hafif kompresör -> faz döndürme -> kazanç (hedef -5 LUFS) -> öngörülü true-peak sınırlayıcı (-0,5 dBTP).
 - Kompresör: oran 2, eşik konuşmanın kendi seviyesine göre; kelimeler arası seviye farkını azaltır.
 - Faz döndürme: yayıncılıktaki tüm geçiren süzgeç; tınıyı değiştirmeden konuşmanın asimetrik tepelerini dengeler.
 - Sınırlayıcı: 4x örneklemede tepe ölçer, kazancı üç kademede (30, 5 ve 0,5 ms pencere) indirir; dalga biçimi
   kırpılmaz (clipping yok).
 - Bozulma koruması: sınırlayıcı çıkışının, girişin kazanç uygulanmış hâlinden sapması (20 ms çerçevelerde artık
   enerji) BOZULMA_SINIRI'nı aşmayan en yüksek kazanç kullanılır. Konuşmanın tepe/ortalama oranı yüksek olduğu için
   dosyaların çoğu bu sınıra -5 LUFS'tan önce ulaşır.
Son .ogg çözülüp yeniden ölçülür: tepe > -0,5 dBTP ise tavan düşürülüp yeniden yazılır; tam ölçek örnek
(clipping) varsa hata verir.
Kullanım: python araclar/yukseklik_azami.py <kaynak_kök> <hedef_kök> [--olcum olcum.json]
"""
import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from scipy.signal import lfilter, resample_poly

HEDEF, TAVAN = -5.0, -0.5
BOZULMA_SINIRI = -18.0  # dB (kazanca göre artık enerji)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-9))


def k_agirlik(x, sr):
    """ITU-R BS.1770 ön filtreleri (örnekleme hızına göre katsayılar)."""
    def biquad(f0, q, kazanc=None):
        k = np.tan(np.pi * f0 / sr)
        if kazanc is None:  # yüksek geçiren
            a0 = 1 + k / q + k * k
            return [1.0, -2.0, 1.0], [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
        vh = 10 ** (kazanc / 20)
        vb = vh ** 0.4996667741545416
        a0 = 1 + k / q + k * k
        return ([(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0],
                [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0])
    for b, a in (biquad(1681.974450955533, 0.7071752369554196, 3.999843853973347),
                 biquad(38.13547087602444, 0.5003270373238773)):
        x = lfilter(b, a, x)
    return x


def lufs(x, sr):
    """Tümleşik yükseklik. Kısa klip, dcs_tr_ses.lufs_olc gibi art arda çalınmış sayılır."""
    x = np.tile(x, max(1, int(np.ceil(4 * sr / len(x)))))
    e = np.concatenate([[0.0], np.cumsum(k_agirlik(x, sr) ** 2)])
    blok, adim = int(0.4 * sr), int(0.1 * sr)
    i = np.arange(0, len(x) - blok + 1, adim)
    g = (e[i + blok] - e[i]) / blok
    g = g[g > 10 ** ((-70 + 0.691) / 10)]
    if not len(g):
        return -70.0
    g = g[g > g.mean() * 0.1]
    return float(-0.691 + 10 * np.log10(g.mean()))


def tepe_zarfi(x):
    y = np.abs(resample_poly(np.pad(x, 16), 4, 1))[64:-64]
    return np.maximum(maximum_filter1d(y, 5)[::4][:len(x)], np.abs(x))


def kompresor(x, sr):
    seviye = np.sqrt(uniform_filter1d(x * x, int(0.02 * sr)) + 1e-12)
    d = db(maximum_filter1d(seviye, int(0.03 * sr)))
    esik = 20 * np.log10(np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2)) + 1e-9) - 6 if np.any(np.abs(x) > 0.02) else -20
    kis = np.maximum(d - esik, 0) * 0.5  # oran 2
    return x * 10 ** (-uniform_filter1d(kis, int(0.03 * sr)) / 20)


def faz_dondur(x, sr, f=200.0, kademe=4):
    w = 2 * np.pi * f / sr
    al = np.sin(w) / 1.4
    a = [1 + al, -2 * np.cos(w), 1 - al]
    for _ in range(kademe):
        x = lfilter(a[::-1], a, x)
    return x


def sinirla(x, sr, tavan):
    for sure, us in ((0.03, 0.5), (0.005, 0.5), (0.0005, 1.0)):
        n = int(sure * sr) | 1
        g = np.minimum(1.0, tavan / np.maximum(tepe_zarfi(x), 1e-9))
        # pencere minimumunun aynı uzunlukta ortalaması, o örneğin gerektirdiği kazancı asla aşmaz;
        # yavaş kademeler (us < 1) tepenin bir bölümünü alır, kalanı hızlı kademeye bırakır
        x = x * np.clip(uniform_filter1d(minimum_filter1d(g, n), n), 0, 1) ** us
    return x


def bozulma(giris, cikis, sr):
    """20 ms'lik çerçevelerde, çerçevenin en iyi kazancı çıkarıldıktan sonra kalan artık enerji (dB, ortalama)."""
    n = int(0.02 * sr)
    if len(giris) < 2 * n:
        return -99.0
    w = np.hanning(n)
    a = np.lib.stride_tricks.sliding_window_view(giris, n)[::n // 2] * w
    b = np.lib.stride_tricks.sliding_window_view(cikis, n)[::n // 2] * w
    e = (b * b).sum(1)
    sec = e / n > 1e-4
    if not sec.any():
        return -99.0
    a, b, e = a[sec], b[sec], e[sec]
    g = (a * b).sum(1) / ((a * a).sum(1) + 1e-12)
    return float(10 * np.log10(np.mean(((b - g[:, None] * a) ** 2).sum(1) / e) + 1e-10))


def isle(kaynak, hedef, sinir=BOZULMA_SINIRI):
    x, sr = sf.read(kaynak, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    once = lufs(x, sr)
    pay = int(0.02 * sr)  # faz döndürmenin kuyruğu ve sınırlayıcı penceresi için
    k = faz_dondur(kompresor(np.pad(x, (0, pay)), sr), sr)
    taban = lufs(k, sr)
    tavan = TAVAN - 0.1
    for _ in range(8):
        c = 10 ** (tavan / 20)

        def dene(kazanc):
            y = sinirla(k * 10 ** (kazanc / 20), sr, c)
            return y, lufs(y, sr), bozulma(k, y, sr)
        alt, ust = db(c) - db(tepe_zarfi(k).max()), HEDEF - taban + 12  # alt: sınırlayıcının hiç çalışmadığı kazanç
        kazanc, (y, l_, bz) = alt, dene(alt)
        for _ in range(9):  # iki koşulu (<= -5 LUFS, bozulma sınırı) sağlayan en yüksek kazanç
            orta = (alt + ust) / 2
            s = dene(orta)
            if s[1] <= HEDEF and s[2] <= sinir:
                alt = kazanc = orta
                y, l_, bz = s
            else:
                ust = orta
        hedef.parent.mkdir(parents=True, exist_ok=True)
        gecici = hedef.with_name(hedef.name + ".tmp")
        sf.write(gecici, y, sr, format="OGG", subtype="VORBIS", compression_level=0.3)
        z, _ = sf.read(gecici, dtype="float64")
        tp = float(db(tepe_zarfi(z).max()))
        if tp <= TAVAN:
            break
        tavan -= tp - TAVAN + 0.05
    else:
        raise RuntimeError(f"{kaynak}: tepe {tp:.2f} dBTP, tavanın altına inmedi")
    if np.abs(z).max() >= 0.999:
        raise RuntimeError(f"{kaynak}: clipping")
    os.replace(gecici, hedef)
    kisma = kazanc + float(db(tepe_zarfi(k).max())) - tavan  # sınırlayıcının indirdiği en yüksek tepe
    return {"once": round(once, 2), "lufs": round(lufs(z, sr), 2), "tepe": round(tp, 2), "bozulma": round(bz, 1),
            "en_cok_kisma": round(float(kisma), 2), "sinirlayici": bool(kisma > 0.1), "sure": round(len(z) / sr, 2)}


def _is(a):
    return a[2], isle(Path(a[0]), Path(a[1]))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("kaynak", type=Path)
    p.add_argument("hedef", type=Path)
    p.add_argument("--olcum", type=Path)
    p.add_argument("--islem", type=int, default=max(1, (os.cpu_count() or 4) // 2))
    a = p.parse_args()
    if a.kaynak.resolve() == a.hedef.resolve():
        sys.exit("kaynak ve hedef aynı olamaz (aynı dosya iki kez işlenmesin)")
    dosyalar = sorted(a.kaynak.rglob("*.ogg"))
    with ProcessPoolExecutor(a.islem) as h:
        sonuc = dict(h.map(_is, [(str(f), str(a.hedef / f.relative_to(a.kaynak)), f.relative_to(a.kaynak).as_posix())
                                 for f in dosyalar], chunksize=8))
    if a.olcum:
        a.olcum.write_text(json.dumps(sonuc, ensure_ascii=False, indent=0), encoding="utf-8")
    v = np.array([s["lufs"] for s in sonuc.values()])
    print(f"{len(v)} dosya: LUFS ortalama {v.mean():.2f}, en düşük {v.min():.2f}, en yüksek {v.max():.2f}; "
          f"en yüksek tepe {max(s['tepe'] for s in sonuc.values()):.2f} dBTP; "
          f"sınırlayıcı devrede: {sum(s['sinirlayici'] for s in sonuc.values())}")


if __name__ == "__main__":
    main()
