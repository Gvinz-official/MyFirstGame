#!/usr/bin/env python3
"""Собирает черновую (greybox) сцену уровня «Школа»: scenes/levels/school.tscn,
а также его диалоги (resources/dialogues/school/) и воспоминания (resources/memories/).

Одноразовый генератор; общие функции — в tools/level_kit.py.
ВНИМАНИЕ: после ручных правок сцены в редакторе Godot этот скрипт не перезапускать —
он перезапишет файлы целиком.

Планировка (X — восток, Z — юг, потолок 3.2 м):
  Холл (гардероб, стенд с фото класса)  x 0..10,  z 0..10, вход с юга
  Коридор A                              x 0..34,  z -3.2..-0.2
  Класс 1А / Класс 2Б                    x 8..16.9 / 17.1..26, z -11.4..-3.4
  Старое крыло: F1 → F2 → F3 → F4        коридор с поворотами («Someone Is Following You»)
  Учительская (журнал), архив, двор      x 34..43, z 22.2..36
"""
import math
import os

import level_kit as K
from level_kit import *  # noqa: F401,F403

set_height(3.2)
H = 3.2
OUT = os.path.join(ROOT, "scenes", "levels", "school.tscn")
LEVEL = SCR("levels/school.gd")
RECEPTACLE = SCR("memory/memory_receptacle.gd")
SACRIFICE = SCR("memory/sacrifice_point.gd")
FOLLOWING = SCR("horror/following_event.gd")


def D(dialogue_id, *lines):
    return write_dialogue("school", dialogue_id, list(lines))


E, L = "Элиас", "Лина"

# ================================================================================================
# Текст: воспоминания и диалоги
# ================================================================================================
MEM_DESK = write_memory(
    "memory_003_desk", "memory_003", "Парта у окна",
    "Первый день во втором классе. Лина выбрала парту у окна — «чтобы видеть, когда ты придёшь». "
    "Я пообещал приходить вовремя.", "guilt", "Elias Vane", ["lina", "school"], 2, ["school_name_restored"])
MEM_FALSE = write_memory(
    "memory_004_school_party", "memory_004", "Школьный праздник",
    "Актовый зал в гирляндах. Я стою у окна с зелёным рюкзаком и жду маму. "
    "Концерт давно закончился, а она всё не приходит.", "grief", "Daniel Cross", ["school", "false"], 0,
    ["school_false_memory"])
MEM_ANNA = write_memory(
    "memory_005_anna_note", "memory_005", "Записка в архиве",
    "«Элиас. Если ты снова здесь — значит, система опять собирает школу из чужих воспоминаний. "
    "Ты помнишь, что случилось в 03:17? Остановись, пока помнишь, зачем начал. — А. В.»",
    "fear", "Anna Weiss", ["school", "archive", "anna"], 3, ["school_archive"])

DLG_S = {
    "arrival": D("sch_arrival", (E, "Школа Лины. Я забирал её отсюда каждый день."), (E, "...Почти каждый."),
                 (E, "Часы и здесь стоят на 03:17.")),
    "entrance": D("sch_entrance", (E, "Двери не открываются. За стеклом только туман.")),
    "photo_missing": D("sch_photo_missing", (E, "Второй «Б». Двадцать три лица... и пустое место во втором ряду."),
                       (E, "Её здесь нет. Будто её никогда не было.")),
    "photo_restored": D("sch_photo_restored", (E, "Вторая слева во втором ряду. Лина. Щурится — солнце било в глаза.")),
    "hooks": D("sch_hooks", (E, "Крючки подписаны: «Маша К.», «Дима С.»... Между ними пустой крючок без имени.")),
    "name_tag": D("sch_name_tag", (E, "Бирка с крючка. «Лина В.» Её почерк — буква «Л» с завитком.")),
    "raincoat": D("sch_raincoat", (E, "Жёлтый дождевик. Она не снимала его даже в солнечные дни.")),
    "reception": D("sch_reception", (E, "Журнал посещений. Последняя запись: «Вейн — забрать в 16:00». Подписи нет.")),
    "drawing": D("sch_drawing", (E, "Её рисунок. Школа, рядом машина. И подпись: «Папа приедет в 4»."),
                 (E, "Шкатулка замолчала.")),
    "cupboard": D("sch_cupboard", (E, "Шкаф для поделок. Пустые полки, пыль.")),
    "class_1a": D("sch_class_1a", (E, "Класс 1А. Стулья на партах, как будто уроки кончились навсегда.")),
    "class_2b": D("sch_class_2b", (E, "Её класс. Парты на месте... а её парты нет.")),
    "chalkboard": D("sch_chalkboard", (E, "На доске мелом: «Не забудьте забрать детей до 16:00»."),
                    (E, "Кто-то трижды подчеркнул «до».")),
    "chalkboard_m": D("sch_chalkboard_memory", (E, "«Тема урока: моя семья». Почерк учительницы, ровный и круглый.")),
    "traces": D("sch_traces_found", (E, "Бирка с её именем. Её рисунок. Она здесь училась. Училась!")),
    "wing_open": D("sch_wing_open", ("", "Где-то в конце коридора со скрипом открылась дверь."),
                   (E, "Старое крыло. Учительская там.")),
    "wing_locked": D("sch_wing_locked", (E, "Заперто. За дверью старое крыло... Мне туда пока не нужно. Или не пускают?")),
    "follow_start": D("sch_follow_start", (E, "В конце коридора кто-то стоит.")),
    "follow_final": D("sch_follow_final", (L, "Папа... не оборачивайся.", 3.0)),
    "follow_after": D("sch_follow_after", (E, "Никого. Только шаги за спиной... мои шаги.")),
    "register_missing": D("sch_register_missing",
                          (E, "Классный журнал второго «Б». Её фамилии нет. Строчка пустая."),
                          (E, "Нужно что-то, что докажет: она здесь училась.")),
    "register_need": D("sch_register_need_memory", (E, "Бирка, рисунок... Этого мало."),
                       (E, "Я должен вспомнить её здесь сам. Её место в классе.")),
    "register_false": D("sch_register_false", (E, "Я вспоминаю... актовый зал, гирлянды..."),
                        ("", "Чернила сами выводят в пустой строке: «Даниил К.»")),
    "distortion": D("sch_distortion", (E, "Нет. Это не она. Мальчик с зелёным рюкзаком."),
                    (E, "Это чужая память. Кто-то вшил её сюда вместо Лины."),
                    (E, "Её настоящее место — в классе. У окна.")),
    "register_solved": D("sch_register_solved",
                         (E, "Первый день во втором классе. Парта у окна, «чтобы видеть, когда ты придёшь»."),
                         ("", "В пустой строке медленно проступает: «Вейн Лина».")),
    "register_reread": D("sch_register_reread", (E, "«Вейн Лина». Пропусков нет. Ни одного.")),
    "name_restored": D("sch_name_restored", (L, "Ты вспомнил, как меня зовут.", 3.5),
                       (E, "Я никогда не забывал."), (L, "Тогда почему ты не пришёл?", 3.5)),
    "exit_locked": D("sch_exit_locked", (E, "Дверь во двор. Заперта. Сначала архив.")),
    "archive_locked": D("sch_archive_locked", (E, "Архив. Замка нет — только светящееся стекло рядом с дверью.")),
    "plate_inactive": D("sch_sacrifice_inactive", (E, "Мутное стекло. Под ним что-то шевелится, как буквы под водой.")),
    "plate_first": D("sch_sacrifice_first",
                     ("", "На стекле проступают буквы: «Чтобы открыть архив, оставь здесь то, что помнишь».")),
    "plate_nothing": D("sch_sacrifice_nothing", (E, "Стекло холодное. Мне нечего ему отдать... пока.")),
    "plate_done": D("sch_sacrifice_done", (E, "...Я что-то отдал. Знаю, что отдал. Не помню что.")),
    "plate_after": D("sch_sacrifice_after", (E, "Стекло потускнело. Здесь больше ничего нет.")),
    "archive_shelves": D("sch_archive_shelves",
                         (E, "Личные дела учеников. Половина папок пустые — только имена на корешках.")),
    "exit_open": D("sch_exit_open", (E, "Анна... Она была здесь. Она знала."),
                   ("", "Дверь во двор открылась.")),
    "teacher_room": D("sch_teacher_room", (E, "Учительская. Чашки с засохшим чаем. Время здесь тоже кончилось.")),
    "final_default": D("sch_final_default", (L, "Папа, я ждала у окна. До самого вечера.", 4.0),
                       (E, "Я знаю. Я иду.")),
    "final_music": D("sch_final_music_box", (L, "Папа, спой мне ту песню.", 3.0),
                     (E, "Какую?.. Я... не помню мелодию."), (L, "Ты отдал её. Как и меня.", 3.5)),
    "final_drawing": D("sch_final_drawing", (L, "Ты повесил мой рисунок на холодильник?", 3.5),
                       (E, "Какой рисунок?"), (L, "Ничего, папа. Я нарисую новый.", 3.5)),
}

