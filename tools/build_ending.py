#!/usr/bin/env python3
"""Собирает финальную главу «Внутри THE RECALL»: scenes/levels/ending.tscn, обёртку
scenes/main/ending_game.tscn и диалоги (resources/dialogues/ending/).

Одноразовый генератор; общие функции — tools/level_kit.py, модели en_* — tools/blender/build_archive_props.py.
ВНИМАНИЕ: после ручных правок сцены в редакторе Godot этот скрипт не перезапускать.

Пустота внутри ядра и парящие острова из воспоминаний (верх островов на y = 0):
  Старт                  (0, 0)      r 4.5   Смотритель
  Остров «Дом»           (0, -14)    r 4.5   разорванное семейное фото     мост B1 с юга — только в MEMORY
  Остров «Школа»         (14, -14)   r 4.5   фото класса                   мост B2 с запада — только в REALITY
  Остров «Площадь»       (14, -28)   r 4.5   часы 03:17                    мост B3 с севера — только в MEMORY
  Остров «Комната»       (-3, -28)   r 7     комната Лины / капсула и пульт ядра   мост B4 с востока — обе реальности
Мосты B2..B4 появляются, когда вспомнена предыдущая правда. По краям островов и мостов — невидимые ограждения.
"""
import math
import os
import random

import level_kit
from level_kit import *  # noqa: F401,F403

OUT = os.path.join(ROOT, "scenes", "levels", "ending.tscn")
LEVEL = SCR("levels/ending.gd")
FLAG_ACTION = SCR("interactables/flag_action.gd")
CHOICE = SCR("interactables/ending_choice.gd")
CARETAKER = SCR("npc/caretaker.gd")
DRIFT = SCR("fx/drift.gd")

RNG = random.Random(317)
E, L, C = "Элиас", "Лина", "Смотритель"
set_height(2.8)
level_kit.TRIM = False


def D(dialogue_id, *lines):
    return write_dialogue("ending", dialogue_id, list(lines))


def tf_scaled(pos, sx, sy, sz, yaw=0.0):
    cy, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    rows = [[cy * sx, 0.0, sn * sz], [0.0, sy, 0.0], [-sn * sx, 0.0, cy * sz]]
    vals = [rows[r][c] for r in range(3) for c in range(3)] + list(pos)
    return "Transform3D(" + ", ".join(f(v) for v in vals) + ")"


def tf_roll(pos, roll):
    """Поворот в плоскости XY (циферблат лицом на +Z): roll градусов по часовой стрелке."""
    a = math.radians(-roll)
    c, s = math.cos(a), math.sin(a)
    rows = [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]
    vals = [rows[r][k] for r in range(3) for k in range(3)] + list(pos)
    return "Transform3D(" + ", ".join(f(v) for v in vals) + ")"


# ================================================================================================
# Материалы
# ================================================================================================
EN = {
    "en_rock": mat("en_rock", (0.42, 0.4, 0.38), texture="concrete_floor_worn_001"),
    "home_r": mat("en_home_r", (0.45, 0.45, 0.5), texture="herringbone_parquet"),
    "home_m": mat("en_home_m", (1.0, 0.9, 0.78), texture="herringbone_parquet"),
    "school_r": mat("en_school_r", (0.5, 0.52, 0.56), texture="terrazzo_tiles"),
    "school_m": mat("en_school_m", (1.0, 0.95, 0.88), texture="terrazzo_tiles"),
    "square_r": mat("en_square_r", (0.45, 0.46, 0.5), texture="cobblestone_pavement"),
    "square_m": mat("en_square_m", (0.95, 0.88, 0.78), texture="cobblestone_pavement"),
    "room_r": mat("en_room_r", (0.42, 0.44, 0.48), texture="concrete_floor_worn_001"),
    "room_m": mat("en_room_m", (1.0, 0.88, 0.75), texture="wood_floor_worn"),
    "start_r": mat("en_start_r", (0.4, 0.42, 0.46), texture="concrete_floor_worn_001"),
    "start_m": mat("en_start_m", (0.95, 0.9, 0.85), texture="concrete_floor_worn_001"),
    "bridge_r": mat("en_bridge_r", (0.35, 0.37, 0.42), 0.6, metal=0.3, texture="painted_metal_shutter"),
    "bridge_m": mat("en_bridge_m", (0.95, 0.88, 0.75), texture="oak_veneer_01"),
    "wall_r": mat("en_wall_r", (0.45, 0.47, 0.52), texture="worn_plaster_wall"),
    "wall_m": mat("en_wall_m", (1.0, 0.84, 0.9), texture="beige_wall_002"),
    "home_wall_r": mat("en_home_wall_r", (0.45, 0.46, 0.5), texture="beige_wall_001"),
    "home_wall_m": mat("en_home_wall_m", (1.0, 0.92, 0.8), texture="beige_wall_001"),
    "glow_m": mat("en_glow_m", (1.0, 0.9, 0.7), 0.5, emission=(1.0, 0.85, 0.6), energy=1.5),
    "glow_r": mat("en_glow_r", (0.4, 0.6, 0.9), 0.5, emission=(0.35, 0.6, 1.0), energy=1.5),
    "hand": mat("en_clock_hand", (0.08, 0.08, 0.09), 0.4, metal=0.6),
    "cable": mat("en_cable", (0.04, 0.04, 0.045), 0.5),
    "rug_m": mat("en_rug_m", (0.85, 0.55, 0.6), texture="wool_boucle"),
}
GLOW = (EN["glow_r"], EN["glow_m"])

