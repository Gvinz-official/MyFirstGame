#!/usr/bin/env python3
"""Процедурные модели Архива памяти (MEMORY FOUNDATION): Blender (bpy) -> assets/models/furniture/ar_*.glb.

Те же правила, что в build_furniture.py (общий класс Model): координаты Godot, начало модели —
центр следа на полу, лицевая сторона на +Z, имена материалов = файлы assets/materials/<имя>.tres
(их пишет tools/build_archive.py).

Запуск: python3 tools/blender/build_archive_props.py [имя ...]
Затем: импорт Godot -> python3 tools/blender/set_external_materials.py -> импорт ещё раз.
Лицензия: модели создаются этим скриптом и принадлежат проекту.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_furniture as BF  # noqa: E402  (подключает bpy, bmesh)
from build_furniture import Model, _tube, model  # noqa: E402
import build_square_props as SQP  # noqa: E402,F401  (материалы превью площади; его модели не нужны)

import bpy  # noqa: E402

BF.PREVIEW.update({
    "lab_metal": (0.62, 0.64, 0.66), "lab_white": (0.85, 0.86, 0.85), "rack_black": (0.05, 0.055, 0.06),
    "led_green": (0.2, 1.0, 0.4), "led_red": (1.0, 0.15, 0.1), "capsule_glass": (0.5, 0.8, 0.9),
    "memory_glow": (0.5, 0.9, 1.0), "screen_glow": (0.3, 0.5, 0.8), "lab_coat": (0.9, 0.9, 0.88),
    "cake_cream": (0.95, 0.88, 0.8), "candle": (0.9, 0.6, 0.7), "gift_red": (0.7, 0.1, 0.12),
    "ribbon_gold": (0.9, 0.7, 0.2), "rubber": (0.03, 0.03, 0.03), "balloon_red": (0.8, 0.1, 0.1),
    "balloon_blue": (0.2, 0.35, 0.85), "balloon_yellow": (0.95, 0.8, 0.2), "lamp_tube": (1.0, 1.0, 0.95),
    "raincoat_yellow": (0.95, 0.78, 0.15), "core_ring": (0.3, 0.32, 0.36),
    "en_rock": (0.3, 0.29, 0.28), "skin_pale": (0.85, 0.78, 0.72), "coat_dark": (0.08, 0.08, 0.09),
})

# Модели архива собираются отдельно.
BF.MODELS.clear()

_SLICE_STEP = {"ar_core": 0.6, "ar_server_rack": 0.7, "ar_capsule": 0.35, "ar_capsule_broken": 0.35,
               "ar_debris": 0.5, "ar_console": 0.3, "ar_turnstile": 0.3, "ar_locker_tall": 0.3,
               "ar_hospital_bed": 0.25, "ar_staff": 0.5, "ar_glass_shards": 5.0, "ar_ceiling_lamp": 0.5,
               "ar_balloons": 5.0, "en_lina": 0.4, "en_elias_sleeper": 0.5, "en_island": 5.0}
_current = [BF.STEP]
_orig_slice = SQP._orig_slice


def _slice(part, dims, step=None, axes=(0, 1, 2)):
    _orig_slice(part, dims, _current[0], axes)


BF._slice = _slice


# ================================================================================================
# Вестибюль
# ================================================================================================
@model
def ar_turnstile(m: Model):
    """Турникет-трипод: тумба 0.3 x 1.0 x 0.9 (по Z), три штанги вращаются через проход на +X,
    считыватель пропуска на тумбе. Начало — центр тумбы. Панели на винтах, вентиляционные прорези,
    стрелка и «крест» на торцах, потёртая резина основания."""
    m.box((0, 0.5, 0), (0.3, 1.0, 0.9), "lab_metal", bevel=0.03, seg=3)
    m.box((0, 1.01, 0), (0.34, 0.04, 0.94), "chrome", bevel=0.012, seg=3)
    m.box((0.155, 0.6, 0), (0.01, 0.6, 0.7), "rack_black", bevel=0.003)          # тёмная вставка
    for s in (-1, 1):
        for y in (0.33, 0.87):
            for z in (-0.33, 0.33):
                m.cyl((s * 0.152, y, z), 0.007, 0.004, "chrome", seg=8, rot=(0, 0, 90))   # винты
        for k in range(6):                                                        # прорези
            m.box((-0.152, 0.15 + k * 0.03, s * 0.25), (0.004, 0.008, 0.18), "rack_black", bevel=0.0)
    for s, mat in ((-1, "led_red"), (1, "led_green")):                          # индикаторы на торцах
        m.box((0, 0.88, s * 0.452), (0.12, 0.12, 0.006), "rack_black", bevel=0.004)
        if s > 0:
            m.box((0, 0.88, 0.456), (0.06, 0.016, 0.004), mat, bevel=0.0)
            m.box((0.02, 0.88, 0.456), (0.03, 0.03, 0.004), mat, bevel=0.0, rot=(0, 0, 45))
        else:
            for a in (45, -45):
                m.box((0, 0.88, -0.456), (0.07, 0.014, 0.004), mat, bevel=0.0, rot=(0, 0, a))
    # Считыватель: наклонная панель с окном, красным и зелёным огоньком.
    m.box((0, 1.08, 0.25), (0.22, 0.06, 0.2), "rack_black", bevel=0.012, seg=3, rot=(-20, 0, 0))
    m.box((0, 1.11, 0.24), (0.14, 0.004, 0.1), "screen_glow", bevel=0.001, rot=(-20, 0, 0))
    m.box((-0.05, 1.12, 0.31), (0.03, 0.01, 0.02), "led_red", bevel=0.003, rot=(-20, 0, 0))
    m.box((0.05, 1.12, 0.31), (0.03, 0.01, 0.02), "led_green", bevel=0.003, rot=(-20, 0, 0))
    # Ступица и три штанги (одна поперёк прохода).
    hub = (0.17, 0.82, 0)
    m.cyl(hub, 0.075, 0.09, "chrome", seg=20, rot=(0, 0, 90), bevel=0.01)
    m.cyl((0.22, 0.82, 0), 0.04, 0.02, "rack_black", seg=16, rot=(0, 0, 90))
    for end in ((0.72, 0.85, 0.0), (0.4, 0.42, 0.3), (0.4, 0.42, -0.3)):
        _tube(m, hub, end, 0.019, "chrome", seg=12)
        m.ellipsoid(end, (0.024, 0.024, 0.024), "rubber", seg=10)
    m.box((0, 0.02, 0), (0.36, 0.04, 0.96), "rubber", bevel=0.01)
    for z in (-0.4, 0.4):                                                         # анкерные болты
        m.cyl((0.14, 0.045, z), 0.012, 0.01, "chrome", seg=6)


@model
def ar_badge(m: Model):
    """Пропуск сотрудника: пластиковая карточка с фото, полосой и штрихкодом, клипса и обрывок шнурка
    (лежит плашмя)."""
    m.floor_shadow = False
    m.box((0, 0.002, 0), (0.054, 0.004, 0.086), "lab_white", bevel=0.002)
    m.box((0.012, 0.0045, -0.012), (0.022, 0.001, 0.028), "photo", bevel=0.0005)      # фото
    for k in range(3):                                                                # строки текста
        m.box((-0.014, 0.0045, -0.022 + k * 0.009), (0.018, 0.001, 0.003), "black", bevel=0.0)
    m.box((0, 0.0045, 0.03), (0.048, 0.001, 0.009), "gift_red", bevel=0.0005)
    for k in range(12):                                                               # штрихкод
        m.box((-0.018 + k * 0.0033, 0.0045, 0.018), (0.0012 + (k % 3) * 0.0006, 0.001, 0.008), "black", bevel=0.0)
    m.box((0, 0.004, -0.05), (0.014, 0.004, 0.016), "chrome", bevel=0.001)
    m.torus((0, 0.004, -0.062), 0.006, 0.0015, "chrome", seg=10)
    for k in range(5):                                                                # шнурок
        m.box((0.004 * k, 0.003, -0.072 - k * 0.012), (0.01, 0.002, 0.014), "balloon_blue", bevel=0.0,
              rot=(0, k * 12, 0))


@model
def ar_keypad(m: Model):
    """Кодовый замок на стене (лицом на +Z): корпус с козырьком и винтами, экранчик за стеклом,
    12 кнопок с цифрами-насечками, динамик, индикатор."""
    m.floor_shadow = False
    m.box((0, 0, 0.015), (0.16, 0.24, 0.03), "lab_metal", bevel=0.008, seg=3)
    m.box((0, 0.125, 0.04), (0.17, 0.01, 0.05), "lab_metal", bevel=0.004)             # козырёк
    for x in (-0.065, 0.065):
        for y in (-0.105, 0.105):
            m.cyl((x, y, 0.031), 0.004, 0.003, "chrome", seg=6, rot=(90, 0, 0))
    m.box((0, 0.075, 0.031), (0.12, 0.04, 0.004), "screen_glow", bevel=0.001)
    m.box((0, 0.075, 0.034), (0.126, 0.046, 0.002), "glass", bevel=0.001)
    for r in range(4):
        for c in range(3):
            x, y = -0.04 + c * 0.04, 0.025 - r * 0.035
            m.box((x, y, 0.033), (0.034, 0.03, 0.004), "rack_black", bevel=0.002)      # гнездо
            m.box((x, y, 0.037), (0.028, 0.024, 0.008), "chrome", bevel=0.003, seg=3)
            m.box((x, y, 0.0415), (0.008, 0.01, 0.001), "black", bevel=0.0)             # цифра
    for k in range(4):                                                                # динамик
        m.box((-0.03 + k * 0.02, -0.105, 0.031), (0.004, 0.012, 0.002), "black", bevel=0.0)
    m.box((0.065, 0.1, 0.032), (0.012, 0.012, 0.004), "led_red", bevel=0.002)


# ================================================================================================
# Лаборатории и кабинеты
# ================================================================================================
@model
def ar_lab_desk(m: Model):
    """Лабораторный стол 1.6 x 0.8 (верх на 0.76): металлические ножки-рама, тумба слева, монитор
    и клавиатура. Под столом можно спрятаться (справа свободно)."""
    W, D = 1.6, 0.8
    m.box((0, 0.76, 0), (W, 0.03, D), "lab_white", bevel=0.006)
    for x in (-W / 2 + 0.04, W / 2 - 0.04):
        m.box((x, 0.37, 0), (0.04, 0.74, D - 0.08), "lab_metal", bevel=0.006)
        m.box((x, 0.03, 0), (0.06, 0.06, D - 0.02), "lab_metal", bevel=0.01)
    m.box((0, 0.5, -D / 2 + 0.03), (W - 0.1, 0.4, 0.02), "lab_metal", bevel=0.004)      # задняя панель
    # Тумба с ящиками.
    m.box((-0.5, 0.38, 0.02), (0.45, 0.68, 0.68), "lab_metal", bevel=0.008)
    for k in range(3):
        y = 0.6 - k * 0.21
        m.box((-0.5, y, 0.365), (0.41, 0.18, 0.012), "lab_white", bevel=0.003)
        m.box((-0.5, y + 0.05, 0.375), (0.12, 0.015, 0.012), "chrome", bevel=0.003)
    # Монитор, клавиатура, бумаги, кружка.
    m.box((0.1, 0.78, -0.2), (0.22, 0.02, 0.16), "rack_black", bevel=0.005)
    m.box((0.1, 0.86, -0.2), (0.04, 0.15, 0.03), "rack_black", bevel=0.005)
    m.box((0.1, 1.06, -0.18), (0.56, 0.34, 0.04), "rack_black", bevel=0.01)
    m.box((0.1, 1.06, -0.159), (0.52, 0.3, 0.003), "screen_glow", bevel=0.001)
    m.box((0.1, 0.785, 0.12), (0.44, 0.02, 0.15), "rack_black", bevel=0.004)
    m.box((0.5, 0.779, 0.05), (0.22, 0.006, 0.3), "paper", bevel=0.001, rot=(0, 12, 0))
    m.cyl((-0.55, 0.82, -0.15), 0.04, 0.1, "lab_white", seg=14)
    m.torus((-0.505, 0.82, -0.15), 0.025, 0.006, "lab_white", seg=10, rot=(90, 0, 0))   # ручка кружки
    for r in range(4):                                                                # клавиши
        for c in range(12):
            m.box((-0.1 + c * 0.034 + (r % 2) * 0.008, 0.797, 0.07 + r * 0.032), (0.028, 0.008, 0.026), "lab_metal",
                  bevel=0.002, seg=1)
    m.ellipsoid((0.42, 0.786, 0.18), (0.03, 0.016, 0.05), "rack_black", seg=10)        # мышь
    _tube(m, (0.42, 0.79, 0.13), (0.3, 0.78, -0.3), 0.003, "rack_black", seg=4)
    _tube(m, (0.1, 0.9, -0.21), (0.0, 0.5, -0.37), 0.004, "rack_black", seg=4)         # кабель монитора
    for k, (x, y, a) in enumerate(((-0.12, 1.2, 4), (0.32, 1.17, -6), (0.33, 0.96, 3))):   # стикеры
        m.box((x, y, -0.157), (0.05, 0.05, 0.001), ("balloon_yellow", "balloon_yellow", "fabric_pink")[k],
              bevel=0.0, rot=(0, 0, a))
    m.cyl((-0.68, 0.83, 0.1), 0.035, 0.11, "lab_metal", seg=14)                          # стакан с ручками
    for k in range(4):
        m.cyl((-0.68 + 0.01 * (k - 1.5), 0.9, 0.1 + 0.008 * (k % 2)), 0.004, 0.14,
              ("rack_black", "balloon_blue", "balloon_red", "rack_black")[k], seg=6, rot=(4 * (k - 1.5), 0, 0))
    for k in range(3):                                                                # стопка бумаг
        m.box((0.55, 0.78 + k * 0.004, 0.05), (0.22, 0.003, 0.3), "paper", bevel=0.0, rot=(0, 12 + k * 4, 0))


@model
def ar_office_chair(m: Model):
    """Офисное кресло: пятилучевая крестовина на сдвоенных колёсиках, газлифт с кожухом, механизм под
    сиденьем с рычагом, сиденье и спинка с прострочкой, подлокотники (спинка на -Z)."""
    for k in range(5):
        a = k / 5 * math.tau
        end = (math.sin(a) * 0.3, 0.075, math.cos(a) * 0.3)
        _tube(m, (0, 0.11, 0), end, 0.022, "rack_black", seg=8)
        m.cyl((end[0], 0.065, end[2]), 0.012, 0.02, "chrome", seg=8)
        for s in (-1, 1):                                                             # сдвоенное колесо
            off = 0.013 * s
            m.cyl((end[0] + math.cos(a) * off, 0.03, end[2] - math.sin(a) * off), 0.03, 0.012, "rubber", seg=14,
                  rot=(90, math.degrees(a), 0))
    m.cyl((0, 0.12, 0), 0.05, 0.04, "rack_black", seg=14, bevel=0.01)
    m.cyl((0, 0.22, 0), 0.03, 0.16, "rack_black", seg=14)                              # кожух
    m.cyl((0, 0.35, 0), 0.022, 0.14, "chrome", seg=12)
    m.box((0, 0.43, 0.02), (0.2, 0.04, 0.22), "rack_black", bevel=0.008)              # механизм
    m.cyl((0.15, 0.42, 0.08), 0.007, 0.12, "chrome", seg=8, rot=(0, 0, 90))            # рычаг
    m.ellipsoid((0.21, 0.42, 0.08), (0.016, 0.012, 0.012), "rack_black", seg=8)
    m.cushion((0, 0.48, 0), (0.48, 0.08, 0.46), "rack_black", soft=0.4)
    for x in (-0.1, 0.1):                                                             # прострочка
        m.box((x, 0.522, 0.02), (0.004, 0.002, 0.34), "rubber", bevel=0.0)
    m.box((0, 0.52, -0.24), (0.06, 0.28, 0.03), "rack_black", bevel=0.01, rot=(-10, 0, 0))
    m.cushion((0, 0.82, -0.27), (0.44, 0.5, 0.07), "rack_black", soft=0.45, rot=(-8, 0, 0))
    m.box((0, 0.8, -0.232), (0.3, 0.004, 0.002), "rubber", bevel=0.0, rot=(-8, 0, 0))
    for x in (-0.26, 0.26):                                                           # подлокотники
        m.box((x, 0.56, -0.02), (0.03, 0.2, 0.04), "rack_black", bevel=0.008)
        m.box((x, 0.67, 0.02), (0.07, 0.03, 0.26), "rack_black", bevel=0.012, seg=3)


@model
def ar_file_cabinet(m: Model):
    """Картотечный шкаф 0.5 x 1.3 x 0.65, четыре ящика с табличками (фасад на +Z)."""
    m.box((0, 0.65, 0), (0.5, 1.3, 0.65), "lab_metal", bevel=0.008)
    for k in range(4):
        y = 1.12 - k * 0.3
        m.box((0, y, 0.327), (0.45, 0.27, 0.012), "lab_metal", bevel=0.004)
        m.box((0, y + 0.07, 0.336), (0.12, 0.04, 0.006), "paper", bevel=0.001)
        m.box((0, y - 0.03, 0.338), (0.14, 0.022, 0.016), "chrome", bevel=0.005)
    # Один ящик выдвинут, внутри папки.
    m.box((0, 0.52, 0.45), (0.44, 0.24, 0.26), "lab_metal", bevel=0.004)
    for k in range(6):
        m.box((-0.15 + k * 0.06, 0.6, 0.45), (0.01, 0.2, 0.24), "book_beige", bevel=0.002)
    for k in range(6):                                                                # ярлыки папок
        m.box((-0.15 + k * 0.06, 0.705, 0.4 + (k % 3) * 0.05), (0.012, 0.02, 0.04), "paper", bevel=0.0)
    for x in (-0.215, 0.215):                                                         # направляющие
        m.box((x, 0.42, 0.45), (0.012, 0.02, 0.27), "chrome", bevel=0.002)
    m.cyl((0.18, 1.28, 0.328), 0.012, 0.01, "chrome", seg=10, rot=(90, 0, 0))          # замок
    for k in range(4):                                                                # строчки на ярлыках
        m.box((0, 1.19 - k * 0.3, 0.3395), (0.08, 0.004, 0.001), "black", bevel=0.0)
    m.box((0, 0.02, 0), (0.46, 0.04, 0.6), "rack_black", bevel=0.004)                 # цоколь


@model
def ar_console(m: Model):
    """Пульт записи памяти 2.2 x 1.0: наклонная панель с экранами, тумблерами и лампочками (оператор на +Z)."""
    m.box((0, 0.42, -0.1), (2.2, 0.84, 0.8), "lab_metal", bevel=0.01)
    m.box((0, 0.88, 0.1), (2.24, 0.06, 0.5), "lab_white", bevel=0.01, rot=(18, 0, 0))
    for k, x in enumerate((-0.7, 0.0, 0.7)):
        m.box((x, 1.25, -0.33), (0.56, 0.42, 0.12), "rack_black", bevel=0.015, rot=(-8, 0, 0))
        m.box((x, 1.25, -0.265), (0.5, 0.36, 0.005), "screen_glow", bevel=0.001, rot=(-8, 0, 0))
    rnd = random.Random(4)
    for k in range(22):
        x = -1.0 + k * 0.095
        mat = rnd.choice(["led_green", "led_red", "chrome", "chrome"])
        m.box((x, 0.93, 0.18 + (k % 2) * 0.12), (0.035, 0.03, 0.035), mat, bevel=0.006, rot=(18, 0, 0))
    m.box((0, 0.07, -0.1), (2.16, 0.14, 0.76), "rack_black", bevel=0.004)
    for k in range(8):                                                                # поворотные ручки
        m.cyl((-0.9 + k * 0.26, 0.97, 0.02), 0.022, 0.03, "rack_black", seg=14, rot=(18, 0, 0), bevel=0.004)
        m.box((-0.9 + k * 0.26, 0.985, 0.01), (0.004, 0.004, 0.02), "lab_white", bevel=0.0, rot=(18, 0, 0))
    for k in range(6):                                                                # фейдеры
        x = 0.35 + k * 0.1
        m.box((x, 0.905, 0.3), (0.012, 0.004, 0.16), "rack_black", bevel=0.0, rot=(18, 0, 0))
        m.box((x, 0.915, 0.27 + (k % 3) * 0.03), (0.03, 0.02, 0.018), "lab_white", bevel=0.003, rot=(18, 0, 0))
    for x in (-0.55, -0.35):                                                          # стрелочные индикаторы
        m.box((x, 0.95, -0.05), (0.14, 0.06, 0.01), "paper", bevel=0.002, rot=(18, 0, 0))
        m.box((x + 0.02, 0.96, -0.048), (0.002, 0.045, 0.002), "led_red", bevel=0.0, rot=(18, 0, 25))
    m.cyl((-0.95, 0.99, 0.15), 0.02, 0.02, "chrome", seg=6, rot=(18, 0, 0))            # ключ-выключатель
    m.box((-0.95, 1.01, 0.15), (0.006, 0.03, 0.006), "brass", bevel=0.001, rot=(18, 0, 30))
    _tube(m, (0.9, 0.95, -0.1), (0.9, 1.25, 0.05), 0.006, "chrome", seg=6)              # микрофон на гибкой ножке
    _tube(m, (0.9, 1.25, 0.05), (0.85, 1.32, 0.15), 0.006, "chrome", seg=6)
    m.ellipsoid((0.84, 1.33, 0.17), (0.025, 0.025, 0.04), "rack_black", seg=10)
    for s in (-1, 1):                                                                 # наушники
        m.cyl((0.6 + s * 0.08, 0.93, 0.1), 0.04, 0.03, "rack_black", seg=14, rot=(18, 0, 0))
    m.torus((0.6, 0.94, 0.1), 0.08, 0.008, "rack_black", seg=14, rot=(18, 0, 0))


@model
def ar_recorder(m: Model):
    """Катушечный магнитофон Анны: корпус, две катушки, кнопки, микрофон на подставке."""
    m.floor_shadow = False
    m.box((0, 0.06, 0), (0.42, 0.12, 0.3), "lab_metal", bevel=0.01)
    m.box((0, 0.121, 0.0), (0.4, 0.002, 0.28), "rack_black", bevel=0.001)
    for x in (-0.1, 0.1):
        m.cyl((x, 0.13, -0.03), 0.075, 0.012, "chrome", seg=24)
        m.cyl((x, 0.14, -0.03), 0.055, 0.012, "rack_black", seg=24)
        m.cyl((x, 0.15, -0.03), 0.012, 0.02, "chrome", seg=10)
    for k in range(5):
        m.box((-0.12 + k * 0.06, 0.125, 0.11), (0.04, 0.012, 0.03), "lab_white", bevel=0.003)
    m.box((0.17, 0.125, 0.11), (0.02, 0.006, 0.02), "led_red", bevel=0.002)
    m.cyl((0.3, 0.01, 0.05), 0.04, 0.02, "rack_black", seg=14)
    _tube(m, (0.3, 0.02, 0.05), (0.3, 0.16, 0.02), 0.006, "chrome", seg=8)
    m.ellipsoid((0.3, 0.19, 0.02), (0.025, 0.04, 0.025), "rack_black", seg=12)


@model
def ar_tray_cart(m: Model):
    """Тележка с подносом инструментов (0.6 x 0.9 x 0.4) — то, что падает и шумит: стойки с поворотными
    колёсами, поднос с бортиком, ручка, на подносе пинцеты, ножницы, шприц и салфетка; внизу коробка."""
    for x in (-0.27, 0.27):
        for z in (-0.17, 0.17):
            m.cyl((x, 0.47, z), 0.012, 0.82, "chrome", seg=10)
            m.cyl((x, 0.065, z), 0.015, 0.03, "chrome", seg=8)                          # вилка
            m.cyl((x + 0.015, 0.035, z), 0.03, 0.018, "rubber", seg=14, rot=(90, 0, 0))
    m.box((0, 0.88, 0), (0.6, 0.012, 0.4), "chrome", bevel=0.004)
    for x in (-0.3, 0.3):                                                             # бортик
        m.box((x, 0.9, 0), (0.008, 0.03, 0.4), "chrome", bevel=0.002)
    for z in (-0.2, 0.2):
        m.box((0, 0.9, z), (0.6, 0.03, 0.008), "chrome", bevel=0.002)
    _tube(m, (-0.3, 0.88, -0.15), (-0.38, 0.9, -0.15), 0.01, "chrome", seg=8)        # ручка
    _tube(m, (-0.3, 0.88, 0.15), (-0.38, 0.9, 0.15), 0.01, "chrome", seg=8)
    _tube(m, (-0.38, 0.9, -0.15), (-0.38, 0.9, 0.15), 0.012, "chrome", seg=8)
    m.box((0, 0.35, 0), (0.58, 0.012, 0.38), "chrome", bevel=0.004)
    m.box((0.1, 0.42, 0.02), (0.26, 0.13, 0.2), "lab_white", bevel=0.006)             # коробка
    m.box((-0.1, 0.888, 0.05), (0.2, 0.002, 0.16), "lab_white", bevel=0.0, rot=(0, 10, 0))   # салфетка
    for k in range(4):                                                                # пинцеты
        m.box((-0.18 + k * 0.03, 0.892, 0.04), (0.008, 0.004, 0.14), "chrome", bevel=0.001, rot=(0, 6 * k, 0))
    for s in (-1, 1):                                                                 # ножницы
        m.box((0.12, 0.893, -0.05), (0.01, 0.004, 0.13), "chrome", bevel=0.001, rot=(0, s * 12, 0))
        m.torus((0.12 + s * 0.02, 0.893, -0.13), 0.015, 0.003, "chrome", seg=10)
    m.cyl((0.18, 0.9, 0.08), 0.01, 0.1, "glass", seg=10, rot=(90, 0, 0))               # шприц
    m.cyl((0.18, 0.9, 0.14), 0.002, 0.03, "chrome", seg=6, rot=(90, 0, 0))


@model
def ar_tray_fallen(m: Model):
    """Поднос и инструменты, рассыпанные на полу (после падения): перевёрнутый поднос с бортиком,
    пинцеты, ножницы, шприц, коробка и салфетка."""
    m.floor_shadow = False
    m.box((0.1, 0.02, 0.05), (0.6, 0.012, 0.4), "chrome", bevel=0.004, rot=(0, 25, 0))
    for dx, dz, w, d in ((0.3, 0, 0.008, 0.4), (-0.3, 0, 0.008, 0.4), (0, 0.2, 0.6, 0.008), (0, -0.2, 0.6, 0.008)):
        r = math.radians(25)
        m.box((0.1 + dx * math.cos(r) + dz * math.sin(r), 0.01, 0.05 - dx * math.sin(r) + dz * math.cos(r)),
              (w, 0.02, d), "chrome", bevel=0.002, rot=(0, 25, 0))
    rnd = random.Random(7)
    for k in range(9):
        m.box((rnd.uniform(-0.6, 0.7), 0.004, rnd.uniform(-0.5, 0.5)), (0.008, 0.004, 0.14), "chrome",
              bevel=0.001, rot=(0, rnd.uniform(0, 180), 0))
    for s in (-1, 1):                                                                 # ножницы
        m.box((-0.35, 0.004, 0.3), (0.01, 0.004, 0.13), "chrome", bevel=0.001, rot=(0, 40 + s * 12, 0))
        m.torus((-0.35 + s * 0.02 - 0.05, 0.004, 0.35), 0.015, 0.003, "chrome", seg=10)
    m.cyl((0.5, 0.01, -0.35), 0.01, 0.1, "glass", seg=10, rot=(90, 60, 0))             # шприц
    m.box((-0.5, 0.06, -0.3), (0.26, 0.12, 0.2), "lab_white", bevel=0.006, rot=(70, 30, 0))   # коробка
    m.box((0.6, 0.002, 0.3), (0.2, 0.002, 0.16), "lab_white", bevel=0.0, rot=(0, -20, 0))     # салфетка


# ================================================================================================
# Серверный зал: стойки, капсулы памяти, стекло
# ================================================================================================
@model
def ar_server_rack(m: Model):
    """Серверная стойка 0.8 (X) x 2.2 x 1.1 (Z), двери-решётки с двух сторон (±Z), огоньки, кабели сверху."""
    W, H, D = 0.8, 2.2, 1.1
    m.box((0, H / 2, 0), (W, H, D), "rack_black", bevel=0.01)
    rnd = random.Random(11)
    for side in (-1, 1):
        z = side * (D / 2 + 0.006)
        # Решётка двери и юниты за ней.
        m.box((0, H / 2, z), (W - 0.06, H - 0.1, 0.01), "rack_black", bevel=0.003)
        for k in range(9):
            y = 0.25 + k * 0.205
            m.box((0, y, z + side * 0.006), (W - 0.14, 0.17, 0.004), "lab_metal", bevel=0.0)
            for j in range(2):
                mat = rnd.choice(["led_green", "led_green", "led_red"])
                m.box((-0.3 + j * 0.035, y + 0.04, z + side * 0.01), (0.014, 0.014, 0.004), mat, bevel=0.0)
        m.box((W / 2 - 0.06, H * 0.55, z + side * 0.015), (0.02, 0.2, 0.02), "chrome", bevel=0.006)
        for k in range(18):                                              # перфорация двери
            m.box((0, 0.12 + k * 0.11, z + side * 0.012), (W - 0.1, 0.006, 0.002), "lab_metal", bevel=0.0)
        for k in range(9):                                               # этикетки юнитов
            m.box((0.22, 0.29 + k * 0.205, z + side * 0.009), (0.08, 0.02, 0.001), "paper", bevel=0.0)
        for x in (-W / 2 + 0.03, W / 2 - 0.03):                          # петли
            for y in (0.3, H - 0.3):
                m.cyl((x, y, z + side * 0.008), 0.01, 0.06, "chrome", seg=8)
        m.cyl((W / 2 - 0.06, H * 0.55 + 0.13, z + side * 0.02), 0.01, 0.006, "black", seg=8, rot=(90, 0, 0))
    m.box((0, H + 0.02, 0), (W + 0.02, 0.04, D + 0.02), "lab_metal", bevel=0.006)
    m.box((0, 0.04, 0), (W - 0.04, 0.08, D - 0.04), "rubber", bevel=0.004)
    for k in range(4):                                                   # пучок кабелей уходит вверх
        _tube(m, (-0.25 + k * 0.15, H + 0.02, 0.0), (-0.25 + k * 0.15, H + 0.35, -0.2), 0.02, "rubber", seg=8)
    for k in range(3):                                                   # тонкие цветные кабели
        _tube(m, (0.2 + k * 0.05, H + 0.02, 0.1), (0.2 + k * 0.05, H + 0.35, 0.25), 0.007,
              ("balloon_blue", "balloon_yellow", "balloon_red")[k], seg=6)
    for x in (-W / 2 + 0.01, W / 2 - 0.01):                              # боковые вентиляционные щели
        for k in range(10):
            m.box((x, 0.5 + k * 0.12, 0), (0.002, 0.012, D - 0.3), "black", bevel=0.0)


def _capsule(m: Model, broken: bool):
    """Капсула памяти: стальное основание с кабелями, стеклянный цилиндр r 0.42 x 1.5, крышка-кольцо.
    Внутри — светящийся «сгусток» (memory_glow). Разбитая — осколки стекла, сгусток угас."""
    m.cyl((0, 0.15, 0), 0.55, 0.3, "lab_metal", seg=28, bevel=0.02)
    m.cyl((0, 0.32, 0), 0.47, 0.06, "chrome", seg=28)
    m.torus((0, 0.33, 0), 0.47, 0.025, "rack_black", seg=28)
    top = 1.9
    m.cyl((0, top, 0), 0.5, 0.18, "lab_metal", seg=28, bevel=0.015)
    m.torus((0, top - 0.09, 0), 0.47, 0.02, "chrome", seg=28)
    for k in range(4):                                                   # стойки рамы
        a = k / 4 * math.tau + math.pi / 4
        m.cyl((math.cos(a) * 0.47, 1.1, math.sin(a) * 0.47), 0.025, 1.6, "chrome", seg=10)
    for k in range(3):                                                   # кабели к полу
        a = k / 3 * math.tau
        _tube(m, (math.cos(a) * 0.5, 0.15, math.sin(a) * 0.5), (math.cos(a) * 0.85, 0.02, math.sin(a) * 0.85),
              0.03, "rubber", seg=8)
    m.box((0, 0.2, 0.55), (0.18, 0.12, 0.02), "screen_glow", bevel=0.004)
    m.box((0, 0.2, 0.548), (0.2, 0.14, 0.018), "rack_black", bevel=0.004)
    for k in range(12):                                                  # болты основания и крышки
        a = k / 12 * math.tau
        m.cyl((math.cos(a) * 0.52, 0.305, math.sin(a) * 0.52), 0.014, 0.012, "chrome", seg=6)
        m.cyl((math.cos(a) * 0.48, top + 0.092, math.sin(a) * 0.48), 0.012, 0.012, "chrome", seg=6)
    for k in range(3):                                                   # хомуты кабелей
        a = k / 3 * math.tau
        m.torus((math.cos(a) * 0.62, 0.1, math.sin(a) * 0.62), 0.035, 0.008, "chrome", seg=10,
                rot=(0, -math.degrees(a), 60))
    m.box((0.38, 0.22, 0.38), (0.12, 0.05, 0.004), "paper", bevel=0.0, rot=(0, -45, 0))   # табличка
    for k in range(6):                                                   # трубки охлаждения на крышке
        a = k / 6 * math.tau
        _tube(m, (math.cos(a) * 0.3, top + 0.09, math.sin(a) * 0.3), (math.cos(a) * 0.12, top + 0.22, math.sin(a) * 0.12),
              0.012, "lab_metal", seg=6)
    m.cyl((0, top + 0.24, 0), 0.13, 0.05, "lab_metal", seg=18, bevel=0.01)
    if not broken:
        m.cyl((0, 1.1, 0), 0.42, 1.5, "capsule_glass", seg=28)
        m.ellipsoid((0, 1.1, 0), (0.13, 0.22, 0.13), "memory_glow", seg=18)
    else:
        rnd = random.Random(23)
        # Остатки стекла: зубчатая нижняя кромка и обломки у верха.
        for k in range(18):
            a = k / 18 * math.tau
            h = rnd.uniform(0.08, 0.5)
            m.box((math.cos(a) * 0.42, 0.36 + h / 2, math.sin(a) * 0.42), (0.15, h, 0.012), "capsule_glass",
                  bevel=0.0, rot=(0, -math.degrees(a) + 90, rnd.uniform(-6, 6)))
        for k in range(9):
            a = k / 9 * math.tau + 0.2
            h = rnd.uniform(0.06, 0.3)
            m.box((math.cos(a) * 0.42, top - 0.1 - h / 2, math.sin(a) * 0.42), (0.15, h, 0.012), "capsule_glass",
                  bevel=0.0, rot=(0, -math.degrees(a) + 90, rnd.uniform(-8, 8)))
        m.ellipsoid((0, 0.4, 0), (0.08, 0.05, 0.08), "rack_black", seg=14)


@model
def ar_capsule(m: Model):
    _capsule(m, broken=False)


@model
def ar_capsule_broken(m: Model):
    _capsule(m, broken=True)


@model
def ar_glass_shards(m: Model):
    """Россыпь битого стекла 2.4 x 2.4 м (лежит на полу; по ней хрустят шаги)."""
    m.floor_shadow = False
    rnd = random.Random(31)
    for k in range(140):
        r = rnd.uniform(0, 1.15) ** 0.8
        a = rnd.uniform(0, math.tau)
        s = rnd.uniform(0.02, 0.09) * (1.4 - r * 0.6)
        m.box((math.cos(a) * r, 0.004, math.sin(a) * r), (s, 0.006, s * rnd.uniform(0.3, 0.9)), "capsule_glass",
              bevel=0.0, rot=(rnd.uniform(-8, 8), rnd.uniform(0, 180), rnd.uniform(-8, 8)))


# ================================================================================================
# Укрытия
# ================================================================================================
@model
def ar_locker_tall(m: Model):
    """Двухстворчатый металлический шкаф 1.0 x 2.05 x 0.65 (дверцы на +Z, одна приоткрыта): в нём прячутся."""
    W, H, D = 1.0, 2.05, 0.65
    m.box((0, H / 2, -D / 2 + 0.015), (W, H, 0.03), "lab_metal", bevel=0.004)         # задняя стенка
    for x in (-W / 2 + 0.015, W / 2 - 0.015):
        m.box((x, H / 2, 0), (0.03, H, D), "lab_metal", bevel=0.004)
    m.box((0, H - 0.015, 0), (W, 0.03, D), "lab_metal", bevel=0.004)
    m.box((0, 0.06, 0), (W, 0.12, D), "lab_metal", bevel=0.004)
    m.box((0, 1.7, -0.02), (W - 0.06, 0.02, D - 0.1), "lab_metal", bevel=0.003)        # полка
    _tube(m, (-0.45, 1.55, -0.05), (0.45, 1.55, -0.05), 0.01, "chrome", seg=8)          # штанга
    m.box((-0.15, 1.12, -0.05), (0.4, 0.8, 0.08), "lab_coat", bevel=0.03)                 # халат на штанге
    # Дверцы: левая закрыта, правая приоткрыта на 25°.
    m.box((-W / 4, H / 2 + 0.02, D / 2), (W / 2 - 0.01, H - 0.16, 0.02), "lab_metal", bevel=0.004)
    hx = W / 2
    a = math.radians(25)
    cx, cz = hx - math.cos(a) * W / 4, D / 2 + math.sin(a) * W / 4
    m.box((cx, H / 2 + 0.02, cz), (W / 2 - 0.01, H - 0.16, 0.02), "lab_metal", bevel=0.004, rot=(0, 25, 0))
    for k in range(6):                                                     # вентиляционные прорези
        m.box((-W / 4, 1.72 - k * 0.035, D / 2 + 0.011), (0.3, 0.012, 0.003), "rack_black", bevel=0.001)
    m.box((-0.04, 1.0, D / 2 + 0.02), (0.015, 0.16, 0.025), "chrome", bevel=0.005)
    m.box((0, H / 2, D / 2 - 0.12), (0.006, H - 0.2, 0.006), "rack_black", bevel=0.0)   # щель видна изнутри
    for y in (0.35, 1.0, 1.65):                                          # петли левой дверцы
        m.cyl((-W / 2 + 0.01, y, D / 2 + 0.005), 0.01, 0.07, "chrome", seg=8)
    m.box((-W / 4, 1.85, D / 2 + 0.012), (0.12, 0.04, 0.002), "paper", bevel=0.0)        # табличка с именем
    m.box((-W / 4, 0.4, D / 2 + 0.011), (0.3, 0.02, 0.002), "rack_black", bevel=0.0)     # нижние прорези
    m.box((-W / 4, 0.44, D / 2 + 0.011), (0.3, 0.02, 0.002), "rack_black", bevel=0.0)
    m.cyl((0.3, 1.76, -0.1), 0.04, 0.1, "lab_white", seg=12)                              # кружка на полке


# ================================================================================================
# Палата Лины
# ================================================================================================
@model
def ar_hospital_bed(m: Model):
    """Детская больничная кровать 0.95 x 2.0 (изголовье на -Z): трубчатая рама, колёса, бортики,
    матрас, подушка, одеяло с жёлтым зайцем-подушкой."""
    W, L = 0.95, 2.0
    for x in (-W / 2, W / 2):
        for z in (-L / 2 + 0.06, L / 2 - 0.06):
            m.cyl((x, 0.3, z), 0.02, 0.5, "lab_white", seg=10)
            m.ellipsoid((x, 0.05, z), (0.04, 0.05, 0.04), "rubber", seg=10)
    m.box((0, 0.48, 0), (W, 0.06, L), "lab_white", bevel=0.01)
    # Изголовье и изножье: трубы.
    for z, h in ((-L / 2, 1.05), (L / 2, 0.8)):
        _tube(m, (-W / 2, 0.5, z), (-W / 2, h, z), 0.022, "lab_white", seg=10)
        _tube(m, (W / 2, 0.5, z), (W / 2, h, z), 0.022, "lab_white", seg=10)
        _tube(m, (-W / 2, h, z), (W / 2, h, z), 0.022, "lab_white", seg=10)
        m.box((0, (0.5 + h) / 2 + 0.05, z), (W - 0.08, h - 0.6, 0.02), "lab_white", bevel=0.004)
    for x in (-W / 2 - 0.02, W / 2 + 0.02):                                # бортики
        _tube(m, (x, 0.72, -0.6), (x, 0.72, 0.3), 0.015, "chrome", seg=8)
        for z in (-0.55, -0.15, 0.25):
            _tube(m, (x, 0.5, z), (x, 0.72, z), 0.012, "chrome", seg=8)
    m.cushion((0, 0.58, 0), (W - 0.06, 0.16, L - 0.08), "linen", soft=0.4)
    m.pillow((0, 0.72, -L / 2 + 0.28), (0.6, 0.14, 0.36), "linen", puff=0.7, seed=5)
    m.drape((0, 0.67, 0.25), (W - 0.02, 1.3), "fabric_pink", drop=(0.18, 0.18, 0.0, 0.12))
    for x in (-W / 2, W / 2):                                              # тормоза на колёсах
        for z in (-L / 2 + 0.06, L / 2 - 0.06):
            m.box((x + (0.05 if x > 0 else -0.05), 0.09, z), (0.05, 0.015, 0.03), "balloon_red", bevel=0.004)
    m.cyl((0, 0.36, L / 2 + 0.04), 0.012, 0.08, "chrome", seg=8, rot=(90, 0, 0))   # рукоять подъёма
    m.cyl((0, 0.36, L / 2 + 0.08), 0.03, 0.015, "chrome", seg=12, rot=(90, 0, 0))
    _tube(m, (0, 0.36, L / 2 + 0.08), (0.06, 0.32, L / 2 + 0.09), 0.008, "chrome", seg=6)
    m.box((0.18, 0.62, L / 2 + 0.02), (0.18, 0.24, 0.012), "lab_white", bevel=0.004)   # карта пациента
    m.box((0.18, 0.62, L / 2 + 0.027), (0.15, 0.2, 0.002), "paper", bevel=0.0)
    m.box((0.18, 0.73, L / 2 + 0.03), (0.06, 0.02, 0.012), "chrome", bevel=0.003)
    m.box((-0.2, 0.86, -L / 2 - 0.012), (0.2, 0.06, 0.004), "paper", bevel=0.0)          # табличка с именем
    m.box((-0.2, 0.86, -L / 2 - 0.015), (0.16, 0.012, 0.002), "balloon_blue", bevel=0.0)
    for x in (-W / 2 - 0.02, W / 2 + 0.02):                                # заглушки бортиков
        for z in (-0.6, 0.3):
            m.ellipsoid((x, 0.72, z), (0.02, 0.02, 0.02), "lab_white", seg=8)


@model
def ar_nightlight(m: Model):
    """Ночник «звёздное небо»: шар с вырезанными звёздами и месяцем на подставке с кнопкой и проводом
    (светится изнутри)."""
    m.floor_shadow = False
    m.cyl((0, 0.02, 0), 0.07, 0.04, "lab_white", seg=24, bevel=0.01)
    m.cyl((0, 0.045, 0), 0.05, 0.02, "lab_white", seg=20, radius_top=0.04)
    m.cyl((0.055, 0.025, 0.03), 0.008, 0.006, "balloon_blue", seg=10, rot=(0, 0, 90))   # кнопка
    _tube(m, (-0.06, 0.01, 0), (-0.2, 0.002, 0.08), 0.003, "lab_white", seg=5)          # провод
    m.ellipsoid((0, 0.13, 0), (0.09, 0.09, 0.09), "memory_glow", seg=24)
    rnd = random.Random(9)
    for k in range(22):
        a, b = rnd.uniform(0, math.tau), rnd.uniform(-0.8, 1.2)
        p = (math.cos(a) * math.cos(b) * 0.092, 0.13 + math.sin(b) * 0.092, math.sin(a) * math.cos(b) * 0.092)
        m.ellipsoid(p, (0.008 + 0.006 * (k % 3) / 2, 0.008 + 0.006 * (k % 3) / 2, 0.008), "balloon_yellow", seg=6)
    m.torus((0.0, 0.16, 0.088), 0.022, 0.006, "balloon_yellow", seg=12)                 # месяц
    m.ellipsoid((0.01, 0.165, 0.092), (0.016, 0.02, 0.004), "memory_glow", seg=10)


@model
def ar_ward_hook(m: Model):
    """Вешалка-крючок на стене (лицом на +Z): планка с фаской на шурупах, три двойных крючка."""
    m.floor_shadow = False
    m.box((0, 0, 0.012), (0.5, 0.08, 0.024), "wood_light", bevel=0.008, seg=3)
    for x in (-0.23, 0.23):
        m.cyl((x, 0, 0.025), 0.006, 0.003, "chrome", seg=8, rot=(90, 0, 0))
    for x in (-0.16, 0.0, 0.16):
        m.cyl((x, 0.0, 0.028), 0.014, 0.01, "chrome", seg=10, rot=(90, 0, 0))
        _tube(m, (x, 0.0, 0.024), (x, -0.02, 0.09), 0.008, "chrome", seg=8)
        m.ellipsoid((x, -0.015, 0.095), (0.012, 0.012, 0.012), "chrome", seg=8)
        _tube(m, (x, 0.0, 0.03), (x, 0.03, 0.06), 0.006, "chrome", seg=8)             # верхний рожок
        m.ellipsoid((x, 0.034, 0.062), (0.009, 0.009, 0.009), "chrome", seg=8)


# ================================================================================================
# День рождения
# ================================================================================================
@model
def ar_cake(m: Model):
    """Праздничный торт в два яруса на блюде на ножке: кремовые завитки по краю, ягоды, надпись-шоколад,
    восемь свечей (огоньки — memory_glow)."""
    m.floor_shadow = False
    m.cyl((0, 0.005, 0), 0.08, 0.01, "lab_white", seg=20)
    m.cyl((0, 0.02, 0), 0.025, 0.03, "lab_white", seg=14)
    m.cyl((0, 0.04, 0), 0.21, 0.012, "lab_white", seg=32, bevel=0.004)
    m.cyl((0, 0.095, 0), 0.16, 0.1, "cake_cream", seg=32, bevel=0.012)
    m.cyl((0, 0.18, 0), 0.11, 0.07, "cake_cream", seg=32, bevel=0.012)
    m.torus((0, 0.145, 0), 0.155, 0.012, "balloon_red", seg=32)
    for k in range(16):                                                               # завитки крема
        a = k / 16 * math.tau
        m.ellipsoid((math.cos(a) * 0.15, 0.05, math.sin(a) * 0.15), (0.014, 0.012, 0.014), "cake_cream", seg=8)
        if k % 2 == 0:
            b = a + 0.2
            m.ellipsoid((math.cos(b) * 0.135, 0.15, math.sin(b) * 0.135), (0.012, 0.012, 0.012), "balloon_red", seg=8)
    for k in range(12):
        a = k / 12 * math.tau
        m.ellipsoid((math.cos(a) * 0.1, 0.214, math.sin(a) * 0.1), (0.011, 0.009, 0.011), "cake_cream", seg=8)
    m.box((0, 0.2155, 0.03), (0.08, 0.002, 0.012), "wood_dark", bevel=0.0)             # надпись «8»
    m.torus((0, 0.2158, -0.02), 0.012, 0.003, "wood_dark", seg=10, rot=(90, 0, 0))
    for k in range(8):
        a = k / 8 * math.tau
        p = (math.cos(a) * 0.075, 0.235, math.sin(a) * 0.075)
        m.cyl(p, 0.006, 0.05, "candle", seg=8)
        m.cyl((p[0], 0.264, p[2]), 0.0012, 0.008, "black", seg=4)
        m.ellipsoid((p[0], 0.275, p[2]), (0.006, 0.012, 0.006), "memory_glow", seg=8)


@model
def ar_gift(m: Model):
    """Подарок: коробка в красной бумаге в горошек, с золотой лентой крест-накрест, пышный бант
    с хвостиками и открыткой-биркой (0.3 x 0.2 x 0.25)."""
    m.box((0, 0.1, 0), (0.3, 0.2, 0.25), "gift_red", bevel=0.006, seg=3)
    m.box((0, 0.195, 0), (0.31, 0.02, 0.26), "gift_red", bevel=0.006)                 # крышка
    for x in (-0.1, 0.0, 0.1):                                                        # горошек
        for y in (0.06, 0.13):
            m.cyl((x + (0.05 if y > 0.1 else 0), y, 0.126), 0.012, 0.002, "ribbon_gold", seg=10, rot=(90, 0, 0))
    m.box((0, 0.1, 0), (0.04, 0.21, 0.265), "ribbon_gold", bevel=0.002)
    m.box((0, 0.1, 0), (0.315, 0.21, 0.04), "ribbon_gold", bevel=0.002)
    for s in (-1, 1):
        m.torus((s * 0.045, 0.225, 0), 0.04, 0.013, "ribbon_gold", seg=16, rot=(0, 0, s * 35))
        m.torus((0, 0.222, s * 0.04), 0.03, 0.01, "ribbon_gold", seg=14, rot=(s * 35, 0, 0))
        m.box((s * 0.05, 0.208, 0.07), (0.025, 0.003, 0.1), "ribbon_gold", bevel=0.001, rot=(0, s * 25, 0))
    m.ellipsoid((0, 0.218, 0), (0.024, 0.018, 0.024), "ribbon_gold", seg=12)
    m.box((0.1, 0.207, -0.07), (0.07, 0.002, 0.05), "paper", bevel=0.001, rot=(0, 20, 0))   # бирка


@model
def ar_candles(m: Model):
    """Коробочка праздничных свечей (8 штук) с подставками-«цветочками», крышка открыта, с надписью-полосками."""
    m.floor_shadow = False
    m.box((0, 0.015, 0), (0.12, 0.03, 0.07), "lab_white", bevel=0.003)
    m.box((0, 0.031, 0), (0.114, 0.002, 0.064), "balloon_blue", bevel=0.0)           # вкладыш
    cols = ("candle", "balloon_red", "candle", "balloon_blue")
    for k in range(8):
        x, z = -0.045 + (k % 4) * 0.03, -0.015 + (k // 4) * 0.03
        m.cyl((x, 0.035, z), 0.005, 0.05, cols[k % 4], seg=8, rot=(90, 0, 0))
        m.cyl((x, 0.035, z + 0.027), 0.0012, 0.006, "black", seg=4, rot=(90, 0, 0))   # фитиль
    m.box((0, 0.05, -0.05), (0.12, 0.004, 0.07), "balloon_blue", bevel=0.002, rot=(70, 0, 0))
    for k in range(3):
        m.box((-0.03 + k * 0.03, 0.055, -0.052), (0.02, 0.0015, 0.006), "ribbon_gold", bevel=0.0, rot=(70, 0, 0))


@model
def ar_balloons(m: Model):
    """Связка из пяти воздушных шаров на ленточках (привязана к стулу/полу)."""
    m.floor_shadow = False
    rnd = random.Random(5)
    for k, mat in enumerate(["balloon_red", "balloon_blue", "balloon_yellow", "balloon_red", "balloon_blue"]):
        p = (rnd.uniform(-0.3, 0.3), 1.5 + rnd.uniform(0, 0.4), rnd.uniform(-0.3, 0.3))
        m.ellipsoid(p, (0.14, 0.17, 0.14), mat, seg=20)
        m.cyl((p[0], p[1] - 0.18, p[2]), 0.014, 0.025, mat, seg=10, radius_top=0.004)       # узелок
        m.ellipsoid((p[0] - 0.05, p[1] + 0.06, p[2] + 0.1), (0.03, 0.045, 0.01), "lab_white", seg=8)   # блик
        steps = 10
        q0 = (0.0, 0.0, 0.0)
        for i in range(1, steps + 1):                                    # ленточка с лёгкой спиралью
            t = i / steps
            q1 = (p[0] * t + 0.02 * math.sin(t * 12 + k), (p[1] - 0.19) * t, p[2] * t + 0.02 * math.cos(t * 12 + k))
            _tube(m, q0, q1, 0.003, "ribbon_gold", seg=4)
            q0 = q1


# ================================================================================================
# Ядро THE RECALL, люди, мусор, светильники
# ================================================================================================
@model
def ar_core(m: Model):
    """THE RECALL: ядро системы. Постамент r 2.6, центральная стеклянная колонна r 0.9 x 4.2 со светящимся
    «облаком» памяти, три кольца-ускорителя, пучки кабелей, кресло для подключения на +Z."""
    m.cyl((0, 0.2, 0), 2.6, 0.4, "lab_metal", seg=40, bevel=0.03)
    m.cyl((0, 0.45, 0), 2.2, 0.1, "chrome", seg=40)
    m.cyl((0, 0.65, 0), 1.2, 0.3, "core_ring", seg=36, bevel=0.02)
    m.cyl((0, 2.9, 0), 0.9, 4.2, "capsule_glass", seg=36)
    for y, r in ((1.4, 0.55), (2.6, 0.7), (3.8, 0.5)):
        m.ellipsoid((0, y, 0), (r, r * 0.6, r), "memory_glow", seg=20)
    for y in (1.2, 2.9, 4.6):
        m.torus((0, y, 0), 1.35, 0.14, "core_ring", seg=40, seg_minor=10)
        for k in range(8):
            a = k / 8 * math.tau
            m.box((math.cos(a) * 1.35, y, math.sin(a) * 1.35), (0.18, 0.34, 0.18), "lab_metal", bevel=0.02,
                  rot=(0, -math.degrees(a), 0))
    m.cyl((0, 5.15, 0), 1.2, 0.3, "lab_metal", seg=36, bevel=0.02)
    for k in range(6):                                                   # кабели к потолку и полу
        a = k / 6 * math.tau + 0.3
        _tube(m, (math.cos(a) * 1.0, 5.3, math.sin(a) * 1.0), (math.cos(a) * 1.6, 7.5, math.sin(a) * 1.6), 0.08,
              "rubber", seg=10)
        _tube(m, (math.cos(a) * 2.4, 0.25, math.sin(a) * 2.4), (math.cos(a) * 3.6, 0.06, math.sin(a) * 3.6),
              0.07, "rubber", seg=10)
    # Кресло подключения.
    z = 2.0
    m.box((0, 0.75, z), (0.7, 0.12, 0.6), "rack_black", bevel=0.03)
    m.box((0, 1.15, z + 0.3), (0.7, 0.8, 0.12), "rack_black", bevel=0.03, rot=(-15, 0, 0))
    m.cyl((0, 0.55, z), 0.12, 0.3, "chrome", seg=14)
    m.torus((0, 1.75, z + 0.4), 0.17, 0.035, "chrome", seg=20, rot=(75, 0, 0))   # обруч для головы
    _tube(m, (0, 1.75, z + 0.4), (0, 2.4, 0.8), 0.03, "rubber", seg=8)


def _staff_details(m: Model, h, reach):
    """Бейдж на кармане, ручки в нагрудном кармане, очки; у тянущегося — планшет с листами."""
    sc = h / 1.75
    sh = 1.45 * sc
    m.box((-0.1 * sc, sh - 0.2 * sc, 0.155 * sc), (0.075 * sc, 0.1 * sc, 0.008), "lab_white", bevel=0.002)   # бейдж
    m.box((-0.1 * sc, sh - 0.165 * sc, 0.16 * sc), (0.03 * sc, 0.012, 0.01), "led_red", bevel=0.001)
    m.box((0.1 * sc, sh - 0.2 * sc, 0.155 * sc), (0.09 * sc, 0.1 * sc, 0.012), "lab_coat", bevel=0.003)       # карман
    for k, mat in enumerate(("toy_blue", "black")):
        m.cyl((0.08 * sc + k * 0.025, sh - 0.14 * sc, 0.16 * sc), 0.006, 0.12 * sc, mat, seg=6)
    hr = 0.11 * sc
    hc_y = sh + 0.06 * sc + hr
    for side in (-1, 1):                                                           # очки
        m.torus((side * hr * 0.35, hc_y + hr * 0.05, 0.012 + hr * 0.9), hr * 0.22, 0.004, "black", seg=12, seg_minor=4,
                rot=(90, 0, 0))
        _tube(m, (side * hr * 0.57, hc_y + hr * 0.05, 0.012 + hr * 0.88), (side * hr * 0.8, hc_y + hr * 0.02, 0.0),
              0.004, "black", seg=4)
    # Рубашка и галстук в вырезе халата, боковые карманы, стёжка по краю, шнурок бейджа.
    m.box((0, sh - 0.1 * sc, 0.15 * sc), (0.07 * sc, 0.16 * sc, 0.008), "lab_white", bevel=0.002, rot=(-10, 0, 0))
    m.box((0, sh - 0.11 * sc, 0.158 * sc), (0.022 * sc, 0.15 * sc, 0.006), "toy_blue", bevel=0.002, rot=(-10, 0, 0))
    m.box((0, sh - 0.035 * sc, 0.152 * sc), (0.03 * sc, 0.025 * sc, 0.01), "toy_blue", bevel=0.002)
    for side in (-1, 1):
        m.box((side * 0.14 * sc, sh - 0.62 * sc, 0.2 * sc), (0.12 * sc, 0.13 * sc, 0.012), "lab_coat", bevel=0.003,
              rot=(-6, side * 18, 0))
        m.box((side * 0.14 * sc, sh - 0.56 * sc, 0.206 * sc), (0.12 * sc, 0.008, 0.008), "lab_white", bevel=0.001,
              rot=(-6, side * 18, 0))
        _tube(m, (side * 0.05 * sc, sh + 0.02 * sc, 0.06 * sc), (-0.1 * sc + side * 0.0, sh - 0.15 * sc, 0.16 * sc),
              0.003, "toy_blue", seg=4)
    for k in range(4):
        m.cyl((0.0, sh - 0.28 * sc - k * 0.13 * sc, 0.168 * sc), 0.011 * sc, 0.008, "lab_white", seg=8, rot=(90, 0, 0))
    if reach:
        # Планшет лежит в ладонях (кисти «reach» на высоте плеч − 0.1, вынесены на 0.53 вперёд).
        y, z = sh - 0.13 * sc, 0.52 * sc
        m.box((0, y, z), (0.3, 0.36, 0.02), "lab_metal", bevel=0.005, rot=(-62, 0, 0))
        m.box((0, y + 0.01, z + 0.006), (0.27, 0.31, 0.006), "lab_white", bevel=0.001, rot=(-62, 0, 0))
        m.box((0, y + 0.08, z - 0.08), (0.08, 0.03, 0.02), "lab_metal", bevel=0.004, rot=(-62, 0, 0))     # зажим


@model
def ar_staff(m: Model):
    """Сотрудник лаборатории в халате (силуэт в воспоминании, без лица), смотрит на +Z, планшет в руках."""
    SQP._figure(m, "lab_coat", "crowd_grey", 1.78, coat_len=0.72, arms="reach", collar=True, hair="short")
    _staff_details(m, 1.78, True)


@model
def ar_staff_walk(m: Model):
    SQP._figure(m, "lab_coat", "crowd_grey", 1.7, coat_len=0.7, step=1.0, hair="bun")
    _staff_details(m, 1.7, False)


@model
def ar_extinguisher(m: Model):
    """Огнетушитель на настенном кронштейне (стена на -Z, низ баллона на y = 0.3) и табличка над ним."""
    m.box((0, 0.62, -0.02), (0.12, 0.5, 0.03), "lab_metal", bevel=0.005)                  # кронштейн
    m.torus((0, 0.7, 0.09), 0.1, 0.012, "lab_metal", seg=16, seg_minor=4)                 # хомут
    m.cyl((0, 0.58, 0.1), 0.09, 0.56, "balloon_red", seg=20)                              # баллон
    m.ellipsoid((0, 0.86, 0.1), (0.09, 0.05, 0.09), "balloon_red", seg=16)                # купол
    m.ellipsoid((0, 0.3, 0.1), (0.09, 0.02, 0.09), "balloon_red", seg=16)
    m.box((0, 0.6, 0.19), (0.12, 0.18, 0.004), "lab_white", bevel=0.001)                  # этикетка
    m.box((0, 0.6, 0.192), (0.1, 0.03, 0.004), "black", bevel=0.001)
    m.cyl((0, 0.93, 0.1), 0.025, 0.06, "black", seg=10)                                   # горловина
    m.box((0, 0.98, 0.12), (0.03, 0.03, 0.14), "black", bevel=0.005, rot=(-10, 0, 0))     # рукоять
    m.box((0, 1.01, 0.08), (0.025, 0.02, 0.12), "black", bevel=0.004, rot=(12, 0, 0))     # рычаг
    m.cyl((0.04, 0.96, 0.12), 0.022, 0.02, "chrome", seg=10, rot=(0, 0, 90))              # манометр
    _tube(m, (-0.02, 0.95, 0.12), (-0.11, 0.7, 0.16), 0.012, "black", seg=6)              # шланг
    _tube(m, (-0.11, 0.7, 0.16), (-0.1, 0.45, 0.17), 0.012, "black", seg=6)
    m.cyl((-0.1, 0.42, 0.17), 0.016, 0.07, "black", seg=8, radius_top=0.012)
    m.box((0, 1.38, -0.015), (0.24, 0.24, 0.01), "balloon_red", bevel=0.003)              # табличка
    m.box((0, 1.38, -0.009), (0.2, 0.2, 0.004), "lab_white", bevel=0.001)
    m.box((0, 1.36, -0.006), (0.05, 0.12, 0.004), "balloon_red", bevel=0.001)
    m.ellipsoid((0, 1.43, -0.006), (0.03, 0.02, 0.003), "balloon_red", seg=8)


@model
def ar_debris(m: Model):
    """Обвал: упавшие потолочные панели, перекрученная труба, кабели (около 3 x 1.2 x 2.5)."""
    rnd = random.Random(41)
    for k in range(9):
        m.box((rnd.uniform(-1.3, 1.3), 0.05 + k * 0.04, rnd.uniform(-1.0, 1.0)), (0.6, 0.025, 0.6), "lab_white",
              bevel=0.004, rot=(rnd.uniform(-25, 25), rnd.uniform(0, 90), rnd.uniform(-25, 25)))
    _tube(m, (-1.4, 0.1, -0.6), (1.2, 1.1, 0.4), 0.09, "lab_metal", seg=14)
    _tube(m, (1.2, 1.1, 0.4), (1.5, 2.6, 0.5), 0.09, "lab_metal", seg=14)
    for k in range(5):
        _tube(m, (rnd.uniform(-1, 1), 2.8, rnd.uniform(-1, 1)), (rnd.uniform(-1.4, 1.4), 0.03, rnd.uniform(-1, 1)),
              0.018, "rubber", seg=6)
    m.box((0.3, 0.35, 0.2), (1.2, 0.7, 0.5), "lab_metal", bevel=0.02, rot=(0, 30, 12))
    # Обломки бетона, арматура, куски утеплителя, пыль.
    for k in range(14):
        sz = rnd.uniform(0.06, 0.22)
        m.box((rnd.uniform(-1.4, 1.4), sz * 0.35, rnd.uniform(-1.1, 1.1)), (sz, sz * 0.7, sz * 0.9), "stone_granite",
              bevel=sz * 0.2, seg=1, rot=(rnd.uniform(-30, 30), rnd.uniform(0, 180), rnd.uniform(-30, 30)))
    for k in range(4):
        a = rnd.uniform(0, math.pi)
        x, z = rnd.uniform(-1, 1), rnd.uniform(-0.8, 0.8)
        _tube(m, (x, 0.05, z), (x + math.cos(a) * 0.9, rnd.uniform(0.2, 0.7), z + math.sin(a) * 0.9), 0.008,
              "rack_black", seg=5)
    for k in range(3):
        m.box((rnd.uniform(-1.2, 1.2), 0.04, rnd.uniform(-0.9, 0.9)), (0.4, 0.06, 0.3), "balloon_yellow",
              bevel=0.02, seg=1, rot=(rnd.uniform(-10, 10), rnd.uniform(0, 180), 0))
    for k in range(5):                                                     # пылевые кучки
        m.ellipsoid((rnd.uniform(-1.3, 1.3), 0.0, rnd.uniform(-1, 1)), (rnd.uniform(0.2, 0.4), 0.03, rnd.uniform(0.15, 0.3)),
                    "stone_granite", seg=10)


@model
def ar_ceiling_lamp(m: Model):
    """Потолочный светильник 1.2 x 0.3 с двумя трубками (подвешен; начало — точка крепления, низ на -0.12):
    корпус с торцевыми крышками, отражатель, цоколи трубок, решётка-рассеиватель, подвесы на тросиках."""
    m.floor_shadow = False
    m.box((0, -0.035, 0), (1.22, 0.05, 0.3), "lab_metal", bevel=0.008)
    m.box((0, -0.062, 0), (1.18, 0.006, 0.26), "lab_white", bevel=0.002)             # отражатель
    for x in (-0.6, 0.6):                                                             # торцы
        m.box((x, -0.07, 0), (0.025, 0.07, 0.3), "lab_metal", bevel=0.006)
    for z in (-0.07, 0.07):
        m.cyl((0, -0.09, z), 0.019, 1.1, "lamp_tube", seg=12, rot=(0, 0, 90))
        for x in (-0.56, 0.56):                                                       # цоколи
            m.cyl((x, -0.09, z), 0.022, 0.03, "lab_metal", seg=12, rot=(0, 0, 90))
    for k in range(13):                                                               # решётка
        m.box((-0.54 + k * 0.09, -0.11, 0), (0.006, 0.012, 0.26), "lab_metal", bevel=0.0)
    for z in (-0.13, 0.13):
        m.box((0, -0.11, z), (1.14, 0.012, 0.008), "lab_metal", bevel=0.0)
    for x in (-0.45, 0.45):                                                           # подвесы
        m.cyl((x, -0.005, 0), 0.003, 0.02, "metal", seg=6)
        m.cyl((x, 0.0, 0), 0.02, 0.006, "lab_metal", seg=10)



# ------------------------------------------------------------------------------------------------
# Финал (внутри THE RECALL)
# ------------------------------------------------------------------------------------------------
@model
def en_lina(m: Model):
    """Лина, 8 лет: жёлтый дождевик с капюшоном, резиновые сапоги, в руке плюшевый медведь.
    Лица нет (образ из памяти). Лицом на +Z."""
    H = 1.22
    SQP._figure(m, "raincoat_yellow", "skin_pale", H, coat_len=0.5, child=True)
    s = H / 1.75
    shoulder = 1.45 * s
    hr = 0.11 * s * 1.12
    head_y = shoulder + 0.06 * s + hr
    # Капюшон: объём над головой, мягкий обод вокруг лица, складка сзади.
    m.ellipsoid((0, head_y + 0.015, -0.02), (hr * 1.1, hr * 1.12, hr * 1.1), "raincoat_yellow", seg=18)
    m.torus((0, head_y - hr * 0.05, hr * 0.86), hr * 0.78, hr * 0.12, "raincoat_yellow", seg=20, seg_minor=6,
            rot=(90, 0, 0))
    m.box((0, head_y - hr * 0.15, hr * 0.9), (hr * 1.4, hr * 1.5, 0.01), "skin_pale", bevel=0.004)
    m.box((0, head_y + hr * 0.4, -hr * 0.9), (0.01, hr * 0.9, hr * 0.3), "raincoat_yellow", bevel=0.004)
    # Две косички выглядывают из-под капюшона.
    for side in (-1, 1):
        _tube(m, (side * hr * 0.75, head_y - hr * 0.5, hr * 0.2), (side * hr * 0.95, head_y - hr * 1.6, hr * 0.35),
              0.016, "bark", seg=6)
        m.ellipsoid((side * hr * 0.96, head_y - hr * 1.65, hr * 0.36), (0.022, 0.03, 0.022), "toy_blue", seg=8)
    # Застёжки-клыки и светоотражающая полоса.
    for k in range(4):
        y = shoulder - 0.08 - k * 0.1
        m.box((0.0, y, 0.15 * s + 0.012), (0.06, 0.018, 0.02), "black", bevel=0.004)
    m.torus((0, shoulder - 0.5 * s, 0), 0.19 * s, 0.01, "lab_white", seg=24, seg_minor=4)
    # Резиновые сапоги до середины голени поверх ног.
    for side in (-1, 1):
        x = side * 0.09 * s
        m.cyl((x, 0.17 * s, 0.0), 0.06 * s, 0.3 * s, "toy_blue", seg=12, radius_top=0.065 * s)
        m.ellipsoid((x, 0.05 * s, 0.07 * s), (0.06 * s, 0.05 * s, 0.11 * s), "toy_blue", seg=12)
        m.torus((x, 0.32 * s, 0.0), 0.065 * s, 0.01, "toy_blue", seg=12, seg_minor=4)
    # Медведь в правой руке.
    hx, hy, hz = 0.26 * s, shoulder - 0.66 * s, 0.03
    m.ellipsoid((hx + 0.02, hy - 0.08, hz + 0.03), (0.06, 0.08, 0.05), "teddy", seg=10)        # тело
    m.ellipsoid((hx + 0.02, hy + 0.02, hz + 0.04), (0.05, 0.05, 0.045), "teddy", seg=10)       # голова
    for e in (-1, 1):
        m.ellipsoid((hx + 0.02 + e * 0.035, hy + 0.065, hz + 0.04), (0.018, 0.018, 0.012), "teddy", seg=6)
        m.ellipsoid((hx + 0.02 + e * 0.035, hy - 0.16, hz + 0.05), (0.022, 0.03, 0.022), "teddy", seg=6)
    m.ellipsoid((hx + 0.02, hy + 0.01, hz + 0.08), (0.018, 0.014, 0.012), "cake_cream", seg=6)


@model
def en_elias_sleeper(m: Model):
    """Элиас в капсуле: стоит, уронив голову, руки вдоль тела; к вискам тянутся провода, на запястье браслет."""
    SQP._figure(m, "coat_dark", "skin_pale", 1.8, coat_len=0.55, collar=False, hair="short", bow=1.0)
    s = 1.8 / 1.75
    sh = 1.45 * s
    hr = 0.11 * s
    hc = (0, sh + 0.06 * s + hr - hr * 0.42, 0.012 + hr * 0.62)
    m.torus((hc[0], hc[1] + hr * 0.25, hc[2]), hr * 0.92, 0.012, "chrome", seg=20, seg_minor=5, rot=(12, 0, 0))
    for side in (-1, 1):                                                           # датчики и провода
        m.cyl((side * hr * 0.88, hc[1] + hr * 0.15, hc[2]), 0.02, 0.02, "led_green", seg=8, rot=(0, 0, 90))
        _tube(m, (side * hr * 0.9, hc[1] + hr * 0.15, hc[2] - 0.01), (side * 0.12, sh + 0.55, -0.3), 0.008,
              "rubber", seg=5)
    m.torus((0.27 * s, sh - 0.55 * s, 0.0), 0.04, 0.008, "lab_white", seg=10, seg_minor=4)   # браслет пациента


@model
def en_island(m: Model):
    """Парящий остров: перевёрнутый каменный конус (верх на y = 0, радиус 1) — слои породы, свисающие корни,
    сталактиты и светящиеся осколки памяти снизу. В уровне масштабируется по X/Z до радиуса острова."""
    m.floor_shadow = False
    rnd = random.Random(7)
    m.cyl((0, -0.35, 0), 1.0, 0.7, "en_rock", seg=28, radius_top=1.02)
    m.cyl((0, -1.6, 0), 0.35, 1.8, "en_rock", seg=20, radius_top=1.0)
    for k, (y, r) in enumerate(((-0.72, 0.97), (-1.1, 0.8), (-1.6, 0.62))):         # уступы слоёв породы
        m.torus((0, y, 0), r, 0.05 + k * 0.01, "en_rock", seg=28, seg_minor=5)
    m.torus((0, -0.03, 0), 1.0, 0.035, "bark", seg=32, seg_minor=5)                # дёрн по краю
    for k in range(14):
        a = k / 14 * math.tau + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(0.45, 0.85)
        m.ellipsoid((math.cos(a) * r, -rnd.uniform(0.7, 1.6), math.sin(a) * r),
                    (rnd.uniform(0.15, 0.3), rnd.uniform(0.3, 0.6), rnd.uniform(0.15, 0.3)), "en_rock", seg=8)
    for k in range(18):                                                            # свисающие корни
        a = k / 18 * math.tau + rnd.uniform(-0.1, 0.1)
        r0 = rnd.uniform(0.85, 0.98)
        top = (math.cos(a) * r0, -0.1, math.sin(a) * r0)
        mid = (math.cos(a) * (r0 + 0.05), -0.6 - rnd.uniform(0, 0.4), math.sin(a) * (r0 + 0.05))
        end = (math.cos(a) * (r0 - 0.1), -1.1 - rnd.uniform(0, 0.8), math.sin(a) * (r0 - 0.1))
        _tube(m, top, mid, 0.012, "bark", seg=5)
        _tube(m, mid, end, 0.007, "bark", seg=4)
    for k in range(7):                                                             # сталактиты
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.1, 0.35)
        ln = rnd.uniform(0.4, 0.9)
        m.cyl((math.cos(a) * r, -2.4 - ln / 2, math.sin(a) * r), 0.01, ln, "en_rock", seg=7,
              radius_top=rnd.uniform(0.06, 0.12))
    m.cyl((0, -2.9, 0), 0.02, 1.0, "en_rock", seg=10, radius_top=0.33)
    for k in range(6):                                                             # светящиеся осколки снизу
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.3, 0.7)
        m.box((math.cos(a) * r, -rnd.uniform(1.0, 1.9), math.sin(a) * r), (0.05, 0.22, 0.05), "memory_glow",
              bevel=0.005, rot=(rnd.uniform(-30, 30), rnd.uniform(0, 90), rnd.uniform(-30, 30)))

if __name__ == "__main__":
    os.makedirs(BF.OUT_DIR, exist_ok=True)
    only = set(sys.argv[1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    BF.setup_bake()
    total = 0
    for name, fn in BF.MODELS.items():
        if only and name not in only:
            continue
        _current[0] = _SLICE_STEP.get(name, BF.STEP)
        m = Model(name)
        fn(m)
        m.name = name
        total += m.export()
    print(f"done: {total} tris")