# ================================================================================================
# Материалы школы
# ================================================================================================
SM = {
    # Классическая школьная покраска: стены светлые, в REALITY холодные и грязные.
    "wall_r": mat("school_wall_r", (0.5, 0.58, 0.55), texture="plastered_wall"),
    "wall_m": mat("school_wall_m", (0.88, 1.0, 0.9), texture="plastered_wall"),
    "corr_floor_r": mat("school_corridor_floor_r", (0.5, 0.5, 0.52), texture="terrazzo_tiles"),
    "corr_floor_m": mat("school_corridor_floor_m", (1.0, 0.97, 0.92), texture="terrazzo_tiles"),
    "class_floor_r": mat("school_class_floor_r", (0.45, 0.45, 0.47), texture="laminate_floor_02"),
    "class_floor_m": mat("school_class_floor_m", (1.0, 0.92, 0.82), texture="laminate_floor_02"),
    "chalkboard": mat("chalkboard", (0.08, 0.16, 0.12), 0.9),
    "metal_green": mat("metal_green", (0.45, 0.7, 0.55), texture="painted_metal_shutter"),
    "glass_glow_r": mat("memory_glass_r", (0.3, 0.45, 0.6), 0.1, emission=(0.35, 0.55, 0.8), energy=0.8),
    "fog": mat("yard_fog", (0.5, 0.55, 0.6), 1.0, emission=(0.35, 0.38, 0.42), energy=0.6),
    "raincoat": mat("raincoat_yellow", (0.95, 0.78, 0.15), 0.6),
    "green_bag": mat("bag_green", (0.2, 0.45, 0.2), 0.8),
}
S_WALL = (SM["wall_r"], SM["wall_m"])
S_CORR = (SM["corr_floor_r"], SM["corr_floor_m"])
S_CEIL = (M["ceil_r"], M["ceil_m"])
S_WOOD = (SM["class_floor_r"], SM["class_floor_m"])

# ================================================================================================
# Корень уровня
# ================================================================================================
S.node("School", "Node3D", None, {"script": LEVEL},
       node_paths=["wing_door", "exit_door", "music_point", "distortion_lights"])
ROOT_PROPS = S.nodes[-1]

env_r = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.01, 0.012, 0.016),
    "ambient_light_source": "2", "ambient_light_color": color(0.28, 0.33, 0.38), "ambient_light_energy": "0.3",
    "tonemap_mode": "2", "fog_enabled": "true", "fog_light_color": color(0.04, 0.05, 0.06), "fog_density": "0.04",
})
env_m = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.55, 0.62, 0.7),
    "ambient_light_source": "2", "ambient_light_color": color(0.75, 0.72, 0.62), "ambient_light_energy": "0.6",
    "tonemap_mode": "2", "fog_enabled": "true", "fog_light_color": color(0.7, 0.68, 0.6), "fog_density": "0.006",
})
S.node("WorldEnvironment", "WorldEnvironment", ".", {
    "environment": env_r, "script": R_ENV, "reality_environment": env_r, "memory_environment": env_m})
S.node("Ambience", "Node", ".", {
    "script": R_AMB, "reality_stream": SND("ambience/ambience_school_night.ogg"),
    "memory_stream": SND("ambience/ambience_school_memory.ogg"), "volume_db": "-6.0"})

# ================================================================================================
# Геометрия
# ================================================================================================
G = S.node("Geometry", "Node3D")
WALLS = S.node("Walls", "Node3D", G)
FLOORS = S.node("Floors", "Node3D", G)


def wx(z0, z1, x0, x1, openings=()):
    wall_x(WALLS, z0, z1, x0, x1, openings, reality=S_WALL)


def wz(x0, x1, z0, z1, openings=()):
    wall_z(WALLS, x0, x1, z0, z1, openings, reality=S_WALL)


ARCH = 2.6  # высота широких проёмов без дверей

# Холл и коридор A.
wx(-0.2, 0, 0, 34, [(4.0, 6.0, 0.0, ARCH)])                       # холл/коридор
wx(10, 10.2, -0.2, 10.2, [door_gap(5.0, 2.0)])                     # вход (двустворчатая дверь-декор)
wz(-0.2, 0, -3.4, 10.2)                                            # запад
wz(10, 10.2, 0, 10)                                                # восток холла
wx(-3.4, -3.2, -0.2, 34.2, [door_gap(12.0), door_gap(21.5)])       # коридор A, север (двери классов)
wz(34, 34.2, -3.2, -0.2, [door_gap(-1.7)])                         # дверь в старое крыло
# Классы.
# Окна по бокам от досок (доска висит на глухой стене между ними, а не поверх окна).
wx(-11.6, -11.4, 7.8, 26.2, [window_gap(8.6, 10.6), window_gap(14.4, 16.4), window_gap(17.6, 19.6),
                              window_gap(23.5, 25.5)])
wz(7.8, 8.0, -11.4, -3.4)
wz(16.9, 17.1, -11.4, -3.4)
wz(26.0, 26.2, -11.4, -3.4)
# Старое крыло.
wx(-3.4, -3.2, 34.2, 50.2)                                         # F1 север
wx(-0.2, 0, 34.2, 47)                                              # F1 юг
wz(50, 50.2, -3.4, 14.2)                                           # F1/F2 восток
wz(46.8, 47, 0, 11)                                                # F2 запад
wx(14, 14.2, 40.0, 50.2)                                           # F2/F3 юг
wx(10.8, 11, 36.8, 46.8)                                           # F3 север
wz(36.8, 37, 10.8, 22)                                             # F3/F4 запад
wz(40, 40.2, 14.2, 22)                                             # F4 восток
# Учительская, архив, двор.
wx(22, 22.2, 33.8, 43.2, [door_gap(38.5)])
wx(30, 30.2, 34, 43, [door_gap(38.5)])
wx(36, 36.2, 33.8, 43.2)
wz(33.8, 34, 22, 36.2)
wz(43, 43.2, 22, 36.2, [door_gap(33.0)])


def room(name, x0, x1, z0, z1, floor):
    x0e, x1e, z0e, z1e = x0 - 0.1, x1 + 0.1, z0 - 0.1, z1 + 0.1
    size = (x1e - x0e, 0.1, z1e - z0e)
    extra = {"metadata/surface": '&"school"'} if floor is S_CORR else None   # звук шагов (footsteps.gd)
    solid(FLOORS, f"{name}Floor", ((x0e + x1e) / 2, -0.05, (z0e + z1e) / 2), size, floor[0], reality=floor, extra=extra)
    solid(FLOORS, f"{name}Ceiling", ((x0e + x1e) / 2, H + 0.05, (z0e + z1e) / 2), size, S_CEIL[0], reality=S_CEIL)


