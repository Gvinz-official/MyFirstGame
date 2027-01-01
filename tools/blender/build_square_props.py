#!/usr/bin/env python3
"""Процедурные модели Центральной площади: Blender (bpy) -> assets/models/furniture/sq_*.glb.

Те же правила, что в build_furniture.py (общий класс Model): координаты Godot, начало модели —
центр следа на полу, имена материалов = файлы assets/materials/<имя>.tres (их пишет tools/build_square.py).

Запуск: python3 tools/blender/build_square_props.py [имя ...]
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

import bpy  # noqa: E402

BF.PREVIEW.update({
    "cast_iron": (0.05, 0.05, 0.055), "lamp_glass": (1.0, 0.8, 0.5), "bench_wood": (0.35, 0.22, 0.14),
    "stone_granite": (0.5, 0.5, 0.5), "tram_paint": (0.55, 0.12, 0.1), "tram_trim": (0.85, 0.8, 0.65),
    "glass_dark": (0.1, 0.12, 0.14), "kiosk_paint": (0.2, 0.35, 0.3), "charred": (0.04, 0.035, 0.03),
    "fire_frozen": (1.0, 0.5, 0.1), "crowd_grey": (0.6, 0.62, 0.66), "coat_dark": (0.06, 0.06, 0.07),
    "skin_pale": (0.7, 0.66, 0.62), "bark": (0.2, 0.16, 0.13), "awning": (0.45, 0.1, 0.1),
    "window_frame": (0.8, 0.78, 0.72), "zinc": (0.6, 0.62, 0.64),
})

# Модели площади собираются отдельно от мебели квартиры.
BF.MODELS.clear()

# Нарезка плоских граней (нужна для запекания AO в вершины): у крупных моделей шаг больше,
# иначе трамвай или фонтан набирают сотни тысяч треугольников.
_SLICE_STEP = {**{n: 5.0 for n in ("sq_person_coat", "sq_person_walk", "sq_person_umbrella", "sq_person_child", "sq_person_woman", "sq_person_old", "sq_caretaker")},
               "sq_tram": 0.6, "sq_fountain": 0.5, "sq_spire": 0.8, "sq_column": 0.6, "sq_kiosk": 0.35,
               "sq_kiosk_burnt": 0.35, "sq_window": 5.0, "sq_tram_stop": 0.4, "sq_awning": 0.5,
               "sq_balcony": 0.5, "sq_downpipe": 2.0, "sq_chimney": 0.5, "sq_balustrade": 0.5, "sq_flagpole": 1.0}
_current = [BF.STEP]
_orig_slice = BF._slice


def _slice(part, dims, step=None, axes=(0, 1, 2)):
    _orig_slice(part, dims, _current[0], axes)


BF._slice = _slice


# ================================================================================================
# Уличная мебель
# ================================================================================================
@model
def sq_street_lamp(m: Model):
    """Чугунный фонарь 4.3 м: фигурное основание, каннелированный столб, фонарь-«домик» со стеклом."""
    m.cyl((0, 0.12, 0), 0.26, 0.24, "cast_iron", seg=8, radius_top=0.22, bevel=0.02)
    m.cyl((0, 0.36, 0), 0.2, 0.24, "cast_iron", seg=8, radius_top=0.13, bevel=0.015)
    m.torus((0, 0.5, 0), 0.12, 0.03, "cast_iron", seg=16)
    m.cyl((0, 1.0, 0), 0.11, 1.0, "cast_iron", seg=16, radius_top=0.085)
    for k in range(8):                                                     # каннелюры
        a = k / 8 * math.tau
        m.box((math.cos(a) * 0.1, 1.0, math.sin(a) * 0.1), (0.025, 0.9, 0.025), "cast_iron", bevel=0.008,
              rot=(0, -math.degrees(a), 0))
    m.torus((0, 1.52, 0), 0.09, 0.025, "cast_iron", seg=16)
    m.cyl((0, 2.6, 0), 0.07, 2.1, "cast_iron", seg=14, radius_top=0.055)
    m.torus((0, 3.62, 0), 0.075, 0.022, "cast_iron", seg=16)
    # Перекладина под лестницу фонарщика и завитки.
    m.box((0, 3.4, 0), (0.6, 0.035, 0.035), "cast_iron", bevel=0.01)
    for s in (-1, 1):
        m.ellipsoid((s * 0.3, 3.4, 0), (0.035, 0.035, 0.035), "cast_iron", seg=10)
        _tube(m, (s * 0.06, 3.65, 0), (s * 0.16, 3.52, 0), 0.015, "cast_iron", seg=8)
    # Фонарь: дно, стекло, рёбра, крыша, шишка.
    m.cyl((0, 3.72, 0), 0.12, 0.08, "cast_iron", seg=6, radius_top=0.17)
    m.cyl((0, 3.98, 0), 0.17, 0.44, "lamp_glass", seg=6, radius_top=0.22)
    for k in range(6):
        a = k / 6 * math.tau + math.pi / 6
        _tube(m, (math.cos(a) * 0.17, 3.76, math.sin(a) * 0.17), (math.cos(a) * 0.22, 4.2, math.sin(a) * 0.22),
              0.012, "cast_iron", seg=6)
    m.cyl((0, 4.25, 0), 0.25, 0.1, "cast_iron", seg=6, radius_top=0.08)
    m.cyl((0, 4.34, 0), 0.08, 0.08, "cast_iron", seg=6, radius_top=0.03)
    m.cyl((0, 3.95, 0), 0.05, 0.12, "bulb", seg=12)                                  # лампа внутри
    m.cyl((0, 3.87, 0), 0.03, 0.05, "brass", seg=10)
    m.box((0, 0.32, 0.178), (0.12, 0.18, 0.01), "cast_iron", bevel=0.004, rot=(-18, 0, 0))   # лючок в основании
    m.cyl((0, 0.32, 0.19), 0.008, 0.006, "cast_iron", seg=8, rot=(72, 0, 0))
    for k in range(4):                                                             # болты основания
        a = k / 4 * math.tau + math.pi / 4
        m.cyl((math.cos(a) * 0.24, 0.245, math.sin(a) * 0.24), 0.018, 0.02, "cast_iron", seg=6)
    m.box((0, 2.2, 0.065), (0.08, 0.12, 0.004), "white", bevel=0.001)              # номер столба
    m.box((0, 2.2, 0.0675), (0.04, 0.05, 0.001), "black", bevel=0.0)
    m.ellipsoid((0, 4.42, 0), (0.035, 0.05, 0.035), "cast_iron", seg=10)


@model
def sq_bench(m: Model):
    """Парковая скамья 1.8 м: чугунные боковины с подлокотниками, деревянные рейки сиденья и спинки (спинка на -Z)."""
    for x in (-0.82, 0.82):
        _tube(m, (x, 0.0, 0.25), (x, 0.42, 0.18), 0.03, "cast_iron", seg=8)       # передняя ножка
        _tube(m, (x, 0.0, -0.22), (x, 0.42, -0.18), 0.03, "cast_iron", seg=8)     # задняя
        _tube(m, (x, 0.42, -0.2), (x, 0.88, -0.32), 0.028, "cast_iron", seg=8)    # стойка спинки
        _tube(m, (x, 0.42, 0.22), (x, 0.42, -0.2), 0.025, "cast_iron", seg=8)
        _tube(m, (x, 0.6, 0.24), (x, 0.6, -0.24), 0.022, "cast_iron", seg=8)      # подлокотник
        _tube(m, (x, 0.42, 0.2), (x, 0.6, 0.24), 0.022, "cast_iron", seg=8)
        m.ellipsoid((x, 0.6, 0.26), (0.035, 0.035, 0.035), "cast_iron", seg=10)
        m.cyl((x, 0.015, 0.25), 0.05, 0.03, "cast_iron", seg=10)
        m.cyl((x, 0.015, -0.22), 0.05, 0.03, "cast_iron", seg=10)
    for k in range(5):
        m.box((0, 0.44, 0.19 - k * 0.095), (1.86, 0.03, 0.075), "bench_wood", bevel=0.008)
    for k in range(4):
        y = 0.55 + k * 0.095
        m.box((0, y, -0.21 - (y - 0.55) * 0.26), (1.86, 0.075, 0.028), "bench_wood", bevel=0.008, rot=(-15, 0, 0))
    for k in range(5):                                                             # болты реек
        for x in (-0.82, 0.82):
            m.cyl((x, 0.458, 0.19 - k * 0.095), 0.007, 0.004, "cast_iron", seg=6)
    m.box((0, 0.75, -0.277), (0.2, 0.05, 0.004), "brass", bevel=0.001, rot=(-15, 0, 0))   # памятная табличка
    for x, a in ((-0.4, 10), (0.3, -25), (0.6, 5)):                                 # вырезанные царапины
        m.box((x, 0.4555, 0.0), (0.12, 0.001, 0.004), "stone_dark", bevel=0.0, rot=(0, a, 0))


@model
def sq_bin(m: Model):
    """Урна: чугунная корзина из вертикальных прутьев на трёх гнутых ножках, обручи, внутри вкладыш
    и мусор (скомканная бумага, стаканчик)."""
    m.torus((0, 0.76, 0), 0.27, 0.025, "cast_iron", seg=24)
    m.torus((0, 0.46, 0), 0.255, 0.014, "cast_iron", seg=24)
    m.torus((0, 0.16, 0), 0.24, 0.02, "cast_iron", seg=24)
    for k in range(20):                                                               # прутья корзины
        a = k / 20 * math.tau
        _tube(m, (math.cos(a) * 0.24, 0.16, math.sin(a) * 0.24), (math.cos(a) * 0.27, 0.76, math.sin(a) * 0.27),
              0.008, "cast_iron", seg=5)
    m.cyl((0, 0.16, 0), 0.235, 0.012, "cast_iron", seg=20)                           # дно
    m.cyl((0, 0.45, 0), 0.225, 0.58, "zinc", seg=18, radius_top=0.255)              # вкладыш
    for k in range(3):
        a = k / 3 * math.tau
        _tube(m, (math.cos(a) * 0.2, 0.0, math.sin(a) * 0.2), (math.cos(a) * 0.235, 0.18, math.sin(a) * 0.235),
              0.025, "cast_iron", seg=8)
        m.ellipsoid((math.cos(a) * 0.2, 0.01, math.sin(a) * 0.2), (0.035, 0.015, 0.035), "cast_iron", seg=8)
    m.cyl((0, 0.7, 0), 0.24, 0.02, "black", seg=18)
    m.ellipsoid((0.06, 0.74, 0.04), (0.06, 0.045, 0.05), "paper", seg=8)              # мусор
    m.ellipsoid((-0.08, 0.73, -0.05), (0.045, 0.035, 0.05), "paper", seg=8)
    m.cyl((-0.02, 0.77, 0.09), 0.03, 0.09, "paper", seg=10, radius_top=0.036, rot=(70, 20, 0))


@model
def sq_bollard(m: Model):
    """Чугунный столбик: цоколь, ствол с каннелюрами, поясок, шар-навершие, потёртости у основания."""
    m.cyl((0, 0.04, 0), 0.15, 0.08, "cast_iron", seg=16, radius_top=0.13, bevel=0.01)
    m.cyl((0, 0.44, 0), 0.105, 0.72, "cast_iron", seg=16, radius_top=0.088, bevel=0.01)
    for k in range(8):                                                                # каннелюры
        a = k / 8 * math.tau
        _tube(m, (math.cos(a) * 0.104, 0.12, math.sin(a) * 0.104), (math.cos(a) * 0.088, 0.58, math.sin(a) * 0.088),
              0.01, "cast_iron", seg=5)
    m.torus((0, 0.6, 0), 0.098, 0.02, "cast_iron", seg=18)
    m.torus((0, 0.11, 0), 0.115, 0.015, "cast_iron", seg=18)
    m.cyl((0, 0.8, 0), 0.08, 0.04, "cast_iron", seg=16, radius_top=0.06, bevel=0.008)
    m.ellipsoid((0, 0.86, 0), (0.07, 0.065, 0.07), "cast_iron", seg=16)
    m.torus((0, 0.82, 0), 0.07, 0.01, "zinc", seg=16)                                  # стёртый до металла край


@model
def sq_barrier(m: Model):
    """Дорожное заграждение 2.4 м: бело-красные доски на опорах (перекрыта улица)."""
    for x in (-1.1, 1.1):
        _tube(m, (x - 0.3, 0.0, 0.25), (x, 1.05, 0), 0.025, "metal", seg=8)
        _tube(m, (x + 0.3, 0.0, -0.25), (x, 1.05, 0), 0.025, "metal", seg=8)
    for k in range(6):
        mat = "fabric_red" if k % 2 == 0 else "white"
        m.box((-1.2 + 0.2 + k * 0.4, 0.95, 0.03), (0.4, 0.22, 0.03), mat, bevel=0.003)
    m.box((0, 0.6, 0.03), (2.4, 0.08, 0.025), "white", bevel=0.003)
    for x in (-1.1, 1.1):                                                          # утяжелители на опорах
        m.box((x - 0.3, 0.06, 0.25), (0.3, 0.12, 0.2), "rubber", bevel=0.02)
        m.box((x + 0.3, 0.06, -0.25), (0.3, 0.12, 0.2), "rubber", bevel=0.02)
    for x in (-0.8, 0.8):                                                          # катафоты
        m.cyl((x, 0.95, 0.047), 0.03, 0.006, "led_red", seg=12, rot=(90, 0, 0))
    _tube(m, (-1.1, 1.05, 0), (-1.1, 1.18, 0), 0.01, "metal", seg=6)              # сигнальный фонарь
    m.cyl((-1.1, 1.24, 0), 0.06, 0.1, "led_red", seg=14, bevel=0.01)
    m.box((0.5, 0.6, 0.044), (0.5, 0.06, 0.001), "black", bevel=0.0)               # надпись-трафарет


# ================================================================================================
# Фонтан
# ================================================================================================
@model
def sq_fountain(m: Model):
    """Круглый фонтан r = 3.4: гранитный бортик из блоков, две чаши на постаменте, навершие.
    Поверхность воды/льда — отдельный меш в сцене (меняется по реальности)."""
    R, seg = 3.4, 28
    for k in range(seg):
        a = (k + 0.5) / seg * math.tau
        w = 2 * R * math.sin(math.pi / seg) + 0.02
        m.box((math.cos(a) * R, 0.28, math.sin(a) * R), (w, 0.56, 0.42), "stone_granite", bevel=0.02,
              rot=(0, -math.degrees(a) + 90, 0))
        m.box((math.cos(a) * R, 0.6, math.sin(a) * R), (w + 0.02, 0.08, 0.56), "stone_granite", bevel=0.025,
              rot=(0, -math.degrees(a) + 90, 0))
    m.cyl((0, 0.06, 0), R - 0.18, 0.12, "stone_dark", seg=seg)                       # дно чаши
    m.cyl((0, 0.55, 0), 0.55, 1.0, "stone_granite", seg=8, radius_top=0.42, bevel=0.03)   # постамент
    m.cyl((0, 1.1, 0), 0.5, 0.12, "stone_granite", seg=16, bevel=0.03)
    m.cyl((0, 1.32, 0), 0.3, 0.35, "stone_granite", seg=16, radius_top=1.6, bevel=0.02)  # нижняя чаша
    m.cyl((0, 1.52, 0), 1.6, 0.08, "stone_granite", seg=28, bevel=0.02)
    m.torus((0, 1.55, 0), 1.6, 0.05, "stone_granite", seg=32)
    m.cyl((0, 1.95, 0), 0.2, 0.8, "stone_granite", seg=12, radius_top=0.16)
    m.cyl((0, 2.4, 0), 0.15, 0.2, "stone_granite", seg=16, radius_top=0.85)          # верхняя чаша
    m.cyl((0, 2.52, 0), 0.85, 0.06, "stone_granite", seg=24)
    m.torus((0, 2.54, 0), 0.85, 0.04, "stone_granite", seg=28)
    m.cyl((0, 2.75, 0), 0.08, 0.4, "stone_granite", seg=10, radius_top=0.05)
    m.ellipsoid((0, 3.0, 0), (0.14, 0.16, 0.14), "stone_granite", seg=14)
    for k in range(4):                                                               # рожки-львиные носики
        a = k / 4 * math.tau
        m.box((math.cos(a) * 0.5, 0.95, math.sin(a) * 0.5), (0.1, 0.1, 0.18), "cast_iron", bevel=0.02,
              rot=(0, -math.degrees(a) + 90, 0))


# ================================================================================================
# Трамвай
# ================================================================================================
@model
def sq_tram(m: Model):
    """Старый трамвай 11.5 x 2.5 x 3.1 м вдоль оси X: окна, двери, бампер, фары, пантограф, тележки, салон."""
    L, W, H0 = 11.5, 2.5, 0.55
    m.box((0, H0 + 0.6, 0), (L, 1.2, W), "tram_paint", bevel=0.08)                 # нижний пояс
    m.box((0, H0 + 1.95, 0), (L, 1.5, W - 0.04), "tram_trim", bevel=0.06)          # оконный пояс
    m.box((0, H0 + 2.82, 0), (L - 0.1, 0.25, W - 0.06), "tram_paint", bevel=0.08)  # крыша
    m.box((0, H0 + 2.98, 0), (L - 1.2, 0.08, W - 0.6), "tram_trim", bevel=0.03)
    m.box((0, H0 + 1.24, 0), (L + 0.02, 0.06, W + 0.02), "tram_trim", bevel=0.01)  # молдинг
    # Окна (тёмное стекло) и стойки.
    for side in (-1, 1):
        z = side * (W / 2 - 0.005)
        for k in range(9):
            x = -L / 2 + 1.0 + k * 1.15
            if k in (2, 6):
                continue                                                           # место дверей
            m.box((x, H0 + 2.0, z), (0.95, 1.0, 0.03), "glass_dark", bevel=0.01)
        for dx in (-L / 2 + 3.3, L / 2 - 3.3):                                    # двери
            m.box((dx, H0 + 1.3, z), (1.0, 2.4, 0.04), "tram_paint", bevel=0.01)
            for s in (-0.25, 0.25):
                m.box((dx + s, H0 + 1.75, z + side * 0.01), (0.4, 1.1, 0.03), "glass_dark", bevel=0.01)
            m.box((dx, H0 + 0.1, z + side * 0.25), (1.0, 0.06, 0.5), "metal", bevel=0.01)   # ступенька
    # Лобовые части: большие стёкла, фары, номер маршрута.
    for sx in (-1, 1):
        x = sx * (L / 2 + 0.01)
        m.box((x, H0 + 2.05, 0), (0.04, 1.1, W - 0.4), "glass_dark", bevel=0.01)
        for z in (-0.8, 0.8):
            m.cyl((x + sx * 0.02, H0 + 0.75, z), 0.12, 0.08, "lamp_glass", seg=14, rot=(0, 0, 90))
        m.box((x + sx * 0.03, H0 + 2.78, 0), (0.05, 0.3, 0.9), "lamp_glass", bevel=0.01)  # табло маршрута
        m.box((x + sx * 0.08, H0 + 0.25, 0), (0.16, 0.16, W - 0.1), "cast_iron", bevel=0.03)  # бампер
    # Тележки и колёса.
    for bx in (-3.6, 3.6):
        m.box((bx, 0.42, 0), (2.4, 0.3, W - 0.5), "cast_iron", bevel=0.04)
        for wx in (-0.7, 0.7):
            for z in (-0.72, 0.72):
                m.cyl((bx + wx, 0.35, z), 0.35, 0.1, "cast_iron", seg=20, rot=(90, 0, 0))
                m.cyl((bx + wx, 0.35, z * 1.06), 0.12, 0.06, "metal", seg=12, rot=(90, 0, 0))
    # Пантограф.
    m.box((0, H0 + 3.06, 0), (1.2, 0.08, 0.8), "cast_iron", bevel=0.02)
    _tube(m, (-0.5, H0 + 3.1, 0), (0.2, H0 + 3.8, 0), 0.03, "cast_iron", seg=8)
    _tube(m, (0.2, H0 + 3.8, 0), (-0.2, H0 + 4.3, 0), 0.025, "cast_iron", seg=8)
    m.box((-0.2, H0 + 4.32, 0), (0.08, 0.05, 1.4), "metal", bevel=0.01)
    # Салон: ряды сидений, поручни.
    for k in range(7):
        x = -L / 2 + 1.6 + k * 1.3
        if k in (2, 5):
            continue
        for z in (-0.75, 0.75):
            m.box((x, H0 + 0.75, z), (0.5, 0.08, 0.85), "bench_wood", bevel=0.02)
            m.box((x - 0.24, H0 + 1.1, z), (0.06, 0.7, 0.85), "bench_wood", bevel=0.02)
    _tube(m, (-L / 2 + 0.8, H0 + 2.25, 0.3), (L / 2 - 0.8, H0 + 2.25, 0.3), 0.015, "chrome", seg=8)
    _tube(m, (-L / 2 + 0.8, H0 + 2.25, -0.3), (L / 2 - 0.8, H0 + 2.25, -0.3), 0.015, "chrome", seg=8)
    # Детали кузова: заклёпки по поясу, вентиляторы на крыше, зеркала, дворники, сцепка, поручни у дверей.
    for side in (-1, 1):
        z = side * (W / 2 + 0.005)
        for k in range(46):
            x = -L / 2 + 0.2 + k * (L - 0.4) / 45
            m.cyl((x, H0 + 0.08, z), 0.012, 0.012, "tram_trim", seg=6, rot=(90, 0, 0))
            m.cyl((x, H0 + 1.15, z), 0.012, 0.012, "tram_trim", seg=6, rot=(90, 0, 0))
        m.box((0, H0 + 0.62, z + side * 0.01), (L - 1.0, 0.14, 0.01), "tram_trim", bevel=0.003)   # полоса по борту
        for dx in (-L / 2 + 3.3, L / 2 - 3.3):
            for e in (-0.56, 0.56):
                _tube(m, (dx + e, H0 + 0.4, z + side * 0.04), (dx + e, H0 + 1.9, z + side * 0.04), 0.015, "chrome", seg=8)
            m.box((dx, H0 + 2.55, z + side * 0.06), (1.1, 0.06, 0.12), "tram_paint", bevel=0.01)  # козырёк
    for k in range(4):                                                             # вентиляционные колпаки
        x = -L / 2 + 1.8 + k * 2.6
        m.box((x, H0 + 3.03, 0), (0.7, 0.1, 0.5), "tram_paint", bevel=0.03)
        m.box((x, H0 + 3.1, 0), (0.6, 0.05, 0.4), "tram_trim", bevel=0.02)
    for sx in (-1, 1):
        x = sx * (L / 2 + 0.03)
        for z in (-0.5, 0.5):                                                       # дворники
            _tube(m, (x + sx * 0.02, H0 + 1.6, z), (x + sx * 0.02, H0 + 2.25, z * 0.4), 0.008, "black", seg=5)
        for z in (-1, 1):                                                           # зеркала на кронштейнах
            _tube(m, (x - sx * 0.2, H0 + 2.3, z * (W / 2)), (x + sx * 0.12, H0 + 2.3, z * (W / 2 + 0.25)), 0.012,
                  "cast_iron", seg=6)
            m.box((x + sx * 0.12, H0 + 2.3, z * (W / 2 + 0.28)), (0.04, 0.22, 0.14), "glass_dark", bevel=0.01)
        for z in (-0.8, 0.8):                                                       # козырьки фар
            m.cyl((x + sx * 0.06, H0 + 0.82, z), 0.14, 0.06, "tram_paint", seg=14, rot=(0, 0, 90))
        m.box((x + sx * 0.25, H0 + 0.25, 0), (0.35, 0.1, 0.18), "cast_iron", bevel=0.02)   # сцепка
        m.cyl((x + sx * 0.43, H0 + 0.25, 0), 0.08, 0.12, "cast_iron", seg=12)
    for k in range(10):                                                            # ремни-ручки в салоне
        x = -L / 2 + 1.2 + k * 1.0
        for z in (-0.3, 0.3):
            _tube(m, (x, H0 + 2.25, z), (x, H0 + 2.0, z), 0.008, "black", seg=4)
            m.torus((x, H0 + 1.95, z), 0.045, 0.01, "black", seg=10, seg_minor=4, rot=(90, 0, 0))
    _tube(m, (-0.2, H0 + 4.32, 0), (-0.2, H0 + 4.6, 0), 0.012, "metal", seg=6)     # провод к пантографу


# ================================================================================================
# Киоск, замёрзший огонь
# ================================================================================================
def _kiosk(m: Model, burnt: bool):
    paint = "charred" if burnt else "kiosk_paint"
    rnd = random.Random(5)
    m.box((0, 0.45, 0), (2.6, 0.9, 2.6), paint, bevel=0.02)                        # цоколь
    for x in (-1.27, 1.27):
        for z in (-1.27, 1.27):
            m.box((x, 1.45, z), (0.08, 1.9, 0.08), paint, bevel=0.01)
    m.box((0, 1.45, -1.28), (2.5, 1.9, 0.05), paint, bevel=0.01)                   # задняя стена
    for side in (-1, 1):
        m.box((side * 1.28, 1.45, 0), (0.05, 1.9, 2.5), paint, bevel=0.01)
    if not burnt:
        m.box((0, 1.6, 1.28), (2.4, 1.2, 0.03), "glass_dark", bevel=0.005)          # витрина
        for x in (-0.6, 0.0, 0.6):
            m.box((x, 1.6, 1.29), (0.04, 1.2, 0.04), paint, bevel=0.005)
        for k in range(10):                                                         # газеты и журналы
            m.box((-1.0 + k * 0.22, 1.25 + rnd.uniform(0, 0.4), 1.2), (0.2, 0.28, 0.01),
                  rnd.choice(["paper", "fabric_red", "toy_blue", "paper", "toy_yellow"]), bevel=0.0,
                  rot=(rnd.uniform(-8, 8), 0, rnd.uniform(-6, 6)))
    m.box((0, 0.96, 1.42), (2.6, 0.05, 0.36), paint, bevel=0.01)                  # прилавок
    m.box((0, 2.48, 0), (3.0, 0.16, 3.0), paint, bevel=0.03, rot=(0, 0, -4 if burnt else 0))   # крыша
    m.box((0, 2.77, 1.25), (2.4, 0.4, 0.08), "charred" if burnt else "paper", bevel=0.01)       # вывеска
    for x in (-0.9, 0.9):                                                           # кронштейны вывески
        m.box((x, 2.66, 1.12), (0.05, 0.2, 0.22), "cast_iron", bevel=0.005)
        _tube(m, (x, 2.56, 0.95), (x, 2.9, 1.2), 0.012, "cast_iron", seg=6)
    m.box((0, 2.4, 1.52), (3.02, 0.06, 0.02), paint, bevel=0.005)                 # кант крыши
    m.box((1.29, 1.2, 0.2), (0.02, 1.7, 0.7), paint, bevel=0.006)                   # боковая дверь
    m.box((1.31, 1.2, 0.45), (0.02, 0.04, 0.12), "cast_iron", bevel=0.004)           # ручка
    m.box((1.32, 1.1, 0.45), (0.025, 0.06, 0.04), "brass" if not burnt else "cast_iron", bevel=0.005)   # замок
    for k in range(3):                                                              # вентиляционная решётка
        m.box((-1.29, 2.1 - k * 0.05, 0.6), (0.02, 0.02, 0.35), "cast_iron", bevel=0.0)
    m.box((0, 0.5, 1.305), (2.5, 0.02, 0.01), "cast_iron", bevel=0.002)             # молдинг цоколя
    _tube(m, (0.0, 2.38, 1.35), (0.0, 2.3, 1.5), 0.01, "cast_iron", seg=5)          # лампа над окном
    m.cyl((0.0, 2.27, 1.52), 0.08, 0.06, "lamp_shade" if not burnt else "charred", seg=14, radius_top=0.04)
    if not burnt:
        for k in range(4):                                                          # ценники
            m.box((-0.9 + k * 0.6, 1.08, 1.296), (0.08, 0.05, 0.002), "white", bevel=0.0)
        for k in range(3):                                                          # стопка газет на прилавке
            m.box((-0.7, 1.0 + k * 0.012, 1.45), (0.35, 0.01, 0.26), "paper", bevel=0.001, rot=(0, k * 5 - 5, 0))
        m.box((-0.7, 1.04, 1.45), (0.3, 0.002, 0.04), "black", bevel=0.0)
        m.box((0.6, 1.03, 1.45), (0.18, 0.08, 0.14), "cast_iron", bevel=0.008)      # блюдце для мелочи
        m.cyl((0.6, 1.075, 1.45), 0.04, 0.008, "brass", seg=12)
    if burnt:
        rnd2 = random.Random(9)
        for k in range(8):                                                          # копоть и пятна гари
            sx = 1 if k % 2 else -1
            m.box((sx * 1.307, rnd2.uniform(1.0, 2.2), rnd2.uniform(-1.0, 1.0)), (0.003, rnd2.uniform(0.2, 0.6), rnd2.uniform(0.2, 0.5)),
                  "stone_dark", bevel=0.0)
        for k in range(5):                                                          # обгоревшие газеты
            m.box((rnd2.uniform(-1.0, 1.0), 0.988 + k * 0.003, rnd2.uniform(1.32, 1.52)), (0.18, 0.004, 0.14), "debris",
                  bevel=0.0, rot=(rnd2.uniform(-5, 5), rnd2.uniform(0, 180), 0))
        for k in range(6):                                                          # обломки
            m.box((rnd.uniform(-1.4, 1.4), 0.05, rnd.uniform(1.4, 2.2)), (rnd.uniform(0.2, 0.6), 0.06, 0.15),
                  "charred", bevel=0.01, rot=(0, rnd.uniform(0, 180), 0))


@model
def sq_kiosk(m: Model):
    """Газетный киоск 2.6 x 2.6 x 2.8: витрина с газетами, прилавок, вывеска (фасад на +Z)."""
    _kiosk(m, False)


@model
def sq_kiosk_burnt(m: Model):
    """Тот же киоск после пожара: обугленный, без стекла, крыша просела."""
    _kiosk(m, True)


@model
def sq_bucket(m: Model):
    """Оцинкованное ведро: рёбра жёсткости, завальцованный край, ушки, дужка с деревянной ручкой,
    немного воды на дне."""
    m.cyl((0, 0.15, 0), 0.12, 0.3, "zinc", seg=22, radius_top=0.15)
    m.torus((0, 0.3, 0), 0.15, 0.009, "zinc", seg=24)
    for y in (0.08, 0.2):                                                             # рёбра
        r = 0.12 + y / 0.3 * 0.03
        m.torus((0, y, 0), r + 0.002, 0.004, "zinc", seg=22)
    m.torus((0, 0.005, 0), 0.118, 0.006, "zinc", seg=22)
    m.cyl((0, 0.05, 0), 0.118, 0.004, "glass_dark", seg=20)                           # вода
    for s in (-1, 1):
        m.box((s * 0.152, 0.27, 0), (0.01, 0.04, 0.03), "zinc", bevel=0.004)
        m.cyl((s * 0.158, 0.27, 0), 0.008, 0.015, "metal", seg=8, rot=(0, 0, 90))
    for k in range(9):                                                                # дужка
        a = k / 8 * math.pi
        b = (k + 1) / 8 * math.pi
        _tube(m, (math.cos(a) * 0.155, 0.27 + math.sin(a) * 0.14, 0), (math.cos(b) * 0.155, 0.27 + math.sin(b) * 0.14, 0),
              0.004, "metal", seg=6)
    m.cyl((0, 0.41, 0), 0.014, 0.1, "bench_wood", seg=10, rot=(0, 0, 90), bevel=0.004)


# ================================================================================================
# Остановка, афишная тумба, деревья
# ================================================================================================
@model
def sq_tram_stop(m: Model):
    """Трамвайная остановка 3.2 м: навес на стойках, скамья, табличка (лицом на +Z)."""
    for x in (-1.5, 1.5):
        _tube(m, (x, 0, -0.55), (x, 2.5, -0.55), 0.04, "cast_iron", seg=10)
        _tube(m, (x, 2.45, -0.55), (x, 2.55, 0.5), 0.035, "cast_iron", seg=8)
    m.box((0, 2.58, -0.02), (3.4, 0.06, 1.3), "cast_iron", bevel=0.02, rot=(5, 0, 0))
    m.box((0, 1.4, -0.58), (3.0, 2.0, 0.02), "glass_dark", bevel=0.005)
    m.box((0, 0.45, -0.35), (2.6, 0.05, 0.36), "bench_wood", bevel=0.01)
    for x in (-1.1, 1.1):
        m.box((x, 0.22, -0.35), (0.06, 0.44, 0.3), "cast_iron", bevel=0.01)
    _tube(m, (1.75, 0, 0.3), (1.75, 2.4, 0.3), 0.03, "cast_iron", seg=8)
    m.cyl((1.75, 2.55, 0.3), 0.22, 0.04, "paper", seg=20, rot=(90, 0, 0))        # круглая табличка «Т»
    m.torus((1.75, 2.55, 0.3), 0.22, 0.012, "cast_iron", seg=20, rot=(90, 0, 0))
    m.box((1.75, 2.55, 0.322), (0.12, 0.2, 0.004), "black", bevel=0.0)             # буква «Т»
    m.box((1.75, 2.63, 0.322), (0.22, 0.04, 0.004), "black", bevel=0.0)
    m.box((1.75, 1.6, 0.34), (0.3, 0.4, 0.02), "cast_iron", bevel=0.006)          # расписание
    m.box((1.75, 1.6, 0.352), (0.26, 0.36, 0.002), "paper", bevel=0.0)
    for k in range(7):
        m.box((1.75, 1.74 - k * 0.045, 0.354), (0.2, 0.008, 0.001), "black", bevel=0.0)
    for x in (-0.75, 0.0, 0.75):                                                   # рама стекла
        m.box((x, 1.4, -0.565), (0.03, 2.0, 0.02), "cast_iron", bevel=0.005)
    m.box((0, 2.4, -0.565), (3.0, 0.03, 0.02), "cast_iron", bevel=0.005)
    m.box((0, 0.4, -0.565), (3.0, 0.03, 0.02), "cast_iron", bevel=0.005)
    m.box((0, 0.7, -0.52), (2.6, 0.22, 0.03), "bench_wood", bevel=0.01, rot=(-12, 0, 0))   # спинка скамьи
    m.cyl((-1.3, 0.3, 0.1), 0.18, 0.6, "metal_green", seg=16)                      # урна
    m.cyl((-1.3, 0.62, 0.1), 0.19, 0.04, "cast_iron", seg=16)


@model
def sq_ad_column(m: Model):
    """Афишная тумба: цилиндр, обклеенный афишами, карниз и купол."""
    m.cyl((0, 0.15, 0), 0.6, 0.3, "cast_iron", seg=24, bevel=0.02)
    m.cyl((0, 1.55, 0), 0.52, 2.5, "paper", seg=24)
    m.cyl((0, 2.86, 0), 0.62, 0.12, "cast_iron", seg=24, bevel=0.02)
    m.torus((0, 0.31, 0), 0.6, 0.02, "cast_iron", seg=24)
    m.cyl((0, 3.05, 0), 0.6, 0.3, "cast_iron", seg=24, radius_top=0.2)
    m.ellipsoid((0, 3.25, 0), (0.12, 0.12, 0.12), "cast_iron", seg=12)


def _branch(m, rnd, start, direction, length, radius, depth):
    end = [start[i] + direction[i] * length for i in range(3)]
    _tube(m, start, end, radius, "bark", seg=7 if depth < 2 else 5)
    if depth >= 4 or radius < 0.012:
        for _ in range(rnd.choice((2, 3))):                                         # тонкие веточки
            d = [direction[0] + rnd.uniform(-0.6, 0.6), direction[1] + rnd.uniform(0.0, 0.5),
                 direction[2] + rnd.uniform(-0.6, 0.6)]
            n = math.sqrt(sum(c * c for c in d))
            tw = [end[i] + d[i] / n * length * 0.45 for i in range(3)]
            _tube(m, end, tw, max(radius * 0.5, 0.003), "bark", seg=3)
        return
    for _ in range(rnd.choice((2, 2, 3))):
        yaw = rnd.uniform(0, math.tau)
        tilt = rnd.uniform(0.35, 0.85)
        d = [direction[0] * 0.5 + math.cos(yaw) * tilt, direction[1] * 0.6 + 0.4, direction[2] * 0.5 + math.sin(yaw) * tilt]
        n = math.sqrt(sum(c * c for c in d))
        d = [c / n for c in d]
        _branch(m, rnd, end, d, length * rnd.uniform(0.55, 0.75), radius * 0.62, depth + 1)


@model
def sq_tree_bare(m: Model):
    """Голое дерево 7 м: ствол с корневыми наплывами и ветвление в четыре порядка."""
    rnd = random.Random(23)
    m.floor_shadow = False
    m.cyl((0, 0.15, 0), 0.3, 0.3, "bark", seg=10, radius_top=0.2)
    for k in range(5):
        a = k / 5 * math.tau
        _tube(m, (0, 0.25, 0), (math.cos(a) * 0.38, 0.02, math.sin(a) * 0.38), 0.07, "bark", seg=6)
    _tube(m, (0, 0.2, 0), (0.08, 2.6, 0.05), 0.17, "bark", seg=10)
    for k in range(4):
        a = k / 4 * math.tau + 0.4
        d = [math.cos(a) * 0.55, 0.8, math.sin(a) * 0.55]
        n = math.sqrt(sum(c * c for c in d))
        _branch(m, rnd, (0.08, 2.5, 0.05), [c / n for c in d], 1.7, 0.1, 1)


@model
def sq_planter(m: Model):
    m.box((0, 0.35, 0), (1.2, 0.7, 1.2), "stone_granite", bevel=0.04)
    m.box((0, 0.68, 0), (1.05, 0.05, 1.05), "charred", bevel=0.01)
    rnd = random.Random(3)
    for _ in range(7):                                                             # сухие стебли
        x, z = rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4)
        _tube(m, (x, 0.7, z), (x + rnd.uniform(-0.15, 0.15), 1.0 + rnd.uniform(0, 0.3), z + rnd.uniform(-0.15, 0.15)),
              0.008, "bark", seg=5)
    for k in range(6):                                                           # комья земли и листья
        m.ellipsoid((rnd.uniform(-0.45, 0.45), 0.71, rnd.uniform(-0.45, 0.45)), (0.05, 0.02, 0.04), "charred", seg=8)
        m.box((rnd.uniform(-0.45, 0.45), 0.707, rnd.uniform(-0.45, 0.45)), (0.05, 0.002, 0.03), "bark", bevel=0.0,
              rot=(0, rnd.uniform(0, 180), 0))


# ================================================================================================
# Кафе
# ================================================================================================
@model
def sq_cafe_table(m: Model):
    """Столик бистро: мраморная столешница с латунным ободом, чугунная нога с «лапами», два венских
    стула с гнутыми спинками; на столе пепельница и забытая чашка."""
    m.cyl((0, 0.74, 0), 0.36, 0.03, "stone_granite", seg=28, bevel=0.01)
    m.torus((0, 0.74, 0), 0.362, 0.012, "brass", seg=28)
    m.cyl((0, 0.4, 0), 0.03, 0.66, "cast_iron", seg=12)
    m.cyl((0, 0.7, 0), 0.06, 0.05, "cast_iron", seg=12, radius_top=0.1)
    for y in (0.2, 0.55):
        m.torus((0, y, 0), 0.035, 0.01, "cast_iron", seg=12)
    for k in range(3):                                                                # лапы
        a = k / 3 * math.tau
        _tube(m, (0, 0.12, 0), (math.cos(a) * 0.26, 0.01, math.sin(a) * 0.26), 0.02, "cast_iron", seg=8)
        m.ellipsoid((math.cos(a) * 0.27, 0.015, math.sin(a) * 0.27), (0.04, 0.02, 0.04), "cast_iron", seg=8)
    m.cyl((0.12, 0.765, 0.08), 0.05, 0.02, "glass", seg=14, radius_top=0.055)          # пепельница
    m.cyl((-0.1, 0.79, -0.05), 0.035, 0.07, "ceramic", seg=14, radius_top=0.04)         # чашка
    m.cyl((-0.1, 0.758, -0.05), 0.065, 0.006, "ceramic", seg=16)                        # блюдце
    for s in (-1, 1):
        x = s * 0.62
        m.cyl((x, 0.46, 0), 0.2, 0.03, "bench_wood", seg=20, bevel=0.006)
        m.torus((x, 0.44, 0), 0.19, 0.01, "cast_iron", seg=18)
        for k in range(4):
            a = k / 4 * math.tau + math.pi / 4
            _tube(m, (x + math.cos(a) * 0.15, 0.0, math.sin(a) * 0.15), (x + math.cos(a) * 0.13, 0.45, math.sin(a) * 0.13),
                  0.012, "cast_iron", seg=6)
        m.torus((x, 0.18, 0), 0.14, 0.008, "cast_iron", seg=16)                       # кольцо ножек
        # Гнутая спинка: дуга из отрезков.
        pts = [(x + s * (0.15 + 0.06 * math.sin(t / 8 * math.pi)), 0.46 + 0.4 * math.sin(t / 8 * math.pi),
                -0.12 * math.cos(t / 8 * math.pi)) for t in range(9)]
        for a, b in zip(pts, pts[1:]):
            _tube(m, a, b, 0.012, "cast_iron", seg=6)
        m.box((x + s * 0.2, 0.8, 0), (0.025, 0.09, 0.26), "bench_wood", bevel=0.008, rot=(0, 0, s * -8))


@model
def sq_awning(m: Model):
    """Маркиза кафе 6 м: наклонное полотнище с фестонами, кронштейны (стена на -Z, свес на +Z)."""
    m.floor_shadow = False
    m.box((0, 0, 0.6), (6.0, 0.03, 1.3), "awning", bevel=0.01, rot=(18, 0, 0))
    for k in range(15):
        m.box((-2.8 + k * 0.4, -0.32, 1.22), (0.36, 0.22, 0.02), "awning", bevel=0.05, rot=(18, 0, 0))
    for x in (-2.9, 0.0, 2.9):
        _tube(m, (x, 0.05, -0.02), (x, -0.4, 1.2), 0.02, "cast_iron", seg=6)
    m.box((0, 0.05, -0.02), (6.1, 0.12, 0.08), "cast_iron", bevel=0.01)
    for x in (-2.9, 0.0, 2.9):                                                     # крепления к стене
        m.box((x, 0.05, -0.05), (0.1, 0.16, 0.03), "cast_iron", bevel=0.005)
        for dy in (-0.05, 0.05):
            m.cyl((x, 0.05 + dy, -0.03), 0.01, 0.01, "metal", seg=6, rot=(90, 0, 0))
    _tube(m, (2.95, 0.05, 0.0), (2.95, -0.9, 0.05), 0.008, "metal", seg=6)         # ручка привода
    m.cyl((2.95, -0.92, 0.05), 0.015, 0.03, "metal", seg=8)


# ================================================================================================
# Фасад: окно-модуль, колонна, шпиль, часовые стрелки
# ================================================================================================
@model
def sq_window(m: Model):
    """Оконный модуль фасада 1.2 x 1.8 (центр проёма на y = 0, стекло в плоскости z = 0, наружу +Z):
    глубокий откос, две створки с профилем и штапиком, импост, форточка, наличник с профилем и
    замковым камнем, подоконник с отливом и кронштейнами, сандрик."""
    m.floor_shadow = False
    W, Hh = 1.2, 1.8
    m.box((0, 0, -0.07), (W, Hh, 0.02), "glass_dark", bevel=0.0, seg=1)
    # Откос: проём уходит в толщу стены.
    for x in (-W / 2 - 0.005, W / 2 + 0.005):
        m.box((x, 0, -0.02), (0.01, Hh, 0.14), "window_frame", bevel=0.0, seg=1)
    m.box((0, Hh / 2 + 0.005, -0.02), (W, 0.01, 0.14), "window_frame", bevel=0.0, seg=1)
    # Коробка и створки: профиль из двух ступеней, штапик вокруг стекла.
    def frame(x0, x1, y0, y1, z, t, d, bev):
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        m.box((x0 + t / 2, cy, z), (t, h, d), "window_frame", bevel=bev, seg=1)
        m.box((x1 - t / 2, cy, z), (t, h, d), "window_frame", bevel=bev, seg=1)
        m.box((cx, y0 + t / 2, z), (w - 2 * t, t, d), "window_frame", bevel=bev, seg=1)
        m.box((cx, y1 - t / 2, z), (w - 2 * t, t, d), "window_frame", bevel=bev, seg=1)
    frame(-W / 2, W / 2, -Hh / 2, Hh / 2, -0.05, 0.06, 0.05, 0.01)                   # коробка
    frame(-W / 2 + 0.05, -0.02, -Hh / 2 + 0.05, 0.18, -0.045, 0.055, 0.045, 0.008)   # левая створка
    frame(0.02, W / 2 - 0.05, -Hh / 2 + 0.05, 0.18, -0.045, 0.055, 0.045, 0.008)     # правая створка
    frame(-W / 2 + 0.05, W / 2 - 0.05, 0.23, Hh / 2 - 0.05, -0.045, 0.05, 0.045, 0.008)  # фрамуга
    m.box((0, 0.205, -0.045), (W - 0.1, 0.05, 0.05), "window_frame", bevel=0.008, seg=1)  # импост
    m.box((0, -0.35, -0.045), (0.04, Hh - 0.6, 0.05), "window_frame", bevel=0.006, seg=1)  # притвор
    m.box((0.6 * 0.5 - 0.05, 0.56, -0.046), (0.03, 0.62, 0.04), "window_frame", bevel=0.006)  # переплёт
    for x in (-0.09, 0.09):                                                           # ручки
        m.box((x, -0.2, -0.01), (0.015, 0.1, 0.02), "brass", bevel=0.005)
    # Наличник: профиль из двух полос и замковый камень.
    for x in (-W / 2 - 0.07, W / 2 + 0.07):
        m.box((x, 0, 0.03), (0.14, Hh + 0.28, 0.05), "window_frame", bevel=0.015, seg=1)
        m.box((x, 0, 0.06), (0.08, Hh + 0.2, 0.03), "window_frame", bevel=0.01, seg=1)
    m.box((0, Hh / 2 + 0.07, 0.03), (W + 0.28, 0.14, 0.05), "window_frame", bevel=0.015, seg=1)
    m.box((0, Hh / 2 + 0.07, 0.06), (W + 0.2, 0.08, 0.03), "window_frame", bevel=0.01, seg=1)
    m.box((0, Hh / 2 + 0.1, 0.085), (0.16, 0.24, 0.05), "window_frame", bevel=0.015, seg=1)   # замок
    # Подоконник с отливом и капельником.
    m.box((0, -Hh / 2 - 0.045, 0.07), (W + 0.32, 0.06, 0.26), "window_frame", bevel=0.02, seg=1)
    m.box((0, -Hh / 2 - 0.02, -0.02), (W, 0.02, 0.1), "zinc", bevel=0.004)
    m.box((0, -Hh / 2 - 0.082, 0.19), (W + 0.3, 0.02, 0.02), "window_frame", bevel=0.006)
    for x in (-0.42, 0.42):
        m.box((x, -Hh / 2 - 0.14, 0.05), (0.07, 0.13, 0.14), "window_frame", bevel=0.025, seg=1)
        m.box((x, -Hh / 2 - 0.2, 0.03), (0.05, 0.06, 0.09), "window_frame", bevel=0.02, seg=1)
    # Сандрик: карниз из трёх полос.
    m.box((0, Hh / 2 + 0.25, 0.06), (W + 0.5, 0.07, 0.2), "window_frame", bevel=0.02, seg=1)
    m.box((0, Hh / 2 + 0.31, 0.07), (W + 0.6, 0.05, 0.24), "window_frame", bevel=0.015, seg=1)
    m.box((0, Hh / 2 + 0.35, 0.05), (W + 0.4, 0.04, 0.16), "window_frame", bevel=0.015, seg=1)


@model
def sq_column(m: Model):
    """Полуколонна ратуши 4.5 м с базой и капителью (у стены на -Z)."""
    m.box((0, 0.2, 0), (0.75, 0.4, 0.75), "stone_granite", bevel=0.03)
    m.cyl((0, 0.48, 0), 0.32, 0.16, "stone_granite", seg=20, bevel=0.03)
    m.cyl((0, 2.45, 0), 0.27, 3.8, "stone_granite", seg=20, radius_top=0.24)
    for k in range(16):
        a = k / 16 * math.tau
        m.box((math.cos(a) * 0.255, 2.45, math.sin(a) * 0.255), (0.035, 3.6, 0.035), "stone_granite", bevel=0.01,
              rot=(0, -math.degrees(a), 0))
    m.cyl((0, 4.4, 0), 0.25, 0.14, "stone_granite", seg=20, radius_top=0.34)
    m.box((0, 4.55, 0), (0.78, 0.14, 0.78), "stone_granite", bevel=0.02)
    m.torus((0, 0.58, 0), 0.29, 0.03, "stone_granite", seg=20)                      # торус базы
    m.torus((0, 4.28, 0), 0.25, 0.025, "stone_granite", seg=20)                     # астрагал
    for k in range(8):                                                            # овы капители
        a = k / 8 * math.tau
        m.ellipsoid((math.cos(a) * 0.3, 4.44, math.sin(a) * 0.3), (0.05, 0.04, 0.03), "stone_granite", seg=8,
                    rot=(0, -math.degrees(a), 0))
    m.box((0, 4.63, 0), (0.82, 0.03, 0.82), "stone_granite", bevel=0.01)           # абака
    for k in range(3):                                                            # потёки от дождя
        a = 0.6 + k * 0.7
        m.box((math.cos(a) * 0.272, 3.2, math.sin(a) * 0.272), (0.04, 1.6, 0.003), "stone_dark", bevel=0.0,
              rot=(0, 90 - math.degrees(a), 0))


@model
def sq_spire(m: Model):
    """Шпиль часовой башни: восьмигранная крыша 6 м, слуховые окна, яблоко и флюгер."""
    m.floor_shadow = False
    m.box((0, 0.15, 0), (6.4, 0.3, 6.4), "stone_granite", bevel=0.05)
    m.cyl((0, 2.6, 0), 3.2, 4.6, "roof_metal", seg=8, radius_top=0.5)
    m.cyl((0, 6.0, 0), 0.5, 2.2, "roof_metal", seg=8, radius_top=0.08)
    m.ellipsoid((0, 7.2, 0), (0.22, 0.22, 0.22), "brass", seg=14)
    _tube(m, (0, 7.3, 0), (0, 8.6, 0), 0.03, "cast_iron", seg=6)
    m.box((0.25, 8.3, 0), (0.5, 0.25, 0.02), "cast_iron", bevel=0.005)             # флажок флюгера
    for k in range(4):                                                             # слуховые окна
        a = k / 4 * math.tau
        x, z = math.cos(a) * 2.4, math.sin(a) * 2.4
        m.box((x, 1.6, z), (0.8, 1.1, 0.8), "roof_metal", bevel=0.03, rot=(0, -math.degrees(a), 0))
        m.box((x * 1.17, 1.6, z * 1.17), (0.04, 0.7, 0.5), "glass_dark", bevel=0.0, rot=(0, -math.degrees(a), 0))
        m.cyl((x * 1.0, 2.2, z * 1.0), 0.42, 0.18, "roof_metal", seg=4, radius_top=0.05,
              rot=(0, 45 - math.degrees(a), 0))                                   # крыша слухового окна
        m.box((x * 1.175, 1.6, z * 1.175), (0.03, 0.72, 0.03), "cast_iron", bevel=0.0, rot=(0, -math.degrees(a), 0))
    for k in range(8):                                                             # фальцы кровли по рёбрам
        a = k / 8 * math.tau + math.pi / 8
        _tube(m, (math.cos(a) * 3.15, 0.32, math.sin(a) * 3.15), (math.cos(a) * 0.5, 4.88, math.sin(a) * 0.5), 0.03,
              "roof_metal", seg=5)
    for k in range(3):                                                             # горизонтальные пояски
        y = 1.2 + k * 1.2
        r = 3.2 - (y - 0.3) / 4.6 * 2.7
        m.torus((0, y, 0), r, 0.02, "roof_metal", seg=8, seg_minor=4, rot=(0, 22.5, 0))
    for k in range(4):                                                             # буквы сторон света флюгера
        a = k / 4 * math.tau
        _tube(m, (0, 7.7, 0), (math.cos(a) * 0.3, 7.7, math.sin(a) * 0.3), 0.01, "cast_iron", seg=4)
        m.box((math.cos(a) * 0.33, 7.7, math.sin(a) * 0.33), (0.06, 0.08, 0.01), "cast_iron", bevel=0.0,
              rot=(0, 90 - math.degrees(a), 0))


def _hand(m: Model, length, width):
    """Кованая стрелка: втулка с гайкой, стержень с ажурной «лопаткой» (кольцо с завитками),
    противовес-хвост, наконечник-ромб с рёбрами."""
    m.floor_shadow = False
    m.cyl((0, 0, 0.02), width * 1.2, 0.04, "cast_iron", seg=20, rot=(90, 0, 0), bevel=0.006)   # втулка
    m.cyl((0, 0, 0.05), width * 0.5, 0.025, "brass", seg=6, rot=(90, 0, 0), bevel=0.003)       # гайка
    m.box((0, length * 0.42, 0.03), (width * 0.3, length * 0.8, 0.025), "cast_iron", bevel=0.006, seg=2)
    m.box((0, length * 0.42, 0.044), (width * 0.1, length * 0.76, 0.006), "cast_iron", bevel=0.002)  # ребро
    m.box((0, -length * 0.12, 0.03), (width * 0.45, length * 0.25, 0.025), "cast_iron", bevel=0.006, seg=2)
    m.ellipsoid((0, -length * 0.25, 0.03), (width * 0.65, width * 0.65, 0.018), "cast_iron", seg=16)
    m.torus((0, length * 0.6, 0.03), width * 0.55, width * 0.12, "cast_iron", seg=20, rot=(90, 0, 0))   # ажур
    for s in (-1, 1):                                                                  # завитки
        m.torus((s * width * 0.3, length * 0.6, 0.03), width * 0.22, width * 0.06, "cast_iron", seg=14,
                rot=(90, 0, 0))
    m.ellipsoid((0, length * 0.6, 0.03), (width * 0.15, width * 0.15, 0.02), "cast_iron", seg=10)
    m.box((0, length * 0.92, 0.03), (width * 0.32, length * 0.16, 0.022), "cast_iron", bevel=0.005,
          rot=(0, 0, 45))
    m.box((0, length * 0.92, 0.043), (width * 0.08, length * 0.2, 0.006), "cast_iron", bevel=0.002)


@model
def sq_clock_hand_hour(m: Model):
    """Часовая стрелка башенных часов: ось в начале координат, указывает на +Y (12), лицом на +Z."""
    _hand(m, 0.95, 0.16)


@model
def sq_clock_hand_minute(m: Model):
    _hand(m, 1.3, 0.12)


def _gear(m: Model, c, radius, teeth, mat="brass", thick=0.035, spokes=4, phase=0.0):
    """Шестерня в плоскости XY (ось — вдоль Z): обод с фаской, трапециевидные зубья, спицы с рёбрами,
    ступица со шпонкой и заклёпками, стальная ось."""
    x, y, z = c
    rim = max(0.012, radius * 0.09)
    m.torus((x, y, z), radius - rim, rim, mat, seg=max(20, teeth), seg_minor=6, rot=(90, 0, 0))
    m.torus((x, y, z), radius - rim * 1.9, rim * 0.35, mat, seg=max(20, teeth), seg_minor=4, rot=(90, 0, 0))
    tooth = 2 * math.pi * radius / teeth * 0.5
    for k in range(teeth):
        a = phase + k / teeth * math.tau
        r0 = radius + rim * 0.5
        m.box((x + math.cos(a) * r0, y + math.sin(a) * r0, z), (rim * 1.8, tooth, thick), mat, bevel=0.002,
              rot=(0, 0, math.degrees(a)))
        m.box((x + math.cos(a) * (r0 + rim), y + math.sin(a) * (r0 + rim), z), (rim * 0.6, tooth * 0.6, thick),
              mat, bevel=0.001, rot=(0, 0, math.degrees(a)))                           # вершина зуба
    for k in range(spokes):
        a = phase + k / spokes * math.pi
        m.box((x, y, z), (radius * 2 - rim * 2, rim * 1.1, thick * 0.6), mat, bevel=0.002,
              rot=(0, 0, math.degrees(a)))
        m.box((x, y, z + thick * 0.35), (radius * 2 - rim * 2.4, rim * 0.35, thick * 0.2), mat, bevel=0.001,
              rot=(0, 0, math.degrees(a)))                                             # ребро спицы
    hub = radius * 0.18 + 0.01
    m.cyl((x, y, z), hub, thick * 1.6, mat, seg=18, rot=(90, 0, 0), bevel=0.004)
    for k in range(4):                                                                 # заклёпки
        a = phase + k / 4 * math.tau + math.pi / 4
        m.cyl((x + math.cos(a) * hub * 0.65, y + math.sin(a) * hub * 0.65, z + thick * 0.8), hub * 0.12,
              0.006, "metal", seg=8, rot=(90, 0, 0))
    m.box((x, y + 0.012 + hub * 0.2, z + thick * 0.8), (0.01, hub * 0.4, 0.006), "metal", bevel=0.0)   # шпонка
    m.cyl((x, y, z - 0.08), 0.012, 0.2, "metal", seg=10, rot=(90, 0, 0))


@model
def sq_clock_mechanism(m: Model):
    """Часовой механизм башни у её подножия: шкаф из чугуна и тёмного дерева, открытые шестерни,
    анкер и маятник, малый циферблат с гнёздами стрелок, гири на цепях и заводная рукоять (фасад на +Z)."""
    m.floor_shadow = True
    W, H, D = 1.3, 2.05, 0.52
    # Цоколь и карниз.
    m.box((0, 0.08, 0), (W + 0.12, 0.16, D + 0.1), "stone_dark", bevel=0.02)
    m.box((0, 0.2, 0), (W + 0.04, 0.08, D + 0.04), "cast_iron", bevel=0.01)
    m.box((0, H - 0.04, 0), (W + 0.14, 0.08, D + 0.12), "cast_iron", bevel=0.015)
    m.box((0, H + 0.04, 0), (W + 0.06, 0.08, D + 0.06), "wood_dark", bevel=0.01)
    for k in range(9):                                                             # фронтон-ступенька
        w = 0.9 - k * 0.09
        m.box((0, H + 0.1 + k * 0.025, 0.02), (w, 0.025, D * 0.6), "wood_dark", bevel=0.004)
    # Угловые колонки с базами и капителями.
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * (W / 2 - 0.04), sz * (D / 2 - 0.04)
            m.cyl((cx, 1.1, cz), 0.035, 1.75, "cast_iron", seg=10)
            m.box((cx, 0.27, cz), (0.1, 0.06, 0.1), "brass", bevel=0.005)
            m.box((cx, 1.95, cz), (0.1, 0.06, 0.1), "brass", bevel=0.005)
    # Задняя стенка и боковины (дерево с филёнками).
    m.box((0, 1.1, -D / 2 + 0.02), (W - 0.06, 1.75, 0.03), "wood_dark", bevel=0.005)
    for sx in (-1, 1):
        m.box((sx * (W / 2 - 0.02), 1.1, 0), (0.03, 1.75, D - 0.08), "wood_dark", bevel=0.005)
        for y in (0.7, 1.5):
            m.box((sx * (W / 2 + 0.002), y, 0), (0.012, 0.55, D - 0.2), "door_wood", bevel=0.004)
    # Рама механизма: латунные стойки и поперечины.
    for x in (-0.48, 0.48):
        m.box((x, 1.35, 0.0), (0.05, 1.1, 0.04), "brass", bevel=0.004)
    for y in (0.82, 1.88):
        m.box((0, y, 0.0), (1.0, 0.05, 0.04), "brass", bevel=0.004)
    m.box((0, 1.35, -0.12), (0.98, 1.08, 0.02), "cast_iron", bevel=0.004)        # задняя пластина
    # Шестерни и маятник — отдельные модели (sq_clock_gear_*, sq_clock_pendulum): их крутит скрипт.
    # Анкер (вилка спуска) над маятником.
    m.box((0, 1.0, 0.16), (0.36, 0.03, 0.02), "metal", bevel=0.003, rot=(0, 0, 8))
    for sx in (-1, 1):
        m.box((sx * 0.17, 0.96, 0.16), (0.025, 0.08, 0.02), "metal", bevel=0.003)
    # Гири на цепях (по бокам маятника).
    for x, low in ((-0.36, 0.55), (0.36, 0.7)):
        for k in range(int((1.8 - low) / 0.035)):
            yk = 1.8 - k * 0.035
            m.box((x, yk, 0.14), (0.012, 0.03, 0.006 if k % 2 else 0.018), "metal", bevel=0.0)
        m.cyl((x, low - 0.12, 0.14), 0.05, 0.24, "cast_iron", seg=14, bevel=0.006)
        m.cyl((x, low + 0.005, 0.14), 0.015, 0.03, "brass", seg=8)
    # Малый циферблат под карнизом (не задевает его): гнёзда для двух стрелок.
    DY = 1.78                                                                   # верх рамки 1.94 < низ карниза 1.97
    m.box((0, DY, D / 2 - 0.02), (0.46, 0.32, 0.04), "wood_dark", bevel=0.01)
    m.cyl((0, DY, D / 2 + 0.005), 0.15, 0.02, "paper", seg=32, rot=(90, 0, 0))
    m.torus((0, DY, D / 2 + 0.016), 0.155, 0.012, "brass", seg=32, seg_minor=6, rot=(90, 0, 0))
    for k in range(12):
        a = k / 12 * math.tau
        m.box((math.sin(a) * 0.12, DY + math.cos(a) * 0.12, D / 2 + 0.017), (0.012, 0.03 if k % 3 else 0.045, 0.004),
              "black", bevel=0.0, rot=(0, 0, -math.degrees(a)))
    for k, rr in enumerate((0.03, 0.02)):                                          # два гнезда
        m.cyl((0, DY, D / 2 + 0.02 + k * 0.01), rr, 0.012, "brass" if k == 0 else "metal", seg=12, rot=(90, 0, 0))
    # Заводная рукоять справа.
    _tube(m, (W / 2 + 0.01, 1.3, 0.05), (W / 2 + 0.12, 1.3, 0.05), 0.018, "metal", seg=8)
    _tube(m, (W / 2 + 0.12, 1.3, 0.05), (W / 2 + 0.12, 1.08, 0.12), 0.016, "metal", seg=8)
    m.cyl((W / 2 + 0.17, 1.08, 0.12), 0.025, 0.1, "wood_dark", seg=10, rot=(0, 0, 90), bevel=0.005)
    # Латунная табличка на цоколе.
    m.box((0, 0.42, D / 2 + 0.005), (0.6, 0.12, 0.01), "brass", bevel=0.003)


# Шестерни механизма: (центр относительно механизма, радиус, зубьев, материал, спиц). Центр модели — ось.
CLOCK_GEARS = [((-0.2, 1.42, 0.06), 0.27, 30, "brass", 4), ((0.2, 1.17, 0.1), 0.16, 18, "brass", 4),
               ((0.27, 1.6, 0.03), 0.13, 14, "brass", 3), ((-0.28, 1.02, 0.12), 0.12, 14, "brass", 3),
               ((0.0, 1.72, 0.12), 0.09, 12, "metal", 2), ((0.33, 0.96, 0.03), 0.08, 10, "metal", 2)]
CLOCK_PENDULUM_PIVOT = (0.0, 0.98, 0.17)


def _make_gear_model(k, radius, teeth, mat, spokes):
    def fn(m: Model):
        m.floor_shadow = False
        _gear(m, (0, 0, 0), radius, teeth, mat=mat, spokes=spokes)
    fn.__name__ = f"sq_clock_gear_{k}"
    BF.MODELS[fn.__name__] = fn


for _k, (_c, _r, _t, _mat, _sp) in enumerate(CLOCK_GEARS):
    _make_gear_model(_k, _r, _t, _mat, _sp)


@model
def sq_clock_pendulum(m: Model):
    """Маятник: начало модели — точка подвеса. Пружинный подвес, стержень с гравированными кольцами,
    латунная линза с ободом и гайкой регулировки хода."""
    m.floor_shadow = False
    m.cyl((0, 0, 0), 0.022, 0.035, "metal", seg=12, rot=(90, 0, 0), bevel=0.004)
    m.box((0, -0.03, 0), (0.025, 0.04, 0.004), "metal", bevel=0.001)                 # пружина подвеса
    _tube(m, (0, -0.05, 0), (0, -0.53, 0), 0.008, "brass", seg=8)
    for y in (-0.15, -0.3, -0.45):
        m.torus((0, y, 0), 0.01, 0.003, "brass", seg=10, rot=(0, 0, 0))
    m.cyl((0, -0.56, 0), 0.09, 0.025, "brass", seg=28, rot=(90, 0, 0), bevel=0.006)
    m.torus((0, -0.56, 0), 0.088, 0.006, "brass", seg=28, rot=(90, 0, 0))
    m.ellipsoid((0, -0.56, 0.012), (0.05, 0.05, 0.006), "brass", seg=16)                # выпуклость линзы
    m.cyl((0, -0.66, 0), 0.012, 0.02, "metal", seg=8, bevel=0.003)                      # гайка


# ================================================================================================
# Люди: застывшая толпа и Смотритель
# ================================================================================================
def _fig_hand(m: Model, wrist, direction, s, skin, open_hand=False):
    """Кисть: ладонь и пять пальцев. direction — куда смотрят пальцы (единичный вектор)."""
    dx, dy, dz = direction
    palm = (wrist[0] + dx * 0.045 * s, wrist[1] + dy * 0.045 * s, wrist[2] + dz * 0.045 * s)
    m.ellipsoid(palm, (0.036 * s, 0.05 * s, 0.022 * s), skin, seg=10)
    # Пальцы веером поперёк ладони; у сжатой руки они короче и подогнуты.
    flen = (0.075 if open_hand else 0.05) * s
    side = (dz, 0.0, -dx) if abs(dy) > 0.5 else (0.0, 0.0, 1.0)
    for k, off in enumerate((-0.024, -0.008, 0.008, 0.024)):
        base = (palm[0] + dx * 0.04 * s + side[0] * off * s, palm[1] + dy * 0.04 * s,
                palm[2] + dz * 0.04 * s + side[2] * off * s)
        ln = flen * (0.85 if k in (0, 3) else 1.0)
        tip = (base[0] + dx * ln, base[1] + dy * ln - (0 if open_hand else 0.02 * s), base[2] + dz * ln)
        _tube(m, base, tip, 0.0085 * s, skin, seg=6)
    thumb0 = (palm[0] - side[0] * 0.03 * s, palm[1] + 0.01 * s, palm[2] - side[2] * 0.03 * s + 0.015 * s)
    _tube(m, thumb0, (thumb0[0] + dx * 0.04 * s, thumb0[1] + dy * 0.04 * s, thumb0[2] + dz * 0.04 * s + 0.01 * s),
          0.01 * s, skin, seg=6)


def _arm(m: Model, sh, el, wr, s, coat, skin, hand_dir=None, open_hand=False, hidden=False):
    """Рукав пальто (плечо, локоть, манжета) и кисть."""
    _tube(m, sh, el, 0.062 * s, coat, seg=10)
    m.ellipsoid(el, (0.058 * s, 0.058 * s, 0.058 * s), coat, seg=8)
    _tube(m, el, wr, 0.054 * s, coat, seg=10)
    m.torus(wr, 0.052 * s, 0.012 * s, coat, seg=12, seg_minor=5,
            rot=(math.degrees(math.atan2(math.hypot(wr[0] - el[0], wr[2] - el[2]), wr[1] - el[1])),
                 math.degrees(math.atan2(wr[0] - el[0], wr[2] - el[2])), 0))
    if hidden:
        return
    d = hand_dir
    if d is None:
        v = (wr[0] - el[0], wr[1] - el[1], wr[2] - el[2])
        n = math.sqrt(sum(c * c for c in v)) or 1.0
        d = tuple(c / n for c in v)
    _fig_hand(m, wr, d, s, skin, open_hand)


def _figure(m: Model, coat, skin, height=1.75, coat_len=0.55, hat=None, umbrella=False, child=False,
            step=0.0, arms="down", collar=False, bag=None, scarf=False, belt=False, hair=None, cane=False,
            backpack=False, skirt=False, bow=0.0):
    """Человек без лица. step — шаг (0 — стоит), arms — поза рук (down/pockets/umbrella/reach),
    hat — None/"fedora"/"beret"/"cap", bag — None/"briefcase"/"handbag", hair — None/"short"/"bun"."""
    s = height / 1.75
    hip = 0.88 * s
    trousers = coat if coat_len > 0.8 else "coat_dark"
    # Ноги: бедро, колено, голень сужаются; ботинок с носком и каблуком.
    for side in (-1, 1):
        f = step * side
        x = side * 0.09 * s
        hip_pt = (x, hip, 0.0)
        ankle = (x, 0.1 * s, f * 0.2 * s)
        knee = (x, hip * 0.5, f * 0.1 * s + 0.035 * s)
        if not skirt:
            m.cyl(((hip_pt[0] + knee[0]) / 2, (hip_pt[1] + knee[1]) / 2, (hip_pt[2] + knee[2]) / 2), 0.074 * s,
                  hip - knee[1] + 0.02, trousers, seg=12, radius_top=0.08 * s,
                  rot=(math.degrees(math.atan2(knee[2] - hip_pt[2], hip_pt[1] - knee[1])), 0, 0))
        _tube(m, knee, ankle, 0.052 * s, "coat_dark" if skirt else trousers, seg=10)
        m.ellipsoid(knee, (0.066 * s, 0.07 * s, 0.07 * s), "coat_dark" if skirt else trousers, seg=10)
        z = ankle[2]
        m.box((x, 0.03 * s, z - 0.03 * s), (0.1 * s, 0.06 * s, 0.17 * s), "black", bevel=0.025)        # пятка
        m.ellipsoid((x, 0.042 * s, z + 0.08 * s), (0.052 * s, 0.042 * s, 0.1 * s), "black", seg=12)    # носок
        m.box((x, 0.006, z + 0.02 * s), (0.1 * s, 0.012, 0.28 * s), "black", bevel=0.004)               # подошва
    # Корпус: грудь, талия, полы пальто расширяются книзу.
    shoulder = 1.45 * s
    bottom = shoulder - coat_len * height
    waist = shoulder - 0.42 * s
    m.ellipsoid((0, shoulder - 0.17 * s, 0.01 * s), (0.2 * s, 0.22 * s, 0.13 * s), coat, seg=16)           # грудь
    m.cyl((0, (shoulder - 0.05 * s + waist) / 2, 0), 0.165 * s, shoulder - 0.05 * s - waist, coat, seg=18,
          radius_top=0.2 * s)
    hem_r = (0.3 if skirt else 0.26) * s
    if bottom < waist:
        m.cyl((0, (waist + bottom) / 2, 0), hem_r, waist - bottom, coat, seg=20, radius_top=0.17 * s)
        # Шлица сзади и складки полы.
        m.box((0, bottom + 0.12 * s, -hem_r + 0.01), (0.012, 0.24 * s, 0.03), "coat_dark", bevel=0.003)
    m.ellipsoid((0, shoulder, 0), (0.23 * s, 0.075 * s, 0.13 * s), coat, seg=14)                           # плечи
    # Лацканы буквой V, пуговицы, карманы.
    for side in (-1, 1):
        m.box((side * 0.055 * s, shoulder - 0.13 * s, 0.125 * s), (0.07 * s, 0.24 * s, 0.018), coat, bevel=0.006,
              rot=(-12, 0, side * 14))
    for k in range(3 if coat_len > 0.4 else 2):
        m.cyl((0.03 * s, shoulder - 0.3 * s - k * 0.13 * s, 0.155 * s if k == 0 else 0.15 * s), 0.013 * s, 0.012,
              "black", seg=8, rot=(90, 0, 0))
    if bottom < waist - 0.1:
        for side in (-1, 1):
            m.box((side * 0.12 * s, waist - 0.12 * s, 0.17 * s), (0.12 * s, 0.025 * s, 0.03), coat, bevel=0.006,
                  rot=(-8, side * 22, 0))
    if belt:
        m.torus((0, waist, 0), 0.172 * s, 0.018 * s, coat, seg=20, seg_minor=5)
        m.box((0, waist, 0.18 * s), (0.06 * s, 0.05 * s, 0.015), "black", bevel=0.004)
    if collar:
        m.cyl((0, shoulder + 0.04 * s, -0.015), 0.1 * s, 0.13 * s, coat, seg=14, radius_top=0.118 * s)
    if scarf:
        m.torus((0, shoulder + 0.035 * s, 0.0), 0.085 * s, 0.038 * s, "coat_dark", seg=16, seg_minor=8)
        _tube(m, (0.05 * s, shoulder + 0.01 * s, 0.1 * s), (0.07 * s, shoulder - 0.28 * s, 0.165 * s), 0.035 * s,
              "coat_dark", seg=8)
    # Руки.
    for side in (-1, 1):
        sh = (side * 0.22 * s, shoulder - 0.05 * s, 0)
        if arms == "pockets":
            _arm(m, sh, (side * 0.25 * s, shoulder - 0.33 * s, 0.05 * s),
                 (side * 0.16 * s, shoulder - 0.53 * s, 0.13 * s), s, coat, skin, hidden=True)
        elif arms == "umbrella" and side == 1:
            _arm(m, sh, (0.25 * s, shoulder - 0.28 * s, 0.18 * s), (0.13 * s, shoulder - 0.07 * s, 0.3 * s),
                 s, coat, skin, hand_dir=(0, 1, 0))
        elif arms == "reach":
            _arm(m, sh, (side * 0.22 * s, shoulder - 0.15 * s, 0.25 * s), (side * 0.18 * s, shoulder - 0.1 * s, 0.53 * s),
                 s, coat, skin, open_hand=True)
        elif cane and side == 1:
            wr = (0.27 * s, shoulder - 0.6 * s, 0.14 * s)
            _arm(m, sh, (0.27 * s, shoulder - 0.32 * s, 0.03 * s), wr, s, coat, skin, hand_dir=(0, -1, 0))
            _tube(m, (wr[0], wr[1] - 0.02, wr[2] + 0.02), (wr[0] + 0.04, 0.0, wr[2] + 0.12), 0.013, "bark", seg=8)
            m.torus((wr[0], wr[1] + 0.02, wr[2] + 0.06), 0.04, 0.012, "bark", seg=10, seg_minor=5, rot=(0, 0, 90))
        else:
            sw = step * side * -0.1
            _arm(m, sh, (side * 0.25 * s, shoulder - 0.31 * s, sw), (side * 0.26 * s, shoulder - 0.6 * s, sw * 1.8),
                 s, coat, skin)
    if umbrella:
        hand_top = (0.13 * s, shoulder - 0.07 * s + 0.08 * s, 0.3 * s)
        top = (0.13 * s, shoulder + 0.75 * s, 0.3 * s)
        _tube(m, hand_top, top, 0.011, "black", seg=6)
        m.torus((hand_top[0], hand_top[1] - 0.12, hand_top[2] + 0.03), 0.035, 0.01, "black", seg=10, seg_minor=5,
                rot=(0, 90, 90))
        cy = top[1] - 0.1
        m.cyl((top[0], cy, top[2]), 0.56 * s, 0.24 * s, "coat_dark", seg=8, radius_top=0.03)
        for k in range(8):
            ang = math.radians(k * 45 + 22.5)
            _tube(m, (top[0], top[1] - 0.02, top[2]),
                  (top[0] + math.cos(ang) * 0.56 * s, cy - 0.13 * s, top[2] + math.sin(ang) * 0.56 * s),
                  0.007, "black", seg=4)
    # Шея и голова: гладкое лицо без черт, но с формой черепа, скул и ушей.
    # bow — голова опущена (0..1): шея наклоняется вперёд, голова уходит вниз и вперёд.
    m.cyl((0, shoulder + 0.05 * s, 0.005 + 0.03 * s * bow), 0.05 * s, 0.1 * s, skin, seg=12, radius_top=0.046 * s,
          rot=(28 * bow, 0, 0))
    hr = 0.11 * s * (1.12 if child else 1.0)
    hc = (0, shoulder + 0.06 * s + hr - hr * 0.42 * bow, 0.012 + hr * 0.62 * bow)
    m.ellipsoid(hc, (hr * 0.82, hr, hr * 0.96), skin, seg=18)                                  # череп
    # Подбородок и скулы сливаются с черепом: лицо гладкое, без черт.
    m.ellipsoid((0, hc[1] - hr * 0.38, hc[2] + hr * 0.12), (hr * 0.64, hr * 0.6, hr * 0.8), skin, seg=14)
    for side in (-1, 1):
        m.ellipsoid((side * hr * 0.8, hc[1] - hr * 0.08, hc[2] - hr * 0.05), (hr * 0.1, hr * 0.22, hr * 0.15),
                    skin, seg=8)                                                               # уши
    if hair == "short":
        m.ellipsoid((0, hc[1] + hr * 0.16, hc[2] - hr * 0.1), (hr * 0.9, hr * 0.92, hr * 1.0), "coat_dark", seg=16)
    elif hair == "bun":
        m.ellipsoid((0, hc[1] + hr * 0.12, hc[2] - hr * 0.1), (hr * 0.9, hr * 0.96, hr * 1.0), "coat_dark", seg=16)
        m.ellipsoid((0, hc[1] + hr * 0.5, hc[2] - hr * 0.85), (hr * 0.42, hr * 0.4, hr * 0.38), "coat_dark", seg=10)
    if hat == "fedora":
        ht = hc[1] + hr * 0.62
        m.cyl((0, ht, 0.01), 0.2 * s, 0.014, coat, seg=22)
        m.torus((0, ht + 0.004, 0.01), 0.2 * s, 0.008, coat, seg=22, seg_minor=4)
        m.cyl((0, ht + 0.07 * s, 0.01), 0.105 * s, 0.13 * s, coat, seg=16, radius_top=0.09 * s)
        m.box((0, ht + 0.135 * s, 0.01), (0.07 * s, 0.02, 0.16 * s), coat, bevel=0.008)       # залом тульи
        m.cyl((0, ht + 0.025 * s, 0.01), 0.107 * s, 0.03 * s, "black", seg=16)                # лента
    elif hat == "beret":
        m.cyl((0.02, hc[1] + hr * 0.7, hc[2] - 0.01), 0.13 * s, 0.05 * s, coat, seg=18, radius_top=0.1 * s,
              rot=(0, 0, -8))
    elif hat == "cap":
        m.ellipsoid((0, hc[1] + hr * 0.3, hc[2]), (hr * 0.9, hr * 0.78, hr * 1.0), coat, seg=14)
        m.box((0, hc[1] + hr * 0.25, hc[2] + hr * 0.95), (hr * 1.3, 0.012, hr * 0.6), coat, bevel=0.004)
    if bag == "briefcase":
        y = shoulder - 0.75 * s
        m.box((-0.29 * s, y, 0.02), (0.09 * s, 0.3 * s, 0.4 * s), "black", bevel=0.02)
        m.torus((-0.29 * s, y + 0.17 * s, 0.02), 0.05 * s, 0.01, "black", seg=10, seg_minor=5, rot=(90, 0, 0))
    elif bag == "handbag":
        y = shoulder - 0.55 * s
        m.box((-0.27 * s, y, 0.04), (0.1 * s, 0.2 * s, 0.26 * s), "black", bevel=0.03)
        _tube(m, (-0.25 * s, y + 0.1 * s, 0.04), (-0.2 * s, shoulder - 0.02 * s, 0.0), 0.008, "black", seg=5)
    if backpack:
        m.box((0, shoulder - 0.22 * s, -0.18 * s), (0.28 * s, 0.32 * s, 0.13 * s), "awning", bevel=0.04)
        for side in (-1, 1):
            _tube(m, (side * 0.1 * s, shoulder, -0.08 * s), (side * 0.1 * s, shoulder - 0.32 * s, 0.13 * s),
                  0.015 * s, "awning", seg=5)


@model
def sq_person_coat(m: Model):
    """Застывший прохожий в пальто (лицом на +Z): шляпа, шарф, портфель."""
    _figure(m, "crowd_grey", "crowd_grey", 1.78, coat_len=0.62, hat="fedora", collar=True, bag="briefcase",
            scarf=True)


@model
def sq_person_walk(m: Model):
    _figure(m, "crowd_grey", "crowd_grey", 1.72, coat_len=0.5, step=1.0, hair="short", belt=True)


@model
def sq_person_umbrella(m: Model):
    _figure(m, "crowd_grey", "crowd_grey", 1.68, coat_len=0.58, umbrella=True, arms="umbrella", hair="short",
            belt=True)


@model
def sq_person_child(m: Model):
    _figure(m, "crowd_grey", "crowd_grey", 1.2, coat_len=0.45, child=True, arms="reach", hat="cap", backpack=True)


@model
def sq_person_woman(m: Model):
    """Женщина в длинном пальто с поясом, сумка на плече, волосы в пучок."""
    _figure(m, "crowd_grey", "crowd_grey", 1.66, coat_len=0.68, hair="bun", bag="handbag", belt=True, skirt=True,
            scarf=True)


@model
def sq_person_old(m: Model):
    """Пожилой мужчина с тростью, в кепке."""
    _figure(m, "crowd_grey", "crowd_grey", 1.7, coat_len=0.6, hat="cap", cane=True, collar=True)


# ================================================================================================
# Детали фасадов: балконы, водостоки, печные трубы, балюстрада, флагшток
# ================================================================================================
@model
def sq_balcony(m: Model):
    """Балкон 1.9 x 0.75 м под окно: плита с карнизом, консоли и кованая решётка. Начало — низ плиты у стены,
    балкон выступает на +Z."""
    m.box((0, 0.07, 0.37), (1.9, 0.14, 0.75), "stone_granite", bevel=0.02)
    m.box((0, 0.0, 0.37), (1.94, 0.04, 0.79), "stone_granite", bevel=0.01)
    for x in (-0.75, 0.75):                                                        # консоли
        m.box((x, -0.18, 0.2), (0.14, 0.3, 0.4), "stone_granite", bevel=0.03)
        m.ellipsoid((x, -0.33, 0.06), (0.07, 0.07, 0.08), "stone_granite", seg=8)
    for k in range(19):                                                            # прутья решётки
        x = -0.9 + k * 0.1
        m.cyl((x, 0.6, 0.72), 0.009, 0.9, "cast_iron", seg=6)
    for z in (0.05, 0.4):                                                          # боковые прутья
        for x in (-0.92, 0.92):
            m.cyl((x, 0.6, z + 0.15), 0.009, 0.9, "cast_iron", seg=6)
    _tube(m, (-0.93, 1.06, 0.73), (0.93, 1.06, 0.73), 0.022, "cast_iron", seg=8)    # перила
    _tube(m, (-0.93, 0.2, 0.73), (0.93, 0.2, 0.73), 0.012, "cast_iron", seg=6)
    for x in (-0.93, 0.93):
        _tube(m, (x, 1.06, 0.73), (x, 1.06, 0.0), 0.02, "cast_iron", seg=8)
    for k in range(6):                                                             # завитки
        x = -0.75 + k * 0.3
        m.torus((x, 0.85, 0.73), 0.08, 0.008, "cast_iron", seg=12, seg_minor=4, rot=(90, 0, 0))
    m.cyl((-0.55, 0.26, 0.45), 0.13, 0.24, "charred", seg=14, radius_top=0.15)        # старый цветочный горшок
    m.ellipsoid((-0.55, 0.38, 0.45), (0.13, 0.02, 0.13), "bark", seg=12)
    for k in range(4):
        a = k * 1.7
        _tube(m, (-0.55, 0.38, 0.45), (-0.55 + math.cos(a) * 0.12, 0.6, 0.45 + math.sin(a) * 0.12), 0.006, "bark", seg=4)


@model
def sq_downpipe(m: Model):
    """Водосточная труба высотой 12 м (по высоте масштабируется): воронка с «короной», колено и отлив
    внизу, звенья с фальцевыми стыками, хомуты на штырях через 1.5 м, ржавые потёки."""
    m.cyl((0, 6.0, 0.12), 0.055, 11.6, "zinc", seg=14)
    for k in range(11):                                                               # стыки звеньев
        m.cyl((0, 0.7 + k * 1.05, 0.12), 0.058, 0.04, "zinc", seg=14)
    m.box((0, 6.0, 0.176), (0.012, 11.0, 0.004), "roof_metal", bevel=0.0)                    # потёк
    m.cyl((0, 11.85, 0.14), 0.07, 0.3, "zinc", seg=14, radius_top=0.16)             # воронка
    for k in range(8):                                                                 # «корона»
        a = k / 8 * math.tau
        m.box((math.cos(a) * 0.16, 12.02, 0.14 + math.sin(a) * 0.16), (0.03, 0.05, 0.02), "zinc", bevel=0.004,
              rot=(0, -math.degrees(a), 0))
    m.box((0, 12.0, 0.08), (0.36, 0.05, 0.22), "zinc", bevel=0.01)
    for k in range(8):
        y = 0.9 + k * 1.5
        m.torus((0, y, 0.12), 0.06, 0.011, "zinc", seg=14, seg_minor=4)
        m.box((0.06, y, 0.12), (0.03, 0.025, 0.02), "zinc", bevel=0.003)                # ушко хомута
        m.cyl((0, y, 0.03), 0.008, 0.1, "cast_iron", seg=6, rot=(90, 0, 0))            # штырь
        m.cyl((0, y, 0.0), 0.02, 0.01, "cast_iron", seg=8, rot=(90, 0, 0))
    _tube(m, (0, 0.25, 0.12), (0, 0.12, 0.3), 0.055, "zinc", seg=14)
    m.box((0, 0.03, 0.42), (0.18, 0.04, 0.35), "zinc", bevel=0.01)
    m.box((0, 0.055, 0.42), (0.15, 0.01, 0.32), "glass_dark", bevel=0.0)              # вода в отливе


@model
def sq_chimney(m: Model):
    """Кирпичная печная труба на крыше (низ на y = 0): кладка с выступающими поясками, оцинкованный
    фартук у кровли, бетонный оголовок, две дымовые трубки с колпаками-«домиками», копоть."""
    m.box((0, 0.7, 0), (0.9, 1.4, 0.6), "stone_granite", bevel=0.02)
    for y in (0.5, 1.0):
        m.box((0, y, 0), (0.94, 0.06, 0.64), "stone_granite", bevel=0.01)
    m.box((0, 0.08, 0), (1.0, 0.16, 0.7), "zinc", bevel=0.01)                          # фартук
    m.box((0, 1.45, 0), (1.02, 0.1, 0.72), "stone_granite", bevel=0.02)
    m.box((0, 1.38, 0), (0.92, 0.02, 0.62), "black", bevel=0.0)                        # копоть под оголовком
    for x in (-0.2, 0.2):
        m.cyl((x, 1.65, 0), 0.1, 0.35, "cast_iron", seg=12, radius_top=0.09)
        for z in (-0.06, 0.06):                                                        # ножки колпака
            m.box((x, 1.86, z), (0.012, 0.08, 0.012), "zinc", bevel=0.0)
        m.box((x - 0.06, 1.93, 0), (0.15, 0.008, 0.2), "zinc", bevel=0.002, rot=(0, 0, 25))   # «домик»
        m.box((x + 0.06, 1.93, 0), (0.15, 0.008, 0.2), "zinc", bevel=0.002, rot=(0, 0, -25))
        m.cyl((x, 1.83, 0), 0.092, 0.01, "black", seg=12)


@model
def sq_balustrade(m: Model):
    """Каменная балюстрада 4 м для крыши ратуши (вдоль X): цоколь, балясины, поручень, тумбы по краям."""
    m.box((0, 0.1, 0), (4.0, 0.2, 0.5), "stone_granite", bevel=0.02)
    m.box((0, 0.88, 0), (4.0, 0.14, 0.5), "stone_granite", bevel=0.03)
    for k in range(13):
        x = -1.65 + k * 0.275
        m.cyl((x, 0.32, 0), 0.07, 0.22, "stone_granite", seg=10, radius_top=0.11)
        m.ellipsoid((x, 0.5, 0), (0.1, 0.1, 0.1), "stone_granite", seg=10)
        m.cyl((x, 0.7, 0), 0.06, 0.3, "stone_granite", seg=10, radius_top=0.08)
    for x in (-1.92, 1.92):
        m.box((x, 0.5, 0), (0.24, 0.98, 0.56), "stone_granite", bevel=0.02)
        m.ellipsoid((x, 1.12, 0), (0.13, 0.14, 0.13), "stone_granite", seg=10)
    for x in (-1.92, 1.92):                                                        # филёнки тумб
        m.box((x, 0.5, 0.281), (0.16, 0.6, 0.004), "stone_dark", bevel=0.0)
        m.box((x, 1.02, 0), (0.28, 0.04, 0.6), "stone_granite", bevel=0.01)
    m.box((0, 0.955, 0), (4.0, 0.01, 0.52), "stone_granite", bevel=0.004)          # профиль поручня
    rnd = random.Random(19)
    for k in range(6):                                                            # мох на цоколе и сколы
        m.ellipsoid((rnd.uniform(-1.8, 1.8), 0.2, 0.25), (rnd.uniform(0.08, 0.2), 0.03, 0.02), "bark", seg=8)
        m.box((rnd.uniform(-1.8, 1.8), 0.95, 0.25), (0.06, 0.03, 0.02), "stone_dark", bevel=0.005,
              rot=(rnd.uniform(-20, 20), 0, rnd.uniform(-30, 30)))


@model
def sq_flagpole(m: Model):
    """Наклонный флагшток со стены (крепление на y = 0, флагшток смотрит на +Z и вверх) с поникшим флагом:
    кованый кронштейн на болтах, хомут, шар-навершие, шнур с кольцами, флаг в складках с обмахренным краем."""
    m.box((0, 0, 0.02), (0.22, 0.32, 0.03), "cast_iron", bevel=0.01)
    for x in (-0.08, 0.08):
        for y in (-0.12, 0.12):
            m.cyl((x, y, 0.04), 0.012, 0.012, "zinc", seg=6, rot=(90, 0, 0))
    m.cyl((0, 0, 0.08), 0.045, 0.1, "cast_iron", seg=12, rot=(58, 0, 0), bevel=0.008)   # гильза
    _tube(m, (0, 0.02, 0.1), (0, 1.1, 1.9), 0.024, "cast_iron", seg=10)
    _tube(m, (0, -0.12, 0.03), (0, 0.25, 0.42), 0.01, "cast_iron", seg=6)             # подкос
    m.torus((0, 0.45, 0.78), 0.03, 0.008, "zinc", seg=10, rot=(58, 0, 0))
    m.ellipsoid((0, 1.13, 1.95), (0.05, 0.05, 0.05), "brass", seg=12)
    m.cyl((0, 1.1, 1.9), 0.03, 0.03, "brass", seg=10, rot=(58, 0, 0))
    # Флаг: шесть вертикальных складок, немного закрученных, по краю бахрома.
    for k in range(6):
        z = 1.55 + k * 0.065
        m.box((0.018 * ((k % 2) * 2 - 1), 0.56 + 0.03 * k, z), (0.016, 1.0 - 0.02 * k, 0.07), "awning", bevel=0.006,
              rot=(-6 + k * 3, 0, ((k % 2) * 2 - 1) * 4))
    for k in range(10):
        m.box((0.0, 0.05 + 0.04 * k, 1.53 + k * 0.004), (0.004, 0.03, 0.004), "ribbon_gold", bevel=0.0)
    _tube(m, (0.03, 1.05, 1.88), (0.03, 0.06, 0.9), 0.003, "linen", seg=4)             # шнур


@model
def sq_caretaker(m: Model):
    """Смотритель: высокий мужчина в длинном тёмном пальто с поясом, шляпа, шарф, руки в карманах."""
    _figure(m, "coat_dark", "skin_pale", 1.86, coat_len=0.8, hat="fedora", arms="pockets", collar=True, belt=True)
    _caretaker_details(m, 1.86)


def _caretaker_details(m: Model, height):
    """Детали Смотрителя: накидка на плечах (пальто-«инвернесс»), двубортная застёжка, шарф с бахромой,
    часы на цепочке (он «хранит время»), связка старых ключей на поясе, ремешок на шляпе, швы рукавов."""
    s = height / 1.75
    sh = 1.45 * s
    waist = sh - 0.42 * s
    # Накидка: короткий расширяющийся конус до середины груди, открытый спереди, и её кромка.
    m.cyl((0, sh - 0.12 * s, -0.01), 0.3 * s, 0.26 * s, "coat_dark", seg=22, radius_top=0.2 * s)
    m.torus((0, sh - 0.25 * s, -0.01), 0.3 * s, 0.012 * s, "black", seg=24, seg_minor=4)
    # Двубортная застёжка: два ряда по три пуговицы с латунным ободком.
    for side in (-1, 1):
        for k in range(3):
            y = sh - 0.3 * s - k * 0.14 * s
            m.cyl((side * 0.07 * s, y, 0.172 * s), 0.016 * s, 0.012, "black", seg=10, rot=(90, 0, 0))
            m.torus((side * 0.07 * s, y, 0.176 * s), 0.016 * s, 0.003, "brass", seg=10, seg_minor=3, rot=(90, 0, 0))
    # Шарф: виток на шее и два длинных конца с бахромой, один заброшен за плечо.
    m.torus((0, sh + 0.035 * s, 0.0), 0.088 * s, 0.04 * s, "fabric_red", seg=18, seg_minor=8)
    _tube(m, (0.04 * s, sh + 0.0, 0.11 * s), (0.06 * s, sh - 0.42 * s, 0.19 * s), 0.036 * s, "fabric_red", seg=8)
    _tube(m, (-0.05 * s, sh + 0.04 * s, -0.08 * s), (-0.09 * s, sh - 0.3 * s, -0.2 * s), 0.034 * s, "fabric_red", seg=8)
    for k in range(5):
        dx = (k - 2) * 0.012 * s
        _tube(m, (0.06 * s + dx, sh - 0.43 * s, 0.19 * s), (0.06 * s + dx, sh - 0.48 * s, 0.195 * s), 0.004, "fabric_red",
              seg=4)
    # Часы на цепочке: цепочка провисает дугой от пуговицы к карману, корпус часов у кармана.
    pts = [(0.07 * s, sh - 0.44 * s, 0.175 * s)]
    for k in range(1, 7):
        t = k / 6
        pts.append((0.07 * s + 0.09 * s * t, sh - 0.44 * s - 0.07 * s * math.sin(math.pi * t) - 0.04 * s * t,
                    0.175 * s + 0.01 * t))
    for p0, p1 in zip(pts, pts[1:]):
        _tube(m, p0, p1, 0.003, "brass", seg=4)
    m.cyl((pts[-1][0], pts[-1][1] - 0.025 * s, pts[-1][2] + 0.01), 0.025 * s, 0.012, "brass", seg=14, rot=(90, 0, 0))
    m.cyl((pts[-1][0], pts[-1][1] - 0.025 * s, pts[-1][2] + 0.017), 0.02 * s, 0.004, "paper", seg=14, rot=(90, 0, 0))
    # Связка ключей на кольце у левого бедра.
    ring = (-0.19 * s, waist - 0.06 * s, 0.08 * s)
    m.torus(ring, 0.035 * s, 0.004, "zinc", seg=12, seg_minor=3, rot=(90, 0, 0))
    for k in range(4):
        a = math.radians(-60 + k * 30)
        tip = (ring[0] + math.sin(a) * 0.09 * s, ring[1] - 0.035 * s - math.cos(a) * 0.08 * s, ring[2] + 0.01)
        _tube(m, (ring[0] + math.sin(a) * 0.03 * s, ring[1] - math.cos(a) * 0.03 * s, ring[2]), tip, 0.004,
              "brass" if k % 2 else "zinc", seg=4)
        m.box((tip[0], tip[1], tip[2]), (0.012 * s, 0.018 * s, 0.004), "brass" if k % 2 else "zinc", bevel=0.001)
    # Стёжка и шов по краю пол, манжеты рукавов у карманов.
    hem_y = sh - 0.8 * height
    m.torus((0, hem_y + 0.03 * s, 0), 0.258 * s, 0.006 * s, "black", seg=24, seg_minor=3)
    for side in (-1, 1):
        m.torus((side * 0.17 * s, sh - 0.5 * s, 0.11 * s), 0.05 * s, 0.01 * s, "black", seg=12, seg_minor=4,
                rot=(60, 0, side * 20))


def _bicycle(m: Model, frame_mat, lean=9.0):
    """Городской велосипед вдоль оси Z (руль на +Z), стоит на подножке с наклоном lean градусов влево."""
    a = math.radians(lean)

    def L(p):
        x, y, z = p
        return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)

    def tube(p0, p1, r, mat, seg=8):
        _tube(m, L(p0), L(p1), r, mat, seg=seg)

    R = 0.33
    rear, front = (0, R, -0.52), (0, R, 0.52)
    bb = (0, 0.3, -0.06)
    seat_top = (0, 0.84, -0.2)
    head_top, head_bot = (0, 0.88, 0.36), (0, 0.72, 0.4)
    for c in (rear, front):
        m.torus(L(c), R - 0.015, 0.018, "black", seg=28, seg_minor=6, rot=(0, 0, 90 + lean))      # шина
        m.torus(L(c), R - 0.04, 0.008, "zinc", seg=28, seg_minor=4, rot=(0, 0, 90 + lean))        # обод
        m.cyl(L(c), 0.025, 0.1, "zinc", seg=10, rot=(0, 0, 90 + lean))                            # втулка
        for k in range(14):
            ang = math.radians(k * 360 / 14)
            tube((0.03 * (1 if k % 2 else -1), c[1], c[2]),
                 (0, c[1] + math.sin(ang) * (R - 0.045), c[2] + math.cos(ang) * (R - 0.045)), 0.0022, "zinc", seg=3)
    # Рама: подседельная, верхняя, нижняя трубы, перья, вилка, рулевая.
    tube(bb, seat_top, 0.017, frame_mat)
    tube(seat_top, head_top, 0.015, frame_mat)
    tube(bb, head_bot, 0.02, frame_mat)
    tube(head_bot, head_top, 0.021, frame_mat)
    for sx in (-0.04, 0.04):
        tube((sx, bb[1], bb[2]), (sx, rear[1], rear[2]), 0.009, frame_mat)
        tube((sx * 0.5, seat_top[1] - 0.05, seat_top[2]), (sx, rear[1], rear[2]), 0.008, frame_mat)
        tube((sx * 0.6, head_bot[1], head_bot[2]), (sx, front[1], front[2]), 0.011, frame_mat)
    # Крылья над колёсами.
    for c in (rear, front):
        sg = -1 if c is rear else 1          # крыло закрывает колесо сверху и со стороны от рамы
        for k in range(7):
            a0, a1 = math.radians(-45 + k * 19), math.radians(-45 + (k + 1) * 19)
            tube((0, c[1] + (R + 0.04) * math.cos(a0), c[2] + sg * (R + 0.04) * math.sin(a0)),
                 (0, c[1] + (R + 0.04) * math.cos(a1), c[2] + sg * (R + 0.04) * math.sin(a1)), 0.022, frame_mat, seg=6)
    # Седло, подседельный штырь, руль с ручками, педали, звезда, багажник.
    tube(seat_top, (0, 0.95, -0.23), 0.012, "zinc")
    m.ellipsoid(L((0, 0.97, -0.24)), (0.075, 0.035, 0.13), "black", seg=10)
    stem = (0, 1.0, 0.33)
    tube(head_top, stem, 0.012, "zinc")
    tube((-0.28, 1.02, 0.28), (0.28, 1.02, 0.28), 0.011, "zinc")
    tube(stem, (0, 1.02, 0.28), 0.011, "zinc")
    for sx in (-1, 1):
        tube((sx * 0.28, 1.02, 0.28), (sx * 0.27, 1.02, 0.18), 0.011, "zinc")
        tube((sx * 0.27, 1.02, 0.18), (sx * 0.26, 1.02, 0.08), 0.017, "black")
    m.torus(L((0.05, bb[1], bb[2])), 0.09, 0.008, "zinc", seg=24, seg_minor=4, rot=(0, 0, 90 + lean))
    for sx, dz in ((0.07, 0.16), (-0.07, -0.16)):
        pedal = (sx * 1.4, bb[1] - 0.12 * (1 if dz > 0 else -1), bb[2] + dz * 0.4)
        tube((sx, bb[1], bb[2]), pedal, 0.009, "zinc")
        m.box(L((sx * 1.8, pedal[1], pedal[2])), (0.09, 0.02, 0.06), "black", bevel=0.004, rot=(0, 0, lean))
    tube((0.04, rear[1], rear[2] - 0.12), (0.04, 0.78, -0.42), 0.006, "zinc")
    tube((-0.04, rear[1], rear[2] - 0.12), (-0.04, 0.78, -0.42), 0.006, "zinc")
    m.box(L((0, 0.79, -0.5)), (0.14, 0.01, 0.34), "zinc", bevel=0.003, rot=(0, 0, lean))
    m.cyl(L((0.2, 1.04, 0.28)), 0.022, 0.018, "zinc", seg=12, rot=(0, 0, lean))          # звонок
    m.ellipsoid(L((0, 0.7, 0.48)), (0.045, 0.045, 0.03), "zinc", seg=10)                  # фара
    m.cyl(L((0, 0.7, 0.51)), 0.035, 0.005, "bulb", seg=10, rot=(90, 0, 0))
    m.box(L((0, 0.78, -0.68)), (0.05, 0.03, 0.01), "led_red", bevel=0.003, rot=(0, 0, lean))   # задний катафот
    for k in range(10):                                                           # цепь
        t = k / 10
        z = bb[2] + (rear[2] - bb[2]) * t
        m.box(L((0.055, bb[1] + (rear[1] - bb[1]) * t + 0.06, z)), (0.006, 0.01, 0.05), "rack_black", bevel=0.0)
        m.box(L((0.055, bb[1] + (rear[1] - bb[1]) * t - 0.06, z)), (0.006, 0.01, 0.05), "rack_black", bevel=0.0)
    # Подножка (на неё велосипед опирается при наклоне).
    _tube(m, L((-0.03, bb[1], bb[2] - 0.08)), (L((-0.03, bb[1], bb[2] - 0.08))[0] - 0.05, 0.0, bb[2] - 0.12), 0.009, "zinc",
          seg=5)


@model
def sq_bicycle(m: Model):
    _bicycle(m, "kiosk_paint")


@model
def sq_bicycle_red(m: Model):
    _bicycle(m, "tram_paint", lean=-8.0)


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
