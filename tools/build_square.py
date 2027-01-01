#!/usr/bin/env python3
"""Собирает уровень «Центральная площадь»: scenes/levels/square.tscn,
его диалоги (resources/dialogues/square/) и воспоминания (resources/memories/).

Одноразовый генератор; общие функции — в tools/level_kit.py, модели — tools/blender/build_square_props.py,
надписи и окна — tools/generate_square_textures.py.
ВНИМАНИЕ: после ручных правок сцены в редакторе Godot этот скрипт не перезапускать —
он перезапишет файлы целиком.

Планировка (X — восток, Z — юг):
  Улица от школы (старт)          x -5..5,   z 22..36
  Площадь                         x -22..22, z -22..22, фонтан в (0, 2)
  Ратуша с часовой башней         северная сторона, фасад z = -22, двери в x = 0
  Кафе «Ласточка»                 восточная сторона, вход z = -4, зал x 22..30, z -10..2
  Киоск                           (-14, -6), фасадом на восток
  Трамвай на рельсах              (-10, 14), остановка (-1, 16.6)
"""
import math
import os
import random

from level_kit import *  # noqa: F401,F403

OUT = os.path.join(ROOT, "scenes", "levels", "square.tscn")
LEVEL = SCR("levels/square.gd")
RECEPTACLE = SCR("memory/memory_receptacle.gd")
FLAG_ACTION = SCR("interactables/flag_action.gd")
CLOCK = SCR("puzzles/clock_mechanism.gd")
CARETAKER = SCR("npc/caretaker.gd")
CROWD = SCR("horror/empty_crowd_event.gd")
RAIN = SCR("fx/rain_follow.gd")
FLICKER = SCR("fx/light_flicker.gd")

RNG = random.Random(317)
E, L, C = "Элиас", "Лина", "Смотритель"


def D(dialogue_id, *lines):
    return write_dialogue("square", dialogue_id, list(lines))