room("Lobby", 0, 10, 0, 10, S_CORR)
room("CorridorA", 0, 34.1, -3.2, -0.1, S_CORR)
room("Class1A", 8, 16.9, -11.4, -3.3, S_WOOD)
room("Class2B", 17.1, 26, -11.4, -3.3, S_WOOD)
room("F1", 34.1, 50, -3.2, -0.2, S_CORR)
room("F2", 47, 50, -0.2, 14, S_CORR)
room("F3", 37, 47, 11, 14, S_CORR)
room("F4", 37, 40, 14, 22.1, S_CORR)
room("TeacherRoom", 34, 43, 22.1, 30.1, S_WOOD)
room("Archive", 34, 43, 30.1, 36, S_WOOD)
# Школьный двор (под открытым небом): асфальт, забор с воротами, деревья, фонарь, скамейки.
# Элиас выходит из школы, Лина говорит последнюю реплику, переход начинается у открытых ворот.
YARD = S.node("Yard", "Node3D", G)
YARD_REAL = reality_group(YARD, "YardReality", REALITY)
YM = {"asphalt": mat("yard_asphalt", (0.36, 0.37, 0.4), texture="asphalt_02"),
      "brick": mat("school_brick", (0.55, 0.42, 0.36), texture="plaster_brick_01"),
      "fence": mat("yard_fence", (0.14, 0.2, 0.17), 0.5, metal=0.5),
      "curb": mat("yard_curb", (0.5, 0.5, 0.5), texture="concrete_floor_worn_001"),
      "grass": mat("yard_grass", (0.12, 0.16, 0.1), 1.0),
      "chalk": mat("yard_chalk", (0.85, 0.85, 0.8), 1.0)}
solid(YARD, "YardFloor", (51.6, -0.05, 33.0), (16.8, 0.1, 22.0), YM["asphalt"], extra={"metadata/surface": '&"concrete"'})
for k, (c, sz) in enumerate([((48.0, 0.0, 23.6), (9.0, 0.04, 2.6)), ((48.0, 0.0, 42.4), (9.0, 0.04, 2.6)),
                             ((57.6, 0.0, 24.4), (2.4, 0.04, 4.0)), ((57.6, 0.0, 41.6), (2.4, 0.04, 4.0))]):
    mesh(YARD, f"Lawn{k}", c, sz, YM["grass"])
    mesh(YARD, f"Curb{k}", (c[0], 0.06, c[2] + (sz[2] / 2 + 0.06) * (1 if c[2] < 33 else -1)), (sz[0], 0.12, 0.12),
         YM["curb"])
# Фасад школы со стороны двора: кирпич, над дверью козырёк и фонарь.
for k, (z0, z1, y0, y1) in enumerate([(22.0, 32.4, 0.0, 9.6), (33.6, 44.0, 0.0, 9.6), (32.4, 33.6, 2.15, 9.6)]):
    solid(YARD, f"Facade{k}", (43.27, (y0 + y1) / 2, (z0 + z1) / 2), (0.1, y1 - y0, z1 - z0), YM["brick"])
for k, y in enumerate((3.0, 6.2, 9.5)):
    mesh(YARD, f"FacadeBand{k}", (43.36, y, 33.0), (0.1, 0.18 if k < 2 else 0.35, 22.0), YM["curb"])
WIN_YARD = (mat("yard_glass", (0.04, 0.05, 0.07), 0.1, metal=0.6), M["window_m"])
k = 0
for y in (1.6, 4.6, 7.8):                                   # тёмные окна трёх этажей
    for z in (24.0, 26.8, 29.6, 36.4, 39.2, 42.0):
        mesh(YARD, f"FacadeWin{k}", (43.33, y, z), (0.02, 1.4, 1.4), WIN_YARD[0], reality=WIN_YARD)
        mesh(YARD, f"FacadeSill{k}", (43.4, y - 0.74, z), (0.14, 0.06, 1.6), YM["curb"])
        mesh(YARD, f"FacadeMull{k}", (43.34, y, z), (0.03, 1.4, 0.05), YM["curb"])
        k += 1
mesh(YARD, "Canopy", (44.0, 2.45, 33.0), (1.5, 0.08, 2.2), YM["curb"])
mesh(YARD, "Porch", (43.9, 0.06, 33.0), (1.3, 0.12, 2.4), YM["curb"])
picture(YARD, "SchoolSign", (43.33, 2.75, 33.0), (1.6, 0.4), "school_sign.png", yaw=90)
# Забор: стойки и прутья по периметру, ворота открыты наружу.
FENCE = [((43.3, 22.4), (59.0, 22.4)), ((43.3, 43.6), (59.0, 43.6)), ((59.0, 22.4), (59.0, 31.6)),
         ((59.0, 34.4), (59.0, 43.6))]
for k, (a, b) in enumerate(FENCE):
    ln = math.dist(a, b)
    along_x = abs(a[1] - b[1]) < 0.01
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    for j, y in enumerate((0.12, 1.75)):
        mesh(YARD, f"FenceRail{k}_{j}", (c[0], y, c[1]), (ln, 0.05, 0.05) if along_x else (0.05, 0.05, ln), YM["fence"])
    n = int(ln / 0.14)
    for i in range(n + 1):
        t = i / n
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        mesh(YARD, f"FenceBar{k}_{i}", (x, 0.95, z), (0.022, 1.9, 0.022), YM["fence"])
    for i in range(int(ln / 2.5) + 1):
        t = min(1.0, i * 2.5 / ln)
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        mesh(YARD, f"FencePost{k}_{i}", (x, 1.0, z), (0.08, 2.0, 0.08), YM["fence"])
    body = S.node(f"FenceWall{k}", "StaticBody3D", YARD, {"transform": tf((c[0], 1.5, c[1]))})
    S.node("Collision", "CollisionShape3D", body, {"shape": box_shape((ln, 3.0, 0.2) if along_x else (0.2, 3.0, ln))})
for k, (z, yaw) in enumerate(((31.6, -110), (34.4, 110))):     # створки ворот распахнуты наружу
    gate = S.node(f"GateLeaf{k}", "Node3D", YARD, {"transform": tf((59.0, 0, z), yaw)})
    for j, y in enumerate((0.15, 1.0, 1.8)):
        mesh(gate, f"Rail{j}", (0, y, 0.7 if z < 33 else -0.7), (0.04, 0.05, 1.4), YM["fence"])
    for i in range(10):
        mesh(gate, f"Bar{i}", (0, 0.97, (0.07 + i * 0.14) * (1 if z < 33 else -1)), (0.022, 1.7, 0.022), YM["fence"])
# Деревья, фонари, скамейки, турник, урна, классики мелом на асфальте.
for i, (x, z, yaw) in enumerate([(46.5, 23.8, 20), (52.0, 23.4, 140), (49.5, 42.3, 260), (57.5, 42.0, 80),
                                 (57.8, 24.2, 200)]):
    prop(YARD, f"Tree{i}", (x, 0.0, z), [((0, 1.5, 0), (0.4, 3.0, 0.4), None)], yaw=yaw, model="sq_tree_bare")
for i, (x, z) in enumerate([(56.8, 30.6), (46.2, 41.0)]):
    prop(YARD, f"YardLamp{i}", (x, 0, z), [((0, 2.2, 0), (0.3, 4.4, 0.3), None)], model="sq_street_lamp")
    S.node(f"YardLampLight{i}", "OmniLight3D", YARD, {"transform": tf((x, 4.05, z)), "light_color": color(1.0, 0.72, 0.42),
                                                     "light_energy": "1.8", "omni_range": "11.0",
                                                     "shadow_enabled": "true" if i == 0 else "false"})
for i, (x, z, yaw) in enumerate([(50.0, 25.3, 0), (54.0, 25.3, 0), (52.0, 40.7, 180)]):
    prop(YARD, f"YardBench{i}", (x, 0, z), [((0, 0.45, 0), (2.0, 0.9, 0.7), None)], yaw=yaw, model="sq_bench")
prop(YARD, "YardBin", (56.0, 0, 25.3), [((0, 0.4, 0), (0.6, 0.8, 0.6), None)], model="sq_bin")
for k, (c, sz) in enumerate([((53.0, 1.1, 37.5), (0.06, 2.2, 0.06)), ((53.0, 1.1, 39.5), (0.06, 2.2, 0.06)),
                             ((53.0, 2.2, 38.5), (0.04, 0.04, 2.0))]):
    mesh(YARD, f"Bar{k}", c, sz, YM["fence"])
