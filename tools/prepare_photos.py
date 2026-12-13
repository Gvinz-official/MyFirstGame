#!/usr/bin/env python3
"""Готовит фотографии для уровней из исходников ElevenLabs (tools/source_images/).

- family_photo_restored / family_photo_torn: семейное фото Элиаса и Лины; у порванного — три рваные дыры
  ровно там, где лежат обрывки головоломки «Broken Photograph» (PhotoPieceA/B/C).
- class_photo_full / class_photo_missing: фото 2 «Б»; на «пропавшем» вместо Лины (второй ряд, вторая слева)
  выцветшее пустое пятно, табличка переписана по-русски.

Запуск: python3 tools/prepare_photos.py
"""
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "tools", "source_images")
OUT = os.path.join(ROOT, "assets", "textures", "pictures")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RNG = random.Random(7)


def aged(im, warm=1.0):
    """Старый отпечаток: чуть выцветший, тёплый, с пылинками и светлыми царапинами."""
    im = ImageEnhance.Color(im).enhance(0.8)
    im = ImageEnhance.Contrast(im).enhance(0.92)
    r, g, b = im.split()
    im = Image.merge("RGB", (r.point(lambda v: min(255, int(v * (1.0 + 0.04 * warm)))), g,
                             b.point(lambda v: int(v * (1.0 - 0.06 * warm)))))
    d = ImageDraw.Draw(im)
    w, h = im.size
    for _ in range(140):
        x, y = RNG.randrange(w), RNG.randrange(h)
        d.point((x, y), fill=(235, 230, 215))
    for _ in range(4):
        x = RNG.randrange(w)
        d.line([(x, 0), (x + RNG.randint(-30, 30), h)], fill=(220, 215, 200), width=1)
    return im


def torn_holes(im, holes):
    """holes — прямоугольники в долях (cx, cy, w, h) от центра снимка; рваные края, под ними тёмный картон."""
    w, h = im.size
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    for cx, cy, hw, hh in holes:
        x0, x1 = (0.5 + cx - hw / 2) * w, (0.5 + cx + hw / 2) * w
        y0, y1 = (0.5 - cy - hh / 2) * h, (0.5 - cy + hh / 2) * h
        pts = []
        n = 14
        for i in range(n):
            pts.append((x0 + (x1 - x0) * i / n, y0 + RNG.uniform(-10, 10)))
        for i in range(n):
            pts.append((x1 + RNG.uniform(-10, 10), y0 + (y1 - y0) * i / n))
        for i in range(n):
            pts.append((x1 - (x1 - x0) * i / n, y1 + RNG.uniform(-10, 10)))
        for i in range(n):
            pts.append((x0 + RNG.uniform(-10, 10), y1 - (y1 - y0) * i / n))
        d.polygon(pts, fill=255)
    # Белая кромка разрыва: бумага на сломе светлее.
    edge = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(7)), mask)
    im = Image.composite(Image.new("RGB", im.size, (226, 220, 204)), im, edge)
    return Image.composite(Image.new("RGB", im.size, (22, 19, 18)), im, mask)


def family():
    src = Image.open(os.path.join(SRC, "family_photo.png")).convert("RGB")
    im = aged(src.crop((160, 0, 1140, 720)).resize((1024, 752)))
    im.save(os.path.join(OUT, "family_photo_restored.jpg"), quality=90)
    # Те же места, что у HoleA/B/C в tools/build_apartment.py (снимок 0.6 × 0.44 м).
    holes = [(-0.17 / 0.6, 0.08 / 0.44, 0.16 / 0.6, 0.18 / 0.44),
             (0.16 / 0.6, -0.08 / 0.44, 0.18 / 0.6, 0.14 / 0.44),
             (0.02 / 0.6, 0.12 / 0.44, 0.12 / 0.6, 0.14 / 0.44)]
    torn_holes(im, holes).save(os.path.join(OUT, "family_photo_torn.jpg"), quality=90)


def class_photo():
    src = Image.open(os.path.join(SRC, "class_photo.png")).convert("RGB")
    d = ImageDraw.Draw(src)
    # Табличка: по-русски.
    d.rectangle((548, 576, 714, 680), fill=(28, 28, 30))
    font = ImageFont.truetype(FONT, 18)
    for i, line in enumerate(("ШКОЛА № 17", "2 «Б» КЛАСС", "2001 – 2002")):
        tw = font.getlength(line)
        d.text((631 - tw / 2, 588 + i * 30), line, font=font, fill=(222, 222, 214))
    full = aged(src.crop((64, 0, 1216, 720)), warm=0.6)
    full.save(os.path.join(OUT, "class_photo_full.jpg"), quality=90)
    # Без Лины: на её месте выцветшее пятно цвета стены, мягкие края.
    missing = full.copy()
    mask = Image.new("L", full.size, 0)
    md = ImageDraw.Draw(mask)
    ox = 64
    md.ellipse((222 - ox, 228, 352 - ox, 338), fill=255)          # голова с хвостиками
    md.rounded_rectangle((205 - ox, 318, 354 - ox, 398), 26, fill=255)  # плечи и туловище
    md.rounded_rectangle((205 - ox, 390, 264 - ox, 490), 18, fill=255)  # колени (рядом мальчик спереди)
    mask = mask.filter(ImageFilter.GaussianBlur(9))
    wall = full.crop((420 - ox, 10, 470 - ox, 40)).resize((1, 1)).getpixel((0, 0))
    blank = Image.new("RGB", full.size, wall)
    blank = Image.blend(blank, full.filter(ImageFilter.GaussianBlur(28)), 0.35)
    missing = Image.composite(blank, missing, mask)
    missing.save(os.path.join(OUT, "class_photo_missing.jpg"), quality=90)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    family()
    class_photo()
    print("ok")
