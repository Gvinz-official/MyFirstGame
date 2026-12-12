#!/usr/bin/env python3
"""Детские рисунки мелками для стен и столов (квартира Лины, школа).

Рисуются процедурно (Pillow): дрожащие штрихи в несколько проходов, «восковая» фактура,
бумага с волокнами, корявые подписи. Сторонних ассетов нет.

Запуск:  python3 tools/generate_drawings.py   → assets/textures/pictures/drawing_*.png
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "textures", "pictures"))
W, H = 768, 576
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CRAYON = {
    "red": (196, 46, 40), "blue": (40, 78, 170), "sky": (96, 150, 214), "yellow": (236, 190, 40),
    "orange": (226, 120, 36), "green": (58, 140, 60), "dark_green": (36, 96, 44), "brown": (120, 74, 40),
    "black": (36, 32, 34), "pink": (222, 120, 160), "purple": (120, 66, 150), "grey": (110, 110, 116),
}


class Drawing:
    def __init__(self, seed, paper=(236, 228, 208)):
        self.rng = random.Random(seed)
        self.img = Image.new("RGB", (W, H), paper)
        self.ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.ink)
        self._paper()

    def _paper(self):
        px = self.img.load()
        for _ in range(9000):                      # волокна бумаги
            x, y = self.rng.randrange(W), self.rng.randrange(H)
            c = px[x, y]
            k = self.rng.randint(-10, 6)
            px[x, y] = tuple(max(0, min(255, v + k)) for v in c)

    def j(self, p, a=2.5):
        return (p[0] + self.rng.uniform(-a, a), p[1] + self.rng.uniform(-a, a))

    def line(self, pts, color, width=6, passes=3, wobble=2.5):
        """Штрих мелком: несколько дрожащих полупрозрачных проходов."""
        col = CRAYON[color] if isinstance(color, str) else color
        for _ in range(passes):
            path = []
            for a, b in zip(pts, pts[1:]):
                n = max(2, int(math.dist(a, b) / 12))
                for i in range(n):
                    t = i / n
                    path.append(self.j((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), wobble))
            path.append(self.j(pts[-1], wobble))
            alpha = self.rng.randint(150, 220)
            self.d.line(path, fill=col + (alpha,), width=max(2, int(width * self.rng.uniform(0.6, 1.0))),
                        joint="curve")

    def circle(self, c, r, color, width=6, fill=None, rough=0.08):
        n = 36
        pts = []
        start = self.rng.uniform(0, math.tau)
        for i in range(n + 2):
            a = start + i / n * math.tau
            rr = r * (1 + self.rng.uniform(-rough, rough))
            pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
        if fill:
            self.scribble_poly(pts, fill)
        self.line(pts, color, width)

    def scribble_poly(self, poly, color, density=7):
        """Закраска мелком: косые штрихи внутри многоугольника, с пропусками."""
        col = CRAYON[color] if isinstance(color, str) else color
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        k = x0 - (y1 - y0)
        while k < x1:
            a = (k + self.rng.uniform(-2, 2), y1)
            b = (k + (y1 - y0) + self.rng.uniform(-2, 2), y0)
            ld.line([a, b], fill=col + (self.rng.randint(110, 190),), width=self.rng.randint(4, 7))
            k += density * self.rng.uniform(0.7, 1.3)
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
        self.ink.alpha_composite(layer)

    def rect(self, x0, y0, x1, y1, color, fill=None, width=6):
        poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        if fill:
            self.scribble_poly(poly[:-1], fill)
        self.line(poly, color, width)

    def person(self, x, ground, h, body, hair=None, skirt=False, arms_to=None, smile=True, pigtails=False):
        """Человечек-«палочка» с головой-кругом и туловищем-треугольником или прямоугольником."""
        head_r = h * 0.13
        hy = ground - h + head_r
        self.circle((x, hy), head_r, "black", 4, fill=(240, 200, 170))
        if hair:
            self.line([(x - head_r, hy - head_r * 0.3), (x - head_r * 0.6, hy - head_r * 1.05),
                       (x + head_r * 0.6, hy - head_r * 1.05), (x + head_r, hy - head_r * 0.3)], hair, 7)
            if pigtails:
                for s in (-1, 1):
                    self.circle((x + s * head_r * 1.3, hy - head_r * 0.1), head_r * 0.32, hair, 5, fill=hair)
        self.d.ellipse([x - head_r * 0.45 - 3, hy - head_r * 0.25 - 3, x - head_r * 0.45 + 3, hy - head_r * 0.25 + 3],
                       fill=CRAYON["black"] + (230,))
        self.d.ellipse([x + head_r * 0.45 - 3, hy - head_r * 0.25 - 3, x + head_r * 0.45 + 3, hy - head_r * 0.25 + 3],
                       fill=CRAYON["black"] + (230,))
        if smile:
            self.line([(x - head_r * 0.45, hy + head_r * 0.3), (x, hy + head_r * 0.55),
                       (x + head_r * 0.45, hy + head_r * 0.3)], "red", 4, 2)
        neck = hy + head_r
        hip = ground - h * 0.42
        if skirt:
            body_poly = [(x, neck), (x - h * 0.2, hip + h * 0.05), (x + h * 0.2, hip + h * 0.05)]
        else:
            body_poly = [(x - h * 0.12, neck), (x + h * 0.12, neck), (x + h * 0.12, hip), (x - h * 0.12, hip)]
        self.scribble_poly(body_poly, body)
        self.line(body_poly + [body_poly[0]], body, 5)
        # Ноги и руки.
        for s in (-1, 1):
            self.line([(x + s * h * 0.06, hip + (h * 0.05 if skirt else 0)), (x + s * h * 0.1, ground)], "black", 5, 2)
        sh = neck + h * 0.08
        left = arms_to[0] if arms_to and arms_to[0] else (x - h * 0.3, sh + h * 0.2)
        right = arms_to[1] if arms_to and arms_to[1] else (x + h * 0.3, sh + h * 0.2)
        self.line([(x - h * 0.08, sh), left], "black", 5, 2)
        self.line([(x + h * 0.08, sh), right], "black", 5, 2)

    def sun(self, c, r):
        self.circle(c, r, "orange", 6, fill="yellow")
        for i in range(10):
            a = i / 10 * math.tau + self.rng.uniform(-0.1, 0.1)
            self.line([(c[0] + math.cos(a) * r * 1.3, c[1] + math.sin(a) * r * 1.3),
                       (c[0] + math.cos(a) * r * 1.8, c[1] + math.sin(a) * r * 1.8)], "orange", 5, 2)

    def grass(self, y=None):
        y = y or H - 70
        pts = [(x, y + self.rng.uniform(-6, 6)) for x in range(10, W - 10, 40)]
        self.scribble_poly([(10, y)] + pts + [(W - 10, y), (W - 10, H - 20), (10, H - 20)], "green", 9)
        for x in range(20, W - 20, 18):
            self.line([(x, y + 4), (x + self.rng.uniform(-6, 6), y - self.rng.uniform(10, 24))], "dark_green", 3, 1)

    def sky(self):
        self.scribble_poly([(10, 10), (W - 10, 10), (W - 10, 70 + self.rng.uniform(-8, 8)), (10, 60)], "sky", 10)

    def text(self, xy, s, size=40, color="black", angle=0.0):
        """Корявая подпись: каждая буква своим размером, с наклоном и подпрыгиванием."""
        font_cache = {}
        x, y = xy
        col = CRAYON[color]
        for ch in s:
            sz = int(size * self.rng.uniform(0.85, 1.15))
            font = font_cache.setdefault(sz, ImageFont.truetype(FONT, sz))
            glyph = Image.new("RGBA", (sz * 2, sz * 2), (0, 0, 0, 0))
            ImageDraw.Draw(glyph).text((sz * 0.4, sz * 0.3), ch, font=font, fill=col + (215,))
            glyph = glyph.rotate(self.rng.uniform(-14, 14) + angle, resample=Image.BICUBIC)
            self.ink.alpha_composite(glyph, (int(x), int(y + self.rng.uniform(-5, 5))))
            x += font.getlength(ch) * self.rng.uniform(1.0, 1.15) if ch != " " else sz * 0.45

    def burn_corner(self):
        """Обожжённый угол листа (рисунок из воспоминания memory_001)."""
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        pts = [(W, H - 200)]
        for i in range(12):
            t = i / 11
            pts.append((W - 200 * t + self.rng.uniform(-14, 14), H - 200 * (1 - t) + self.rng.uniform(-14, 14)))
        pts += [(W - 200, H), (W, H)]
        md.polygon(pts, fill=255)
        edge = mask.filter(ImageFilter.GaussianBlur(14))
        dark = Image.new("RGB", (W, H), (40, 24, 14))
        self.img = Image.composite(dark, self.img, edge)
        self.ink.putalpha(ImageChops.subtract(self.ink.getchannel("A"), mask.filter(ImageFilter.GaussianBlur(8))))

    def save(self, name):
        out = self.img.convert("RGBA")
        wax = self.ink.filter(ImageFilter.GaussianBlur(0.6))
        out.alpha_composite(wax)
        # Лёгкая неровность освещения листа и виньетка.
        shade = Image.radial_gradient("L").resize((W, H)).point(lambda v: 255 - v // 6)
        out = Image.composite(out, Image.new("RGBA", (W, H), (150, 140, 120, 255)), shade)
        os.makedirs(OUT, exist_ok=True)
        out.convert("RGB").save(os.path.join(OUT, f"drawing_{name}.png"))
        print("drawing_" + name)


# ------------------------------------------------------------------------------------------------
def papa_and_lina():
    """memory_001: мужчина и девочка держатся за руки, подпись «Папа и Лина», угол обожжён."""
    d = Drawing(1)
    d.sky()
    d.sun((640, 110), 50)
    d.grass()
    hand = (360, 330)
    d.person(260, 500, 330, "blue", hair="brown", arms_to=(None, hand))
    d.person(450, 500, 220, "yellow", hair="brown", skirt=True, pigtails=True, arms_to=(hand, None))
    d.text((90, 30), "Папа и Лина", 54, "purple")
    d.burn_corner()
    d.save("papa_lina")


def lina_house():
    d = Drawing(2)
    d.sky()
    d.sun((110, 100), 45)
    d.grass()
    d.rect(300, 230, 560, 500, "brown", fill="orange")
    d.scribble_poly([(280, 235), (430, 110), (580, 235)], "red")
    d.line([(280, 235), (430, 110), (580, 235), (280, 235)], "red", 7)
    d.rect(330, 280, 410, 350, "blue", fill="sky")
    d.rect(460, 380, 520, 500, "brown", fill="brown")
    d.person(170, 510, 200, "yellow", hair="brown", skirt=True, pigtails=True)
    d.text((80, 520), "МОЙ ДОМ", 34, "blue")
    d.save("lina_house")


def school_and_car():
    """Школьный рисунок Лины: школа, машина папы, подпись «Папа приедет в 4»."""
    d = Drawing(3)
    d.sky()
    d.sun((660, 100), 42)
    d.grass()
    d.rect(80, 170, 380, 500, "grey", fill=(200, 160, 120))
    for r in range(2):
        for c in range(3):
            d.rect(105 + c * 92, 205 + r * 110, 165 + c * 92, 265 + r * 110, "blue", fill="sky")
    d.rect(200, 420, 260, 500, "brown", fill="brown")
    d.text((120, 130), "ШКОЛА", 32, "black")
    # Машина.
    d.scribble_poly([(430, 420), (470, 360), (600, 360), (650, 420), (690, 425), (690, 470), (420, 470)], "red")
    d.line([(430, 420), (470, 360), (600, 360), (650, 420), (690, 425), (690, 470), (420, 470), (430, 420)], "red", 6)
    d.rect(485, 372, 545, 415, "blue", fill="sky")
    for cx in (475, 640):
        d.circle((cx, 478), 26, "black", 6, fill="black")
    d.person(390, 505, 150, "yellow", hair="brown", skirt=True, pigtails=True)
    d.text((410, 230), "Папа", 44, "red")
    d.text((410, 285), "приедет в 4", 40, "red")
    d.save("school_car")


def kids_1a():
    """Пять рисунков первоклассников на стене класса 1А."""
    themes = []

    def cat(d):
        d.grass()
        d.circle((380, 360), 110, "black", 6, fill="orange")
        d.circle((380, 220), 70, "black", 6, fill="orange")
        for s in (-1, 1):
            d.line([(380 + s * 40, 170), (380 + s * 60, 120), (380 + s * 15, 160)], "black", 6)
            for k in (-12, 0, 12):
                d.line([(380 + s * 20, 235 + k * 0.3), (380 + s * 100, 225 + k)], "black", 3, 1)
        d.line([(490, 400), (580, 330), (600, 260)], "orange", 14)
        d.text((60, 40), "КОТ МУРЗИК", 44, "purple")
    themes.append(cat)

    def flowers(d):
        d.sky()
        d.grass()
        for i, c in enumerate(("red", "pink", "purple", "yellow", "orange")):
            x = 110 + i * 135
            d.line([(x, 500), (x + d.rng.uniform(-10, 10), 300)], "dark_green", 7)
            for k in range(6):
                a = k / 6 * math.tau
                d.circle((x + math.cos(a) * 30, 280 + math.sin(a) * 30), 22, c, 4, fill=c)
            d.circle((x, 280), 18, "brown", 4, fill="yellow")
        d.text((200, 90), "ДЛЯ МАМЫ", 48, "red")
    themes.append(flowers)

    def rocket(d):
        d.img.paste((30, 34, 70), (0, 0, W, H))
        for _ in range(40):
            x, y = d.rng.randrange(20, W - 20), d.rng.randrange(20, H - 20)
            d.line([(x - 6, y), (x + 6, y)], "yellow", 3, 1)
            d.line([(x, y - 6), (x, y + 6)], "yellow", 3, 1)
        d.scribble_poly([(380, 90), (440, 200), (440, 420), (320, 420), (320, 200)], (225, 225, 230))
        d.line([(380, 90), (440, 200), (440, 420), (320, 420), (320, 200), (380, 90)], "red", 7)
        d.circle((380, 260), 36, "blue", 6, fill="sky")
        d.scribble_poly([(320, 420), (280, 480), (320, 460)], "red")
        d.scribble_poly([(440, 420), (480, 480), (440, 460)], "red")
        d.scribble_poly([(340, 425), (380, 540), (420, 425)], "orange")
        d.circle((620, 130), 60, "grey", 5, fill="grey")
        d.text((40, 480), "ЛЕЧУ НА ЛУНУ", 40, "yellow")
    themes.append(rocket)

    def tree(d):
        d.sky()
        d.sun((660, 90), 40)
        d.grass()
        d.rect(340, 300, 420, 510, "brown", fill="brown")
        d.circle((380, 230), 150, "dark_green", 7, fill="green")
        for _ in range(8):
            d.circle((d.rng.uniform(270, 490), d.rng.uniform(150, 320)), 14, "red", 4, fill="red")
        d.text((60, 520), "ЯБЛОНЯ", 36, "brown")
    themes.append(tree)

    def dog(d):
        d.grass()
        d.sun((100, 100), 40)
        d.scribble_poly([(250, 320), (520, 320), (520, 430), (250, 430)], "brown")
        d.line([(250, 320), (520, 320), (520, 430), (250, 430), (250, 320)], "black", 6)
        d.circle((560, 290), 60, "black", 6, fill="brown")
        d.scribble_poly([(520, 250), (540, 330), (500, 310)], "black")
        for x in (270, 320, 450, 500):
            d.line([(x, 430), (x, 500)], "black", 9)
        d.line([(250, 330), (190, 260)], "brown", 9)
        d.text((80, 40), "МОЙ ДРУГ ШАРИК", 42, "blue")
    themes.append(dog)

    for i, fn in enumerate(themes):
        d = Drawing(100 + i, paper=((236, 228, 208), (240, 236, 226), (228, 222, 204), (238, 230, 214),
                                    (232, 228, 214))[i])
        fn(d)
        d.save(f"kids_1a_{i}")


def family_2b():
    """Шесть рисунков «Моя семья» в классе 2Б."""
    sets = [
        [("blue", "black", False), ("red", "yellow", True), ("green", "brown", False)],
        [("purple", "brown", True), ("orange", "black", False), ("pink", "yellow", True), ("blue", "brown", False)],
        [("red", "black", True), ("yellow", "yellow", True)],
        [("green", "brown", False), ("blue", "black", True), ("orange", "brown", False), ("pink", "black", True)],
        [("grey", "grey", True), ("brown", "grey", False), ("sky", "yellow", False)],
        [("blue", "brown", False), ("red", "orange", True), ("yellow", "brown", True)],
    ]
    titles = ["МОЯ СЕМЬЯ", "МОЯ СЕМЬЯ", "Я И МАМА", "НАША СЕМЬЯ", "Я, БАБУШКА И ДЕДУШКА", "МОЯ СЕМЬЯ"]
    for i, people in enumerate(sets):
        d = Drawing(200 + i)
        d.sky()
        if i % 2 == 0:
            d.sun((660, 100), 40)
        d.grass()
        n = len(people)
        for k, (body, hair, skirt) in enumerate(people):
            x = 140 + k * (500 / max(1, n - 1)) if n > 1 else 380
            h = (330, 300, 230, 200)[min(k, 3)] * d.rng.uniform(0.9, 1.05)
            d.person(x, 505, h, body, hair=hair, skirt=skirt, pigtails=skirt and h < 260)
        d.text((60, 90), titles[i], 40 if len(titles[i]) < 14 else 32, ("red", "blue", "purple")[i % 3])
        d.save(f"family_2b_{i}")


if __name__ == "__main__":
    papa_and_lina()
    lina_house()
    school_and_car()
    kids_1a()
    family_2b()