for k, (dx, dz) in enumerate([(0, 0), (0.62, 0), (1.24, -0.3), (1.24, 0.3), (1.86, 0), (2.48, -0.3), (2.48, 0.3), (3.1, 0)]):
    x, z = 47.5 + dx, 29.0 + dz
    for j, (ox, oz, sx, sz) in enumerate([(-0.28, 0, 0.03, 0.56), (0.28, 0, 0.03, 0.56), (0, -0.28, 0.56, 0.03),
                                          (0, 0.28, 0.56, 0.03)]):
        mesh(YARD_REAL, f"Hop{k}_{j}", (x + ox, 0.004, z + oz), (sx, 0.006, sz), YM["chalk"])
deco(YARD_REAL, "YardTrash", "trashbag", (58.2, 0, 35.8), yaw=60, collide=(0.5, 0.5, 0.45))
deco(YARD, "YardFootball", "football/deflated", (48.7, 0.0, 36.4))
# За забором — туман и темнота: дальше города не видно.
_fog_grad = S.sub("Gradient", {"colors": "PackedColorArray(0.32, 0.36, 0.42, 0, 0.32, 0.36, 0.42, 0.85)"})
_fog_tex = S.sub("GradientTexture2D", {"gradient": _fog_grad, "fill_from": "Vector2(0, 0)", "fill_to": "Vector2(0, 1)",
                                       "width": "8", "height": "128"})
FOG_FADE = S.sub("StandardMaterial3D", {"transparency": "1", "shading_mode": "0", "cull_mode": "2",
                                        "albedo_texture": _fog_tex})
for k, (c, sz, yaw) in enumerate([((66.0, 4.0, 33.0), (40.0, 8.0), -90), ((51.0, 4.0, 16.0), (32.0, 8.0), 0),
                                  ((51.0, 4.0, 50.0), (32.0, 8.0), 180)]):
    S.node(f"YardFog{k}", "MeshInstance3D", YARD, {"transform": tf(c, yaw), "mesh": S.sub(
        "QuadMesh", {"size": f"Vector2({f(sz[0])}, {f(sz[1])})", "material": FOG_FADE})})
solid(YARD, "OutsideGround", (63.0, -0.06, 33.0), (8.0, 0.1, 30.0), YM["asphalt"])
for k, (c, sz) in enumerate([((65.0, 1.5, 33.0), (0.2, 3.0, 30.0)), ((62.0, 1.5, 21.0), (6.0, 3.0, 0.2)),
                             ((62.0, 1.5, 45.0), (6.0, 3.0, 0.2))]):
    b = S.node(f"OutsideBound{k}", "StaticBody3D", YARD, {"transform": tf(c)})
    S.node("Collision", "CollisionShape3D", b, {"shape": box_shape(sz)})

# Окна классов: лунный свет в REALITY, день в MEMORY.
WINDOWS = S.node("Windows", "Node3D", G)
CLASS_WINDOWS = [9.6, 15.4, 18.6, 24.5]
WIN_R = (M["window_r"], mat("school_window_m", (0.75, 0.85, 0.95), 0.2, emission=(0.85, 0.92, 1.0), energy=1.0))
for i, cx in enumerate(CLASS_WINDOWS):
    mesh(WINDOWS, f"Glass{i}", (cx, 1.5, -11.62), (2.0, 1.2, 0.02), WIN_R[0], reality=WIN_R)
    mesh(WINDOWS, f"FrameH{i}", (cx, 1.5, -11.56), (2.0, 0.05, 0.05), M["white"])
    mesh(WINDOWS, f"FrameV{i}", (cx, 1.5, -11.56), (0.05, 1.2, 0.05), M["white"])

for i, cx in enumerate(CLASS_WINDOWS):
    prop(WINDOWS, f"Radiator{i}", (cx, 0, -11.4), [], collide=False, model="radiator")

# ================================================================================================
# Свет
# ================================================================================================
LIGHTS = S.node("Lights", "Node3D")


def light(name, pos, rng, reality_energy, memory_energy, memory_rgb=(1.0, 0.95, 0.85)):
    path = S.node(name, "OmniLight3D", LIGHTS, {
        "transform": tf(pos), "light_color": color(0.62, 0.75, 0.8), "light_energy": f(reality_energy),
        "omni_range": f(rng), "script": R_LIGHT,
        # Настоящие тени от потолочных ламп (без затухания по расстоянию: оно давало засветку на части видеокарт).
        "shadow_enabled": "true", "shadow_bias": "0.06", "shadow_normal_bias": "1.2", "shadow_blur": "1.5",
        "reality_color": color(0.62, 0.75, 0.8), "reality_energy": f(reality_energy),
        "memory_color": color(*memory_rgb), "memory_energy": f(memory_energy)})
    # Плафон-«таблетка»: в MEMORY светится.
    shade = reality_group(LIGHTS, f"{name}Shade", MEMORY)
    S.node("Shade", "MeshInstance3D", shade, {"transform": tf((pos[0], H - 0.04, pos[2])),
                                              "mesh": box_mesh((0.9, 0.06, 0.25), M["lamp_shade"])})
    return f"Lights/{name}"


LOBBY_L = light("LobbyLight", (5, 2.9, 5), 11, 0.45, 1.1)
light("CorridorLight1", (8, 2.9, -1.7), 10, 0.35, 1.0)
CORR2 = light("CorridorLight2", (19, 2.9, -1.7), 10, 0.25, 1.0)
light("CorridorLight3", (29, 2.9, -1.7), 10, 0.35, 1.0)
light("Class1ALight", (12.4, 2.9, -7.4), 9, 0.32, 1.2)
C2B = light("Class2BLight", (21.5, 2.9, -7.4), 9, 0.38, 1.2)
F_LIGHTS = [light("F1Light", (40, 2.9, -1.7), 10, 0.35, 0.8), light("F2Light", (48.5, 2.9, 6), 9, 0.32, 0.8),
            light("F3Light", (43, 2.9, 12.5), 7, 0.3, 0.8), light("F4Light", (38.5, 2.9, 19), 6, 0.3, 0.8)]
TEACHER_L = light("TeacherLight", (38.5, 2.9, 26), 10, 0.4, 1.0)
light("ArchiveLight", (38.5, 2.9, 33), 8, 0.32, 0.9)
S.node("YardLight", "OmniLight3D", LIGHTS, {"transform": tf((45, 2.6, 33)), "light_color": color(0.8, 0.85, 0.95),
                                            "light_energy": "0.6", "omni_range": "5"})

# ================================================================================================
# Двери
# ================================================================================================
DOORS = S.node("Doors", "Node3D")
S.node("Class1ADoor", None, DOORS, {"transform": tf((12.0 - 0.48, 0, -3.3), 90), "door_id": '&"class_1a_door"'},
       instance=DOOR)
S.node("Class2BDoor", None, DOORS, {"transform": tf((21.5 - 0.48, 0, -3.3), 90), "door_id": '&"class_2b_door"'},
       instance=DOOR)
S.node("WingDoor", None, DOORS, {"transform": tf((34.1, 0, -1.7 - 0.48)), "door_id": '&"school_wing_door"',
                                 "locked": "true", "locked_dialogue": DLG_S["wing_locked"]}, instance=DOOR)
S.node("TeacherDoor", None, DOORS, {"transform": tf((38.5 - 0.48, 0, 22.1), 90), "door_id": '&"teacher_door"'},
       instance=DOOR)
S.node("ArchiveDoor", None, DOORS, {"transform": tf((38.5 - 0.48, 0, 30.1), 90), "door_id": '&"archive_door"',
                                    "locked": "true", "locked_dialogue": DLG_S["archive_locked"]}, instance=DOOR)
S.node("ExitDoor", None, DOORS, {"transform": tf((43.1, 0, 33.0 - 0.48)), "door_id": '&"school_exit_door"',
                                 "locked": "true", "locked_dialogue": DLG_S["exit_locked"]}, instance=DOOR)

# Парадные двери (декор): закрыты навсегда.
entrance = examinable(".", "EntranceDoors", (5.0, 0, 10.1), [
    ((-0.5, 1.15, 0), (0.98, 2.3, 0.06), M["wood_dark"]), ((0.5, 1.15, 0), (0.98, 2.3, 0.06), M["wood_dark"]),
    ((0, 1.6, -0.04), (1.6, 0.9, 0.02), M["window_r"])], DLG_S["entrance"], "Открыть двери")

