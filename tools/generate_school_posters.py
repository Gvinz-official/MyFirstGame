#!/usr/bin/env python3
"""Школьные плакаты и стенгазета для коридора и холла (PIL, без внешних ассетов).

Пишет assets/textures/pictures/poster_*.png. Каждый плакат в двух видах: обычный (MEMORY)
и выцветший, с пятнами и надрывами (REALITY, суффикс _old)."""
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "textures", "pictures"))
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def paper(w, h, rgb=(246, 242, 228), seed=0):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), rgb)
    px = im.load()
    for _ in range(w * h // 18):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d = rnd.randint(-10, 6)
        r, g, b = px[x, y]
        px[x, y] = (max(0, r + d), max(0, g + d), max(0, b + d))
    return im


def centered(d, y, text, f, fill, w):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


def bells():
    w, h = 600, 800
    im = paper(w, h, seed=1)
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, w - 13, h - 13), outline=(40, 70, 140), width=6)
    centered(d, 40, "РАСПИСАНИЕ", font(BOLD, 52), (40, 70, 140), w)
    centered(d, 104, "ЗВОНКОВ", font(BOLD, 52), (40, 70, 140), w)
    rows = [("1 урок", "8:30 – 9:15"), ("2 урок", "9:25 – 10:10"), ("3 урок", "10:30 – 11:15"),
            ("4 урок", "11:25 – 12:10"), ("5 урок", "12:20 – 13:05"), ("Продлёнка", "13:30 – 16:00")]
    y = 210
    for name, t in rows:
        d.text((60, y), name, font=font(BOLD, 34), fill=(30, 30, 30))
        d.text((300, y), t, font=font(REG, 34), fill=(30, 30, 30))
        d.line((60, y + 52, w - 60, y + 52), fill=(180, 180, 170), width=2)
        y += 80
    centered(d, h - 100, "Родителей просим забирать", font(REG, 26), (120, 30, 30), w)
    centered(d, h - 66, "детей не позднее 16:00", font(BOLD, 26), (120, 30, 30), w)
    return im


def rules():
    w, h = 600, 800
    im = paper(w, h, rgb=(236, 246, 236), seed=2)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 150), fill=(46, 120, 70))
    centered(d, 30, "ПРАВИЛА", font(BOLD, 50), (255, 255, 255), w)
    centered(d, 88, "поведения в школе", font(REG, 32), (230, 245, 230), w)
    lines = ["Не бегай по коридорам", "Здоровайся со взрослыми", "Береги школьное имущество",
             "Мой руки перед едой", "Помогай младшим", "Не уходи из школы один"]
    y = 200
    for i, t in enumerate(lines, 1):
        d.ellipse((50, y, 100, y + 50), fill=(46, 120, 70))
        tw = d.textlength(str(i), font=font(BOLD, 32))
        d.text((75 - tw / 2, y + 6), str(i), font=font(BOLD, 32), fill=(255, 255, 255))
        d.text((125, y + 8), t, font=font(REG, 30), fill=(30, 40, 30))
        y += 92
    return im


def newspaper():
    """Стенгазета «Наш класс»: заголовок, «фото» детских рисунков, подписи от руки."""
    w, h = 1000, 640
    im = paper(w, h, rgb=(250, 248, 240), seed=3)
    d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    title = "ШКОЛЬНЫЕ НОВОСТИ"
    x = 60
    for ch in title:
        c = rnd.choice([(200, 50, 50), (50, 90, 190), (40, 140, 70), (220, 140, 30)])
        d.text((x, 24 + rnd.randint(-6, 6)), ch, font=font(BOLD, 64), fill=c)
        x += d.textlength(ch, font=font(BOLD, 64)) + 2
    drawings = sorted(f for f in os.listdir(OUT) if f.startswith("drawing_kids_1a_") and f.endswith(".png"))
    captions = ["Осенний кросс", "Наш живой уголок", "Экскурсия в музей"]
    for i in range(3):
        x0, y0 = 50 + i * 315, 140
        d.rectangle((x0 - 6, y0 - 6, x0 + 286, y0 + 226), fill=(255, 255, 255), outline=(200, 200, 190))
        if i < len(drawings):
            pic = Image.open(os.path.join(OUT, drawings[i])).convert("RGB").resize((280, 220))
            im.paste(pic, (x0, y0))
        d.text((x0, y0 + 240), captions[i], font=font(BOLD, 26), fill=(40, 40, 40))
        for k in range(3):
            d.line((x0, y0 + 290 + k * 30, x0 + 270 - rnd.randint(0, 90), y0 + 290 + k * 30),
                   fill=(150, 150, 150), width=3)
    centered(d, h - 60, "Редакция 4 «А» класса", font(REG, 24), (90, 90, 90), w)
    return im


def welcome():
    """Надпись мелом для стоячей доски в холле."""
    w, h = 800, 600
    im = Image.new("RGB", (w, h), (36, 52, 44))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    for _ in range(900):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.point((x, y), fill=(52, 70, 60))
    chalk = (232, 236, 228)
    centered(d, 70, "Добро", font(SERIF, 96), chalk, w)
    centered(d, 180, "пожаловать!", font(SERIF, 96), chalk, w)
    centered(d, 340, "Сегодня дежурит 2 «Б»", font(REG, 40), (240, 220, 140), w)
    centered(d, 410, "После уроков — кружок рисования", font(REG, 34), chalk, w)
    return im