# ================================================================================================
# Диалоги
# ================================================================================================
REM = ""
DQ = {
    "arrival": D("en_arrival", (E, "Внутри ядра... Это не зал. Это мой город — по кусочкам."),
                 (E, "Пустота. И острова из того, что я помню.")),
    "c0_greet": D("en_c0_greet", (C, "Ты дошёл, Элиас."), (E, "Кто ты? Ты всё время был рядом."),
                  (C, "Тот, кого ты оставил помнить, когда сам решил забыть. Я — это ты."),
                  (C, "Мосты здесь держатся на правде. Вспомни — и пройдёшь.")),
    "c0_talk": D("en_c0_talk", (C, "Первый мост помнит прошлое. Посмотри на него из воспоминания.")),
    "c1_greet": D("en_c1_greet", (C, "Вот и всё, что осталось от города. Комната — и капсула."),
                  (C, "Я не могу выбрать за тебя. Я и есть та часть тебя, которая знает ответ."),
                  (C, "Но решать — тебе.")),
    "c1_talk": D("en_c1_talk", (C, "В воспоминании она ждёт тебя. В настоящем — пульт ядра. Выбирай.")),
    "fall": D("en_fall", (E, "...Опять здесь. Пустота не держит тех, кто не помнит дороги.")),
    "home": D("en_home", (E, "Наша фотография. Та самая, разорванная."),
              (E, "Я сам её порвал. В ту ночь, когда вернулся из больницы один."),
              (E, "Не город её забыл. Это я пытался забыть.")),
    "home_after": D("en_home_after", (E, "Обрывки. Я так и не нашёл последний.")),
    "school": D("en_school", (E, "Второй «Б». Пустое место во втором ряду."),
                (E, "Ядру нужны были воспоминания. Чужие. Даниил Кросс, учителя, соседи..."),
                (E, "Я брал их без спроса. Поэтому город пустой: я забрал у людей их собственные утра.")),
    "school_after": D("en_school_after", (E, "Пустое место. Я знаю, чьё оно.")),
    "school_missing": D("en_school_missing", (E, "Фото класса. Сначала — то, что я порвал дома.")),
    "clock": D("en_clock", (E, "Три семнадцать. Все часы в городе стоят на этом времени."),
               (E, "В три семнадцать ночи мне позвонили из больницы. Я был здесь, в лаборатории."),
               (E, "Записывал её голос с диктофона. Я не успел."),
               (E, "И я остановил время — чтобы не наступило утро, в котором её нет.")),
    "clock_after": D("en_clock_after", (E, "Стрелки не сдвинутся. Пока я их держу.")),
    "clock_missing": D("en_clock_missing", (E, "Часы. Не сейчас — я ещё не всё вспомнил.")),
    "truths": D("en_truths", (E, "Теперь я помню всё."), (E, "Последний мост. Там — её комната.")),
    "hollow": D("en_hollow", (E, "Оно... говорит её голосом."),
                (E, "Ты — всё, что я не хотел помнить. Обрывки. Чужие голоса."),
                (E, "Я больше не убегаю.")),
    "lina_locked": D("en_lina_locked", (L, "Пап, подожди. Ты ещё не всё вспомнил.")),
    "lina_ask": D("en_lina_ask", (L, "Пап, останься. Здесь всегда будет четырнадцатое марта, и ты успеешь."),
                  (E, "Если я останусь... я забуду себя."), (L, "Зато не забудешь меня."),
                  (REM, "(Нажмите E ещё раз, чтобы остаться с ней навсегда.)")),
    "lina_wrong": D("en_lina_wrong", (E, "Её здесь нет. В настоящем — только капсула.")),
    "console_locked": D("en_console_locked", (E, "Пульт ядра. Рука не поднимается — я ещё не всё вспомнил.")),
    "console_ask": D("en_console_ask", (E, "Пульт ядра. Одна кнопка: «ОТКЛЮЧИТЬ THE RECALL»."),
                     (E, "Город исчезнет. И она — вместе с ним."),
                     (REM, "(Нажмите E ещё раз, чтобы отключить ядро.)")),
    "console_wrong": D("en_console_wrong", (E, "В воспоминании здесь только её комната. Пульт — в настоящем.")),
    "capsule": D("en_capsule", (E, "Капсула. Внутри — я. Сколько я здесь стою?")),
    "drawing": D("en_drawing", (E, "«Папа и Лина». Она рисовала меня выше дома.")),
    "ending_a": D("en_ending_a", (E, "Прости меня, Лина. Я не пришёл тогда."),
                  (E, "Но я больше не буду держать тебя здесь."),
                  (REM, "(Свет гаснет — остров за островом.)"),
                  (E, "Тишина. Холодный свет лаборатории. Я открываю глаза."),
                  (E, "Её нет. Я помню её. Этого должно хватить.")),
    "ending_b": D("en_ending_b", (L, "Ты остаёшься? Правда?"), (E, "Правда."),
                  (REM, "(Где-то далеко гаснут острова — дом, школа, площадь.)"),
                  (L, "Пап, расскажи, как ты жил без меня?"), (E, "Я... не помню."),
                  (L, "А как тебя зовут?"), (E, "...")),
    "ending_c": D("en_ending_c", (E, "Я отпускаю тебя, Лина. Но одно оставлю себе."),
                  (REM, "(Ядро гаснет. В темноте горит только ночник.)"),
                  (L, "Пап, не грусти. Если я усну надолго — ты всё равно живи. И включай мне звёзды."),
                  (E, "Обещаю. Каждую ночь.")),
}

# ================================================================================================
# Корень, окружение
# ================================================================================================
S.node("Ending", "Node3D", None, {"script": LEVEL}, node_paths=["game_ui", "hollow", "lina_choice", "console_choice",
                                                              "islands", "core_lights", "night_light"])
ROOT_PROPS = S.nodes[-1]
env_r = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.015, 0.02, 0.035),
    "ambient_light_source": "2", "ambient_light_color": color(0.35, 0.4, 0.55), "ambient_light_energy": "1.0",
    "tonemap_mode": "2", "glow_enabled": "true", "glow_intensity": "0.8", "glow_bloom": "0.1",
    "fog_enabled": "true", "fog_light_color": color(0.04, 0.05, 0.09), "fog_density": "0.025"})