REAL = reality_group(".", "RealityOnly", REALITY)
MEM = reality_group(".", "MemoryOnly", MEMORY)
FURN = S.node("Furniture", "Node3D")


def desk(parent, name, pos, yaw=0.0, collide=True):
    """Школьная парта на двоих (столешница 1.2 x 0.5 на 0.72) — greybox."""
    return prop(parent, name, pos, [
        ((0, 0.72, 0), (1.2, 0.04, 0.5), M["wood_light"]),
        ((0, 0.6, -0.2), (1.1, 0.2, 0.03), M["wood_light"]),
        ((-0.55, 0.35, 0), (0.04, 0.7, 0.45), SM["metal_green"]),
        ((0.55, 0.35, 0), (0.04, 0.7, 0.45), SM["metal_green"])], yaw=yaw, collide=collide, model="school_desk")


# ================================================================================================
# Холл: гардероб (бирка — REALITY, дождевик — MEMORY), стенд с фотографией класса, вахта.
# ================================================================================================
examinable(FURN, "CoatRack", (0.19, 0, 5.0), [
    ((0, 1.6, 0), (0.08, 0.06, 5.6), M["wood_dark"]), ((-0.18, 1.45, 0), (0.04, 0.55, 5.6), M["wood_light"]),
    ((0.15, 0.22, -2.7), (0.3, 0.44, 0.06), M["wood_dark"]), ((0.15, 0.22, 2.7), (0.3, 0.44, 0.06), M["wood_dark"])],
    DLG_S["hooks"], "Осмотреть крючки", model="hook_board")
for i in range(12):
    z = 2.6 + i * 0.44
    if i != 6:
        label(FURN, f"HookName{i}", (0.06, 1.7, z), ["Маша К.", "Дима С.", "Оля П.", "Артём Р.", "Саша Б.",
                                                     "Катя Л.", "", "Ваня М.", "Лиза Г.", "Петя Н.", "Аня Ф.",
                                                     "Миша Т."][i], yaw=90, size=22, pixel=0.0025,
              rgb=(0.15, 0.15, 0.15))
for i, (z, c) in enumerate([(3.0, "coat_blue"), (3.9, "coat_red"), (5.7, "coat_blue"), (6.6, "coat_brown")]):
    prop(MEM, f"Coat{i}", (0.17, 0, z), [], collide=False, model=c)
raincoat = examinable(MEM, "Raincoat", (0.17, 0, 5.24), [((0, 1.15, 0), (0.14, 0.62, 0.36), SM["raincoat"])],
                      DLG_S["raincoat"], "Осмотреть дождевик", model="raincoat")
label(MEM, "LinaHookName", (0.06, 1.7, 5.24), "Лина В.", yaw=90, size=22, pixel=0.0025, rgb=(0.15, 0.15, 0.15))
tag = S.node("NameTag", None, REAL, {"transform": tf((1.4, 0.005, 2.5), 30), "item_flag": '&"school_trace_name_tag"',
                                      "display_name": '"бирка с именем"', "pickup_dialogue": DLG_S["name_tag"]},
             instance=PICKUP)
mesh(tag, "Mesh", (0, 0, 0), (0.12, 0.01, 0.05), M["paper"])
prop(FURN, "Bench", (1.0, 0, 5.0), [((0, 0.42, 0), (0.35, 0.05, 4.0), M["wood_light"]),
                                    ((0, 0.2, -1.8), (0.3, 0.4, 0.05), SM["metal_green"]),
                                    ((0, 0.2, 1.8), (0.3, 0.4, 0.05), SM["metal_green"])], model="school_bench")

examinable(FURN, "Reception", (7.6, 0, 3.0), [((0, 0.55, 0), (2.4, 1.1, 0.6), M["wood_dark"]),
                                              ((0, 1.12, 0.05), (2.5, 0.04, 0.75), M["wood_light"])],
           DLG_S["reception"], "Посмотреть журнал посещений", model="reception_desk")

# Стенд «Наш класс — 2Б» на южной стене коридора? Нет: на северной стене холла, справа от проёма.
board = S.node("ClassPhotoBoard", "StaticBody3D", ".", {"transform": tf((7.8, 1.6, 0.04)), "script": EXAMINE,
                                                        "prompt": '"Посмотреть фотографию класса"',
                                                        "dialogue": DLG_S["photo_missing"]})
S.node("Collision", "CollisionShape3D", board, {"shape": box_shape((1.4, 1.0, 0.06))})
mesh(board, "Frame", (0, 0, 0), (1.4, 1.0, 0.04), M["wood_light"])
# Фото класса: пока имя Лины не вернули, на её месте выцветшее пятно (tools/prepare_photos.py).
missing_photo = flag_group(board, "Missing", "school_name_restored", when_set=False)
picture(missing_photo, "Photo", (0, -0.05, 0.022), (1.2, 0.75), "class_photo_missing.jpg")
label(board, "Title", (0, 0.42, 0.03), "2 «Б» класс", size=30, pixel=0.0025, rgb=(0.1, 0.1, 0.1))
restored_photo = flag_group(board, "Restored", "school_name_restored")
picture(restored_photo, "Photo", (0, -0.05, 0.022), (1.2, 0.75), "class_photo_full.jpg")
# После восстановления имени фото осматривается другим диалогом.
S.node("PhotoRestoredLook", "StaticBody3D", restored_photo, {
    "transform": tf((0, 0, 0.05)), "script": EXAMINE, "prompt": '"Посмотреть фотографию класса"',
    "dialogue": DLG_S["photo_restored"]})
S.node("Collision", "CollisionShape3D", f"{restored_photo}/PhotoRestoredLook", {"shape": box_shape((1.4, 1.0, 0.04))})

examinable(FURN, "WallClock", (5.0, 2.6, 9.98), [((0, 0, 0), (0.4, 0.4, 0.04), M["clock_face"])],
           DLG_S["arrival"], "Посмотреть на часы", yaw=180)
label(FURN, "ClockDigits", (5.0, 2.6, 9.95), "03:17", yaw=180, size=44, pixel=0.003)
S.node("ClockTick", "AudioStreamPlayer3D", FURN, {"transform": tf((5.0, 2.6, 9.9)), "script": R_SOUND,
                                                   "stream": SND("sfx/clock_tick_loop.ogg"), "volume_db": "-12.0",
                                                   "unit_size": "2.0", "bus": '&"SFX"'})
mesh(REAL, "LobbyDebris1", (3.2, 0.04, 6.5), (0.5, 0.08, 0.35), M["debris"], yaw=25)
mesh(REAL, "LobbyPapers", (6.4, 0.01, 6.0), (0.6, 0.01, 0.4), M["paper"], yaw=-20)

# Шкафчики вдоль коридора A (декор).
for i in range(6):
    prop(FURN, f"Locker{i}", (1.0 + i * 0.62, 0, -3.0), [((0, 0.9, 0), (0.6, 1.8, 0.4), SM["metal_green"])],
         model="locker")

# ================================================================================================
# Класс 1А: шкатулка звучит в REALITY из шкафа для поделок; там рисунок Лины.
# ================================================================================================
area(".", "Class1AEnter", (12.0, 1.0, -4.2), (1.4, 2.0, 0.8), DLG_TRIGGER, {
    "dialogue": DLG_S["class_1a"], "played_flag": '&"sch_class_1a_entered"'})
area(".", "MusicHint", (12.0, 1.0, -1.7), (3.0, 2.0, 2.4), HINT_TRIGGER, {
    "hint_text": '"Где-то играет музыкальная шкатулка. Идите на звук"', "shown_flag": '&"hint_music_box"',
    "duration": "5.0"})
for r_i in range(3):
    for c in range(2):
        desk(FURN, f"Desk1A_{r_i}{c}", (10.5 + c * 3.2, 0, -9.3 + r_i * 1.6))
        prop(REAL, f"Chairs1A_{r_i}{c}", (10.5 + c * 3.2, 0, -9.3 + r_i * 1.6), [], collide=False,
             model="school_chairs_stacked")
