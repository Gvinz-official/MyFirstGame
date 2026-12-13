#!/usr/bin/env python3
"""Вывески магазинов Центральной площади (PIL, без внешних ассетов).

Пишет assets/textures/pictures/sq_shop_<k>.png (MEMORY: свежая краска) и sq_shop_<k>_old.png
(REALITY: облезлая, в потёках, часть букв осыпалась)."""
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "textures", "pictures"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SHOPS = [("БУЛОЧНАЯ", (96, 40, 30)), ("АПТЕКА", (28, 80, 60)), ("КНИГИ", (40, 50, 90)),
         ("ЧАСЫ · РЕМОНТ", (60, 45, 30)), ("ЦВЕТЫ", (70, 30, 60)), ("ГАСТРОНОМ", (30, 60, 45)),
         ("ФОТОАТЕЛЬЕ", (35, 35, 40)), ("ИГРУШКИ", (110, 60, 20)), ("ОПТИКА", (25, 55, 85)),
         ("МОЛОКО", (45, 75, 95)), ("ОБУВЬ", (80, 40, 35)), ("ГАЛАНТЕРЕЯ", (55, 50, 70))]
W, H = 1024, 192


def sign(text, bg):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    gold = (226, 196, 128)
    d.rectangle((10, 10, W - 11, H - 11), outline=gold, width=5)
    d.rectangle((22, 22, W - 23, H - 23), outline=tuple(int(c * 0.8) for c in gold), width=2)
    size = 110
    f = ImageFont.truetype(FONT, size)
    while d.textlength(text, font=f) > W - 120:
        size -= 4
        f = ImageFont.truetype(FONT, size)
    tw = d.textlength(text, font=f)
    box = d.textbbox((0, 0), text, font=f)
    y = (H - (box[3] - box[1])) / 2 - box[1]
    d.text(((W - tw) / 2 + 3, y + 3), text, font=f, fill=(20, 15, 10))     # тень букв
    d.text(((W - tw) / 2, y), text, font=f, fill=gold)
    return im


def aged(im, seed):
    rnd = random.Random(seed)
    im = ImageEnhance.Color(im).enhance(0.4)
    im = ImageEnhance.Brightness(im).enhance(0.7)
    d = ImageDraw.Draw(im)
    # Облезшая краска: пятна грунта.
    for _ in range(40):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r = rnd.randint(4, 22)
        d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(70, 64, 56))
    # Потёки сверху вниз.
    streak = Image.new("L", im.size, 0)
    sd = ImageDraw.Draw(streak)
    for _ in range(26):
        x = rnd.randrange(W)
        sd.line((x, 0, x + rnd.randint(-6, 6), rnd.randint(H // 3, H)), fill=rnd.randint(60, 140),
                width=rnd.randint(3, 9))
    streak = streak.filter(ImageFilter.GaussianBlur(3))
    im = Image.composite(Image.new("RGB", im.size, (40, 36, 30)), im, streak)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for k, (text, bg) in enumerate(SHOPS):
        im = sign(text, bg)
        im.save(os.path.join(OUT, f"sq_shop_{k}.png"))
        aged(im, 50 + k).save(os.path.join(OUT, f"sq_shop_{k}_old.png"))
    print("ok", len(SHOPS), "signs")
    # Табличка над лестницей в вестибюле ратуши.
    sign("ГОРОДСКОЙ АРХИВ  ↓", (40, 34, 30)).save(os.path.join(OUT, "sq_archive_sign.png"))
    print("ok archive sign")


if __name__ == "__main__":
    main()
