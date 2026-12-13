#!/usr/bin/env python3
"""Текстуры Архива памяти (Pillow): вывески, таблички дверей, открытка Лины, записки Анны,
доска с делами пациентов, предупреждающие знаки. Всё рисуется процедурно; шрифты DejaVu (свободная лицензия).

Запуск: python3 tools/generate_archive_textures.py  → assets/textures/pictures/ar_*.png
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "textures", "pictures"))
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
HAND = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
RNG = random.Random(1403)


def font(path, size):
    if not os.path.exists(path):
        path = SANS
    return ImageFont.truetype(path, size)


def center_text(d, box, text, fnt, fill):
    x0, y0, x1, y1 = box
    bb = d.textbbox((0, 0), text, font=fnt)
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2, (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=fnt, fill=fill)


def aged(im, amount=0.3, seed=0):
    rnd = random.Random(seed)
    w, h = im.size
    layer = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(layer)
    for _ in range(int(50 * amount)):
        x, y, r = rnd.randrange(w), rnd.randrange(h), rnd.randint(3, 22)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(15, 60))
    layer = layer.filter(ImageFilter.GaussianBlur(5))
    return Image.composite(Image.new("RGB", im.size, (60, 50, 40)), im, layer)


def save(im, name):
    im.save(os.path.join(OUT, name))
    print(name, im.size)


def sign(name, title, sub="", w=1024, h=256, bg=(232, 234, 236), fg=(30, 40, 52), stripe=(40, 110, 160)):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 28, h), fill=stripe)
    d.rectangle((6, 6, w - 7, h - 7), outline=(150, 155, 160), width=4)
    center_text(d, (40, 10, w, h * (0.66 if sub else 1.0)), title, fit(d, title, SANS, int(h * 0.36), w - 110), fg)
    if sub:
        center_text(d, (40, h * 0.58, w, h - 10), sub, fit(d, sub, SANS_R, int(h * 0.17), w - 110), (90, 98, 108))
    save(aged(im, 0.25, sum(map(ord, name)) % 100), name)


def fit(d, text, path, size, max_w):
    """Шрифт не крупнее size, при котором текст влезает в max_w пикселей."""
    while size > 10:
        f = font(path, size)
        box = d.textbbox((0, 0), text, font=f)
        if box[2] - box[0] <= max_w:
            return f
        size -= 2
    return font(path, size)


def logo():
    w, h = 2048, 512
    im = Image.new("RGB", (w, h), (18, 22, 28))
    d = ImageDraw.Draw(im)
    # Знак: кольцо и капля памяти.
    cx, cy, r = 260, h // 2, 170
    for k in range(6):
        d.ellipse((cx - r + k * 4, cy - r + k * 4, cx + r - k * 4, cy + r - k * 4), outline=(120, 200, 230), width=3)
    d.ellipse((cx - 50, cy - 70, cx + 50, cy + 70), fill=(140, 220, 245))
    d.text((520, 110), "MEMORY FOUNDATION", font=font(SANS, 150), fill=(225, 232, 238))
    d.text((526, 300), "ФОНД ПАМЯТИ · ПРОЕКТ THE RECALL", font=font(SANS_R, 72), fill=(130, 170, 195))
    save(im, "ar_logo.png")


def card():
    w, h = 768, 512
    im = Image.new("RGB", (w, h), (252, 236, 196))
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)
    for _ in range(26):                                  # конфетти
        x, y, r = rnd.randrange(w), rnd.randrange(h), rnd.randint(6, 14)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.choice([(230, 80, 80), (80, 140, 230), (250, 200, 60),
                                                               (120, 200, 120)]))
    d.rounded_rectangle((40, 40, w - 40, h - 40), 30, fill=(255, 248, 228), outline=(230, 120, 140), width=8)
    hand = font(HAND, 54)
    d.text((80, 80), "Папа!", font=font(SERIF, 66), fill=(200, 50, 70))
    d.text((80, 175), "14 марта мне будет 8!", font=hand, fill=(40, 50, 120))
    d.text((80, 250), "Приходи в 4, будет торт", font=hand, fill=(40, 50, 120))
    d.text((80, 325), "и свечки. Обещаешь?", font=hand, fill=(40, 50, 120))
    d.text((w - 260, h - 120), "— Лина", font=font(SERIF, 52), fill=(200, 50, 70))
    # Детское сердечко.
    d.polygon([(640, 120), (610, 90), (580, 110), (640, 175), (700, 110), (670, 90)], fill=(230, 70, 90))
    save(aged(im, 0.15, 3), "ar_birthday_card.png")


def note(name, lines, w=512, h=704, seed=0):
    im = Image.new("RGB", (w, h), (238, 234, 220))
    d = ImageDraw.Draw(im)
    for y in range(90, h, 46):
        d.line((30, y, w - 30, y), fill=(180, 195, 215), width=2)
    d.line((70, 0, 70, h), fill=(220, 150, 150), width=2)
    f = font(HAND, 30)
    y = 50
    for line in lines:
        d.text((86, y), line, font=f, fill=(30, 35, 80))
        y += 46
    save(aged(im, 0.4, seed), name)


def board():
    """Доска с делами пациентов: фото-карточки, нитки, пометки."""
    w, h = 1536, 1024
    im = Image.new("RGB", (w, h), (150, 120, 85))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    for _ in range(4000):                                 # пробка
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = rnd.randint(110, 175)
        d.point((x, y), fill=(c, int(c * 0.8), int(c * 0.55)))
    cards = [((120, 120), "ПАЦИЕНТ 01", "Кросс Д.", "9 лет. Запись: 06.11", (90, 130, 90)),
             ((560, 90), "ПАЦИЕНТ 04", "Вейн Л.", "8 лет. Палата 6", (230, 200, 70)),
             ((1000, 140), "ПАЦИЕНТ 07", "— стёрто —", "", (120, 120, 130)),
             ((300, 560), "ДОНОР", "Вейн Э.", "инженер, 2-й допуск", (150, 160, 190)),
             ((800, 600), "ОТЧЁТ", "Recall v.3", "отторжение 62%", (220, 220, 210))]
    pins = []
    for (x, y), t1, t2, t3, col in cards:
        d.rectangle((x + 8, y + 8, x + 348, y + 318), fill=(60, 45, 30))
        d.rectangle((x, y, x + 340, y + 310), fill=(245, 242, 232))
        d.rectangle((x + 20, y + 20, x + 150, y + 180), fill=col)
        d.ellipse((x + 55, y + 45, x + 115, y + 105), fill=(70, 60, 55))
        d.rectangle((x + 45, y + 110, x + 125, y + 180), fill=(70, 60, 55))
        d.text((x + 165, y + 25), t1, font=font(SANS, 26), fill=(150, 30, 30))
        d.text((x + 165, y + 70), t2, font=font(SANS_R, 30), fill=(20, 20, 30))
        d.text((x + 20, y + 200), t3, font=font(SANS_R, 26), fill=(40, 40, 50))
        d.ellipse((x + 160, y - 12, x + 184, y + 12), fill=(200, 30, 30))
        pins.append((x + 172, y))
    for a, b in ((0, 1), (1, 3), (3, 4), (0, 4), (1, 2)):
        d.line((pins[a], pins[b]), fill=(190, 20, 20), width=4)
    d.text((1060, 520), "НЕ ВОЗВРАЩАТЬ", font=font(SANS, 44), fill=(170, 20, 20))
    d.text((1060, 580), "Л. В. — НЕЛЬЗЯ", font=font(HAND, 40), fill=(170, 20, 20))
    save(im, "ar_patient_board.png")


def warning(name, text, sub):
    w, h = 512, 640
    im = Image.new("RGB", (w, h), (245, 205, 40))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, w - 15, h - 15), outline=(20, 20, 20), width=12)
    d.polygon([(w / 2, 70), (w / 2 + 150, 330), (w / 2 - 150, 330)], outline=(20, 20, 20), width=18)
    center_text(d, (0, 150, w, 320), "!", font(SANS, 170), (20, 20, 20))
    center_text(d, (20, 360, w - 20, 470), text, font(SANS, 58), (20, 20, 20))
    center_text(d, (20, 470, w - 20, 600), sub, font(SANS_R, 30), (40, 40, 40))
    save(aged(im, 0.4, 7), name)


def screen(name, lines, color=(110, 220, 255)):
    w, h = 512, 320
    im = Image.new("RGB", (w, h), (6, 14, 22))
    d = ImageDraw.Draw(im)
    f = font(MONO, 26)
    for k, line in enumerate(lines):
        d.text((24, 22 + k * 40), line, font=f, fill=color)
    for y in range(0, h, 4):
        d.line((0, y, w, y), fill=(0, 0, 0), width=1)
    save(im.filter(ImageFilter.GaussianBlur(0.6)), name)


def diploma(name, title, lines, seal=(150, 40, 40)):
    """Грамота / диплом в рамке на стене кабинета (вертикальный лист)."""
    w, h = 600, 800
    im = Image.new("RGB", (w, h), (244, 238, 220))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, w - 19, h - 19), outline=(160, 130, 70), width=6)
    d.rectangle((34, 34, w - 35, h - 35), outline=(190, 165, 110), width=2)
    center_text(d, (40, 70, w - 40, 160), title, fit(d, title, SERIF, 54, w - 120), (90, 60, 30))
    f = font(SERIF.replace("Bold", ""), 26) if os.path.exists(SERIF.replace("-Bold", "")) else font(SANS_R, 26)
    for k, line in enumerate(lines):
        center_text(d, (40, 220 + k * 46, w - 40, 260 + k * 46), line, fit(d, line, SANS_R, 28, w - 120), (60, 50, 40))
    d.ellipse((w // 2 - 60, h - 220, w // 2 + 60, h - 100), fill=seal)
    d.ellipse((w // 2 - 46, h - 206, w // 2 + 46, h - 114), outline=(230, 200, 180), width=3)
    save(aged(im, 0.2, sum(map(ord, name)) % 100), name)


def schedule(name):
    """Распорядок экспериментов на стене шлюза."""
    w, h = 900, 600
    im = Image.new("RGB", (w, h), (236, 238, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 70), fill=(170, 40, 40))
    center_text(d, (0, 0, w, 70), "ПОРЯДОК ДОПУСКА К ЯДРУ", font(SANS, 38), (250, 250, 250))
    rows = ["1. Снять металлические предметы.", "2. Пройти дезинфекцию (3 мин).", "3. Подтвердить личность ладонью.",
            "4. Не смотреть в капсулы дольше 10 с.", "5. При отторжении образа — покинуть зал.",
            "6. Донор не должен оставаться один."]
    for k, row in enumerate(rows):
        d.text((40, 100 + k * 76), row, font=font(SANS_R, 32), fill=(30, 36, 44))
    save(aged(im, 0.35, 7), name)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    logo()
    card()
    sign("ar_sign_lab.png", "ЛАБОРАТОРИЯ ЗАПИСИ", "Каб. 1 · только персонал")
    sign("ar_sign_office.png", "КАБИНЕТ 2", "Вейн Э. — ведущий инженер")
    sign("ar_sign_lounge.png", "КОМНАТА ОТДЫХА", "Каб. 3")
    sign("ar_sign_vault.png", "ХРАНИЛИЩЕ", "Серверный зал · допуск 2", stripe=(170, 40, 40))
    sign("ar_sign_anna.png", "Д-Р А. ВАЙС", "Руководитель программы", stripe=(90, 70, 150))
    sign("ar_sign_ward.png", "ПАЛАТА 6", "Наблюдение", stripe=(200, 120, 150))
    sign("ar_sign_core.png", "ЯДРО · THE RECALL", "Вход только с разрешения д-ра Вайс", stripe=(170, 40, 40))
    note("ar_note_anna1.png", ["Э. снова остался на ночь.", "Он говорит с капсулой", "так, будто она слышит.",
                               "", "Recall не возвращает людей.", "Он возвращает то, что мы", "о них помним.",
                               "", "— А. В."], seed=1)
    note("ar_note_anna2.png", ["Протокол 31:", "образ Л. В. нестабилен.", "Отторжение 62%.",
                               "Донор отказывается", "прекращать запись.", "", "Я отключу ядро",
                               "сама, если придётся."], seed=2)
    board()
    warning("ar_warning_glass.png", "ОСТОРОЖНО", "Битое стекло капсул. Не шуметь.")
    screen("ar_screen_vault.png", ["> ДОСТУП: ХРАНИЛИЩЕ", "> ВВЕДИТЕ КОД ____", "> подсказка:", "  день, который", "  ты пропустил"])
    screen("ar_screen_core.png", ["THE RECALL v.3", "ОБРАЗ: ЛИНА ВЕЙН", "СТАБИЛЬНОСТЬ: 38%", "ДОНОР: ПОДКЛЮЧЁН",
                                  "ПАМЯТЬ: ПЕРЕПОЛНЕНА"], color=(255, 120, 110))
    diploma("ar_diploma1.png", "ДИПЛОМ", ["кандидата наук", "Вайс Анна Сергеевна", "Нейрофизиология памяти", "", "1996"])
    diploma("ar_diploma2.png", "ГРАМОТА", ["за создание системы", "THE RECALL", "MEMORY FOUNDATION", "", "2001"],
            seal=(40, 70, 140))
    schedule("ar_core_rules.png")
    warning("ar_warning_core.png", "ВНИМАНИЕ", "Ядро под напряжением памяти.")