cupboard = examinable(FURN, "Cupboard1A", (8.4, 0, -10.6), [((0, 1.0, 0), (0.6, 2.0, 1.2), M["wood_dark"])],
                      DLG_S["cupboard"], "Осмотреть шкаф", yaw=180, model="school_cupboard")
MUSIC_POINT = S.node("MusicPoint", "Marker3D", ".", {"transform": tf((8.8, 1.2, -10.6))})
# Рисунок выпал из шкафа для поделок и лежит на полу перед ним.
drawing = S.node("LinaDrawing", None, REAL, {"transform": tf((9.05, 0.002, -10.35), 80),
                                              "item_flag": '&"school_trace_drawing"', "display_name": '"рисунок Лины"',
                                              "pickup_dialogue": DLG_S["drawing"]}, instance=PICKUP)
picture(drawing, "Mesh", (0, 0.004, 0), (0.3, 0.225), "drawing_school_car.png", pitch=-90)
prop(FURN, "Chalkboard1A", (12.4, 1.6, -11.387), [], collide=False, model="chalkboard")
for i in range(5):
    picture(MEM, f"KidsDrawing1A_{i}", ((9.0, 10.4, 13.6, 15.0, 16.3)[i], 1.8, -3.402), (0.4, 0.3),
            f"drawing_kids_1a_{i}.png", yaw=180)

# ================================================================================================
# Класс 2Б: ложное воспоминание (REALITY, стол учителя), настоящее — парта Лины у окна (MEMORY).
# ================================================================================================
area(".", "Class2BEnter", (21.5, 1.0, -4.2), (1.4, 2.0, 0.8), DLG_TRIGGER, {
    "dialogue": DLG_S["class_2b"], "played_flag": '&"sch_class_2b_entered"'})
for r_i in range(3):
    for c in range(2):
        if c == 0 and r_i == 0:
            continue  # место Лины: в REALITY пусто
        desk(FURN, f"Desk2B_{r_i}{c}", (19.5 + c * 3.4, 0, -9.3 + r_i * 1.6))
desk(REAL, "Desk2BFallen", (25.1, 0, -10.2), yaw=70)
mesh(REAL, "Desk2BDebris", (19.0, 0.05, -6.5), (0.7, 0.1, 0.5), M["debris"], yaw=30)
lina_desk = desk(MEM, "LinaDesk", (19.5, 0, -9.3))
mesh(MEM, "LinaPencilCase", (19.3, 0.76, -9.3), (0.22, 0.05, 0.08), SM["raincoat"])
S.node("DeskMemory", None, MEM, {"transform": tf((19.75, 1.0, -9.3)), "memory": MEM_DESK}, instance=FRAGMENT)
prop(FURN, "TeacherDesk2B", (21.5, 0, -5.0), [((0, 0.75, 0), (1.4, 0.05, 0.7), M["wood_dark"]),
                                              ((0, 0.37, 0.3), (1.3, 0.7, 0.05), M["wood_dark"])], model="teacher_desk")
S.node("FalseMemory", None, REAL, {"transform": tf((21.2, 1.05, -5.0)), "memory": MEM_FALSE}, instance=FRAGMENT)
mesh(REAL, "GreenBag", (22.3, 0.12, -4.4), (0.3, 0.24, 0.15), SM["green_bag"], yaw=20)
board2 = examinable(REAL, "Chalkboard2B", (21.5, 1.6, -11.387), [((0, 0, 0), (3.0, 1.1, 0.05), SM["chalkboard"])],
                    DLG_S["chalkboard"], "Прочитать надпись на доске", model="chalkboard")
label(REAL, "BoardText", (21.5, 1.65, -11.347), "Не забудьте забрать детей ДО 16:00", size=34, pixel=0.003,
      rgb=(0.9, 0.9, 0.85))
examinable(MEM, "Chalkboard2BMemory", (21.5, 1.6, -11.387), [((0, 0, 0), (3.0, 1.1, 0.05), SM["chalkboard"])],
           DLG_S["chalkboard_m"], "Прочитать надпись на доске", model="chalkboard")
label(MEM, "BoardTextMemory", (21.5, 1.65, -11.347), "Тема урока: МОЯ СЕМЬЯ", size=34, pixel=0.003,
      rgb=(0.95, 0.95, 0.9))
for i in range(6):
    picture(MEM, f"FamilyDrawing{i}", ((17.8, 19.2, 20.4, 22.6, 23.8, 25.2)[i], 1.8, -3.402), (0.44, 0.33),
            f"drawing_family_2b_{i}.png", yaw=180)

# ================================================================================================
# Старое крыло: «Someone Is Following You».
# ================================================================================================
S.node("Hollow", None, ".", {"transform": tf((48.5, 0, -1.7))}, instance=HOLLOW)
follow = S.node("FollowingEvent", "Node3D", ".", {
    "script": FOLLOWING, "hollow": 'NodePath("../Hollow")', "stages": 'NodePath("Stages")',
    "lights": "[" + ", ".join(f'NodePath("../{p}")' for p in F_LIGHTS) + "]",
    "start_dialogue": DLG_S["follow_start"], "final_dialogue": DLG_S["follow_final"],
    "after_dialogue": DLG_S["follow_after"]}, node_paths=["hollow", "stages", "lights"])
STAGES = S.node("Stages", "Node3D", follow)
for i, (center, size, spot) in enumerate([
        ((35.6, 1.0, -1.7), (1.6, 2.0, 3.0), (48.6, 0, -1.7)),
        ((48.5, 1.0, 1.0), (3.0, 2.0, 1.4), (48.5, 0, 9.8)),
        ((45.6, 1.0, 12.5), (1.4, 2.0, 3.0), (40.9, 0, 12.5)),
        ((38.5, 1.0, 15.0), (3.0, 2.0, 1.2), (38.5, 0, 17.4))]):
    st = S.node(f"Stage{i}", "Area3D", STAGES, {"transform": tf(center)})
    S.node("Shape", "CollisionShape3D", st, {"shape": box_shape(size)})
    sp = S.node("Spot", "Marker3D", st, {"transform": tf((spot[0] - center[0], -1.0, spot[2] - center[2]))})
    # Контровой свет за фигурой: силуэт читается на светлом пятне. Включает following_event.gd.
    back = [(1.4, 0), (0, 1.4), (-1.4, 0), (0, 1.4)][i]
    S.node("BackLight", "OmniLight3D", sp, {"transform": tf((back[0], 1.6, back[1])), "visible": "false",
                                            "light_color": color(0.75, 0.85, 1.0), "light_energy": "1.6",
                                            "omni_range": "4.5"})
mesh(REAL, "WingDebris1", (44, 0.05, -2.4), (0.6, 0.1, 0.4), M["debris"], yaw=15)
mesh(REAL, "WingDebris2", (49.3, 0.04, 5.0), (0.4, 0.08, 0.6), M["debris"], yaw=-25)
for i in range(4):
    prop(FURN, f"WingLocker{i}", (39.5 + i * 0.62, 0, -3.0), [((0, 0.9, 0), (0.6, 1.8, 0.4), SM["metal_green"])],
         model="locker")

# ================================================================================================
# Учительская: классный журнал (применение воспоминания) и стекло-замок архива (жертва).
# ================================================================================================
area(".", "TeacherRoomEnter", (38.5, 1.0, 22.9), (1.4, 2.0, 0.8), DLG_TRIGGER, {
    "dialogue": DLG_S["teacher_room"], "played_flag": '&"sch_teacher_room_entered"'})
prop(FURN, "TeacherTable", (36.6, 0, 26.0), [((0, 0.74, 0), (1.2, 0.04, 0.9), None)], yaw=90, model="kitchen_table")
for i, (x, z, yaw) in enumerate([(35.7, 25.6, -90), (37.5, 26.4, 90)]):
    prop(FURN, f"TeacherChair{i}", (x, 0, z), [((0, 0.235, 0), (0.42, 0.47, 0.42), None),
                                              ((0, 0.7, -0.19), (0.42, 0.46, 0.04), None)], yaw=yaw, model="chair")