env_m = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.42, 0.36, 0.33),
    "ambient_light_source": "2", "ambient_light_color": color(0.95, 0.82, 0.7), "ambient_light_energy": "0.4",
    "tonemap_mode": "2", "glow_enabled": "true", "glow_intensity": "0.6", "glow_bloom": "0.08",
    "fog_enabled": "true", "fog_light_color": color(0.6, 0.5, 0.44), "fog_density": "0.011"})
S.node("WorldEnvironment", "WorldEnvironment", ".", {
    "environment": env_r, "script": R_ENV, "reality_environment": env_r, "memory_environment": env_m})
# Мягкий «лунный» свет без теней: чтобы острова читались в REALITY и не тонули в тумане в MEMORY.
S.node("MoonLight", "DirectionalLight3D", ".", {
    "transform": tf((0, 20, 0), 35, -50), "light_color": color(0.55, 0.65, 0.95), "light_energy": "0.55",
    "shadow_enabled": "false", "script": R_LIGHT,
    "reality_color": color(0.55, 0.65, 0.95), "reality_energy": "0.55",
    "memory_color": color(1.0, 0.85, 0.7), "memory_energy": "0.2"})
S.node("Ambience", "Node", ".", {
    "script": R_AMB, "reality_stream": SND("ambience/ambience_ending_reality.ogg"),
    "memory_stream": SND("ambience/ambience_ending_memory.ogg"), "volume_db": "-6.0"})

STATIC = S.node("Static", "Node3D")
PROPS = S.node("Props", "Node3D")
LIGHTS = S.node("Lights", "Node3D")
ISLANDS = S.node("Islands", "Node3D")
REAL = reality_group(".", "RealityOnly", REALITY)
MEM = reality_group(".", "MemoryOnly", MEMORY)

# ================================================================================================
# Острова и мосты
# ================================================================================================
# name, center, radius, floor (r, m), направления мостов (углы в градусах: 0 = +X, 90 = -Z)
ISL = [
    ("Start", (0.0, 0.0), 4.5, ("start_r", "start_m"), [90]),
    ("Home", (0.0, -14.0), 4.5, ("home_r", "home_m"), [270, 0]),
    ("School", (14.0, -14.0), 4.5, ("school_r", "school_m"), [180, 90]),
    ("Square", (14.0, -28.0), 4.5, ("square_r", "square_m"), [270, 180]),
    ("Room", (-3.0, -28.0), 7.0, ("room_r", "room_m"), [0]),
]
LIGHT_N = [0]
CORE_LIGHTS = []


def light(pos, r_col, r_en, m_col, m_en, rng=9.0, shadow=False):
    LIGHT_N[0] += 1
    props = {"transform": tf(pos), "omni_range": f(rng), "omni_attenuation": "1.1",
             "light_color": color(*r_col), "light_energy": f(r_en), "script": R_LIGHT,
             "reality_color": color(*r_col), "reality_energy": f(r_en),
             "memory_color": color(*m_col), "memory_energy": f(m_en),
             "distance_fade_enabled": "true", "distance_fade_begin": "26.0", "distance_fade_length": "6.0"}
    if shadow:
        props.update({"shadow_enabled": "true", "shadow_bias": "0.06", "shadow_normal_bias": "1.2",
                      "shadow_blur": "1.0", "distance_fade_shadow": "16.0"})
    path = S.node(f"Light{LIGHT_N[0]}", "OmniLight3D", LIGHTS, props)
    CORE_LIGHTS.append(path)
    return path


COLD, WARM = (0.55, 0.68, 1.0), (1.0, 0.82, 0.62)
WALL_H = 1.8          # невидимые ограждения выше прыжка (0.9 м)
for k, (name, (cx, cz), r, (fr, fm), bridges) in enumerate(ISL):
    node = S.node(name, "StaticBody3D", STATIC, {"transform": tf((cx, 0, cz)), "metadata/surface": '&"concrete"'})
    S.node("Floor", "MeshInstance3D", node, {"transform": tf((0, -0.1, 0)), "script": R_MAT,
                                             "reality_material": EN[fr], "memory_material": EN[fm],
                                             "mesh": S.sub("CylinderMesh", {"material": EN[fr], "top_radius": f(r),
                                                                            "bottom_radius": f(r),
                                                                            "height": "0.2", "radial_segments": "40"},
                                                           key=("isl", r, fr))})
    S.node("Collision", "CollisionShape3D", node, {"transform": tf((0, -0.1, 0)), "shape": S.sub(
        "CylinderShape3D", {"radius": f(r), "height": "0.2"}, key=("islc", r))})
    S.node("Base", None, node, {"transform": tf_scaled((0, -0.2, 0), r, r * 0.9, r, k * 37)},
           instance=MODEL("en_island"))
    # Невидимое ограждение по краю, с проходами к мостам.
    seg_n = 28
    for i in range(seg_n):
        a = (i + 0.5) / seg_n * 360.0
        if any(abs((a - b + 180) % 360 - 180) < math.degrees(1.3 / r) for b in bridges):
            continue
        ar = math.radians(a)
        px, pz = math.cos(ar) * (r + 0.1), -math.sin(ar) * (r + 0.1)
        seg_len = 2 * math.pi * (r + 0.1) / seg_n + 0.05
        S.node(f"Rail{i}", "CollisionShape3D", node, {"transform": tf((px, WALL_H / 2, pz), a + 90),
                                                      "shape": box_shape((seg_len, WALL_H, 0.15))})
    S.node(name, "Marker3D", ISLANDS, {"transform": tf((cx, 0.05, cz)), "metadata/radius": f(r)})
    if name != "Room":
        light((cx, 3.4, cz), COLD, 1.6, WARM, 1.3, 10.0, shadow=(name == "Start"))