def tweak(name, **props):
    """Дописывает/заменяет свойства уже записанного материала assets/materials/<name>.tres."""
    path = os.path.join(MAT_DIR, f"{name}.tres")
    lines = open(path, encoding="utf-8").read().rstrip("\n").split("\n")
    for k, v in props.items():
        lines = [ln for ln in lines if not ln.startswith(f"{k} = ")]
        lines.append(f"{k} = {v}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def scaled(pos, s, yaw=0.0):
    """Transform3D с равномерным масштабом."""
    cy, sy = math.cos(math.radians(yaw)) * s, math.sin(math.radians(yaw)) * s
    vals = [cy, 0, sy, 0, s, 0, -sy, 0, cy] + list(pos)
    return "Transform3D(" + ", ".join(f(v) for v in vals) + ")"


# ================================================================================================
# Материалы (общие файлы: их используют и модели из Blender)
# ================================================================================================
SQ = {
    # Модели площади (имена совпадают с материалами в tools/blender/build_square_props.py).
    "cast_iron": mat("cast_iron", (0.07, 0.075, 0.08), 0.45, metal=0.7),
    "lamp_glass": mat("lamp_glass", (1.0, 0.85, 0.6), 0.2, emission=(1.0, 0.78, 0.48), energy=3.0),
    "bench_wood": mat("bench_wood", (0.62, 0.5, 0.38), texture="oak_veneer_01"),
    "stone_granite": mat("stone_granite", (0.62, 0.62, 0.62), texture="granite_tile"),
    "stone_dark": mat("stone_dark", (0.32, 0.32, 0.33), texture="granite_tile"),
    "tram_paint": mat("tram_paint", (0.52, 0.11, 0.09), 0.45, metal=0.15),
    "tram_trim": mat("tram_trim", (0.82, 0.77, 0.62), 0.5),
    "glass_dark": mat("glass_dark", (0.04, 0.05, 0.07, 0.5), 0.08, metal=0.4),
    "kiosk_paint": mat("kiosk_paint", (0.55, 0.75, 0.6), texture="green_metal_rust"),
    "charred": mat("charred", (0.05, 0.045, 0.04), 1.0),
    "fire_frozen": mat("fire_frozen", (1.0, 0.5, 0.15), 0.4, emission=(1.0, 0.42, 0.08), energy=3.0),
    "crowd_grey": mat("crowd_grey", (0.36, 0.37, 0.4), 0.9, emission=(0.06, 0.065, 0.08), energy=0.4),
    "coat_dark": mat("coat_dark", (0.12, 0.12, 0.13), texture="caban"),
    "skin_pale": mat("skin_pale", (0.72, 0.68, 0.64), 0.7),
    "bark": mat("bark", (0.7, 0.62, 0.55), 1.0, texture="bark_brown_02"),
    "awning": mat("awning", (0.62, 0.18, 0.14), texture="rough_linen"),
    "window_frame": mat("window_frame", (0.8, 0.78, 0.72), 0.5),
    "zinc": mat("zinc", (0.5, 0.52, 0.55), 0.4, metal=0.6, detail="metal_wear"),
    "roof_metal": mat("roof_metal", (0.45, 0.47, 0.5), texture="rusty_metal_02"),
    # Только сцена.
    "cobble_r": mat("cobble_r", (0.42, 0.45, 0.52), texture="cobblestone_pavement"),
    "cobble_m": mat("cobble_m", (1.0, 0.9, 0.76), texture="cobblestone_pavement"),
    "paving_r": mat("paving_r", (0.45, 0.47, 0.52), texture="patterned_paving"),
    "paving_m": mat("paving_m", (1.0, 0.92, 0.8), texture="patterned_paving"),
    "asphalt_r": mat("asphalt_r", (0.4, 0.42, 0.46), texture="asphalt_02"),
    "asphalt_m": mat("asphalt_m", (0.85, 0.8, 0.72), texture="asphalt_02"),
    "hall_r": mat("hall_r", (0.5, 0.52, 0.56), texture="granite_tile"),
    "hall_m": mat("hall_m", (1.0, 0.94, 0.84), texture="granite_tile"),
    "cafe_floor_r": mat("cafe_floor_r", (0.42, 0.42, 0.44), texture="granite_tile"),
    "cafe_floor_m": mat("cafe_floor_m", (0.95, 0.85, 0.72), texture="granite_tile"),
    "rail": mat("rail", (0.35, 0.34, 0.33), 0.3, metal=0.8, detail="metal_wear"),
    "ice": mat("ice", (0.55, 0.68, 0.78), 0.08, metal=0.2, emission=(0.12, 0.18, 0.24), energy=0.5),
    "water": mat("water", (0.1, 0.2, 0.24), 0.04, metal=0.4),
    "puddle": mat("puddle", (0.07, 0.08, 0.1), 0.04, metal=0.35),
    "door_wood": mat("door_wood", (0.45, 0.35, 0.28), texture="american_walnut_veneer"),
    "void": mat("square_void", (0.0, 0.0, 0.0), 1.0, unshaded=True),
    "hall_glow": mat("hall_glow", (0.4, 0.3, 0.2), 1.0, emission=(1.0, 0.7, 0.4), energy=0.8),
    "fog": mat("square_fog", (0.4, 0.45, 0.52), 1.0, emission=(0.18, 0.2, 0.24), energy=0.6),
    "bulb": mat("garland_bulb", (1.0, 0.85, 0.5), 0.3, emission=(1.0, 0.75, 0.4), energy=4.0),
    "wire": mat("garland_wire", (0.05, 0.05, 0.05), 0.6),
    "gears": mat("clock_gears", (0.55, 0.42, 0.25), 0.35, metal=0.85),
}
# Мокрая брусчатка и асфальт блестят (roughness — множитель для карты шероховатости).
for n in ("cobble_r", "paving_r", "asphalt_r"):
    tweak(n, roughness="0.45")
tweak("glass_dark", transparency="1")
tweak("ice", transparency="1", albedo_color=color(0.55, 0.68, 0.78, 0.85))

# Фасады: (оттенок REALITY, оттенок MEMORY, текстура).
FACADES = [
    ((0.5, 0.48, 0.46), (1.0, 0.86, 0.7), "painted_plaster_wall"),
    ((0.42, 0.46, 0.5), (0.85, 0.9, 1.0), "painted_plaster_wall"),
    ((0.55, 0.5, 0.42), (1.0, 0.9, 0.62), "painted_plaster_wall"),
    ((0.45, 0.42, 0.42), (0.95, 0.8, 0.75), "plaster_brick_01"),
    ((0.42, 0.4, 0.4), (0.9, 0.75, 0.66), "dark_brick_wall"),
    ((0.48, 0.5, 0.46), (0.9, 0.96, 0.82), "painted_plaster_wall"),
]
FACADE_R = [(mat(f"facade{i}_r", r, texture=t), mat(f"facade{i}_m", m, texture=t))
            for i, (r, m, t) in enumerate(FACADES)]
HALL_R = (SQ["hall_r"], SQ["hall_m"])
TRIM_R = (mat("facade_trim_r", (0.48, 0.48, 0.5), texture="granite_tile"),
          mat("facade_trim_m", (0.95, 0.92, 0.85), texture="granite_tile"))

# ================================================================================================
# Текст: воспоминания и диалоги
# ================================================================================================
MEM_TRAM = write_memory(
    "memory_006_last_tram", "memory_006", "Последний трамвай",
    "Остановка, дождь, зелёный рюкзак тянет плечи. Мама сказала: «Садись на четырёхчасовой, я встречу». "
    "Трамвай пришёл пустой. Это не моё воспоминание.", "fear", "Daniel Cross", ["square", "borrowed"], 0,
    ["square_borrowed_memory"])
MEM_COIN = write_memory(
    "memory_007_fountain_coin", "memory_007", "Монетка в фонтане",
    "Лина бросает в фонтан монетку и загадывает вслух: «Чтобы папа никогда-никогда не опаздывал». "
    "Я смеюсь и говорю, что желания нельзя говорить вслух — иначе не сбудутся.", "guilt", "Элиас Вейн",
    ["square", "lina"], 1)

DLG_Q = {
    "arrival": D("sq_arrival",
                 (E, "Двор школы вывел меня на площадь. Днём здесь были голуби, трамваи, музыка из кафе."),
                 (E, "Сейчас — ни души. И часы на ратуше... без стрелок."),
                 (E, "Но я знаю, что они показывали. Три семнадцать.")),
    "street_plate": D("sq_street_plate", (E, "«Площадь Памяти». Раньше она называлась иначе. Я не помню как.")),
    "cafe_enter": D("sq_cafe_enter", (E, "Кафе «Ласточка». Мы с Линой брали здесь какао после школы."),
                    (E, "Она всегда просила с пенкой. И всегда съедала мою.")),
    "cafe_counter": D("sq_cafe_counter", (E, "Чашки так и стоят на стойке. Две. Одна с отбитой ручкой.")),
    "bucket": D("sq_bucket", (E, "Ведро уборщицы. В настоящем оно пустое и сухое, но держится крепко.")),
    "kiosk_burnt": D("sq_kiosk_burnt", (E, "Сгоревший киоск. Я покупал здесь Лине журналы с наклейками."),
                     (E, "Когда он сгорел? Я не помню пожара.")),
    "kiosk_missing": D("sq_kiosk_missing", (E, "Огонь застыл, но жар настоящий. Ближе не подойти."),
                       (E, "За пламенем, на прилавке, что-то блестит.")),
    "kiosk_done": D("sq_kiosk_done", (E, "Пламя шипит и гаснет — медленно, будто нехотя.")),
    "kiosk_after": D("sq_kiosk_after", (E, "От огня остался только запах гари.")),
    "minute_hand": D("sq_minute_hand", (E, "Минутная стрелка. Кованая, тяжёлая и ещё тёплая от огня.")),
    "fountain_ice": D("sq_fountain_ice", (E, "Лёд. Ни трещинки. Фонтан замёрз вместе со временем.")),
    "fountain_missing": D("sq_fountain_missing", (E, "В воспоминании вода живая. Было бы во что её набрать...")),
    "fountain_done": D("sq_fountain_done", (E, "Полное ведро. Вода тёплая, как в тот вечер.")),
    "fountain_after": D("sq_fountain_after", (E, "Вода в фонтане шепчет. Или мне кажется.")),
    "timetable": D("sq_timetable", (E, "Расписание. Последний рейс — шестнадцать ноль-ноль."),
                   (E, "Кто-то обвёл это время. Дважды.")),
    "ad_column": D("sq_ad_column", (E, "Афиши: цирк, концерт... и объявление о пропавшем мальчике."),
                   (E, "«Даниил Кросс, девять лет. Был одет в синюю куртку, с зелёным рюкзаком».")),
    "boy": D("sq_boy", (E, "Мальчик с зелёным рюкзаком. Остальные застыли, а он — ждёт."),
             (E, "Его трамвай так и не пришёл.")),
    "tram_need": D("sq_tram_need", (E, "Двери не поддаются. Этот трамвай ждёт кого-то другого.")),
    "tram_solved": D("sq_tram_solved", (E, "Воспоминание мальчика подошло, как ключ. Это неправильно..."),
                     (E, "Но двери открылись.")),
    "tram_reread": D("sq_tram_reread", (E, "Двери открыты. Трамвай никуда не поедет.")),
    "tram_open": D("sq_tram_open", (E, "Внутри пахнет мокрыми куртками и школьными тетрадями."),
                   (E, "Будто трамвай только что остановился.")),
    "hour_hand": D("sq_hour_hand", (E, "Часовая стрелка. На ней мелом: «Д. К.». Он вёз её с собой?")),
    "clock_none": D("sq_clock_none", (E, "Часовой механизм цел, но стрелок нет. Без них часы ничего не скажут.")),
    "clock_one": D("sq_clock_one", (E, "Одна стрелка есть. Нужна вторая.")),
    "clock_installed": D("sq_clock_installed", (E, "Стрелки на месте. Три семнадцать, как я и думал."),
                         (E, "Механизм поддаётся только назад.")),
    "clock_wrong": D("sq_clock_wrong", (E, "Колокол пробил... не то время. Я опоздал не на это.")),
    "clock_solved": D("sq_clock_solved", (E, "Четыре. Последний трамвай. «Папа приедет в четыре»."),
                      (L, "Ты обещал.")),
    "clock_after": D("sq_clock_after", (E, "Часы идут. Впервые за всё это время.")),
    "hall_closed": D("sq_hall_closed", (E, "Заперто. Пока часы стоят, ратуша не откроется."),
                     (E, "Не знаю, откуда я это знаю.")),
    "hall_open": D("sq_hall_open", (E, "Двери ратуши... открылись.")),
    "clock_face": D("sq_clock_face", (E, "Циферблат без стрелок. Как лицо без глаз.")),
    "crowd_first": D("sq_crowd_first", (E, "Откуда здесь столько людей? Все смотрят на башню."),
                     (E, "Ждут, когда пойдут часы.")),
    "crowd_final": D("sq_crowd_final", (L, "Пап... они смотрят на тебя."),
                     ("", "(Свет фонарей дрожит. Фигура среди толпы исчезает.)")),
    "crowd_after": D("sq_crowd_after", (E, "Ушло. Люди снова смотрят на часы. Будто ничего и не было.")),
    "final": D("sq_final", (E, "Ратуша. Внутри — городской архив. Все, кого здесь забыли."),
               (L, "Пап, не ходи туда один."),
               (E, "Я не один, Лина. Ты же со мной.")),
    "bench": D("sq_bench", (E, "Здесь мы ели мороженое, хотя был ноябрь. Лина говорила, что так вкуснее.")),
    "window": D("sq_window", (E, "В окне кто-то стоит. Не двигается. Просто смотрит.")),
    # Смотритель (станции 0..3).
    "c0_greet": D("sq_c0_greet", (C, "Ты пришёл раньше, чем я думал. Обычно сюда приходят поздно."),
                  (E, "Кто вы?"),
                  (C, "Тот, кто присматривает за часами. Их остановили, когда ты забыл, сколько было времени."),
                  (C, "Стрелки разбросаны. Одна там, где огонь не гаснет. Другая уехала с чужим человеком.")),
    "c0_talk": D("sq_c0_talk", (C, "Огонь боится воды. Вода в этом городе замёрзла... но не в каждом его сне."),
                 (C, "А чужие воспоминания открывают чужие двери.")),
    "c1_greet": D("sq_c1_greet", (C, "Минутная. Самая беспокойная из двух."),
                  (C, "Часовая уехала на последнем трамвае. Мальчик, который на нём ехал, помнит дорогу лучше тебя.")),
    "c1_talk": D("sq_c1_talk", (C, "Посмотри на остановку, когда город вспомнит её такой, как тогда.")),
    "c2_greet": D("sq_c2_greet", (C, "Обе стрелки у тебя. Теперь вопрос не где, а когда."),
                  (C, "Во сколько ты должен был прийти, Элиас?")),
    "c2_talk": D("sq_c2_talk", (C, "Отведи время назад. Туда, где ты ещё мог успеть.")),
    "c3_greet": D("sq_c3_greet", (C, "Четыре часа. Ты помнишь."),
                  (C, "Дальше — архив. Там лежит то, что ты спрятал от себя. Не всё оттуда стоит выносить.")),
    "c3_talk": D("sq_c3_talk", (C, "Иди. Я буду здесь, пока часы идут.")),
}

# ================================================================================================
# Корень уровня, окружение, звук
# ================================================================================================
S.node("Square", "Node3D", None, {"script": LEVEL}, node_paths=["bell_point", "door_point"])
ROOT_PROPS = S.nodes[-1]

sky_r = S.sub("ProceduralSkyMaterial", {
    "sky_top_color": color(0.02, 0.026, 0.045), "sky_horizon_color": color(0.1, 0.11, 0.15),
    "ground_bottom_color": color(0.01, 0.01, 0.015), "ground_horizon_color": color(0.1, 0.11, 0.15),
    "sun_angle_max": "1.0", "sky_energy_multiplier": "1.0"})
sky_m = S.sub("ProceduralSkyMaterial", {
    "sky_top_color": color(0.25, 0.3, 0.48), "sky_horizon_color": color(0.95, 0.55, 0.32),
    "ground_bottom_color": color(0.2, 0.14, 0.12), "ground_horizon_color": color(0.95, 0.55, 0.32),
    "sun_angle_max": "1.0", "sky_energy_multiplier": "1.0"})
env_r = S.sub("Environment", {
    "background_mode": "2", "sky": S.sub("Sky", {"sky_material": sky_r}),
    "ambient_light_source": "2", "ambient_light_color": color(0.26, 0.31, 0.42), "ambient_light_energy": "0.65",
    "tonemap_mode": "2", "glow_enabled": "true", "glow_intensity": "0.6", "glow_bloom": "0.05",
    "fog_enabled": "true", "fog_light_color": color(0.08, 0.09, 0.12), "fog_density": "0.032",
    "fog_sky_affect": "0.6"})
env_m = S.sub("Environment", {
    "background_mode": "2", "sky": S.sub("Sky", {"sky_material": sky_m}),
    "ambient_light_source": "2", "ambient_light_color": color(0.7, 0.55, 0.45), "ambient_light_energy": "0.5",
    "tonemap_mode": "2", "glow_enabled": "true", "glow_intensity": "0.5", "glow_bloom": "0.05",
    "fog_enabled": "true", "fog_light_color": color(0.6, 0.45, 0.35), "fog_density": "0.012",
    "fog_sky_affect": "0.4"})
S.node("WorldEnvironment", "WorldEnvironment", ".", {
    "environment": env_r, "script": R_ENV, "reality_environment": env_r, "memory_environment": env_m})
S.node("Ambience", "Node", ".", {
    "script": R_AMB, "reality_stream": SND("ambience/ambience_square_night.ogg"),
    "memory_stream": SND("ambience/ambience_square_memory.ogg"), "volume_db": "-5.0"})

# Луна (REALITY) / закатное солнце (MEMORY).
S.node("Moon", "DirectionalLight3D", ".", {
    "transform": tf((0, 30, 0), 35, -38), "light_color": color(0.55, 0.65, 0.9), "light_energy": "0.45",
    "shadow_enabled": "true", "directional_shadow_max_distance": "45.0", "shadow_blur": "2.0",
    "script": R_LIGHT, "reality_color": color(0.55, 0.65, 0.9), "reality_energy": "0.45",
    "memory_color": color(1.0, 0.62, 0.38), "memory_energy": "0.75"})

REAL = reality_group(".", "RealityOnly", REALITY)
MEM = reality_group(".", "MemoryOnly", MEMORY)
STATIC = S.node("Static", "Node3D")
PROPS = S.node("Props", "Node3D")

# ================================================================================================
# Земля: брусчатка плиткой 5.5 м (у Compatibility не больше 8 источников света на объект),
# одна общая коллизия.
# ================================================================================================
GROUND = S.node("Ground", "Node3D", STATIC)
COBBLE_R = (SQ["cobble_r"], SQ["cobble_m"])


def ground_tiles(name, x0, x1, z0, z1, reality, tile=5.5, y=-0.05):
    nx, nz = max(1, round((x1 - x0) / tile)), max(1, round((z1 - z0) / tile))
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            mesh(GROUND, f"{name}{i}_{j}", (x0 + (i + 0.5) * w, y, z0 + (j + 0.5) * d), (w, 0.1, d),
                 reality[0], reality=reality)
    body = S.node(f"{name}Body", "StaticBody3D", GROUND, {"transform": tf(((x0 + x1) / 2, y, (z0 + z1) / 2)),
                                                          "metadata/surface": '&"stone"'})
    S.node("Collision", "CollisionShape3D", body, {"shape": box_shape((x1 - x0, 0.1, z1 - z0))})


ground_tiles("Plaza", -22, 22, -22, 22, COBBLE_R)
ground_tiles("Street", -5, 5, 22, 44, (SQ["asphalt_r"], SQ["asphalt_m"]), tile=5.0)
ground_tiles("Steps", -14, 14, -22, -19.4, (SQ["paving_r"], SQ["paving_m"]), tile=4.7, y=-0.04)
# Тротуары вдоль домов (чуть выше брусчатки).
for name, c, s in (("WalkW", (-20.9, -0.02, 0), (2.2, 0.1, 44)), ("WalkE", (20.9, -0.02, 0), (2.2, 0.1, 44)),
                   ("WalkSW", (-13.5, -0.02, 20.9), (17, 0.1, 2.2)), ("WalkSE", (13.5, -0.02, 20.9), (17, 0.1, 2.2))):
    n_seg = max(1, round(max(s[0], s[2]) / 6))
    for k in range(n_seg):
        if s[2] > s[0]:
            seg = (s[0], s[1], s[2] / n_seg)
            pos = (c[0], c[1], c[2] - s[2] / 2 + (k + 0.5) * seg[2])
        else:
            seg = (s[0] / n_seg, s[1], s[2])
            pos = (c[0] - s[0] / 2 + (k + 0.5) * seg[0], c[1], c[2])
        mesh(GROUND, f"{name}{k}", pos, seg, SQ["paving_r"], reality=(SQ["paving_r"], SQ["paving_m"]))

# Рельсы вдоль z = 14 и лужи (только в настоящем: после дождя).
for k, z in enumerate((13.28, 14.72)):
    for seg in range(4):
        mesh(GROUND, f"Rail{k}_{seg}", (-22 + 5.5 + seg * 11, 0.03, z), (11, 0.06, 0.08), SQ["rail"])
for i, (x, z, r) in enumerate([(-6, 24, 1.2), (3, 29, 1.6), (-9, 8, 1.4), (8, -3, 1.0), (13, 9, 1.7),
                               (-3, -12, 1.3), (-16, 15, 1.1), (16, -16, 1.5), (5, -17, 0.9), (-12, -16, 1.2)]):
    S.node(f"Puddle{i}", "MeshInstance3D", REAL, {
        "transform": scaled((x, 0.006, z), 1.0, RNG.uniform(0, 180)),
        "mesh": S.sub("CylinderMesh", {"material": SQ["puddle"], "top_radius": f(r), "bottom_radius": f(r * 0.85),
                                       "height": "0.006", "radial_segments": "20"}, key=("puddle", r))})

# ================================================================================================
# Фасады домов: стены с окнами (модель окна, тёмное «нутро» и светящиеся окна по реальности).
# ================================================================================================
FACADE_NODE = S.node("Facades", "Node3D", STATIC)
WIN_DARK = S.sub("QuadMesh", {"material": SQ["void"], "size": "Vector2(1.08, 1.68)"}, key="win_dark")
_win_n = [0]
YAW = {"N": 0.0, "S": 180.0, "W": 90.0, "E": -90.0}


def _face_point(side, plane, u, y, out):
    """Точка на фасаде: u — координата вдоль стены, out — смещение наружу (в сторону площади)."""
    if side == "N":
        return (u, y, plane + out)
    if side == "S":
        return (u, y, plane - out)
    if side == "W":
        return (plane + out, y, u)
    return (plane - out, y, u)


def window(side, plane, u, y, lit_r=None, lit_m=None, scale=1.0):
    _win_n[0] += 1
    n = _win_n[0]
    yaw = YAW[side]
    S.node(f"Window{n}", None, FACADE_NODE, {"transform": scaled(_face_point(side, plane, u, y, 0.02), scale, yaw)},
           instance=MODEL("sq_window"))
    S.node(f"WinBack{n}", "MeshInstance3D", FACADE_NODE, {
        "transform": scaled(_face_point(side, plane, u, y, 0.004), scale, yaw), "mesh": WIN_DARK})
    for group, img in ((REAL, lit_r), (MEM, lit_m)):
        if img is not None:
            picture(group, f"WinLit{n}", _face_point(side, plane, u, y, 0.01), (1.08 * scale, 1.68 * scale),
                    img, yaw=yaw, emission=1.4)


def house(side, plane, a, b, h, style, door=None, shop=True, lit_r=(), lit_m=(), name=None, floors=None,
          bands=True, skip_windows=(), details=True):
    """Дом шириной a..b вдоль фасада на линии plane. door=(u, ширина, высота) — проём в стене.
    lit_r / lit_m — индексы окон (по порядку), которые светятся в REALITY / MEMORY."""
    name = name or f"House{side}{int(a)}"
    reality = FACADE_R[style]
    thick = 0.5
    # Стена (с проёмом двери).
    pieces = [(a, b, 0.0, h)]
    if door:
        du, dw, dh = door
        pieces = [(a, du - dw / 2, 0.0, h), (du + dw / 2, b, 0.0, h), (du - dw / 2, du + dw / 2, dh, h)]
    for k, (u0, u1, y0, y1) in enumerate(pieces):
        if u1 - u0 < 0.01:
            continue
        cu, cy = (u0 + u1) / 2, (y0 + y1) / 2
        if side in ("N", "S"):
            center, size = _face_point(side, plane, cu, cy, -thick / 2), (u1 - u0, y1 - y0, thick)
        else:
            center, size = _face_point(side, plane, cu, cy, -thick / 2), (thick, y1 - y0, u1 - u0)
        solid(FACADE_NODE, f"{name}Wall{k}", center, size, reality[0], reality=reality)
    # Карниз, межэтажный пояс и цоколь.
    band_list = ((h - 0.2, 0.4, 0.35), (3.6, 0.25, 0.12), (0.3, 0.6, 0.06)) if bands else ((h - 0.2, 0.4, 0.35),)
    for k, (y, hh, out) in enumerate(band_list):
        spans = [(a, b)]
        if door and y - hh / 2 < door[2]:                       # пояс не перекрывает дверной проём
            spans = [(a, door[0] - door[1] / 2), (door[0] + door[1] / 2, b)]
        for j, (u0, u1) in enumerate(spans):
            if u1 - u0 < 0.01:
                continue
            cu = (u0 + u1) / 2
            size = (u1 - u0, hh, out * 2) if side in ("N", "S") else (out * 2, hh, u1 - u0)
            mesh(FACADE_NODE, f"{name}Band{k}{'_' + str(j) if j else ''}", _face_point(side, plane, cu, y, 0.0), size,
                 TRIM_R[0], reality=TRIM_R)
    # Окна этажей.
    n = 0
    floors = [y for y in (floors or (5.0, 8.2, 11.4)) if y + 1.4 < h - 0.4]
    count = max(1, int((b - a - 1.2) // 3.0))
    step = (b - a) / count
    for y in floors:
        for i in range(count):
            u = a + (i + 0.5) * step
            if n in skip_windows:                      # место под вывеску
                n += 1
                continue
            window(side, plane, u, y, LIT_R[n % len(LIT_R)] if n in lit_r else None,
                   LIT_M[(n + side_seed(side)) % len(LIT_M)] if n in lit_m else None)
            n += 1
    # Витрины первого этажа.
    if shop:
        for i in range(max(1, int((b - a) // 5.5))):
            u = a + (i + 0.5) * (b - a) / max(1, int((b - a) // 5.5))
            if door and abs(u - door[0]) < door[1] / 2 + 1.5:
                continue
            # Витрина: низ на 1.0 м (над цоколем), подоконник, рама и перемычка.
            yc, sw, sh = 1.75, 2.2, 1.5
            ns = side in ("N", "S")
            p = _face_point(side, plane, u, yc, 0.03)
            mesh(FACADE_NODE, f"{name}Shop{i}", p, (sw, sh, 0.05) if ns else (0.05, sh, sw), SQ["glass_dark"])
            mesh(FACADE_NODE, f"{name}ShopBack{i}", _face_point(side, plane, u, yc, 0.006),
                 (sw, sh, 0.01) if ns else (0.01, sh, sw), SQ["void"])
            mesh(FACADE_NODE, f"{name}ShopSill{i}", _face_point(side, plane, u, yc - sh / 2 - 0.05, 0.08),
                 (sw + 0.3, 0.1, 0.16) if ns else (0.16, 0.1, sw + 0.3), TRIM_R[0], reality=TRIM_R)
            mesh(FACADE_NODE, f"{name}ShopHead{i}", _face_point(side, plane, u, yc + sh / 2 + 0.08, 0.05),
                 (sw + 0.3, 0.16, 0.1) if ns else (0.1, 0.16, sw + 0.3), TRIM_R[0], reality=TRIM_R)
            for e in (-1, 1):
                mesh(FACADE_NODE, f"{name}ShopJamb{i}_{e + 1}", _face_point(side, plane, u + e * (sw / 2 + 0.06), yc, 0.05),
                     (0.12, sh + 0.1, 0.1) if ns else (0.1, sh + 0.1, 0.12), TRIM_R[0], reality=TRIM_R)
            picture(MEM, f"{name}ShopLit{i}", _face_point(side, plane, u, yc, 0.012), (sw - 0.1, sh - 0.1),
                    LIT_M[(i + int(a)) % len(LIT_M)], yaw=YAW[side], emission=1.0)
            # Вывеска над витриной (tools/generate_shop_signs.py): свежая в MEMORY, облезлая в REALITY.
            k = _shop_n[0] % SHOP_SIGNS
            _shop_n[0] += 1
            mesh(FACADE_NODE, f"{name}SignBoard{i}", _face_point(side, plane, u, 3.02, 0.04),
                 (sw + 0.3, 0.5, 0.06) if ns else (0.06, 0.5, sw + 0.3), M["wood_dark"])
            picture(MEM, f"{name}Sign{i}", _face_point(side, plane, u, 3.02, 0.075), (sw + 0.2, 0.4),
                    f"sq_shop_{k}.png", yaw=YAW[side], emission=0.25)
            picture(REAL, f"{name}SignOld{i}", _face_point(side, plane, u, 3.02, 0.075), (sw + 0.2, 0.4),
                    f"sq_shop_{k}_old.png", yaw=YAW[side])
    if details:
        _house_details(name, side, plane, a, b, h, floors, count, step, skip_windows, door)


def _stretched(pos, yaw, ys):
    """Transform3D с поворотом yaw и растяжением только по высоте."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    vals = [cy, 0, sy, 0, ys, 0, -sy, 0, cy] + list(pos)
    return "Transform3D(" + ", ".join(f(v) for v in vals) + ")"


def _house_details(name, side, plane, a, b, h, floors, count, step, skip_windows, door):
    """Водосток у края дома, балконы над каждым вторым окном второго этажа, печные трубы на крыше."""
    yaw = YAW[side]
    S.node(f"{name}Downpipe", None, FACADE_NODE, {"transform": _stretched(_face_point(side, plane, a + 0.3, 0.0, 0.0),
                                                                          yaw, (h - 0.3) / 12.0)},
           instance=MODEL("sq_downpipe"))
    if floors and abs(floors[0] - 5.0) < 0.01 and count >= 2:
        for i in range(0, count, 2):
            if i in skip_windows:
                continue
            u = a + (i + 0.5) * step
            if door and abs(u - door[0]) < 1.5:
                continue
            S.node(f"{name}Balcony{i}", None, FACADE_NODE,
                   {"transform": tf(_face_point(side, plane, u, 5.0 - 1.05, 0.0), yaw)}, instance=MODEL("sq_balcony"))
    for k, t in enumerate((0.28, 0.74) if b - a > 9.5 else (0.6,)):
        S.node(f"{name}Chimney{k}", None, FACADE_NODE,
               {"transform": tf(_face_point(side, plane, a + (b - a) * t, h, -0.3), yaw)}, instance=MODEL("sq_chimney"))


_shop_n = [0]
SHOP_SIGNS = 12


def side_seed(side):
    return {"N": 0, "S": 2, "W": 1, "E": 3}[side]


LIT_R = ["sq_window_lit_1.png", "sq_window_lit_3.png", "sq_window_lit_4.png"]      # с силуэтами
LIT_M = [f"sq_window_lit_{i}.png" for i in range(6)]

# Запад (фасады смотрят на восток): дома 8–9 м шириной.
for k, (z0, z1, h, st) in enumerate([(-22, -13, 14.5, 0), (-13, -5, 12.5, 3), (-5, 4, 13.5, 1),
                                     (4, 13, 15.0, 4), (13, 22, 12.5, 2)]):
    house("W", -22, z0, z1, h, st, lit_r=(4,) if k in (1, 3) else (), lit_m=(0, 2, 3, 5, 7, 8))
# Восток (на запад): кафе в доме z -10..2 (дверь в z = -4).
for k, (z0, z1, h, st) in enumerate([(-22, -10, 13.0, 5), (-10, 2, 12.5, 2), (2, 12, 14.5, 0), (12, 22, 13.0, 3)]):
    door = (-4.0, 1.5, 2.5) if k == 1 else None
    house("E", 22, z0, z1, h, st, door=door, shop=k != 1, lit_r=(1,) if k == 2 else (),
          lit_m=(0, 1, 3, 4, 6, 7), skip_windows=(1,) if k == 1 else ())
# Юг (на север): улица к школе x -5..5.
house("S", 22, -22, -5, 13.0, 1, lit_r=(6,), lit_m=(0, 1, 2, 4, 5, 8, 9))
house("S", 22, 5, 22, 14.0, 4, lit_m=(1, 2, 3, 5, 6, 7, 9))
# Улица к школе: глухие стены домов по бокам.
for sx, side in ((-5, "W"), (5, "E")):
    house(side, sx, 22, 44, 12.0, 0 if sx < 0 else 5, shop=False, lit_m=(1, 3), name=f"Street{side}")
# Север: дома по сторонам от ратуши.
house("N", -22, -22, -14, 13.5, 3, lit_r=(2,), lit_m=(0, 1, 3, 4, 5))
house("N", -22, 14, 22, 13.5, 0, lit_m=(0, 2, 3, 4, 5))

# Табличка улицы и конец улицы: туман, барьеры, невидимая стена.
picture(FACADE_NODE, "StreetPlate", (-4.97, 2.8, 23.6), (0.9, 0.3), "sq_street_plate.png", yaw=90)
examine_zone(".", "StreetPlateLook", (-4.93, 2.8, 23.6), (0.1, 0.4, 1.0), DLG_Q["street_plate"], "Прочитать табличку")
for i, x in enumerate((-2.6, 2.6)):
    prop(PROPS, f"StreetBarrier{i}", (x, 0, 34.5), [((0, 0.5, 0), (3.2, 1.0, 0.4), None)], model="sq_barrier")
# Улица уходит в туман: слои тумана один за другим, без плоской «стены».
fog_layers(STATIC, "StreetFog", (0, 7.0, 35.6), 10.0, 14.0, 180, ((0.16, 0.18, 0.22), (0.62, 0.5, 0.42)),
           count=6, spacing=1.3, alpha=0.3)
solid(STATIC, "StreetEnd", (0, 6, 44.2), (10, 12, 0.4), SQ["void"])
_sb = S.node("StreetBlock", "StaticBody3D", STATIC, {"transform": tf((0, 1.5, 35.0))})
S.node("Collision", "CollisionShape3D", _sb, {"shape": box_shape((10.0, 3.0, 0.3))})
# Невидимые границы над крышами не нужны: стены домов сплошные. Закрываем стыки на углах.
for i, (c, s) in enumerate([((-22.25, 6, -22.25), (0.5, 12, 0.5)), ((22.25, 6, -22.25), (0.5, 12, 0.5)),
                            ((-22.25, 6, 22.25), (0.5, 12, 0.5)), ((22.25, 6, 22.25), (0.5, 12, 0.5))]):
    solid(STATIC, f"Corner{i}", c, s, TRIM_R[0], reality=TRIM_R)

# ================================================================================================
# Ратуша и часовая башня
# ================================================================================================
HALL = S.node("TownHall", "Node3D", STATIC)
house("N", -22, -14, 14, 13.0, 0, door=(0.0, 2.4, 4.0), shop=False, name="Hall", floors=(7.3, 10.6), bands=False,
      details=False)  # стена, пояса, окна
# Каменная облицовка поверх штукатурки: пилястры и колонны.
for i, x in enumerate((-10.5, -6.5, -2.6, 2.6, 6.5, 10.5)):
    prop(HALL, f"Column{i}", (x, 0, -21.36), [((0, 2.3, 0), (1.1, 4.6, 1.1), None)], model="sq_column")
mesh(HALL, "Entablature", (0, 4.85, -21.5), (28.4, 0.5, 1.2), TRIM_R[0], reality=TRIM_R)
mesh(HALL, "Pediment", (0, 13.4, -21.6), (28.6, 0.8, 1.0), TRIM_R[0], reality=TRIM_R)
# Балюстрада по краю крыши, флагштоки над входом и водостоки по углам.
for i, x in enumerate(range(-12, 13, 4)):
    S.node(f"Balustrade{i}", None, HALL, {"transform": tf((x, 13.8, -21.55))}, instance=MODEL("sq_balustrade"))
for i, x in enumerate((-4.6, 4.6)):
    S.node(f"Flagpole{i}", None, HALL, {"transform": tf((x, 5.25, -21.1))}, instance=MODEL("sq_flagpole"))
for i, x in enumerate((-13.7, 13.7)):
    S.node(f"HallDownpipe{i}", None, HALL, {"transform": _stretched((x, 0.0, -22.0), 0.0, 12.7 / 12.0)},
           instance=MODEL("sq_downpipe"))
# Ступени.
for i, (z0, z1) in enumerate(((-19.6, -20.0), (-20.0, -20.4), (-20.4, -22.0))):
    hgt = 0.1 * (i + 1)
    solid(HALL, f"Step{i}", (0, hgt / 2, (z0 + z1) / 2), (8.0, hgt, z0 - z1), SQ["stone_granite"])
# Вестибюль ратуши за дверями (строится ниже, раздел «Вестибюль ратуши»).
picture(HALL, "Sign", (0, 4.85, -20.88), (3.4, 0.45), "sq_townhall_sign.png", emission=0.25)
# Двери: закрыты, пока часы не решены; потом — тёплый свет из вестибюля.
closed = flag_group(HALL, "DoorClosed", "square_townhall_open", when_set=False)
for k, x in enumerate((-0.6, 0.6)):
    examinable(closed, f"DoorLeaf{k}", (x, 0, -21.9), [((0, 2.0, 0), (1.18, 4.0, 0.16), SQ["door_wood"])],
               DLG_Q["hall_closed"], "Открыть двери")
opened = flag_group(HALL, "DoorOpen", "square_townhall_open")
S.node("HallLight", "OmniLight3D", opened, {"transform": tf((0, 2.5, -21.0)), "light_color": color(1.0, 0.75, 0.45),
                                            "light_energy": "1.6", "omni_range": "7.0"})
for k, x in enumerate((-1.45, 1.45)):
    mesh(opened, f"LeafOpen{k}", (x, 2.0, -22.4), (0.16, 4.0, 1.18), SQ["door_wood"])
DOOR_POINT = S.node("DoorPoint", "Marker3D", HALL, {"transform": tf((0, 1.5, -21.5))})

# ================================================================================================
# Вестибюль ратуши: мраморный пол, колонны, люстра, стойка, скамьи, стена «пропавших»;
# в глубине — широкая лестница вниз, в городской архив. Переход начинается на её ступенях.
# ================================================================================================
FOY = S.node("Foyer", "Node3D", HALL)
FM = {"wall_r": mat("foyer_wall_r", (0.42, 0.38, 0.33), texture="painted_plaster_wall"),
      "wall_m": mat("foyer_wall_m", (0.95, 0.86, 0.7), texture="painted_plaster_wall"),
      "panel": mat("foyer_panel", (0.32, 0.2, 0.12), 0.6, texture="dark_wood"),
      "ceil_r": mat("foyer_ceil_r", (0.35, 0.33, 0.3), texture="white_plaster_02"),
      "ceil_m": mat("foyer_ceil_m", (0.95, 0.92, 0.85), texture="white_plaster_02"),
      "brass": mat("foyer_brass", (0.75, 0.55, 0.25), 0.35, metal=0.9, detail="metal_wear", normal_scale=0.6),
      "lamp": mat("foyer_lamp", (1.0, 0.85, 0.6), 1.0, emission=(1.0, 0.78, 0.45), energy=2.5),
      "dark": SQ["void"]}
FW = (FM["wall_r"], FM["wall_m"])
FC = (FM["ceil_r"], FM["ceil_m"])
FY, FH = 0.3, 5.0                                   # пол вестибюля (верхняя ступень) и высота зала
# Пол: целиком перед лестницей и по бокам от её проёма.
for k, (x0, x1, z0, z1) in enumerate([(-5.0, 5.0, -27.5, -22.4), (-5.0, -1.7, -31.0, -27.5), (1.7, 5.0, -31.0, -27.5)]):
    solid(FOY, f"Floor{k}", ((x0 + x1) / 2, FY - 0.05, (z0 + z1) / 2), (x1 - x0, 0.1, z1 - z0), HALL_R[0],
          reality=HALL_R, extra={"metadata/surface": '&"tile"'})
solid(FOY, "Ceiling", (0, FY + FH + 0.05, -26.7), (10.4, 0.1, 8.8), FC[0], reality=FC)
reverb_zone(FOY, "FoyerEcho", (0, FY + 2.5, -26.7), (10.4, 5.0, 8.8), room_size=0.8, wet=0.25)
for k, (c, sz) in enumerate([((-5.1, FY + FH / 2, -26.7), (0.2, FH, 8.8)), ((5.1, FY + FH / 2, -26.7), (0.2, FH, 8.8)),
                             ((-3.35, FY + FH / 2, -31.1), (3.3, FH, 0.2)), ((3.35, FY + FH / 2, -31.1), (3.3, FH, 0.2)),
                             ((0, (FY + 0.6 + FY + FH) / 2, -31.1), (3.4, FH - 0.6, 0.2))]):
    solid(FOY, f"Wall{k}", c, sz, FW[0], reality=FW)
# Деревянные панели по низу стен и карниз.
for k, (c, sz) in enumerate([((-4.99, FY + 0.6, -26.7), (0.02, 1.2, 8.6)), ((4.99, FY + 0.6, -26.7), (0.02, 1.2, 8.6)),
                             ((-3.35, FY + 0.6, -30.99), (3.3, 1.2, 0.02)), ((3.35, FY + 0.6, -30.99), (3.3, 1.2, 0.02))]):
    mesh(FOY, f"Panel{k}", c, sz, FM["panel"])
    mesh(FOY, f"PanelCap{k}", (c[0], FY + 1.22, c[2]), (max(sz[0], 0.06), 0.05, max(sz[2], 0.06)), FM["panel"])
    mesh(FOY, f"Cornice{k}", (c[0], FY + FH - 0.1, c[2]), (max(sz[0], 0.12), 0.2, max(sz[2], 0.12)), TRIM_R[0],
         reality=TRIM_R)
# Лестница вниз и проход под аркой в темноту.
stairs(FOY, "DownStairs", (0, FY, -27.5), 180, 3.4, 14, 0.15, 0.3, SQ["stone_granite"], edge=FM["brass"])
YB = FY - 14 * 0.15
solid(FOY, "LowerFloor", (0, YB - 0.05, -33.6), (3.4, 0.1, 4.0), SQ["stone_dark"])
for k, x in enumerate((-1.8, 1.8)):
    solid(FOY, f"StairWall{k}", (x, (YB + FY) / 2 - 0.4, -30.6), (0.2, FY - YB + 0.8, 6.2), SQ["stone_dark"])
# Проход под стеной вестибюля: потолок поднят, чтобы игрок проходил в полный рост.
solid(FOY, "PassageCeiling", (0, FY + 0.45, -33.5), (3.8, 0.3, 4.4), SQ["stone_dark"])
for k, x in enumerate((-1.8, 1.8)):
    solid(FOY, f"PassageSide{k}", (x, FY + 0.3, -33.4), (0.2, 0.6, 4.6), SQ["stone_dark"])
mesh(FOY, "PassageDark", (0, YB + 1.1, -35.55), (3.4, 2.6, 0.05), FM["dark"])
_pe = S.node("PassageEnd", "StaticBody3D", FOY, {"transform": tf((0, YB + 1.3, -35.6))})
S.node("Collision", "CollisionShape3D", _pe, {"shape": box_shape((3.4, 2.6, 0.2))})
for k, x in enumerate((-1.68, 1.68)):                     # балюстрада вокруг проёма: балясины и поручень
    mesh(FOY, f"BalPlinth{k}", (x, FY + 0.05, -29.25), (0.22, 0.1, 3.5), SQ["stone_granite"])
    mesh(FOY, f"BalCap{k}", (x, FY + 0.93, -29.25), (0.2, 0.07, 3.6), FM["panel"])
    for j in range(13):
        z = -27.7 - j * 0.26
        S.node(f"Baluster{k}_{j}", "MeshInstance3D", FOY, {"transform": tf((x, FY + 0.5, z)), "mesh": S.sub(
            "CylinderMesh", {"top_radius": "0.035", "bottom_radius": "0.05", "height": "0.8", "radial_segments": "8",
                             "material": FM["panel"]})})
    for j, z in enumerate((-27.55, -31.0)):
        mesh(FOY, f"BalPost{k}_{j}", (x, FY + 0.5, z), (0.16, 1.0, 0.16), SQ["stone_granite"])
    b = S.node(f"BalGuard{k}", "StaticBody3D", FOY, {"transform": tf((x, FY + 0.8, -29.25))})
    S.node("Collision", "CollisionShape3D", b, {"shape": box_shape((0.2, 1.6, 3.5))})
picture(FOY, "ArchiveSign", (0, FY + 2.75, -30.98), (2.4, 0.5), "sq_archive_sign.png", emission=0.3)
# Колонны, люстра, стойка, скамьи, кадки.
for k, (x, z) in enumerate([(-3.4, -24.4), (3.4, -24.4), (-3.4, -28.6), (3.4, -28.6)]):
    prop(FOY, f"Column{k}", (x, FY, z), [((0, 2.3, 0), (1.1, 4.6, 1.1), None)], model="sq_column")
S.node("ChainA", "MeshInstance3D", FOY, {"transform": tf((0, FY + FH - 0.5, -26.0)), "cast_shadow": "0",
                                         "mesh": box_mesh((0.03, 1.0, 0.03), FM["brass"])})
S.node("ChandelierRing", "MeshInstance3D", FOY, {"transform": tf((0, FY + FH - 1.05, -26.0)), "cast_shadow": "0", "mesh": S.sub(
    "TorusMesh", {"inner_radius": "0.55", "outer_radius": "0.62", "material": FM["brass"]})})
for k in range(8):
    a = k / 8 * math.tau
    S.node(f"Candle{k}", "MeshInstance3D", FOY, {
        "transform": tf((math.cos(a) * 0.585, FY + FH - 0.95, -26.0 + math.sin(a) * 0.585)), "cast_shadow": "0",
        "mesh": S.sub("SphereMesh", {"radius": "0.05", "height": "0.1", "material": FM["lamp"]})})
S.node("ChandelierLight", "OmniLight3D", FOY, {"transform": tf((0, FY + FH - 1.3, -26.0)),
                                               "light_color": color(1.0, 0.78, 0.5), "light_energy": "1.6",
                                               "omni_range": "11.0", "shadow_enabled": "true"})
S.node("StairsLight", "OmniLight3D", FOY, {"transform": tf((0, YB + 2.3, -34.6)), "light_color": color(1.0, 0.72, 0.42),
                                           "light_energy": "1.1", "omni_range": "6.0"})
# Внизу — дверь архива под тусклой лампой (до неё игрок не доходит: переход случается на ступенях).
for k, (c, sz) in enumerate([((-0.55, YB + 1.07, -35.45), (0.12, 2.14, 0.14)), ((0.55, YB + 1.07, -35.45), (0.12, 2.14, 0.14)),
                             ((0, YB + 2.2, -35.45), (1.22, 0.14, 0.14))]):
    mesh(FOY, f"ArchDoorFrame{k}", c, sz, FM["panel"])
S.node("ArchDoor", None, FOY, {"transform": tf((-0.48, YB, -35.5), 90)}, instance=MODEL("door_panel"))
mesh(FOY, "ArchLamp", (0, YB + 2.32, -35.45), (0.3, 0.1, 0.12), FM["lamp"])
picture(FOY, "ArchDoorSign", (0, YB + 1.75, -35.448), (0.5, 0.16), "sq_archive_sign.png", emission=0.2)
for k, x in enumerate((-1.69, 1.69)):                    # деревянные панели вдоль спуска
    mesh(FOY, f"StairPanel{k}", (x, YB + 0.6, -33.6), (0.02, 1.2, 4.0), FM["panel"])
prop(FOY, "Counter", (-3.9, FY, -26.4), [((0, 0.5, 0), (2.0, 1.0, 0.8), None)], yaw=90, model="reception_desk")
deco(FOY, "CounterLamp", "desk_lamp_arm_01", (-4.1, FY + 1.0, -25.8), yaw=120, scale=0.9)
deco(FOY, "CounterClip", "clipboard", (-3.75, FY + 1.0, -26.6), yaw=95)
for k, z in enumerate((-24.6, -28.4)):
    prop(FOY, f"Bench{k}", (4.4, FY, z), [((0, 0.45, 0), (2.0, 0.9, 0.7), None)], yaw=-90, model="sq_bench")
for k, (x, z) in enumerate([(-4.4, -23.1), (4.4, -23.1), (-4.4, -30.4), (4.4, -30.4)]):
    potted_plant(FOY, f"Plant{k}", (x, FY, z))
# Стена «пропавших»: объявления, которые никто не снял (левая стена).
for k in range(9):
    z = -23.6 - (k % 3) * 0.75 - (k // 3) * 0.08 - (2.9 if k >= 6 else 0)
    y = FY + 1.75 + (k // 3 % 2) * 0.72
    picture(FOY, f"Missing{k}", (-4.965, y, z), (0.5, 0.7), "sq_poster_missing.png", yaw=90)
for k, (x, z) in enumerate([(-1.9, -27.1), (1.9, -27.1)]):
    prop(FOY, f"Stanchion{k}", (x, FY, z), [((0, 0.5, 0), (0.25, 1.0, 0.25), None)], model="sq_bollard")
FREAL = reality_group(FOY, "FoyerReality", REALITY)
for k, (x, z, yaw) in enumerate([(-1.0, -24.2, 30), (1.6, -25.4, -50), (-2.6, -27.0, 110), (2.4, -23.4, 10)]):
    picture(FREAL, f"Paper{k}", (x, FY + 0.004, z), (0.21, 0.3), "sq_poster_missing.png", yaw=yaw, pitch=-90)
# Зоны: в дверях — последняя реплика площади, на ступенях — переход в архив (на ходу).
hall_area = S.node("HallTrigger", "Area3D", ".", {"transform": tf((0, 1.3, -23.6)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", hall_area, {"shape": box_shape((2.6, 2.0, 1.6))})
S.nodes.append('[connection signal="body_entered" from="HallTrigger" to="." method="_on_hall_trigger_body_entered"]')
exit_area = S.node("ExitTrigger", "Area3D", ".", {"transform": tf((0, -0.3, -29.3)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", exit_area, {"shape": box_shape((3.2, 2.4, 1.4))})
S.nodes.append('[connection signal="body_entered" from="ExitTrigger" to="." method="_on_exit_trigger_body_entered"]')

# Башня над ратушей.
solid(HALL, "Tower", (0, 18.75, -26.0), (7.0, 11.5, 7.0), HALL_R[0], reality=HALL_R)
mesh(HALL, "TowerBand0", (0, 13.4, -22.4), (7.6, 0.5, 0.4), TRIM_R[0], reality=TRIM_R)
mesh(HALL, "TowerBand1", (0, 24.3, -26.0), (7.6, 0.4, 7.6), TRIM_R[0], reality=TRIM_R)
S.node("Spire", None, HALL, {"transform": tf((0, 24.5, -26.0))}, instance=MODEL("sq_spire"))
picture(HALL, "ClockFace", (0, 19.0, -22.47), (4.2, 4.2), "sq_clock_face.png", emission=0.5)
face_look = S.node("ClockFaceLook", "StaticBody3D", HALL, {"transform": tf((0, 19.0, -22.45)), "script": EXAMINE,
                                                            "prompt": '"Посмотреть на часы"',
                                                            "dialogue": DLG_Q["clock_face"]})
S.node("Collision", "CollisionShape3D", face_look, {"shape": box_shape((4.2, 4.2, 0.1))})
HANDS = S.node("Hands", "Node3D", HALL, {"transform": tf((0, 19.0, -22.4))})
S.node("HourHand", "Node3D", HANDS, {"transform": tf((0, 0, 0.02))})
S.node("Model", None, f"{HANDS}/HourHand", {"transform": scaled((0, 0, 0), 1.3)}, instance=MODEL("sq_clock_hand_hour"))
S.node("MinuteHand", "Node3D", HANDS, {"transform": tf((0, 0, 0.07))})
S.node("Model", None, f"{HANDS}/MinuteHand", {"transform": scaled((0, 0, 0), 1.4)},
       instance=MODEL("sq_clock_hand_minute"))
S.node("ClockLight", "OmniLight3D", HALL, {"transform": tf((0, 17.0, -19.5)), "light_color": color(0.75, 0.8, 0.95),
                                           "light_energy": "0.9", "omni_range": "7.0"})
BELL = S.node("BellPoint", "Marker3D", HALL, {"transform": tf((0, 22, -26))})
# Часовой механизм в нише у подножия башни.
mesh(HALL, "Niche", (-4.3, 1.35, -21.98), (1.6, 2.1, 0.06), SQ["void"])   # верх прячется за карнизом механизма
clock = S.node("ClockMechanism", "StaticBody3D", HALL, {
    "transform": tf((-4.3, 0.3, -21.65)), "script": CLOCK, "prompt": '"Часовой механизм"',
    "hour_hand": 'NodePath("../Hands/HourHand")', "minute_hand": 'NodePath("../Hands/MinuteHand")',
    "bell_point": 'NodePath("../BellPoint")', "bell_sound": SND("sfx/tower_bell.wav"),
    "turn_sound": SND("sfx/clock_mechanism.wav"),
    "no_hands_dialogue": DLG_Q["clock_none"], "one_hand_dialogue": DLG_Q["clock_one"],
    "installed_dialogue": DLG_Q["clock_installed"], "wrong_hour_dialogue": DLG_Q["clock_wrong"],
    "solved_dialogue": DLG_Q["clock_solved"], "after_dialogue": DLG_Q["clock_after"],
    "gears": "[" + ", ".join(f'NodePath("Gear{k}")' for k in range(6)) + "]",
    "pendulum": 'NodePath("Pendulum")'},
    node_paths=["hour_hand", "minute_hand", "bell_point", "gears", "pendulum"])
S.node("Collision", "CollisionShape3D", clock, {"transform": tf((0, 1.2, 0)), "shape": box_shape((1.45, 2.4, 0.62))})
S.node("Model", None, clock, {}, instance=MODEL("sq_clock_mechanism"))
# Шестерни и маятник — отдельно, чтобы скрипт мог их вращать (центры и радиусы — как в build_square_props.py).
for k, ((gx, gy, gz), gr) in enumerate([((-0.2, 1.42, 0.06), 0.27), ((0.2, 1.17, 0.1), 0.16), ((0.27, 1.6, 0.03), 0.13),
                                        ((-0.28, 1.02, 0.12), 0.12), ((0.0, 1.72, 0.12), 0.09),
                                        ((0.33, 0.96, 0.03), 0.08)]):
    S.node(f"Gear{k}", None, clock, {"transform": tf((gx, gy, gz)),
                                     "metadata/speed": f((1 if k % 2 == 0 else -1) * 0.27 / gr)},
           instance=MODEL(f"sq_clock_gear_{k}"))
S.node("Pendulum", None, clock, {"transform": tf((0.0, 0.98, 0.17))}, instance=MODEL("sq_clock_pendulum"))
label(clock, "Plate", (0, 0.42, 0.277), "ЧАСОВОЙ МЕХАНИЗМ", size=20, pixel=0.0018, rgb=(0.22, 0.14, 0.06))
S.node("MechLight", "OmniLight3D", HALL, {"transform": tf((-4.3, 2.4, -20.8)), "light_color": color(0.9, 0.8, 0.6),
                                          "light_energy": "0.5", "omni_range": "3.5"})

# ================================================================================================
# Фонтан (лёд в REALITY, вода в MEMORY) — здесь набирают воду.
# ================================================================================================
fountain = S.node("Fountain", "StaticBody3D", PROPS, {
    "transform": tf((0, 0, 2)), "script": FLAG_ACTION, "prompt": '"Осмотреть фонтан"',
    "action_prompt": '"Набрать воды"', "required_flags": 'Array[StringName]([&"square_bucket"])',
    "required_state": "1", "set_flag": '&"square_bucket_full"', "sound": SND("sfx/water_splash.wav"),
    "wrong_state_dialogue": DLG_Q["fountain_ice"], "missing_dialogue": DLG_Q["fountain_missing"],
    "done_dialogue": DLG_Q["fountain_done"], "after_dialogue": DLG_Q["fountain_after"]})
S.node("Model", None, fountain, instance=MODEL("sq_fountain"))
S.node("Collision", "CollisionShape3D", fountain, {
    "transform": tf((0, 0.4, 0)), "shape": S.sub("CylinderShape3D", {"radius": "3.65", "height": "0.8"})})
S.node("Column", "CollisionShape3D", fountain, {
    "transform": tf((0, 1.6, 0)), "shape": S.sub("CylinderShape3D", {"radius": "1.0", "height": "3.2"})})
S.node("Surface", "MeshInstance3D", fountain, {
    "transform": tf((0, 0.48, 0)), "script": R_MAT, "reality_material": SQ["ice"], "memory_material": SQ["water"],
    "mesh": S.sub("CylinderMesh", {"material": SQ["ice"], "top_radius": "3.25", "bottom_radius": "3.25",
                                   "height": "0.04", "radial_segments": "28"})})
S.node("WaterSound", "AudioStreamPlayer3D", PROPS, {"transform": tf((0, 1.5, 2)), "script": R_SOUND,
                                                    "stream": SND("sfx/fountain_loop.ogg"), "volume_db": "-8.0",
                                                    "unit_size": "3.0", "bus": '&"SFX"'})
S.node("CoinMemory", None, MEM, {"transform": tf((0, 1.0, -1.25)), "memory": MEM_COIN}, instance=FRAGMENT)
# Скамейки вокруг фонтана (лицом к нему: спинка на -Z).
for i, ang in enumerate((30, 120, 210, 300)):
    a = math.radians(ang)
    x, z = math.sin(a) * 7.2, 2 + math.cos(a) * 7.2
    yaw = ang + 180
    examinable(PROPS, f"Bench{i}", (x, 0, z), [((0, 0.45, 0), (2.0, 0.9, 0.7), None)], DLG_Q["bench"],
               "Посидеть", yaw=yaw, model="sq_bench")
    bx, bz = math.sin(a + 0.32) * 7.6, 2 + math.cos(a + 0.32) * 7.6
    prop(PROPS, f"Bin{i}", (bx, 0, bz), [((0, 0.4, 0), (0.6, 0.8, 0.6), None)], model="sq_bin")

# ================================================================================================
# Киоск: сгоревший в REALITY; в MEMORY целый и горит застывшим огнём, за огнём — минутная стрелка.
# ================================================================================================
KIOSK_POS, KIOSK_YAW = (-14.0, 0, -6.0), 90
KIOSK_SHAPE = [((0, 1.4, -0.2), (3.2, 2.8, 2.6), None)]
examinable(REAL, "KioskBurnt", KIOSK_POS, KIOSK_SHAPE, DLG_Q["kiosk_burnt"], "Осмотреть киоск", yaw=KIOSK_YAW,
           model="sq_kiosk_burnt")
kiosk = prop(MEM, "Kiosk", KIOSK_POS, KIOSK_SHAPE, yaw=KIOSK_YAW, script=FLAG_ACTION, model="sq_kiosk", extra={
    "prompt": '"Осмотреть огонь"', "action_prompt": '"Залить огонь водой"',
    "required_flags": 'Array[StringName]([&"square_bucket_full"])', "set_flag": '&"square_fire_out"',
    "sound": SND("sfx/fire_hiss.wav"), "missing_dialogue": DLG_Q["kiosk_missing"],
    "done_dialogue": DLG_Q["kiosk_done"], "after_dialogue": DLG_Q["kiosk_after"]})
fire = flag_group(MEM, "FrozenFire", "square_fire_out", when_set=False)
FLAME_MAT = S.ext_res("ShaderMaterial", "res://assets/materials/fx/fire_flame.tres")
for k, (x, y0, z, w, h) in enumerate([
        (-12.6, 0.95, -7.0, 1.0, 1.8), (-12.55, 0.95, -6.3, 1.3, 2.4), (-12.6, 0.95, -5.5, 1.1, 2.0),
        (-12.65, 0.95, -4.85, 0.9, 1.6), (-13.4, 2.5, -6.6, 1.2, 1.6), (-14.2, 2.5, -5.6, 1.0, 1.3),
        (-13.0, 2.5, -5.3, 0.9, 1.4), (-13.6, 0.4, -4.55, 0.9, 1.7), (-14.6, 0.5, -4.55, 0.8, 1.4),
        (-13.8, 0.5, -7.45, 0.9, 1.6), (-12.2, 0.0, -6.1, 0.6, 0.7)]):
    S.node(f"Flame{k}", "MeshInstance3D", fire, {
        "transform": tf((x, y0 + h / 2, z)), "cast_shadow": "0",
        "mesh": S.sub("QuadMesh", {"material": FLAME_MAT, "size": f"Vector2({f(w)}, {f(h)})"}, key=("flame", w, h))})
SPARK = S.sub("QuadMesh", {"size": "Vector2(0.035, 0.035)", "material": S.sub("StandardMaterial3D", {
    "shading_mode": "0", "billboard_mode": "1", "albedo_color": color(1.0, 0.62, 0.22)})})
S.node("Sparks", "CPUParticles3D", fire, {
    "transform": tf((-13.3, 1.8, -6.0)), "amount": "45", "lifetime": "2.4", "mesh": SPARK, "emission_shape": "3",
    "emission_box_extents": "Vector3(0.7, 0.9, 1.3)", "direction": "Vector3(0, 1, 0)", "spread": "30.0",
    "gravity": "Vector3(0, 0.45, 0)", "initial_velocity_min": "0.3", "initial_velocity_max": "1.0",
    "scale_amount_min": "0.5", "scale_amount_max": "1.6"})
S.node("FireLight", "OmniLight3D", fire, {"transform": tf((-12.0, 2.0, -6.0)), "light_color": color(1.0, 0.5, 0.15),
                                          "light_energy": "2.2", "omni_range": "8.0",
                                          "script": S.ext_res("Script", "res://scripts/fx/fire_light.gd")})
hand_m = flag_group(MEM, "MinuteHandSpot", "square_fire_out")
mh = S.node("MinuteHandPickup", None, hand_m, {
    "transform": tf((-12.62, 1.0, -6.1), 20, -90), "item_flag": '&"square_minute_hand"',
    "display_name": '"минутная стрелка"', "pickup_dialogue": DLG_Q["minute_hand"]}, instance=PICKUP)
S.node("Model", None, mh, {"transform": scaled((0, 0, 0), 0.6)}, instance=MODEL("sq_clock_hand_minute"))
picture(PROPS, "KioskSignR", (-12.70, 2.77, -6.0), (2.3, 0.38), "sq_kiosk_sign.png", yaw=90)

# ================================================================================================
# Трамвай и остановка: двери открывает чужое воспоминание (memory_006), внутри — часовая стрелка.
# ================================================================================================
TRAM = (-10.0, 0, 14.0)
prop(PROPS, "Tram", TRAM, [((0, 1.85, 0), (11.6, 3.7, 2.55), None)], model="sq_tram")
picture(PROPS, "TramRoute", (-4.22, 3.33, 14.0), (0.85, 0.28), "sq_tram_route.png", yaw=90, emission=0.6)
door_panel = S.node("TramDoor", "StaticBody3D", PROPS, {
    "transform": tf((-7.55, 1.6, 15.32)), "script": RECEPTACLE, "prompt": '"Осмотреть двери трамвая"',
    "apply_prompt": '"Применить воспоминание"', "accepted_memory_ids": 'Array[StringName]([&"memory_006"])',
    "solved_flag": '&"square_tram_open"', "need_memory_dialogue": DLG_Q["tram_need"],
    "solved_dialogue": DLG_Q["tram_solved"], "reread_dialogue": DLG_Q["tram_reread"]})
S.node("Collision", "CollisionShape3D", door_panel, {"shape": box_shape((1.1, 2.4, 0.2))})
tram_open = flag_group(PROPS, "TramOpen", "square_tram_open")
mesh(tram_open, "Doorway", (-7.55, 1.85, 15.29), (0.98, 2.35, 0.03), SQ["void"])
S.node("TramInsideLight", "OmniLight3D", tram_open, {"transform": tf((-7.55, 2.2, 14.6)),
                                                     "light_color": color(0.9, 0.85, 0.6), "light_energy": "0.6",
                                                     "omni_range": "3.0"})
hh = S.node("HourHandPickup", None, tram_open, {
    "transform": tf((-7.55, 0.7, 15.55), 95, -90), "item_flag": '&"square_hour_hand"',
    "display_name": '"часовая стрелка"', "pickup_dialogue": DLG_Q["hour_hand"]}, instance=PICKUP)
S.node("Model", None, hh, {"transform": scaled((0, 0, 0), 0.6)}, instance=MODEL("sq_clock_hand_hour"))

STOP = (-1.0, 0, 16.6)
prop(PROPS, "TramStop", STOP, [((0, 0.25, 0.3), (3.2, 0.5, 0.6), None), ((-1.6, 1.4, 0), (0.15, 2.8, 0.15), None),
                               ((1.6, 1.4, 0), (0.15, 2.8, 0.15), None)], yaw=180, model="sq_tram_stop")
# Расписание наклеено на заднее стекло навеса (лицом к площади).
picture(PROPS, "Timetable", (-2.2, 1.5, 17.165), (0.5, 0.7), "sq_timetable.png", yaw=180, emission=0.15)
examine_zone(".", "TimetableLook", (-2.2, 1.5, 17.1), (0.6, 0.8, 0.1), DLG_Q["timetable"], "Прочитать расписание")
# Мальчик из чужого воспоминания (только в MEMORY) и его воспоминание на скамье.
examinable(MEM, "Boy", (-0.2, 0, 16.2), [((0, 0.65, 0), (0.6, 1.3, 0.5), None)], DLG_Q["boy"], "Посмотреть на мальчика",
           yaw=180, model="sq_person_child")
S.node("BorrowedMemory", None, MEM, {"transform": tf((-1.3, 0.95, 16.75)), "memory": MEM_TRAM}, instance=FRAGMENT)

# ================================================================================================
# Кафе «Ласточка» (восточная сторона): ведро у стойки (в настоящем).
# ================================================================================================
CAFE = S.node("Cafe", "Node3D", STATIC)
CAFE_FLOOR = (SQ["cafe_floor_r"], SQ["cafe_floor_m"])
CAFE_WALL = FACADE_R[2]
mesh(CAFE, "Floor0", (24.25, 0.01, -4), (4.5, 0.02, 12), CAFE_FLOOR[0], reality=CAFE_FLOOR)
mesh(CAFE, "Floor1", (28.25, 0.01, -4), (3.5, 0.02, 12), CAFE_FLOOR[0], reality=CAFE_FLOOR)
cafe_floor = S.node("FloorBody", "StaticBody3D", CAFE, {"transform": tf((26.25, -0.05, -4))})
S.node("Collision", "CollisionShape3D", cafe_floor, {"shape": box_shape((8.5, 0.1, 12))})
solid(CAFE, "Ceiling", (26.25, 3.45, -4), (8.5, 0.1, 12), CEIL_R[0], reality=CEIL_R)
solid(CAFE, "WallBack", (30.25, 1.75, -4), (0.4, 3.5, 12), CAFE_WALL[0], reality=CAFE_WALL)
solid(CAFE, "WallN", (26.25, 1.75, -10.2), (8.5, 3.5, 0.4), CAFE_WALL[0], reality=CAFE_WALL)
solid(CAFE, "WallS", (26.25, 1.75, 2.2), (8.5, 3.5, 0.4), CAFE_WALL[0], reality=CAFE_WALL)
counter = examinable(CAFE, "Counter", (28.6, 0, -6.5), [((0, 0.55, 0), (1.0, 1.1, 4.0), M["wood_dark"])],
                     DLG_Q["cafe_counter"], "Осмотреть стойку")
mesh(counter, "Top", (0, 1.12, 0), (1.2, 0.05, 4.2), SQ["stone_granite"])
for k, z in enumerate((-7.2, -6.8)):
    S.node(f"Cup{k}", "MeshInstance3D", counter, {"transform": tf((-0.2, 1.2, z + 6.5)), "mesh": cyl_mesh(0.045, 0.09, M["ceramic"])})
for k, (x, z) in enumerate([(24.2, -8.2), (24.2, -0.6), (26.6, -3.6)]):
    prop(CAFE, f"Table{k}", (x, 0, z), [((0, 0.4, 0), (1.6, 0.8, 1.0), None)], yaw=90, model="sq_cafe_table")
for k in range(3):
    mesh(CAFE, f"Shelf{k}", (30.0, 1.5 + k * 0.45, -6.5), (0.3, 0.04, 3.5), M["wood_dark"])
    for j in range(6):
        S.node(f"Bottle{k}_{j}", "MeshInstance3D", CAFE, {
            "transform": tf((29.95, 1.64 + k * 0.45, -8.0 + j * 0.55)),
            "mesh": cyl_mesh(0.05, 0.24, [M["book_green"], M["glass"], M["brass"]][(j + k) % 3])})
for k, (c, sz) in enumerate([((30.04, 0.5, -4), (0.06, 1.0, 11.6)), ((26.25, 0.5, -9.96), (8.0, 1.0, 0.06)),
                              ((26.25, 0.5, 1.96), (8.0, 1.0, 0.06))]):
    mesh(CAFE, f"Wainscot{k}", c, sz, M["wood_dark"])
    mesh(CAFE, f"WainscotRail{k}", (c[0], 1.02, c[2]), (sz[0] + 0.03, 0.05, sz[2] + 0.03), M["wood_light"])
for k, (x, z) in enumerate([(24.2, -8.2), (24.2, -0.6), (26.6, -3.6), (28.6, -6.5)]):
    mesh(CAFE, f"PendantCord{k}", (x, 3.05, z), (0.015, 0.8, 0.015), M["black"])
    S.node(f"PendantShade{k}", "MeshInstance3D", CAFE, {
        "transform": tf((x, 2.6, z)), "mesh": S.sub("CylinderMesh", {
            "material": SQ["cast_iron"], "top_radius": "0.06", "bottom_radius": "0.22", "height": "0.18",
            "radial_segments": "16"}, key="pendant")})
    S.node(f"PendantBulb{k}", "MeshInstance3D", CAFE, {"transform": tf((x, 2.5, z)),
                                                       "mesh": sphere_mesh(0.06, SQ["lamp_glass"])})
picture(CAFE, "CafePoster0", (26.0, 1.9, -9.99), (0.7, 1.0), "sq_poster_concert.png")
picture(CAFE, "CafePoster1", (26.5, 1.9, 1.99), (0.7, 1.0), "sq_poster_circus.png", yaw=180)
picture(CAFE, "CafeMenu", (30.03, 2.3, -2.2), (1.4, 0.5), "sq_cafe_sign.png", yaw=-90, emission=0.2)
bucket = S.node("Bucket", None, REAL, {"transform": tf((27.7, 0.2, -8.6)), "item_flag": '&"square_bucket"',
                                       "display_name": '"ведро"', "pickup_dialogue": DLG_Q["bucket"]},
                instance=PICKUP)
S.node("Model", None, bucket, {"transform": tf((0, -0.2, 0))}, instance=MODEL("sq_bucket"))
S.node("CafeLight", "OmniLight3D", CAFE, {
    "transform": tf((26.0, 3.1, -4.0)), "light_color": color(0.6, 0.7, 0.8), "light_energy": "0.5",
    "omni_range": "7.0", "shadow_enabled": "true", "script": R_LIGHT, "reality_color": color(0.6, 0.7, 0.8),
    "reality_energy": "0.45", "memory_color": color(1.0, 0.78, 0.5), "memory_energy": "1.3"})
area(".", "CafeEnter", (23.0, 1.0, -4.0), (1.2, 2.0, 1.6), DLG_TRIGGER, {
    "dialogue": DLG_Q["cafe_enter"], "played_flag": '&"sq_cafe_entered"'})
S.node("Awning", None, CAFE, {"transform": tf((21.95, 3.0, -4.0), -90)}, instance=MODEL("sq_awning"))
picture(CAFE, "Sign", (21.985, 4.25, -4.0), (3.0, 0.75), "sq_cafe_sign.png", yaw=-90, emission=0.35)
for k, z in enumerate((-7.5, -0.6)):
    prop(PROPS, f"CafeTableOut{k}", (19.4, 0, z), [((0, 0.4, 0), (1.6, 0.8, 1.0), None)], yaw=90,
         model="sq_cafe_table")

# ================================================================================================
# Афишная тумба, деревья, столбики, фонари
# ================================================================================================
col = examinable(PROPS, "AdColumn", (12.0, 0, -10.0), [((0, 1.7, 0), (1.5, 3.4, 1.5), None)], DLG_Q["ad_column"],
                 "Посмотреть афиши", model="sq_ad_column")
# Афиши наклеены прямо на цилиндр тумбы (развёртка sq_ad_column_wrap.png).
S.node("PosterWrap", "MeshInstance3D", PROPS, {
    "transform": tf((12.0, 1.55, -10.0)),
    "mesh": S.sub("CylinderMesh", {"material": picture_mat("sq_ad_column_wrap.png", rough=0.9), "top_radius": "0.528",
                                   "bottom_radius": "0.528", "height": "2.4", "radial_segments": "40", "rings": "1",
                                   "cap_top": "false", "cap_bottom": "false"})})
for i, (x, z) in enumerate([(-17.5, -15), (-17.5, 4), (-17.5, 17), (17.5, -15), (17.5, 6), (17.5, 17)]):
    prop(PROPS, f"Planter{i}", (x, 0, z), [((0, 0.6, 0), (1.6, 1.2, 1.6), None)], model="sq_planter")
    prop(PROPS, f"Tree{i}", (x, 0.7, z), [], collide=False, model="sq_tree_bare")
    S.nodes[-1] = S.nodes[-1].replace(tf((x, 0.7, z)), tf((x, 0.7, z), RNG.uniform(0, 360)))
for i, x in enumerate((-4.5, -2.25, 2.25, 4.5)):
    prop(PROPS, f"Bollard{i}", (x, 0, 22.6), [((0, 0.45, 0), (0.4, 0.9, 0.4), None)], model="sq_bollard")

LIGHTS = S.node("Lights", "Node3D")
LAMPS = [(-18, -18), (-18, -6), (-18, 7), (-18, 18), (18, -18), (18, -6), (18, 7), (18, 18),
         (-4.6, 6.6), (4.6, -2.6), (-4.0, 28), (4.0, 31), (-6.0, -19.2), (6.0, -19.2)]
SHADOWED = {8, 9, 12, 13}
FLICKERING = {1, 10}
LAMP_LIGHTS = []
for i, (x, z) in enumerate(LAMPS):
    prop(PROPS, f"Lamp{i}", (x, 0, z), [((0, 2.2, 0), (0.3, 4.4, 0.3), None)], model="sq_street_lamp")
    props = {"transform": tf((x, 4.05, z)), "light_color": color(1.0, 0.72, 0.42), "light_energy": "2.4",
             "omni_range": "13.0", "omni_attenuation": "1.0"}
    if i in SHADOWED:
        props.update({"shadow_enabled": "true", "shadow_bias": "0.08", "shadow_normal_bias": "1.5",
                      "shadow_blur": "1.0"})
    if i in FLICKERING:
        props.update({"script": FLICKER, "buzz": SND("sfx/flicker_buzz.wav"), "min_gap": "2.5", "max_gap": "8.0"})
    else:
        props.update({"script": R_LIGHT, "reality_color": color(1.0, 0.72, 0.42), "reality_energy": "2.4",
                      "memory_color": color(1.0, 0.82, 0.55), "memory_energy": "1.8"})
    LAMP_LIGHTS.append(S.node(f"LampLight{i}", "OmniLight3D", LIGHTS, props))

# Гирлянды (только в воспоминании: праздничный вечер).
GARL = S.node("Garlands", "Node3D", MEM)
BULB = S.sub("SphereMesh", {"material": SQ["bulb"], "radius": "0.06", "height": "0.12", "radial_segments": "8",
                            "rings": "4"})
for g, (a, b) in enumerate([((-4.8, 5.2, 24), (4.8, 5.2, 28)), ((-4.8, 5.2, 30), (4.8, 5.2, 34)),
                            ((-18, 4.3, -6), (-4.6, 4.3, 6.6)), ((18, 4.3, -6), (4.6, 4.3, -2.6)),
                            ((21.6, 3.6, -7.0), (21.6, 3.6, -1.0))]):
    n = 16
    pts = []
    for k in range(n + 1):
        t = k / n
        p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        p[1] -= math.sin(t * math.pi) * 0.8
        pts.append(p)
        S.node(f"Bulb{g}_{k}", "MeshInstance3D", GARL, {"transform": tf((p[0], p[1] - 0.07, p[2])), "mesh": BULB})
    # Провод между лампочками (лампочки висят на нём).
    for k in range(n):
        p0, p1 = pts[k], pts[k + 1]
        d = [p1[i] - p0[i] for i in range(3)]
        ln = math.sqrt(sum(v * v for v in d))
        yaw = math.degrees(math.atan2(d[0], d[2]))
        pitch = -math.degrees(math.asin(d[1] / ln))
        mid = tuple((p0[i] + p1[i]) / 2 for i in range(3))
        S.node(f"Wire{g}_{k}", "MeshInstance3D", GARL, {"transform": tf(mid, yaw, pitch),
                                                        "mesh": box_mesh((0.012, 0.012, ln + 0.01), SQ["wire"])})

# ================================================================================================
# Уличные мелочи (Poly Haven CC0 и велосипеды из build_square_props.py): урны, гидрант,
# электрощиты, ящики, клумбы у кафе, велосипеды, мусор и размокшие газеты (в настоящем).
# ================================================================================================
CLUTTER = S.node("Clutter", "Node3D", PROPS)
for i, (x, z, yaw) in enumerate([(-18.75, -5.2, 90), (18.75, 7.9, -90), (-3.9, 28.6, 90), (18.75, -17.0, -90)]):
    deco(MEM, f"Bin{i}", "metal_trash_can/clean", (x, 0, z), yaw=yaw, collide=(0.6, 0.9, 0.6))
    deco(REAL, f"BinRust{i}", "metal_trash_can/rust", (x, 0, z), yaw=yaw + 8, collide=(0.6, 0.9, 0.6))
deco(CLUTTER, "Hydrant", "fire_hydrant/aged", (19.6, 0, -13.4), yaw=-90, collide=(0.3, 0.8, 0.3))
for i, (x, z, yaw) in enumerate([(-21.74, 13.0, 90), (21.74, 12.0, -90), (-21.74, -13.0, 90)]):
    deco(CLUTTER, f"UtilityBox{i}", "utility_box_01", (x, 0, z), yaw=yaw, collide=(0.52, 1.12, 0.43))
for i, (x, y, z, yaw) in enumerate([(-15.9, 0, -3.5, 10), (-15.9, 0.35, -3.45, -6), (-16.0, 0, -8.6, 80)]):
    deco(CLUTTER, f"Crate{i}", "wooden_crate_01", (x, y, z), yaw=yaw, collide=(0.82, 0.35, 0.41) if y == 0 else None)
for i, z in enumerate((-5.6, -2.4)):
    deco(CLUTTER, f"CafePlanter{i}", "planter_box_01", (21.55, 0, z), yaw=90, collide=(0.41, 0.43, 0.92))
for i, (mdl, x, z, yaw) in enumerate([("sq_bicycle", -18.45, 5.9, 4), ("sq_bicycle_red", 17.35, -17.0, 176),
                                      ("sq_bicycle", 20.9, 0.9, 182), ("sq_bicycle_red", -3.7, 25.0, 2)]):
    prop(CLUTTER, f"Bicycle{i}", (x, 0, z), [((0, 0.5, 0), (0.25, 1.0, 1.6), None)], yaw=yaw, model=mdl)
for i, (x, z, yaw) in enumerate([(20.9, 3.1, 20), (-20.6, -14.6, -30), (-20.7, -15.3, 60)]):
    deco(REAL, f"TrashBag{i}", "trashbag", (x, 0, z), yaw=yaw, collide=(0.5, 0.5, 0.5))
deco(REAL, "KioskBoxes", "cardboard_box_01", (-15.7, 0, -9.0), yaw=35, collide=(0.4, 0.34, 0.5))
for i, (x, z, yaw) in enumerate([(3.2, -8.4, 30), (-6.5, 9.8, -50), (9.6, 15.5, 80), (-12.0, 4.0, 10), (1.5, 21.0, -20)]):
    deco(REAL, f"WetPaper{i}", "office_notepads/a4stack", (x, 0.002, z), yaw=yaw)

# Морось вокруг игрока (только в настоящем).
rain_mesh = S.sub("QuadMesh", {"material": S.sub("StandardMaterial3D", {
    "transparency": "1", "shading_mode": "0", "albedo_color": color(0.7, 0.75, 0.85, 0.35),
    "billboard_mode": "2"}), "size": "Vector2(0.015, 0.45)"})
S.node("Rain", "CPUParticles3D", REAL, {
    "script": RAIN, "min_center_z": "-9.0", "indoor_boxes": "Array[AABB]([AABB(22, -1, -10, 8.5, 6, 12), AABB(-5.2, -2.5, -35.8, 10.4, 9, 13.4), AABB(-15.8, -1, 12.75, 11.6, 5, 2.5)])", "amount": "1400", "lifetime": "0.9", "preprocess": "1.0", "local_coords": "false",
    "mesh": rain_mesh, "emission_shape": "3", "emission_box_extents": vec3(13, 0.5, 13),
    "direction": vec3(0.08, -1, 0.04), "spread": "3.0", "initial_velocity_min": "11.0",
    "initial_velocity_max": "14.0", "gravity": vec3(0, -9.8, 0)})

# ================================================================================================
# Смотритель: станции по флагам прогресса.
# ================================================================================================
care = S.node("Caretaker", "StaticBody3D", ".", {"transform": tf((3.6, 0, 7.6)), "script": CARETAKER,
                                                  "stations": 'NodePath("../CaretakerStations")',
                                                  "appear_sound": SND("sfx/hollow_whisper.wav")},
              node_paths=["stations"])
S.node("Model", None, care, instance=MODEL("sq_caretaker"))
S.node("Collision", "CollisionShape3D", care, {"transform": tf((0, 0.95, 0)),
                                               "shape": S.sub("CapsuleShape3D", {"radius": "0.35", "height": "1.9"})})
S.node("OnScreen", "VisibleOnScreenNotifier3D", care, {"aabb": "AABB(-0.6, 0, -0.6, 1.2, 2.1, 1.2)"})
STATIONS = S.node("CaretakerStations", "Node3D", ".")
for k, (pos, yaw, need) in enumerate([((5.4, 0, 7.4), 200, ""), ((2.4, 0, 18.4), 160, "square_minute_hand"),
                                      ((5.2, 0, -18.2), 200, "square_hour_hand"),
                                      ((3.0, 0, -19.0), 180, "square_clock_solved")]):
    props = {"transform": tf(pos, yaw), "metadata/greet": DLG_Q[f"c{k}_greet"], "metadata/talk": DLG_Q[f"c{k}_talk"]}
    if need:
        props["metadata/required_flag"] = f'&"{need}"'
    S.node(f"Station{k}", "Marker3D", STATIONS, props)

# ================================================================================================
# The Empty Crowd: застывшие люди (только в MEMORY) и The Hollow среди них.
# ================================================================================================
CROWD_NODE = S.node("Crowd", "Node3D", MEM)
MODELS = ["sq_person_coat", "sq_person_walk", "sq_person_woman", "sq_person_umbrella", "sq_person_old",
          "sq_person_child", "sq_person_woman"]


def free_spot(x, z):
    if math.hypot(x, z - 2) < 9.2:                     # фонтан и скамейки
        return False
    if -16.5 < x < -3.5 and 11.5 < z < 17.5:          # трамвай
        return False
    if -3.5 < x < 3.5 and 15 < z < 19:                # остановка
        return False
    if -17 < x < -10 and -9.5 < z < -2.5:             # киоск
        return False
    if 10 < x < 14 and -12 < z < -8:                  # тумба
        return False
    if abs(x) < 4.5 and z < -17.5:                    # ступени ратуши
        return False
    if abs(abs(x) - 17.5) < 1.6:                      # кадки с деревьями
        return False
    return True


figures = 0
for gx in range(-16, 17, 3):
    for gz in range(-15, 21, 3):
        x, z = gx + RNG.uniform(-1.0, 1.0), gz + RNG.uniform(-1.0, 1.0)
        if not free_spot(x, z) or RNG.random() < 0.35:
            continue
        figures += 1
        mdl = MODELS[figures % len(MODELS)]
        body = S.node(f"Figure{figures}", "StaticBody3D", CROWD_NODE,
                      {"transform": tf((x, 0, z), 180 + RNG.uniform(-12, 12))})
        S.node("Model", None, body, instance=MODEL(mdl))
        S.node("Shape", "CollisionShape3D", body, {"transform": tf((0, 0.9, 0)), "shape": box_shape((0.55, 1.8, 0.45))})

S.node("Hollow", None, ".", {"transform": tf((0, 0, -12))}, instance=HOLLOW)
SPOTS = S.node("HollowSpots", "Node3D", ".")
spot_n = 0
for gx in range(-18, 19, 6):
    for gz in range(-16, 21, 6):
        if free_spot(gx, gz):
            S.node(f"Spot{spot_n}", "Marker3D", SPOTS, {"transform": tf((gx, 0, gz))})
            spot_n += 1
for p in ((0, 0, 26), (0, 0, 31), (-12, 0, 20), (12, 0, 20)):
    S.node(f"Spot{spot_n}", "Marker3D", SPOTS, {"transform": tf(p)})
    spot_n += 1
S.node("EmptyCrowd", "Node3D", ".", {
    "script": CROWD, "crowd": 'NodePath("../MemoryOnly/Crowd")', "hollow": 'NodePath("../Hollow")',
    "spots": 'NodePath("../HollowSpots")',
    "lights": "[" + ", ".join(f'NodePath("../{p}")' for p in LAMP_LIGHTS[:10]) + "]",
    "first_dialogue": DLG_Q["crowd_first"], "final_dialogue": DLG_Q["crowd_final"],
    "after_dialogue": DLG_Q["crowd_after"]}, node_paths=["crowd", "hollow", "spots", "lights"])

# Силуэт в окне (REALITY): осматриваемое окно на западной стороне.
examine_zone(".", "WindowWatcher", (-21.85, 2.2, 8.5), (0.2, 2.0, 3.0), DLG_Q["window"], "Посмотреть в окно")

# Свойства корня.
i_root = S.nodes.index(ROOT_PROPS)
S.nodes[i_root] += "\n" + "\n".join([
    'bell_point = NodePath("Static/TownHall/BellPoint")', 'door_point = NodePath("Static/TownHall/DoorPoint")',
    f'arrival_dialogue = {DLG_Q["arrival"]}', f'clock_solved_dialogue = {DLG_Q["hall_open"]}',
    f'tram_open_dialogue = {DLG_Q["tram_open"]}', f'final_dialogue = {DLG_Q["final"]}',
])

S.write(OUT)
print(f"written {OUT}: {len(S.ext)} ext, {len(S.subs)} sub, {len(S.nodes)} nodes, {figures} figures, "
      f"{_win_n[0]} windows, {spot_n} spots")

# Обёртка с игроком и интерфейсом.
GAME = os.path.join(ROOT, "scenes", "main", "square_game.tscn")
with open(GAME, "w", encoding="utf-8") as fh:
    fh.write("""[gd_scene load_steps=4 format=3]

[ext_resource type="PackedScene" path="res://scenes/levels/square.tscn" id="1_level"]
[ext_resource type="PackedScene" path="res://scenes/player/player.tscn" id="2_player"]
[ext_resource type="PackedScene" path="res://scenes/ui/game_ui.tscn" id="3_ui"]

[node name="SquareGame" type="Node3D"]

[node name="Square" parent="." node_paths=PackedStringArray("game_ui") instance=ExtResource("1_level")]
game_ui = NodePath("../GameUI")

[node name="Player" parent="." instance=ExtResource("2_player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.05, 30)

[node name="GameUI" parent="." node_paths=PackedStringArray("player") instance=ExtResource("3_ui")]
player = NodePath("../GameUI/..")
""".replace('player = NodePath("../GameUI/..")', 'player = NodePath("../Player")'))
print(f"written {GAME}")