prop(FURN, "TeacherShelf", (42.75, 0, 25.5), [((0, 0.95, 0), (0.9, 1.9, 0.4), None)], yaw=90, model="bookshelf")
prop(FURN, "TeacherWardrobe", (34.45, 0, 28.6), [((0, 1.0, 0), (0.8, 2.0, 1.4), None)], yaw=180,
     model="wardrobe_tall")
mesh(FURN, "TeacherCups", (36.9, 0.8, 25.7), (0.08, 0.1, 0.08), M["ceramic"])
register = S.node("ClassRegister", "StaticBody3D", ".", {
    "transform": tf((36.6, 0.79, 26.3), 15), "script": RECEPTACLE, "prompt": '"Открыть классный журнал"',
    "required_flags": 'Array[StringName]([&"school_trace_name_tag", &"school_trace_drawing"])',
    "accepted_memory_ids": 'Array[StringName]([&"memory_003"])',
    "false_memory_ids": 'Array[StringName]([&"memory_004"])', "solved_flag": '&"school_name_restored"',
    "missing_dialogue": DLG_S["register_missing"], "need_memory_dialogue": DLG_S["register_need"],
    "false_dialogue": DLG_S["register_false"], "solved_dialogue": DLG_S["register_solved"],
    "reread_dialogue": DLG_S["register_reread"]})
S.node("Collision", "CollisionShape3D", register, {"shape": box_shape((0.42, 0.08, 0.32))})
mesh(register, "Cover", (0, 0, 0), (0.4, 0.04, 0.3), M["fabric_blue"])
mesh(register, "Pages", (0, 0.025, 0), (0.38, 0.01, 0.28), M["paper"])
reg_name = flag_group(register, "NameRestored", "school_name_restored")
S.node("Name", "Label3D", reg_name, {"transform": tf((0, 0.032, 0.02), 0, -90), "pixel_size": "0.0018",
                                      "modulate": color(0.1, 0.15, 0.45), "text": '"Вейн Лина"', "font_size": "26"})
false_name = flag_group(register, "FalseName", "school_false_memory_seen")
S.node("Name", "Label3D", false_name, {"transform": tf((0, 0.033, -0.06), 0, -90), "pixel_size": "0.0018",
                                        "modulate": color(0.45, 0.1, 0.1), "text": '"Даниил К."', "font_size": "26"})

plate = S.node("ArchivePlate", "StaticBody3D", ".", {
    "transform": tf((39.75, 1.3, 29.93)), "script": SACRIFICE, "prompt": '"Коснуться стекла"',
    "title": '"Что ты готов забыть?"',
    "description": '"Стекло просит воспоминание. Выбранное исчезнет: я буду знать, что оно было, но не смогу вспомнить."',
    "required_cost": "1", "required_flag": '&"school_name_restored"', "solved_flag": '&"school_archive_open"',
    "door": 'NodePath("../Doors/ArchiveDoor")',
    "inactive_dialogue": DLG_S["plate_inactive"], "first_dialogue": DLG_S["plate_first"],
    "nothing_to_give_dialogue": DLG_S["plate_nothing"], "done_dialogue": DLG_S["plate_done"],
    "after_dialogue": DLG_S["plate_after"]}, node_paths=["door"])
S.node("Collision", "CollisionShape3D", plate, {"shape": box_shape((0.5, 0.6, 0.08))})
mesh(plate, "Frame", (0, 0, 0), (0.5, 0.6, 0.04), M["metal"])
mesh(plate, "Glass", (0, 0, -0.025), (0.42, 0.52, 0.01), SM["glass_glow_r"])
S.node("Glow", "OmniLight3D", plate, {"transform": tf((0, 0, -0.3)), "light_color": color(0.4, 0.6, 0.9),
                                      "light_energy": "0.5", "omni_range": "2.0"})

# ================================================================================================
# Архив: записка Анны (memory_005), дверь во двор, финал.
# ================================================================================================
for i in range(3):
    examinable(FURN, f"ArchiveShelf{i}", (34.45, 0, 31.2 + i * 1.6), [((0, 1.0, 0), (0.6, 2.0, 1.4), M["metal"])],
               DLG_S["archive_shelves"], "Осмотреть папки", model="archive_shelf")
prop(FURN, "ArchiveDesk", (39.5, 0, 34.8), [((0, 0.74, 0), (1.2, 0.04, 0.9), None)], model="kitchen_table")
S.node("AnnaNote", None, ".", {"transform": tf((39.5, 1.05, 34.8)), "memory": MEM_ANNA}, instance=FRAGMENT)

# ================================================================================================
# Декорации Poly Haven (CC0): следы обычного школьного дня. pos — точка, где стоит низ предмета.
# ================================================================================================
TD_TOP = 0.7725   # верх учительского стола
KT_TOP = 0.76     # верх кухонного стола (учительская, архив)
RC_TOP = 1.14     # верх стойки вахты
# Холл: вахта, забытые вещи, пожарная сигнализация, цветок.
deco(FURN, "ReceptionStapler", "vintage_stapler", (8.25, RC_TOP, 3.1), yaw=-30)
deco(FURN, "ReceptionBinder", "binder_notebook/closed", (7.6, RC_TOP, 2.95), yaw=88)
deco(FURN, "LobbyFireAlarm", "fire_alarm", (10.0, 1.45, 7.5), yaw=-90)
deco(FURN, "LobbyPlant", "pachira_aquatica_01/b", (9.45, 0, 9.4), scale=1.7, collide=(0.6, 1.2, 0.6))
deco(MEM, "LostBasket", "wicker_basket_01", (1.75, 0, 8.7), yaw=15)
deco(MEM, "LobbyBall", "football/inflated", (1.8, 0, 8.7))
deco(REAL, "LobbyBallOld", "football/deflated", (3.6, 0, 8.1), yaw=40)
# Класс 1А: яблоко «для учительницы» (MEMORY), разбросанные листы (REALITY), сдутый мяч в углу.
deco(MEM, "Desk1AApple", "food_apple_01", (13.85, 0.74, -7.8))
deco(MEM, "Desk1APad", "office_notepads/yellowpad", (10.3, 0.74, -6.15), yaw=8)
deco(REAL, "Desk1APapers", "office_notepads/a4stack", (10.8, 0.74, -9.3), yaw=-25)
deco(REAL, "Class1ABall", "football/deflated", (16.3, 0, -10.8), yaw=-60)
# Класс 2Б: учительский стол.
deco(MEM, "TeacherBooks2B", "book_encyclopedia_set_01/row", (21.9, TD_TOP, -4.72))
deco(MEM, "TeacherApple2B", "food_apple_01", (21.62, TD_TOP, -5.18))
deco(FURN, "TeacherBinder2B", "binder_notebook/open", (22.0, TD_TOP, -5.15), yaw=-10)
deco(REAL, "TeacherPapers2B", "office_notepads/a4stack", (20.75, TD_TOP, -5.15), yaw=20)
# Учительская: чайник, папка, цветок.
deco(FURN, "TeacherKettle", "vintage_electric_kettle", (36.4, KT_TOP, 25.65), yaw=-30, scale=0.85)
deco(FURN, "TeacherClipboard", "clipboard", (36.86, KT_TOP, 25.95), yaw=90)
deco(FURN, "TeacherPlant", "pachira_aquatica_01/b", (42.45, 0, 22.8), scale=1.5, collide=(0.6, 1.1, 0.6))
deco(FURN, "TeacherFireAlarm", "fire_alarm", (34.0, 1.45, 23.6), yaw=90)
prop(FURN, "TeacherSofa", (42.5, 0, 28.0), [((0, 0.42, 0), (2.2, 0.84, 0.9), None)], yaw=90, model="sofa")
prop(FURN, "TeacherCoffeeTable", (41.2, 0, 28.0), [((0, 0.22, 0), (1.2, 0.45, 0.7), None)], yaw=90,
     model="coffee_table")