def bridge(name, a, b, width, reality_state=None, flag=None):
    """Мост от точки a до b (x, z) по прямой вдоль оси. reality_state: REALITY / MEMORY / None — обе."""
    parent = "."
    if flag:
        parent = flag_group(parent, f"{name}Flag", flag)
    if reality_state is not None:
        parent = reality_group(parent, f"{name}Reality", reality_state)
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    yaw = math.degrees(math.atan2(-(b[0] - a[0]), -(b[1] - a[1])))
    c = ((a[0] + b[0]) / 2, -0.08, (a[1] + b[1]) / 2)
    body = S.node(name, "StaticBody3D", parent, {"transform": tf(c, yaw), "metadata/surface": '&"bridge"'})
    mat_r, mat_m = EN["bridge_r"], EN["bridge_m"]
    S.node("Deck", "MeshInstance3D", body, {"script": R_MAT, "reality_material": mat_r, "memory_material": mat_m,
                                            "mesh": box_mesh((width, 0.16, length + 1.2), mat_r)})
    S.node("Collision", "CollisionShape3D", body, {"shape": box_shape((width, 0.16, length + 1.2))})
    for side in (-1, 1):
        x = side * (width / 2 - 0.04)
        # Поручень (виден) и невидимое ограждение выше прыжка.
        S.node(f"RailMesh{side}", "MeshInstance3D", body, {
            "transform": tf((x, 0.95, 0)), "script": R_MAT, "reality_material": EN["glow_r"],
            "memory_material": EN["glow_m"], "mesh": box_mesh((0.05, 0.05, length + 1.0), EN["glow_r"])})
        for zz in range(int(length // 1.5) + 1):
            z = -length / 2 - 0.3 + zz * 1.5
            S.node(f"Post{side}_{zz}", "MeshInstance3D", body, {
                "transform": tf((x, 0.5, z)), "mesh": box_mesh((0.05, 0.9, 0.05), EN["cable"])})
        S.node(f"Fence{side}", "CollisionShape3D", body, {"transform": tf((side * (width / 2 + 0.05), WALL_H / 2, 0)),
                                                          "shape": box_shape((0.12, WALL_H, length + 1.2))})
    return body


BRIDGE_W = 1.8
bridge("BridgeHome", (0.0, -4.2), (0.0, -9.8), BRIDGE_W, MEMORY)
bridge("BridgeSchool", (4.2, -14.0), (9.8, -14.0), BRIDGE_W, REALITY, "ending_truth_home")
bridge("BridgeSquare", (14.0, -18.2), (14.0, -23.8), BRIDGE_W, MEMORY, "ending_truth_school")
bridge("BridgeRoom", (9.8, -28.0), (3.7, -28.0), BRIDGE_W, None, "ending_truth_clock")

# ================================================================================================
# Старт: Смотритель
# ================================================================================================
care = S.node("Caretaker", "StaticBody3D", ".", {"transform": tf((-2.0, 0, -1.5)), "script": CARETAKER,
                                                  "stations": 'NodePath("../CaretakerStations")',
                                                  "met_flag": '&"ending_caretaker_met"',
                                                  "appear_sound": SND("sfx/hollow_whisper.wav")},
              node_paths=["stations"])
S.node("Model", None, care, instance=MODEL("sq_caretaker"))
S.node("Collision", "CollisionShape3D", care, {"transform": tf((0, 0.95, 0)),
                                               "shape": S.sub("CapsuleShape3D", {"radius": "0.35", "height": "1.9"})})
S.node("OnScreen", "VisibleOnScreenNotifier3D", care, {"aabb": "AABB(-0.6, 0, -0.6, 1.2, 2.1, 1.2)"})
STATIONS = S.node("CaretakerStations", "Node3D", ".")
for k, (pos, yaw, need) in enumerate([((-2.0, 0, -1.5), 35, ""), ((2.0, 0, -32.5), 215, "ending_truths_done")]):
    props = {"transform": tf(pos, yaw), "metadata/greet": DQ[f"c{k}_greet"], "metadata/talk": DQ[f"c{k}_talk"]}
    if need:
        props["metadata/required_flag"] = f'&"{need}"'
    S.node(f"Station{k}", "Marker3D", STATIONS, props)


# ================================================================================================
# Фрагменты правды
# ================================================================================================
def fragment_wall(name, center, size, yaw, reality):
    """Обломок стены (стоит на острове): коробка с коллизией."""
    return solid(STATIC, name, center, size, reality[0], reality=reality, yaw=yaw)


def truth(name, pos, size, flag, done, after, required=(), missing=None, prompt="Осмотреть"):
    props = {"script": FLAG_ACTION, "prompt": f'"{prompt}"', "set_flag": f'&"{flag}"',
             "done_dialogue": done, "after_dialogue": after}
    if required:
        props["required_flags"] = "Array[StringName]([" + ", ".join(f'&"{x}"' for x in required) + "])"
        props["missing_dialogue"] = missing
    path = S.node(name, "StaticBody3D", PROPS, {"transform": tf(pos), **props})
    S.node("Collision", "CollisionShape3D", path, {"shape": box_shape(size)})
    return path


HOME_WALL = (EN["home_wall_r"], EN["home_wall_m"])
# «Дом»: обломок стены гостиной, разорванное фото, диван, дверь.
fragment_wall("HomeWall", (1.0, 1.3, -16.2), (3.2, 2.6, 0.18), 0, HOME_WALL)
picture(PROPS, "TornPhoto", (1.0, 1.55, -16.1), (0.7, 0.51), "family_photo_torn.jpg")
truth("TruthHome", (1.0, 1.55, -16.0), (0.8, 0.6, 0.12), "ending_truth_home", DQ["home"], DQ["home_after"],
      prompt="Осмотреть фотографию")
prop(PROPS, "HomeSofa", (-1.6, 0, -13.2), [((0, 0.42, 0), (2.0, 0.84, 0.9), None)], yaw=0, model="sofa")
prop(PROPS, "HomeLamp", (2.6, 0, -13.0), [((0, 0.5, 0), (0.4, 1.0, 0.4), None)], yaw=-30, model="nightstand")
S.node("HomeDoor", None, PROPS, {"transform": tf((-2.9, 0, -15.6), 60)}, instance=MODEL("door_panel"))

# «Школа»: парта со стулом, обломок стены с фото класса.
SCHOOL_WALL = (EN["wall_r"], EN["home_wall_m"])
fragment_wall("SchoolWall", (14.0, 1.3, -16.4), (3.4, 2.6, 0.18), 0, SCHOOL_WALL)
picture(PROPS, "ClassPhoto", (14.0, 1.55, -16.3), (1.15, 0.72), "class_photo_missing.jpg")
truth("TruthSchool", (14.0, 1.55, -16.2), (1.25, 0.8, 0.12), "ending_truth_school", DQ["school"],
      DQ["school_after"], ["ending_truth_home"], DQ["school_missing"], prompt="Осмотреть фото класса")
prop(PROPS, "SchoolDesk", (13.2, 0, -13.2), [((0, 0.38, 0), (1.2, 0.76, 0.6), None)], yaw=180, model="school_desk")
prop(PROPS, "SchoolChair", (13.2, 0, -12.4), [((0, 0.42, 0), (0.45, 0.84, 0.45), None)], yaw=180,
     model="school_chair")

# «Площадь»: столб с циферблатом 03:17, скамья, кусок брусчатки уже есть.
solid(STATIC, "ClockPillar", (14.0, 1.5, -30.6), (0.9, 3.0, 0.9), EN["wall_r"], reality=SCHOOL_WALL)
FACE_Z = -30.6 + 0.46
picture(PROPS, "ClockFace", (14.0, 2.1, FACE_Z), (0.8, 0.8), "sq_clock_face.png")
hour_angle = (3 + 17 / 60) * 30.0
minute_angle = 17 * 6.0
for nm, ang, ln, w in (("HourHand", hour_angle, 0.2, 0.035), ("MinuteHand", minute_angle, 0.3, 0.022)):
    pivot = S.node(nm, "Node3D", PROPS, {"transform": tf_roll((14.0, 2.1, FACE_Z + 0.015), ang)})
    S.node("Mesh", "MeshInstance3D", pivot, {"transform": tf((0, ln / 2 - 0.04, 0)), "mesh": S.sub(
        "BoxMesh", {"material": EN["hand"], "size": vec3(w, ln, 0.01)}, key=("hand", nm))})
truth("TruthClock", (14.0, 2.1, FACE_Z + 0.05), (0.85, 0.85, 0.1), "ending_truth_clock", DQ["clock"],
      DQ["clock_after"], ["ending_truth_school"], DQ["clock_missing"], prompt="Осмотреть часы")
prop(PROPS, "SquareBench", (12.0, 0, -26.0), [((0, 0.4, 0), (1.8, 0.8, 0.6), None)], yaw=90, model="sq_bench")
prop(PROPS, "SquareLamp", (16.6, 0, -26.5), [((0, 1.5, 0), (0.3, 3.0, 0.3), None)], yaw=0, model="sq_street_lamp")

# ================================================================================================
# Комната: MEMORY — комната Лины, REALITY — капсула Элиаса и пульт ядра
# ================================================================================================
ROOM_WALL = (EN["wall_r"], EN["wall_m"])
wall_x(STATIC, -34.4, -34.2, -9.6, 1.5, (), ROOM_WALL)        # задняя стена (до угла, без щели)
wall_z(STATIC, -9.6, -9.4, -34.2, -24.5, (), ROOM_WALL)        # западная стена
mem_room = MEM
S.node("Rug", "MeshInstance3D", mem_room, {"transform": tf((-4.5, 0.01, -29.0)),
                                           "mesh": box_mesh((3.0, 0.01, 2.2), EN["rug_m"])})
prop(mem_room, "Bed", (-7.6, 0, -30.5), [((0, 0.3, 0), (1.0, 0.6, 2.0), None)], yaw=90, model="bed_single_kid")
prop(mem_room, "Nightstand", (-8.9, 0, -32.6), [((0, 0.25, 0), (0.45, 0.5, 0.4), None)], yaw=90,
     model="nightstand_small")
S.node("NightLamp", None, mem_room, {"transform": tf((-8.9, 0.5, -32.6), 90)}, instance=MODEL("ar_nightlight"))
prop(mem_room, "KidDesk", (-2.5, 0, -33.7), [((0, 0.36, 0), (1.0, 0.72, 0.55), None)], yaw=0, model="kid_desk")
prop(mem_room, "Toys", (-5.5, 0, -33.6), [((0, 0.2, 0), (0.6, 0.4, 0.4), None)], yaw=0, model="toys")
examine_zone(mem_room, "Drawing", (-5.0, 1.55, -34.12), (0.62, 0.48, 0.06), DQ["drawing"], "Осмотреть рисунок")
picture(mem_room, "DrawingPic", (-5.0, 1.55, -34.18), (0.6, 0.45), "drawing_papa_lina.png")
picture(mem_room, "DrawingHouse", (-9.38, 1.5, -27.5), (0.5, 0.38), "drawing_lina_house.png", yaw=90)
lina = S.node("Lina", "StaticBody3D", mem_room, {
    "transform": tf((-5.0, 0, -29.6), 90), "script": CHOICE, "choice": '&"stay"', "prompt": '"Поговорить с Линой"',
    "action_prompt": '"Остаться с Линой"', "confirm_prompt": '"Остаться навсегда"',
    "required_flags": 'Array[StringName]([&"ending_truths_done"])', "required_state": "1",
    "locked_dialogue": DQ["lina_locked"], "ask_dialogue": DQ["lina_ask"], "wrong_state_dialogue": DQ["lina_wrong"]})
S.node("Model", None, lina, instance=MODEL("en_lina"))
S.node("Collision", "CollisionShape3D", lina, {"transform": tf((0, 0.62, 0)), "shape": S.sub(
    "CapsuleShape3D", {"radius": "0.28", "height": "1.24"})})
night = S.node("NightLight", "OmniLight3D", LIGHTS, {
    "transform": tf((-8.9, 0.9, -32.3)), "light_color": color(0.55, 0.8, 1.0), "light_energy": "1.2",
    "omni_range": "5.0", "script": R_LIGHT, "reality_color": color(0.55, 0.8, 1.0), "reality_energy": "0.0",
    "memory_color": color(0.55, 0.8, 1.0), "memory_energy": "1.2"})
STAR_MAT = S.ext_res("Material", "res://assets/materials/fx/nightlight_star.tres")
for k in range(30):                                            # звёзды ночника на стенах
    on_back = k % 2 == 0
    if on_back:
        pos, yaw = (RNG.uniform(-8.8, 1.0), RNG.uniform(1.2, 2.6), -34.18), 0
    else:
        pos, yaw = (-9.38, RNG.uniform(1.2, 2.6), RNG.uniform(-33.8, -25.0)), 90
    s = RNG.uniform(0.12, 0.2)
    S.node(f"Star{k}", "MeshInstance3D", mem_room, {"transform": tf(pos, yaw), "mesh": S.sub(
        "QuadMesh", {"material": STAR_MAT, "size": f"Vector2({f(s)}, {f(s)})"}, key=("star", round(s, 2)))})

real_room = REAL
examinable(real_room, "Capsule", (-7.6, 0, -30.5), [((0, 1.0, 0), (1.1, 2.0, 1.1), None)], DQ["capsule"],
           "Осмотреть капсулу", yaw=90, model="ar_capsule")
S.node("Sleeper", None, real_room, {"transform": tf((-7.6, 0.12, -30.5), 90)}, instance=MODEL("en_elias_sleeper"))
for k, (a, b) in enumerate((((-7.0, -30.9), (-3.0, -33.0)), ((-7.0, -30.2), (-2.0, -33.0)),
                            ((-8.2, -31.0), (-9.0, -34.0)))):
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    yaw = math.degrees(math.atan2(-(b[0] - a[0]), -(b[1] - a[1])))
    mesh(real_room, f"Cable{k}", ((a[0] + b[0]) / 2, 0.03, (a[1] + b[1]) / 2), (0.06, 0.05, ln), EN["cable"], yaw=yaw)
S.node("CoreHum", "AudioStreamPlayer3D", real_room, {"transform": tf((-2.5, 1.2, -33.9)), "stream": SND("sfx/core_hum_loop.ogg"),
                                                 "autoplay": "true", "volume_db": "-8.0", "unit_size": "4.0",
                                                 "max_distance": "18.0", "bus": '&"SFX"'})
console = S.node("Console", "StaticBody3D", real_room, {
    "transform": tf((-2.5, 0, -33.4)), "script": CHOICE, "choice": '&"shutdown"', "prompt": '"Осмотреть пульт ядра"',
    "action_prompt": '"Отключить ядро"', "confirm_prompt": '"Отключить THE RECALL"',
    "required_flags": 'Array[StringName]([&"ending_truths_done"])', "required_state": "0",
    "locked_dialogue": DQ["console_locked"], "ask_dialogue": DQ["console_ask"],
    "wrong_state_dialogue": DQ["console_wrong"]})
S.node("Model", None, console, instance=MODEL("ar_console"))
S.node("Collision", "CollisionShape3D", console, {"transform": tf((0, 0.6, 0)), "shape": box_shape((1.4, 1.2, 0.8))})
picture(real_room, "CoreScreen", (-2.5, 1.55, -33.75), (0.6, 0.38), "ar_screen_core.png", emission=1.2)
light((-4.0, 2.6, -28.5), COLD, 1.7, WARM, 1.5, 10.0, shadow=True)
light((1.0, 2.6, -27.0), COLD, 1.2, WARM, 1.1, 8.0)
light((-2.5, 1.4, -32.6), (1.0, 0.25, 0.2), 1.0, WARM, 0.0, 4.0)

S.node("HollowEnd", None, ".", {"transform": tf((2.4, 0, -24.2), -130)}, instance=HOLLOW)

# ================================================================================================
# Парящие обломки города вдали (медленно плывут)
# ================================================================================================
DEBRIS = S.node("Debris", "Node3D", ".")
for k, (model, pos) in enumerate((("ar_server_rack", (-13, -2.5, -8)), ("sq_tram_stop", (24, -1.5, -6)),
                                   ("school_chair", (24, 1.5, -22)), ("sq_bench", (-15, 0.5, -20)),
                                   ("ar_file_cabinet", (6, -4, -40)), ("chair", (-14, 2.5, -36)),
                                   ("sq_clock_gear_2", (26, 3.0, -34)), ("door_panel", (8, -3.0, 6)),
                                   ("sq_planter", (-10, -1.0, 6)), ("ar_capsule_broken", (22, -3.5, -40)))):
    n = S.node(f"Drift{k}", "Node3D", DEBRIS, {"transform": tf(pos, RNG.uniform(0, 360), RNG.uniform(-25, 25)),
                                                "script": DRIFT, "seed": str(k)})
    S.node("Model", None, n, instance=MODEL(model))

# ================================================================================================
# Осколки памяти: разбитое стекло висит в пустоте вокруг островов. В части осколков проступают
# обрывки воспоминаний (фото, рисунки Лины); все медленно плывут и поворачиваются.
# ================================================================================================
SHARDS = S.node("Shards", "Node3D", ".")
GLASS = S.sub("StandardMaterial3D", {"transparency": "1", "cull_mode": "2",
                                     "albedo_color": "Color(0.75, 0.9, 1.0, 0.35)", "metallic": "0.6",
                                     "roughness": "0.05", "emission_enabled": "true",
                                     "emission": "Color(0.45, 0.7, 1.0, 1)", "emission_energy_multiplier": "1.1",
                                     "rim_enabled": "true", "rim": "0.8"})
EDGE = S.sub("StandardMaterial3D", {"shading_mode": "0", "albedo_color": "Color(0.7, 0.9, 1.0, 1)"})
MEMORY_PICS = ["family_photo_restored.jpg", "drawing_papa_lina.png", "drawing_lina_house.png", "class_photo_full.jpg",
               "drawing_school_car.png", "family_photo_torn.jpg"]


def _pic_glass(img):
    return S.sub("StandardMaterial3D", {
        "transparency": "1", "cull_mode": "2", "albedo_texture": S.ext_res("Texture2D", f"res://assets/textures/pictures/{img}"),
        "albedo_color": "Color(1, 1, 1, 0.85)", "roughness": "0.1", "emission_enabled": "true",
        "emission_texture": S.ext_res("Texture2D", f"res://assets/textures/pictures/{img}"),
        "emission_energy_multiplier": "1.3"}, key=("shardpic", img))


ISL_C = [(c, r) for _n, c, r, _m, _b in ISL]


def _near_path(x, y, z):
    """Не загораживать острова и мосты: внизу (y < 3.6) осколки только далеко от дорожек."""
    if -13.0 < x < 5.0 and -38.0 < z < -21.0 and y < 10.0:
        return True                                  # над комнатой не висят: не закрывают небо и не режут стены
    if y > 3.6 or y < -1.8:
        return False
    for (cx, cz), r in ISL_C:
        if math.hypot(x - cx, z - cz) < r + 2.5:
            return True
    return -6.0 < x < 18.0 and -32.0 < z < 3.0 and min(abs(x), abs(x - 14.0), abs(z + 14.0), abs(z + 28.0)) < 2.6


k = 0
tries = 0
while k < 110 and tries < 4000:
    tries += 1
    x, y, z = RNG.uniform(-16, 28), RNG.uniform(-4.0, 7.5), RNG.uniform(-42, 10)
    if _near_path(x, y, z):
        continue
    pic = k % 3 == 1
    sz = RNG.uniform(0.9, 1.7) if pic else RNG.uniform(0.5, 1.8)
    mat_ = _pic_glass(MEMORY_PICS[(k // 4) % len(MEMORY_PICS)]) if pic else GLASS
    n = S.node(f"Shard{k}", "Node3D", SHARDS, {"transform": tf((x, y, z), RNG.uniform(0, 360), RNG.uniform(-60, 60)),
                                               "script": DRIFT, "seed": str(k + 20),
                                               "bob_height": f(RNG.uniform(0.12, 0.4)),
                                               "spin_speed": f(RNG.uniform(3.0, 9.0))})
    S.node("Glass", "MeshInstance3D", n, {"mesh": S.sub("PrismMesh", {
        "left_to_right": f(RNG.uniform(0.1, 0.9)), "size": f"Vector3({f(sz)}, {f(sz * RNG.uniform(0.9, 1.6))}, 0.012)",
        "material": mat_})})
    k += 1
# Мелкая стеклянная крошка ближе к островам — блёстки в свете (без коллизий, выше голов).
for j in range(70):
    x, z = RNG.uniform(-10, 22), RNG.uniform(-36, 6)
    y = RNG.uniform(3.8, 6.5)
    n = S.node(f"Crumb{j}", "Node3D", SHARDS, {"transform": tf((x, y, z), RNG.uniform(0, 360), RNG.uniform(-80, 80)),
                                               "script": DRIFT, "seed": str(j + 200), "bob_height": "0.2",
                                               "spin_speed": f(RNG.uniform(8.0, 20.0))})
    S.node("Glass", "MeshInstance3D", n, {"mesh": S.sub("PrismMesh", {
        "size": f"Vector3({f(RNG.uniform(0.06, 0.16))}, {f(RNG.uniform(0.08, 0.2))}, 0.01)", "material": EDGE})})

# ================================================================================================
# Пол комнаты: углы комнаты выходят за круглый остров — закрываем их плитой (на 1 см ниже острова).
# ================================================================================================
room_floor = S.node("RoomFloor", "StaticBody3D", STATIC, {"transform": tf((-4.05, -0.11, -29.45)),
                                                          "metadata/surface": '&"concrete"'})
S.node("Mesh", "MeshInstance3D", room_floor, {"script": R_MAT, "reality_material": EN["room_r"],
                                              "memory_material": EN["room_m"],
                                              "mesh": box_mesh((11.1, 0.2, 9.9), EN["room_r"])})
S.node("Collision", "CollisionShape3D", room_floor, {"shape": box_shape((11.1, 0.2, 9.9))})

# ================================================================================================
# Небо памяти: над комнатой медленно вращается «гироскоп» THE RECALL — светящиеся кольца;
# от каждого острова вверх уходит столб света; вдали плывут огромные снимки-воспоминания.
# ================================================================================================
SKY = S.node("MemorySky", "Node3D", ".")
for k, (rad, tilt, speed) in enumerate(((7.0, 18, 6.0), (9.5, -32, -4.0), (12.0, 55, 2.5), (15.0, -70, 1.5))):
    hold = S.node(f"Ring{k}", "Node3D", SKY, {"transform": tf((-3.0, 14.0, -28.0), k * 40), "script": DRIFT,
                                               "seed": str(k * 2), "bob_height": "0.6", "spin_speed": f(abs(speed))})
    S.node("Torus", "MeshInstance3D", hold, {"transform": tf((0, 0, 0), 0, tilt), "cast_shadow": "0", "script": R_MAT,
                                             "reality_material": EN["glow_r"], "memory_material": EN["glow_m"],
                                             "mesh": S.sub("TorusMesh", {"inner_radius": f(rad - 0.12), "outer_radius": f(rad),
                                                                         "rings": "96", "ring_segments": "8",
                                                                         "material": EN["glow_r"]}, key=("ring", rad))})
S.node("RecallHeart", "MeshInstance3D", SKY, {"transform": tf((-3.0, 14.0, -28.0)), "cast_shadow": "0", "script": R_MAT,
                                              "reality_material": EN["glow_r"], "memory_material": EN["glow_m"],
                                              "mesh": S.sub("SphereMesh", {"radius": "1.2", "height": "2.4",
                                                                           "material": EN["glow_r"]})})
light((-3.0, 14.0, -28.0), COLD, 2.5, WARM, 2.0, 22.0)
_beam_grad = S.sub("Gradient", {"offsets": "PackedFloat32Array(0, 0.22, 0.49)",
                                "colors": "PackedColorArray(1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0)"})
_beam_tex = S.sub("GradientTexture2D", {"gradient": _beam_grad, "fill_from": "Vector2(0, 0)", "fill_to": "Vector2(0, 1)",
                                        "width": "4", "height": "64"})
BEAM = {st: S.sub("StandardMaterial3D", {
    "transparency": "1", "shading_mode": "0", "cull_mode": "2", "blend_mode": "1", "albedo_texture": _beam_tex,
    "albedo_color": color(*col, 0.15)}) for st, col in ((REALITY, (0.45, 0.65, 1.0)), (MEMORY, (1.0, 0.75, 0.4)))}
for name, (cx, cz), r_, _m, _b in ISL:
    for st in (REALITY, MEMORY):
        grp = reality_group(SKY, f"Beam{name}{st}", st)
        S.node("Beam", "MeshInstance3D", grp, {"transform": tf((cx, 26.0, cz)), "cast_shadow": "0", "mesh": S.sub(
            "CylinderMesh", {"top_radius": f(r_ * 0.35), "bottom_radius": f(r_ * 0.15), "height": "36.0",
                             "radial_segments": "24", "cap_top": "false", "cap_bottom": "false",
                             "material": BEAM[st]}, key=("beam", r_, st))})
# Огромные снимки-воспоминания в рамах, плывущие вдали.
for k, (img, pos, sz) in enumerate((("family_photo_restored.jpg", (-22, 8, -14), 7.0),
                                     ("class_photo_full.jpg", (34, 6, -20), 8.0),
                                     ("drawing_papa_lina.png", (6, 11, -50), 7.5),
                                     ("drawing_lina_house.png", (-20, 4, -44), 6.0),
                                     ("family_photo_torn.jpg", (30, 9, 6), 6.5))):
    hold = S.node(f"BigMemory{k}", "Node3D", SKY, {"transform": tf(pos, math.degrees(math.atan2(-(pos[0] - 4), -(pos[2] + 14)))),
                                                    "script": DRIFT, "seed": str(k + 400), "bob_height": "0.8",
                                                    "spin_speed": "0.6"})
    S.node("Pic", "MeshInstance3D", hold, {"cast_shadow": "0", "mesh": S.sub("QuadMesh", {
        "size": f"Vector2({f(sz)}, {f(sz * 0.72)})", "material": _pic_glass(img)})})
    S.node("Frame", "MeshInstance3D", hold, {"transform": tf((0, 0, -0.06)), "cast_shadow": "0",
                                             "mesh": box_mesh((sz + 0.4, sz * 0.72 + 0.4, 0.08), EN["cable"])})
# Крупные обломки города далеко внизу и по сторонам.
for k, (model, pos, sc) in enumerate((("sq_tram", (-26, -9, -30), 1.0), ("sq_fountain", (32, -7, -36), 1.2),
                                       ("sq_kiosk_burnt", (-24, -5, 2), 1.0), ("sq_tree_bare", (30, -4, -8), 1.4),
                                       ("sq_spire", (10, -12, -52), 1.6))):
    n = S.node(f"BigDrift{k}", "Node3D", DEBRIS, {"transform": tf_scaled(pos, sc, sc, sc, RNG.uniform(0, 360)),
                                                   "script": DRIFT, "seed": str(k + 60), "bob_height": "0.5",
                                                   "spin_speed": "1.2"})
    S.node("Model", None, n, instance=MODEL(model))

# Свойства корня.
i_root = S.nodes.index(ROOT_PROPS)
S.nodes[i_root] += "\n" + "\n".join([
    'hollow = NodePath("HollowEnd")', 'lina_choice = NodePath("MemoryOnly/Lina")',
    'console_choice = NodePath("RealityOnly/Console")', 'islands = NodePath("Islands")',
    "core_lights = [" + ", ".join(f'NodePath("{p}")' for p in CORE_LIGHTS) + "]",
    'night_light = NodePath("Lights/NightLight")',
    f'arrival_dialogue = {DQ["arrival"]}', f'fall_dialogue = {DQ["fall"]}', f'truths_dialogue = {DQ["truths"]}',
    f'hollow_dialogue = {DQ["hollow"]}', f'ending_a_dialogue = {DQ["ending_a"]}',
    f'ending_b_dialogue = {DQ["ending_b"]}', f'ending_c_dialogue = {DQ["ending_c"]}',
])
S.write(OUT)
print(f"written {OUT}: {len(S.ext)} ext, {len(S.subs)} sub, {len(S.nodes)} nodes")

GAME = os.path.join(ROOT, "scenes", "main", "ending_game.tscn")
with open(GAME, "w", encoding="utf-8") as fh:
    fh.write("""[gd_scene load_steps=4 format=3]

[ext_resource type="PackedScene" path="res://scenes/levels/ending.tscn" id="1_level"]
[ext_resource type="PackedScene" path="res://scenes/player/player.tscn" id="2_player"]
[ext_resource type="PackedScene" path="res://scenes/ui/game_ui.tscn" id="3_ui"]

[node name="EndingGame" type="Node3D"]

[node name="Ending" parent="." node_paths=PackedStringArray("game_ui") instance=ExtResource("1_level")]
game_ui = NodePath("../GameUI")

[node name="Player" parent="." instance=ExtResource("2_player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.05, 3)

[node name="GameUI" parent="." node_paths=PackedStringArray("player") instance=ExtResource("3_ui")]
player = NodePath("../Player")
""")
print(f"written {GAME}")
