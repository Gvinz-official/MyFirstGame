#!/usr/bin/env python3
"""Фон журнала воспоминаний: разворот старой тёмной тетради (Pillow, процедурно, сторонних ассетов нет).

Запуск: python3 tools/generate_ui_journal.py  → assets/ui/journal_paper.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "ui", "journal_paper.png"))
W, H = 1280, 760
rnd = random.Random(7)

base = Image.new("RGB", (W, H), (34, 28, 22))
px = base.load()
# Волокна бумаги и неравномерный тон.
noise = Image.effect_noise((W // 4, H // 4), 28).resize((W, H), Image.BICUBIC)
fibres = Image.effect_noise((W, H), 18).filter(ImageFilter.GaussianBlur(0.6))
img = Image.merge("RGB", [Image.blend(base.getchannel(c), Image.blend(noise, fibres, 0.5), 0.18) for c in "RGB"])
img = Image.blend(img, Image.new("RGB", (W, H), (40, 32, 24)), 0.45)

d = ImageDraw.Draw(img, "RGBA")
# Пятна и потёки.
for _ in range(26):
    x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.randint(30, 140)
    d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(18, 12, 8, rnd.randint(14, 34)))
for _ in range(10):                                   # кольца от чашки
    x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.randint(40, 70)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(20, 14, 9, 40), width=3)
# Линейки на правой странице.
for k in range(16):
    y = 150 + k * 34
    d.line([(W // 2 + 60, y), (W - 70, y)], fill=(120, 105, 85, 22), width=1)
# Корешок: тень сгиба посередине.
fold = Image.new("L", (W, H), 0)
fd = ImageDraw.Draw(fold)
for i in range(70):
    a = int(110 * (1 - i / 70) ** 2)
    fd.line([(W // 2 - i, 0), (W // 2 - i, H)], fill=a)
    fd.line([(W // 2 + i, 0), (W // 2 + i, H)], fill=a)
img = Image.composite(Image.new("RGB", (W, H), (8, 6, 4)), img, fold)
# Виньетка и потемневшие края.
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
for i in range(60):
    a = int(200 * (1 - i / 60) ** 2.2)
    vd.rectangle((i, i, W - 1 - i, H - 1 - i), outline=a)
img = Image.composite(Image.new("RGB", (W, H), (6, 4, 3)), img, vig)
# Неровный обрез: прозрачные зазубрины по краю.
img = img.convert("RGBA")
alpha = Image.new("L", (W, H), 255)
ad = ImageDraw.Draw(alpha)
for x in range(0, W, 6):
    ad.rectangle((x, 0, x + 6, rnd.randint(0, 5)), fill=0)
    ad.rectangle((x, H - rnd.randint(0, 5), x + 6, H), fill=0)
for y in range(0, H, 6):
    ad.rectangle((0, y, rnd.randint(0, 5), y + 6), fill=0)
    ad.rectangle((W - rnd.randint(0, 5), y, W, y + 6), fill=0)
img.putalpha(alpha.filter(ImageFilter.GaussianBlur(0.8)))
img.save(OUT)
print(OUT)