def rug():
    """Ковёр учительской: бордовое поле, медальон, орнаментальная кайма, бахрома по коротким краям."""
    w, h = 640, 900
    rnd = random.Random(9)
    im = Image.new("RGB", (w, h), (118, 32, 34))
    d = ImageDraw.Draw(im)
    fr = 26                                                          # бахрома
    d.rectangle((0, 0, w, fr), fill=(214, 200, 170))
    d.rectangle((0, h - fr, w, h), fill=(214, 200, 170))
    for x in range(0, w, 7):
        d.line((x, 0, x + rnd.randint(-2, 2), fr), fill=(170, 155, 125), width=2)
        d.line((x, h - fr, x + rnd.randint(-2, 2), h), fill=(170, 155, 125), width=2)
    # Кайма: тёмно-синяя полоса с ромбами.
    for k, (inset, col) in enumerate([(fr + 12, (30, 36, 70)), (fr + 64, (118, 32, 34))]):
        d.rectangle((12 + (inset - fr - 12) if k else 12, inset, w - 13 - ((inset - fr - 12) if k else 0), h - inset - 1),
                    fill=col)
    for y in range(fr + 22, h - fr - 22, 34):
        for x in (38, w - 38):
            d.polygon([(x, y - 12), (x + 12, y), (x, y + 12), (x - 12, y)], fill=(214, 170, 90))
    for x in range(64, w - 64, 34):
        for y in (fr + 38, h - fr - 38):
            d.polygon([(x, y - 12), (x + 12, y), (x, y + 12), (x - 12, y)], fill=(214, 170, 90))
    # Медальон в центре и угловые узоры.
    cx, cy = w // 2, h // 2
    for r, col in [(190, (30, 36, 70)), (160, (180, 120, 60)), (120, (118, 32, 34)), (70, (214, 170, 90)),
                   (34, (30, 36, 70))]:
        d.polygon([(cx, cy - r * 1.35), (cx + r, cy), (cx, cy + r * 1.35), (cx - r, cy)], fill=col)
    for qx, qy in ((120, 170), (w - 120, 170), (120, h - 170), (w - 120, h - 170)):
        d.ellipse((qx - 40, qy - 40, qx + 40, qy + 40), fill=(30, 36, 70))
        d.ellipse((qx - 18, qy - 18, qx + 18, qy + 18), fill=(214, 170, 90))
    # Ворс: мелкий шум.
    px = im.load()
    for _ in range(w * h // 5):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r, g, b = px[x, y]
        dv = rnd.randint(-14, 10)
        px[x, y] = (max(0, r + dv), max(0, g + dv), max(0, b + dv))
    return im


def worn(im, seed):
    """REALITY для ковра: выцветший, пыльный, в пятнах (без загнутых углов)."""
    rnd = random.Random(seed)
    im = ImageEnhance.Color(im).enhance(0.45)
    im = ImageEnhance.Brightness(im).enhance(0.75)
    im = Image.blend(im, Image.new("RGB", im.size, (120, 110, 90)), 0.2)
    w, h = im.size
    stain = Image.new("L", im.size, 0)
    sd = ImageDraw.Draw(stain)
    for _ in range(6):
        r = rnd.randint(w // 10, w // 5)
        x, y = rnd.randrange(w), rnd.randrange(h)
        sd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(50, 100))
    stain = stain.filter(ImageFilter.GaussianBlur(w // 20))
    return Image.composite(Image.new("RGB", im.size, (70, 60, 45)), im, stain)


def aged(im, seed):
    """REALITY: выцветший, пожелтевший, с пятнами сырости и надрывом в углу."""
    rnd = random.Random(seed)
    im = ImageEnhance.Color(im).enhance(0.35)
    im = ImageEnhance.Brightness(im).enhance(0.82)
    tint = Image.new("RGB", im.size, (150, 135, 95))
    im = Image.blend(im, tint, 0.22)
    w, h = im.size
    stain = Image.new("L", im.size, 0)
    sd = ImageDraw.Draw(stain)
    for _ in range(5):
        r = rnd.randint(w // 12, w // 5)
        x, y = rnd.randrange(w), rnd.randrange(h)
        sd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(40, 90))
    stain = stain.filter(ImageFilter.GaussianBlur(w // 25))
    im = Image.composite(Image.new("RGB", im.size, (110, 95, 60)), im, stain)
    d = ImageDraw.Draw(im)
    c = rnd.randint(w // 7, w // 5)
    d.polygon([(w, 0), (w - c, 0), (w, c)], fill=(70, 66, 58))           # отклеившийся угол: тень
    d.polygon([(w - c, 0), (w, c), (w - c, c)], fill=(205, 196, 168))   # загнутый край
    return im


def school_sign():
    """Табличка над входом со стороны двора: синяя эмаль, белые буквы."""
    im = Image.new("RGB", (800, 200), (28, 52, 104))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 791, 191), outline=(220, 224, 230), width=6)
    centered(d, 30, "ШКОЛА № 17", font(BOLD, 74), (236, 238, 242), 800)
    centered(d, 122, "средняя общеобразовательная", font(REG, 34), (200, 208, 222), 800)
    return worn(im, 5)


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, (name, make) in enumerate([("bells", bells), ("rules", rules), ("news", newspaper), ("welcome", welcome)]):
        im = make()
        im.save(os.path.join(OUT, f"poster_{name}.png"))
        aged(im, 100 + i).save(os.path.join(OUT, f"poster_{name}_old.png"))
        print("ok", name)
    r = rug()
    r.save(os.path.join(OUT, "rug_teacher.png"))
    worn(r, 77).save(os.path.join(OUT, "rug_teacher_old.png"))
    print("ok rug")
    school_sign().save(os.path.join(OUT, "school_sign.png"))
    print("ok sign")


if __name__ == "__main__":
    main()
