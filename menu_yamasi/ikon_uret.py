"""TurkceMenuYamasi.exe ikonu (ikon.ico): lacivert zemin, beyaz telsiz dalgaları, kırmızı "TR".

Kullanım: python ikon_uret.py   (Pillow gerekir)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

B = 256


def ciz():
    im = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, B - 8, B - 8], radius=48, fill=(18, 42, 84, 255))
    cx, cy = 128, 104
    for r, w in ((26, 14), (56, 14), (86, 14)):
        d.arc([cx - r, cy - r, cx + r, cy + r], start=215, end=325, fill=(255, 255, 255, 255), width=w)
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(255, 255, 255, 255))
    try:
        f = ImageFont.truetype("arialbd.ttf", 84)
    except OSError:
        f = ImageFont.load_default()
    d.text((cx, 192), "TR", font=f, fill=(227, 10, 23, 255), anchor="mm")
    return im


if __name__ == "__main__":
    hedef = Path(__file__).with_name("ikon.ico")
    ciz().save(hedef, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print(hedef)
