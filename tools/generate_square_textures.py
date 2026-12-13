#!/usr/bin/env python3
"""Текстуры Центральной площади (Pillow): циферблат башенных часов, вывески, афиши, окна с силуэтами.
Всё рисуется процедурно, сторонних ассетов нет. Подписи — шрифты DejaVu (свободная лицензия).

Запуск: python3 tools/generate_square_textures.py  → assets/textures/pictures/sq_*.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "textures", "pictures"))
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_C = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
RNG = random.Random(17)


def font(path, size):
    if not os.path.exists(path):
        path = SANS
    return ImageFont.truetype(path, size)


def grime(im, amount=0.25, seed=0):
    """Потёки и грязь: тёмные вертикальные разводы и пятна."""
    rnd = random.Random(seed)
    w, h = im.size
    layer = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(layer)
    for _ in range(int(40 * amount)):
        x = rnd.randrange(w)
        d.line([(x, rnd.randrange(h // 3)), (x + rnd.randint(-6, 6), h)], fill=rnd.randint(20, 70),
               width=rnd.randint(2, 10))
    for _ in range(int(60 * amount)):
        x, y, r = rnd.randrange(w), rnd.randrange(h), rnd.randint(4, 30)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(15, 50))
    layer = layer.filter(ImageFilter.GaussianBlur(4))
    dark = Image.new("RGB", im.size, (20, 18, 16))
    return Image.composite(dark, im.convert("RGB"), layer)


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, f"{name}.png"))
    print(name)


def clock_face():
    """Циферблат 1024: римские цифры, минутная шкала, эмаль с трещинами. Стрелки — отдельные модели."""
    S = 1024
    c = S / 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, S - 4, S - 4), fill=(40, 36, 30, 255))
    d.ellipse((28, 28, S - 28, S - 28), fill=(226, 218, 196, 255))
    d.ellipse((60, 60, S - 60, S - 60), outline=(40, 34, 28, 255), width=5)
    d.ellipse((150, 150, S - 150, S - 150), outline=(40, 34, 28, 255), width=3)
    for k in range(60):
        a = k / 60 * math.tau - math.pi / 2
        r0, r1 = (420, 452) if k % 5 else (400, 452)
        d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * r1, c + math.sin(a) * r1)],
               fill=(36, 30, 26, 255), width=4 if k % 5 else 9)
    roman = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    f = font(SERIF, 84)
    for k, txt in enumerate(roman):
        a = k / 12 * math.tau - math.pi / 2
        x, y = c + math.cos(a) * 320, c + math.sin(a) * 320
        g = Image.new("RGBA", (260, 140), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((130, 70), txt, font=f, fill=(30, 26, 22, 255), anchor="mm")
        g = g.rotate(-math.degrees(a + math.pi / 2), resample=Image.BICUBIC, expand=True)
        im.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
    fs = font(SERIF, 30)
    d.text((c, c + 170), "ГОРОДСКИЕ ЧАСЫ · 1911", font=fs, fill=(60, 50, 40, 255), anchor="mm")
    # Трещины в эмали.
    rnd = random.Random(3)
    for _ in range(5):
        x, y = c + rnd.uniform(-300, 300), c + rnd.uniform(-300, 300)
        pts = [(x, y)]
        for _ in range(8):
            x += rnd.uniform(-40, 40)
            y += rnd.uniform(-40, 40)
            pts.append((x, y))
        d.line(pts, fill=(90, 80, 66, 200), width=2)
    rgb = grime(im, 0.6, 1)
    out = Image.new("RGBA", (S, S))
    out.paste(rgb, (0, 0), im.getchannel("A"))
    save(out, "sq_clock_face")


def sign(name, text, sub, w=1024, h=256, bg=(28, 44, 40), fg=(226, 200, 140), size=110, seed=0):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 10, h - 10), outline=fg, width=6)
    d.text((w / 2, h / 2 - (18 if sub else 0)), text, font=font(SERIF, size), fill=fg, anchor="mm")
    if sub:
        d.text((w / 2, h - 46), sub, font=font(SANS_C, 34), fill=fg, anchor="mm")
    save(grime(im, 0.5, seed), name)


def poster(name, title, lines, bg, fg, accent, seed):
    w, h = 512, 720
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 150), fill=accent)
    d.text((w / 2, 78), title, font=font(SANS_C, 64), fill=bg, anchor="mm")
    for i, ln in enumerate(lines):
        d.text((w / 2, 230 + i * 70), ln, font=font(SERIF, 40 if i else 52), fill=fg, anchor="mm")
    # Оборванный угол и выцветание.
    rnd = random.Random(seed)
    pts = [(w, h - 160)] + [(w - i * 25 + rnd.randint(-8, 8), h - 160 + i * 25 + rnd.randint(-8, 8)) for i in range(7)] + [(w, h)]
    d.polygon(pts, fill=(60, 56, 50))
    save(grime(im, 0.7, seed), name)


def windows():
    """Окна жилых домов ночью: тёплый свет за шторами, иногда — силуэт человека, смотрящего вдаль."""
    w, h = 256, 384
    for k in range(6):
        rnd = random.Random(40 + k)
        warm = [(255, 196, 120), (255, 214, 160), (230, 180, 110), (200, 210, 255)][k % 4]
        im = Image.new("RGB", (w, h), tuple(int(c * 0.55) for c in warm))
        d = ImageDraw.Draw(im)
        # Градиент света от лампы под потолком.
        for y in range(h):
            f = 1.0 - y / h * 0.45
            d.line([(0, y), (w, y)], fill=tuple(int(c * f) for c in warm))
        # Шторы по бокам.
        for side in (0, 1):
            x0 = 0 if side == 0 else w - rnd.randint(50, 80)
            x1 = rnd.randint(50, 80) if side == 0 else w
            for x in range(x0, x1, 6):
                k_shade = rnd.uniform(0.35, 0.55)
                d.line([(x, 0), (x, h)], fill=tuple(int(c * k_shade) for c in warm), width=5)
        if k in (1, 3, 4):                     # силуэт: стоит у окна, смотрит в сторону башни
            cx = w * rnd.uniform(0.4, 0.6)
            sil = (25, 20, 18)
            d.ellipse((cx - 26, 110, cx + 26, 172), fill=sil)
            d.polygon([(cx - 70, 400), (cx - 58, 200), (cx - 20, 170), (cx + 20, 170), (cx + 58, 200),
                       (cx + 70, 400)], fill=sil)
        save(im.filter(ImageFilter.GaussianBlur(1.2)), f"sq_window_lit_{k}")


def tram_route():
    im = Image.new("RGB", (256, 128), (10, 10, 10))
    d = ImageDraw.Draw(im)
    d.text((60, 64), "7", font=font(SANS, 96), fill=(255, 200, 80), anchor="mm")
    d.text((170, 50), "ПЛОЩАДЬ", font=font(SANS_C, 22), fill=(255, 200, 80), anchor="mm")
    d.text((170, 84), "ПАМЯТИ", font=font(SANS_C, 22), fill=(255, 200, 80), anchor="mm")
    save(im, "sq_tram_route")


def timetable():
    """Расписание на остановке: последний трамвай — 16:00 (подсказка к часам)."""
    im = Image.new("RGB", (384, 512), (230, 224, 206))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 384, 80), fill=(30, 60, 50))
    d.text((192, 42), "МАРШРУТ № 7", font=font(SANS_C, 38), fill=(240, 230, 200), anchor="mm")
    d.text((192, 112), "Школа № 17 → Площадь Памяти", font=font(SANS_C, 19), fill=(30, 30, 30), anchor="mm")
    times = ["07:10", "08:00", "09:30", "11:00", "12:30", "14:00", "15:30", "16:00"]
    for i, t in enumerate(times):
        y = 160 + i * 40
        d.text((120, y), t, font=font(SERIF, 30), fill=(30, 30, 30), anchor="mm")
        d.text((270, y), "ежедневно", font=font(SANS_C, 22), fill=(60, 60, 60), anchor="mm")
    d.ellipse((50, 430, 190, 474), outline=(180, 30, 30), width=4)          # кто-то обвёл 16:00 ручкой
    d.text((192, 495), "последний рейс", font=font(SANS_C, 22), fill=(120, 30, 30), anchor="mm")
    save(grime(im, 0.6, 9), "sq_timetable")


def street_plate():
    im = Image.new("RGB", (768, 192), (24, 40, 80))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 760, 184), outline=(230, 230, 230), width=6)
    d.text((384, 96), "ПЛОЩАДЬ ПАМЯТИ", font=font(SANS_C, 66), fill=(240, 240, 240), anchor="mm")
    save(grime(im, 0.4, 4), "sq_street_plate")


def ad_column_wrap():
    """Обклейка афишной тумбы: развёртка цилиндра (окружность 3.32 м x 2.4 м, 600 px/м).
    Старая бумага с обрывками прежних афиш и три свежие афиши; «ПРОПАЛ» — на u = 0.861
    (так он смотрит в центр площади). Афиши берутся из уже нарисованных sq_poster_*.png."""
    w, h = 1990, 1440
    rnd = random.Random(31)
    im = Image.new("RGB", (w, h), (196, 186, 160))
    d = ImageDraw.Draw(im)
    for _ in range(70):                                                 # обрывки старых афиш
        x, y = rnd.randrange(-100, w), rnd.randrange(-100, h)
        ww, hh = rnd.randint(120, 420), rnd.randint(120, 520)
        c = rnd.choice([(170, 150, 120), (150, 160, 170), (190, 170, 130), (160, 120, 110), (210, 205, 190)])
        pts = [(x + rnd.randint(-15, 15), y + rnd.randint(-15, 15)), (x + ww + rnd.randint(-15, 15), y),
               (x + ww, y + hh + rnd.randint(-25, 25)), (x + rnd.randint(-15, 15), y + hh)]
        d.polygon(pts, fill=c)
        for _ in range(rnd.randint(2, 6)):                              # строки старого текста
            yy = y + rnd.randint(20, max(21, hh - 20))
            d.line([(x + 20, yy), (x + rnd.randint(40, max(41, ww - 20)), yy)], fill=tuple(v - 50 for v in c),
                   width=rnd.randint(4, 14))
    im = im.filter(ImageFilter.GaussianBlur(1.5))
    names = ["sq_poster_concert", "sq_poster_missing", "sq_poster_circus"]
    pw, ph = 372, 528
    top = 600 - ph // 2                                                  # центр афиш — 1.0 м от верха
    for k, name in enumerate(names):
        u = (0.861 + (k - 1) * 0.17) % 1.0
        cx = int(u * w)
        img = Image.open(os.path.join(OUT, f"{name}.png")).convert("RGB").resize((pw, ph))
        img = img.rotate(rnd.uniform(-1.5, 1.5), expand=False, fillcolor=(196, 186, 160))
        for dx in (-w, 0, w):                                           # шов развёртки
            im.paste(img, (cx - pw // 2 + dx, top))
    d = ImageDraw.Draw(im)
    for k in range(8):                                                  # мелкие объявления ниже
        cx = int(((0.861 + (k - 4) * 0.085) % 1.0) * w)
        y = 960 + rnd.randint(-20, 40)
        d.rectangle((cx - 60, y, cx + 60, y + 150), fill=(232, 228, 214))
        for j in range(5):
            d.line([(cx - 45, y + 22 + j * 24), (cx + rnd.randint(0, 45), y + 22 + j * 24)], fill=(70, 70, 70), width=5)
        for j in range(6):                                              # бахрома отрывных телефонов
            d.line([(cx - 55 + j * 20, y + 150), (cx - 55 + j * 20, y + 185)], fill=(225, 222, 205), width=12)
    save(grime(im, 0.9, 21), "sq_ad_column_wrap")


if __name__ == "__main__":
    clock_face()
    sign("sq_cafe_sign", "Кафе «Ласточка»", "ЧАЙ · ПИРОЖНЫЕ · МОРОЖЕНОЕ", size=86, seed=1)
    sign("sq_kiosk_sign", "ПЕЧАТЬ", "", w=768, h=192, bg=(30, 30, 34), fg=(230, 230, 230), size=110, seed=2)
    sign("sq_townhall_sign", "РАТУША", "1911", w=1024, h=200, bg=(60, 54, 44), fg=(220, 200, 150), size=110, seed=3)
    poster("sq_poster_circus", "ЦИРК", ["ПРИЕЗЖАЕТ!", "Слоны · клоуны", "только 3 дня", "суббота 16:00"],
           (230, 214, 170), (120, 30, 30), (170, 40, 30), 11)
    poster("sq_poster_concert", "КОНЦЕРТ", ["Детский хор", "школы № 17", "«Моя семья»", "актовый зал"],
           (210, 220, 230), (30, 50, 90), (40, 70, 120), 12)
    poster("sq_poster_missing", "ПРОПАЛ", ["РЕБЁНОК?", "", "Имя стёрто", "Видели — сообщите"],
           (226, 226, 220), (30, 30, 30), (20, 20, 20), 13)
    windows()
    tram_route()
    timetable()
    street_plate()
    ad_column_wrap()