deco(FURN, "CoffeeTableBinder", "binder_notebook/open", (41.25, 0.445, 27.8), yaw=100)
deco(MEM, "CoffeeTableApple", "food_apple_01", (41.1, 0.445, 28.35))
prop(FURN, "TeacherBookshelf2", (34.2, 0, 25.2), [((0, 0.95, 0), (0.9, 1.9, 0.4), None)], yaw=-90, model="bookshelf")
deco(FURN, "TeacherWallClock", "wall_clock", (41.6, 2.05, 22.2))
# Архив: настольная лампа, папки, ящики и коробки.
deco(FURN, "ArchiveLamp", "desk_lamp_arm_01", (39.0, KT_TOP, 35.0), yaw=160)
deco(FURN, "ArchiveBinder", "binder_notebook/closed", (40.0, KT_TOP, 34.6), yaw=-80)
deco(FURN, "ArchiveBooks", "book_encyclopedia_set_01/row2", (39.85, KT_TOP, 35.2), yaw=180)
deco(FURN, "ArchiveCrate1", "plastic_crate_01", (35.4, 0, 35.45), collide=(0.3, 0.26, 0.41))
deco(FURN, "ArchiveCrate2", "plastic_crate_01", (35.4, 0.264, 35.45), yaw=12)
deco(FURN, "ArchiveBox", "cardboard_box_01", (41.0, 0, 30.75), yaw=20, collide=(0.4, 0.34, 0.5))
deco(FURN, "ArchiveBox2", "cardboard_box_01", (35.5, 0, 30.75), yaw=-15, collide=(0.4, 0.34, 0.5))
deco(FURN, "ArchiveBox3", "cardboard_box_01", (35.5, 0.342, 30.78), yaw=5)
for i, z in enumerate((31.3, 35.2)):
    examinable(FURN, f"ArchiveShelfE{i}", (42.65, 0, z), [((0, 1.0, 0), (0.6, 2.0, 1.4), M["metal"])],
               DLG_S["archive_shelves"], "Осмотреть папки", yaw=180, model="archive_shelf")
prop(FURN, "ArchiveChair", (39.5, 0, 34.05), [((0, 0.235, 0), (0.42, 0.47, 0.42), None)], model="chair")
# Плакаты (tools/generate_school_posters.py): в MEMORY свежие, в REALITY выцветшие, с отклеившимся углом.
POSTERS = [("PosterBells", (7.0, 1.55, -3.19), (0.45, 0.6), "bells", 0),
           ("PosterNews", (16.7, 1.55, -3.19), (1.0, 0.64), "news", 0),
           ("PosterRules", (27.0, 1.55, -3.19), (0.45, 0.6), "rules", 0),
           ("PosterRulesSouth", (9.0, 1.55, -0.21), (0.45, 0.6), "rules", 180),
           ("PosterBellsSouth", (26.0, 1.55, -0.21), (0.45, 0.6), "bells", 180)]
for name, pos, size, img, yaw in POSTERS:
    picture(MEM, name, pos, size, f"poster_{img}.png", yaw=yaw)
    picture(REAL, name + "Old", pos, size, f"poster_{img}_old.png", yaw=yaw)
# Стоячая доска у входа: «Добро пожаловать!» мелом.
WELCOME = deco(FURN, "WelcomeBoard", "standing_chalkboard_01", (7.3, 0, 8.6), yaw=200, collide=(0.92, 1.5, 0.76))
# Надпись — дочерний узел доски: в 6 мм перед её передней наклонной стороной (наклон 12°).
for grp, img in ((reality_group(WELCOME, "TextMemory", MEMORY), "poster_welcome.png"),
                 (reality_group(WELCOME, "TextReality", REALITY), "poster_welcome_old.png")):
    picture(grp, "Text", (0.014, 0.88, 0.187), (0.66, 0.5), img, pitch=-12.0)

# Ковёр в учительской: под журнальным столиком у дивана.
picture(MEM, "TeacherRug", (41.0, 0.006, 28.0), (2.0, 2.8), "rug_teacher.png", pitch=-90)
picture(REAL, "TeacherRugOld", (41.0, 0.006, 28.0), (2.0, 2.8), "rug_teacher_old.png", pitch=-90)

# Старое крыло: батареи, скамейки, шкафчики, цветы вдоль стен (проход не уже 2.4 м — там идёт погоня).
for i, (x, z, yaw) in enumerate([(36.5, -3.2, 0), (45.5, -3.2, 0), (47.0, 3.5, 90), (50.0, 8.0, -90),
                                 (42.5, 11.0, 0), (40.0, 19.5, -90)]):
    prop(FURN, f"WingRadiator{i}", (x, 0, z), [], yaw=yaw, collide=False, model="radiator")
for i, (x, z, yaw) in enumerate([(43.6, -0.42, 90), (49.58, 4.0, 0), (43.2, 13.58, 90)]):
    prop(FURN, f"WingBench{i}", (x, 0, z), [((0, 0.42, 0), (0.35, 0.05, 4.0), None)], yaw=yaw, model="school_bench")
for i in range(4):
    prop(FURN, f"WingLockerF4_{i}", (37.2, 0, 15.0 + i * 0.62), [((0, 0.9, 0), (0.6, 1.8, 0.4), None)], yaw=90,
         model="locker")
for i, (x, z) in enumerate([(49.45, -2.65), (49.45, 13.45), (37.55, 13.45), (37.55, 21.55)]):
    deco(FURN, f"WingPlant{i}", "pachira_aquatica_01/b", (x, 0, z), scale=1.5, collide=(0.55, 1.1, 0.55))
for i, (pos, img, yaw) in enumerate([((41.0, 1.55, -3.19), "rules", 0), ((49.99, 1.55, 11.5), "bells", -90),
                                     ((44.0, 1.55, 11.01), "news", 0)]):
    size = (1.0, 0.64) if img == "news" else (0.45, 0.6)
    picture(MEM, f"WingPoster{i}", pos, size, f"poster_{img}.png", yaw=yaw)
    picture(REAL, f"WingPosterOld{i}", pos, size, f"poster_{img}_old.png", yaw=yaw)

# Старое крыло (REALITY): брошенная метла и мусор.
deco(REAL, "WingBroom", "plastic_broom", (33.5, 0, -0.55), yaw=200)
deco(REAL, "WingTrash", "trashbag", (49.45, 0, 10.6), yaw=30, collide=(0.5, 0.5, 0.5))

exit_area = S.node("ExitTrigger", "Area3D", ".", {"transform": tf((59.6, 1.0, 33.0)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", exit_area, {"shape": box_shape((2.0, 2.0, 3.0))})
yard_area = S.node("YardTrigger", "Area3D", ".", {"transform": tf((45.0, 1.0, 33.0)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", yard_area, {"shape": box_shape((2.4, 2.0, 4.0))})
S.nodes.append('[connection signal="body_entered" from="YardTrigger" to="." method="_on_yard_trigger_body_entered"]')
S.nodes.append('[connection signal="body_entered" from="ExitTrigger" to="." '
               'method="_on_exit_trigger_body_entered"]')
S.nodes.append('[connection signal="false_memory_applied" from="ClassRegister" to="." method="on_false_memory"]')

# Свойства корня (ссылаются на узлы выше).
i_root = S.nodes.index(ROOT_PROPS)
S.nodes[i_root] += "\n" + "\n".join([
    'wing_door = NodePath("Doors/WingDoor")', 'exit_door = NodePath("Doors/ExitDoor")',
    'music_point = NodePath("MusicPoint")',
    f'distortion_lights = [NodePath("{TEACHER_L}"), NodePath("{C2B}"), NodePath("{LOBBY_L}")]',
    f'arrival_dialogue = {DLG_S["arrival"]}', f'traces_found_dialogue = {DLG_S["traces"]}',
    f'wing_open_dialogue = {DLG_S["wing_open"]}', f'distortion_dialogue = {DLG_S["distortion"]}',
    f'name_restored_dialogue = {DLG_S["name_restored"]}', f'exit_open_dialogue = {DLG_S["exit_open"]}',
    f'final_default_dialogue = {DLG_S["final_default"]}', f'final_music_box_dialogue = {DLG_S["final_music"]}',
    f'final_drawing_dialogue = {DLG_S["final_drawing"]}',
])

S.write(OUT)
print(f"written {OUT}: {len(S.ext)} ext, {len(S.subs)} sub, {len(S.nodes)} nodes")
