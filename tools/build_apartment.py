#!/usr/bin/env python3
"""Собирает черновую (greybox) сцену уровня «Квартира»: scenes/levels/apartment.tscn.

Одноразовый генератор: геометрия (стены с проёмами, полы, мебель) и расстановка
готовых компонентов проекта (двери, головоломки, аномалии, хоррор-сцена).
Общие функции — в tools/level_kit.py.
ВНИМАНИЕ: после ручных правок сцены в редакторе Godot этот скрипт не перезапускать —
он перезапишет файл целиком.

Координаты: X — восток, Z — юг, Y — вверх; пол на y = 0, потолок на y = 2.7.
"""
import os

from level_kit import *  # noqa: F401,F403

OUT = os.path.join(ROOT, "scenes", "levels", "apartment.tscn")
LEVEL = SCR("levels/apartment.gd")


# ================================================================================================
# Корень уровня
# ================================================================================================
S.node("Apartment", "Node3D", None, {"script": LEVEL}, node_paths=["front_door", "corridor_steps"])
S.nodes[-1] += "\n" + "\n".join([
    'front_door = NodePath("Doors/FrontDoor")',
    'corridor_steps = NodePath("CorridorSteps")',
    f'step_sound = {SND("sfx/footstep_03.wav")}',
    f'intro_dialogue = {DLG("apt_intro")}',
    f'footsteps_dialogue = {DLG("apt_footsteps")}',
    f'front_door_open_dialogue = {DLG("apt_front_door_open")}',
    f'leave_dialogue = {DLG("apt_leave")}',
])

# --- Окружение и звук ---------------------------------------------------------------------------
env_r = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.01, 0.01, 0.015),
    "ambient_light_source": "2", "ambient_light_color": color(0.3, 0.33, 0.42), "ambient_light_energy": "0.32",
    "tonemap_mode": "2", "fog_enabled": "true", "fog_light_color": color(0.04, 0.045, 0.06),
    "fog_density": "0.035", "glow_enabled": "true", "glow_intensity": "0.55", "glow_bloom": "0.04", "glow_hdr_threshold": "0.9",
})
env_m = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.05, 0.035, 0.025),
    "ambient_light_source": "2", "ambient_light_color": color(0.62, 0.5, 0.38), "ambient_light_energy": "0.55",
    "tonemap_mode": "2", "fog_enabled": "true", "fog_light_color": color(0.3, 0.22, 0.15),
    "fog_density": "0.01", "glow_enabled": "true", "glow_intensity": "0.55", "glow_bloom": "0.04", "glow_hdr_threshold": "0.9",
})
S.node("WorldEnvironment", "WorldEnvironment", ".", {
    "environment": env_r, "script": R_ENV, "reality_environment": env_r, "memory_environment": env_m})
S.node("Ambience", "Node", ".", {
    "script": R_AMB, "reality_stream": SND("ambience/ambience_reality.ogg"),
    "memory_stream": SND("ambience/ambience_memory.ogg"), "volume_db": "-6.0"})

# --- Геометрия ------------------------------------------------------------------------------------
G = S.node("Geometry", "Node3D")
WALLS = S.node("Walls", "Node3D", G)

# Внешние стены (окна: спальня и комната Лины на севере, гостиная и кухня на юге).
wall_x(WALLS, -T, 0, -T, 11 + T, [window_gap(1.9, 3.1), window_gap(8.9, 10.1)])
wall_x(WALLS, 11, 11 + T, -T, 11 + T, [window_gap(3.4, 4.8), window_gap(8.6, 9.8)])
wall_z(WALLS, -T, 0, 0, 11)
wall_z(WALLS, 11, 11 + T, 0, 4.6)
wall_z(WALLS, 11, 11 + T, 4.6, 6.0, [door_gap(5.3)])
wall_z(WALLS, 11, 11 + T, 6.0, 11)
# Коридор: север (двери спальни, ванной, комнаты Лины) и юг (проёмы в гостиную и кухню).
wall_x(WALLS, 4.4, 4.6, 0, 11, [door_gap(2.6), door_gap(5.1), door_gap(7.2)])
wall_x(WALLS, 6.0, 6.2, 0, 11, [(2.2, 3.8, 0.0, DOOR_H), (7.5, 8.5, 0.0, DOOR_H)])
# Перегородки.
wall_z(WALLS, 3.8, 4.0, 0, 4.4)
wall_z(WALLS, 6.2, 6.4, 0, 4.4)
wall_z(WALLS, 6.4, 6.6, 6.2, 11, [(8.0, 9.2, 0.0, DOOR_H)])
# Подъезд за входной дверью строится ниже (раздел «Подъезд»).

# Полы и потолки (каждая комната на полстены шире, чтобы стыки были под стенами и в проёмах).
FLOORS = S.node("Floors", "Node3D", G)
ROOMS = {
    # name: (x0, x1, z0, z1, floor)
    "Bedroom": (0, 3.8, 0, 4.4, WOOD_R),
    "Bathroom": (4.0, 6.2, 0, 4.4, TILE_R),
    "LinaRoom": (6.4, 11, 0, 4.4, WOOD_R),
    "Corridor": (0, 11, 4.6, 6.0, WOOD_R),
    "LivingRoom": (0, 6.4, 6.2, 11, WOOD_R),
    "Kitchen": (6.6, 11, 6.2, 11, TILE_R),
}
for name, (x0, x1, z0, z1, floor_mats) in ROOMS.items():
    x0e, x1e, z0e, z1e = x0 - T / 2, x1 + T / 2, z0 - T / 2, z1 + T / 2
    if name == "Corridor":
        x1e = x1 + T  # под порогом входной двери
    size_f = (x1e - x0e, 0.1, z1e - z0e)
    surface = {"tile": '&"tile"'} if floor_mats is TILE_R else {}       # звук шагов (footsteps.gd)
    solid(FLOORS, f"{name}Floor", ((x0e + x1e) / 2, -0.05, (z0e + z1e) / 2), size_f, floor_mats[0], reality=floor_mats,
          extra={"metadata/surface": surface["tile"]} if surface else None)
    solid(FLOORS, f"{name}Ceiling", ((x0e + x1e) / 2, H + 0.05, (z0e + z1e) / 2), size_f, CEIL_R[0], reality=CEIL_R)

# Окна: светящееся «стекло» снаружи стены (лунный свет в REALITY, вечер в MEMORY) и рамы.
WINDOWS = S.node("Windows", "Node3D", G)
WIN_R = (M["window_r"], M["window_m"])
for i, (cx, cz, w, along_x) in enumerate([
        (2.5, -T - 0.02, 1.2, True), (9.5, -T - 0.02, 1.2, True),
        (4.1, 11 + T + 0.02, 1.4, True), (9.2, 11 + T + 0.02, 1.2, True)]):
    size = (w, 1.2, 0.02) if along_x else (0.02, 1.2, w)
    mesh(WINDOWS, f"Glass{i}", (cx, 1.5, cz), size, WIN_R[0], reality=WIN_R)
    mesh(WINDOWS, f"FrameH{i}", (cx, 1.5, cz + (0.06 if cz < 0 else -0.06)), (w, 0.04, 0.04), M["wood_dark"])
    mesh(WINDOWS, f"FrameV{i}", (cx, 1.5, cz + (0.06 if cz < 0 else -0.06)), (0.04, 1.2, 0.04), M["wood_dark"])

# Радиаторы под окнами и шторы (кроме кухни: там полка с копилкой рядом с окном).
for i, (cx, cz, yaw, curtains) in enumerate([(2.5, 0.0, 0, "curtains_120"), (9.5, 0.0, 0, "curtains_kid"),
                                             (4.1, 11.0, 180, "curtains_140"), (9.2, 11.0, 180, None)]):
    prop(WINDOWS, f"Radiator{i}", (cx, 0, cz), [], yaw=yaw, collide=False, model="radiator")
    if curtains:
        prop(WINDOWS, f"Curtains{i}", (cx, 0, cz), [], yaw=yaw, collide=False, model=curtains)

# --- Свет -----------------------------------------------------------------------------------------
LIGHTS = S.node("Lights", "Node3D")


def room_light(name, pos, rng, reality_energy, memory_energy, memory_rgb=(1.0, 0.8, 0.58)):
    path = S.node(name, "OmniLight3D", LIGHTS, {
        "transform": tf(pos), "light_color": color(0.7, 0.76, 0.95), "light_energy": f(reality_energy),
        "omni_range": f(rng), "script": R_LIGHT,
        # Настоящие тени от потолочных ламп (без затухания по расстоянию: оно давало засветку на части видеокарт).
        "shadow_enabled": "true", "shadow_bias": "0.06", "shadow_normal_bias": "1.2", "shadow_blur": "1.5",
        "reality_color": color(0.7, 0.76, 0.95), "reality_energy": f(reality_energy),
        "memory_color": color(*memory_rgb), "memory_energy": f(memory_energy)})
    # Плафон: светится только в MEMORY.
    shade = reality_group(LIGHTS, f"{name}Shade", MEMORY)
    S.node("Shade", "MeshInstance3D", shade, {"transform": tf((pos[0], H - 0.12, pos[2])),
                                              "mesh": sphere_mesh(0.16, M["lamp_shade"])})
    return path


room_light("BedroomLight", (1.9, 2.45, 2.2), 6.0, 0.22, 1.0)
room_light("BathroomLight", (5.1, 2.45, 2.2), 4.5, 0.15, 0.9, (0.95, 0.92, 0.85))
LINA_LIGHT = room_light("LinaRoomLight", (8.7, 2.45, 2.2), 6.5, 0.25, 1.0, (1.0, 0.75, 0.8))
CORRIDOR_LIGHT = room_light("CorridorLight", (5.5, 2.45, 5.3), 8.0, 0.18, 0.9)
LIVING_LIGHT = room_light("LivingLight", (3.2, 2.45, 8.6), 7.5, 0.25, 1.1)
KITCHEN_LIGHT = room_light("KitchenLight", (8.8, 2.45, 8.6), 6.5, 0.2, 1.0, (1.0, 0.9, 0.7))

# --- Двери ----------------------------------------------------------------------------------------
DOORS = S.node("Doors", "Node3D")
BEDROOM_DOOR = S.node("BedroomDoor", None, DOORS, {"transform": tf((2.12, 0, 4.5), 90), "door_id": '&"bedroom_door"'},
                      instance=DOOR)
S.node("BathroomDoor", None, DOORS, {"transform": tf((4.62, 0, 4.5), 90), "door_id": '&"bathroom_door"'},
       instance=DOOR)
LINA_DOOR = S.node("LinaRoomDoor", None, DOORS, {
    "transform": tf((6.72, 0, 4.5), 90), "door_id": '&"lina_room_door"', "locked": "true",
    "required_flag": '&"lina_key"', "locked_dialogue": DLG("apt_lina_door_locked"),
    "unlock_dialogue": DLG("apt_lina_door_unlocked")}, instance=DOOR)
S.node("FrontDoor", None, DOORS, {
    "transform": tf((11.1, 0, 4.82)), "door_id": '&"front_door"', "locked": "true",
    "locked_dialogue": DLG("apt_front_door_locked")}, instance=DOOR)

# --- Общие группы реальностей ---------------------------------------------------------------------
REAL = reality_group(".", "RealityOnly", REALITY)
MEM = reality_group(".", "MemoryOnly", MEMORY)
FURN = S.node("Furniture", "Node3D")

# ================================================================================================
# Спальня Элиаса (x 0..3.8, z 0..4.4). Старт игрока.
# ================================================================================================
examinable(FURN, "Bed", (0.95, 0, 1.4), [
    ((0, 0.2, 0), (1.5, 0.4, 2.1), M["wood_dark"]),
    ((0, 0.47, 0.1), (1.4, 0.14, 1.9), M["white"]),
    ((0, 0.56, -0.8), (0.9, 0.12, 0.35), M["white"]),
    ((0, 0.56, 0.35), (1.42, 0.06, 1.3), M["fabric_blue"]),
    ((0, 0.55, -1.02), (1.5, 0.9, 0.06), M["wood_dark"]),
], "apt_bed", "Осмотреть кровать", model="bed_double")
prop(FURN, "Nightstand", (2.15, 0, 0.45), [((0, 0.28, 0), (0.5, 0.56, 0.4), M["wood_dark"])], model="nightstand")
alarm = examinable(FURN, "AlarmClock", (2.15, 0.56, 0.42), [
    ((0, 0.07, 0), (0.22, 0.14, 0.09), M["clock_face"])], "apt_alarm_clock", "Посмотреть на будильник")
label(alarm, "Digits", (0, 0.075, 0.047), "03:17", size=40, pixel=0.0022)
prop(FURN, "BedroomWardrobe", (3.35, 0, 1.6), [((0, 1.0, 0), (0.8, 2.0, 1.4), M["wood_dark"])], model="wardrobe_tall")
CHAIR_SHAPE = [((0, 0.235, 0), (0.42, 0.47, 0.42), None), ((0, 0.7, -0.19), (0.42, 0.46, 0.04), None)]
prop(FURN, "Chair", (3.35, 0, 2.75), CHAIR_SHAPE, yaw=250, model="chair")
examine_zone(FURN, "BedroomWindowLook", (2.5, 1.5, -0.1), (1.2, 1.2, 0.1), "apt_window", "Посмотреть в окно")
# Обрывок C: в REALITY на полу у шкафа.
piece_c = S.node("PhotoPieceC", None, REAL, {"transform": tf((3.0, 0.03, 2.5), 25), "item_flag": '&"photo_piece_c"',
                                             "display_name": '"обрывок фотографии"',
                                             "pickup_dialogue": DLG("apt_piece_c")}, instance=PICKUP)
mesh(piece_c, "Mesh", (0, 0, 0), (0.13, 0.006, 0.1), M["paper"])
# REALITY: разбросанная одежда и мусор; MEMORY: коврик и лампа.
mesh(REAL, "BedroomClutter1", (1.7, 0.03, 3.2), (0.5, 0.06, 0.3), M["fabric_red"], yaw=30)
mesh(REAL, "BedroomClutter2", (0.4, 0.05, 3.6), (0.3, 0.1, 0.25), M["debris"], yaw=-15)
mesh(MEM, "BedroomRug", (1.9, 0.005, 3.0), (1.8, 0.01, 1.2), M["rug"])

# Подсказки обучения.
area(".", "HintInteract", (2.6, 1.0, 3.9), (1.6, 2.0, 0.6), HINT_TRIGGER, {
    "hint_text": '"{interact} — взаимодействовать: двери, предметы, осмотр"', "shown_flag": '&"hint_interact"'})

# ================================================================================================
# Коридор (x 0..11, z 4.6..6.0)
# ================================================================================================
examinable(FURN, "CoatRack", (10.3, 0, 4.8), [
    ((0, 0.9, 0), (0.06, 1.8, 0.06), M["wood_dark"]),
    ((0, 1.35, 0.06), (0.45, 0.8, 0.15), M["fabric_blue"])], "apt_coat", "Осмотреть пальто", model="coat_rack")
prop(FURN, "ShoeShelf", (9.6, 0, 5.85), [((0, 0.2, 0), (0.8, 0.4, 0.25), M["wood_light"])], model="shoe_shelf")
corridor_clock = prop(FURN, "CorridorClock", (6.0, 1.9, 4.6), [((0, 0, 0.02), (0.36, 0.36, 0.04), M["clock_face"])],
                      collide=False)
label(corridor_clock, "Digits", (0, 0, 0.045), "03:17", size=44, pixel=0.003)
mesh(REAL, "CorridorDebris", (4.3, 0.04, 5.6), (0.4, 0.08, 0.3), M["debris"], yaw=40)
mesh(MEM, "CorridorRunner", (5.5, 0.005, 5.3), (8.0, 0.01, 0.7), M["rug"])

# Аномалия: радио включается само, когда игрок выходит в коридор к гостиной.
CORRIDOR_STEPS = S.node("CorridorSteps", "Node3D")
for i, x in enumerate([1.2, 1.9, 2.6, 3.3, 4.0, 4.7]):
    S.node(f"Step{i}", "Marker3D", CORRIDOR_STEPS, {"transform": tf((x, 0.1, 5.1 + (0.18 if i % 2 else 0)))})

# ================================================================================================
# Гостиная (x 0..6.4, z 6.2..11): радио, семейная фотография, рисунок Лины.
# ================================================================================================
prop(FURN, "Sofa", (2.6, 0, 10.45), [
    ((0, 0.22, 0), (2.2, 0.44, 0.9), M["fabric_red"]),
    ((0, 0.6, 0.35), (2.2, 0.5, 0.2), M["fabric_red"]),
    ((-1.0, 0.45, 0), (0.2, 0.3, 0.9), M["fabric_red"]),
    ((1.0, 0.45, 0), (0.2, 0.3, 0.9), M["fabric_red"])], model="sofa")
prop(FURN, "CoffeeTable", (2.6, 0, 9.1), [((0, 0.42, 0), (1.2, 0.05, 0.7), M["wood_light"]),
                                         ((0, 0.2, 0), (1.0, 0.4, 0.5), M["wood_dark"])], model="coffee_table")
prop(FURN, "TvStand", (0.3, 0, 8.6), [((0, 0.25, 0), (0.5, 0.5, 1.6), M["wood_dark"]),
                                      ((0.0, 0.96, 0), (0.1, 0.6, 0.98), M["black"])], model="tv_stand")
prop(FURN, "Bookshelf", (5.9, 0, 10.75), [((0, 0.95, 0), (0.9, 1.9, 0.4), M["wood_dark"])], model="bookshelf")
radio_stand = prop(FURN, "Sideboard", (6.05, 0, 7.1), [((0, 0.4, 0), (0.6, 0.8, 1.0), M["wood_dark"])],
                   model="sideboard")
examinable(REAL, "Radio", (6.05, 0.8, 7.1), [((0, 0.12, 0), (0.3, 0.24, 0.5), M["wood_light"]),
                                             ((-0.16, 0.12, 0), (0.02, 0.16, 0.36), M["metal"])],
           "apt_radio", "Осмотреть радио", model="radio")
examinable(MEM, "RadioMemory", (6.05, 0.8, 7.1), [((0, 0.12, 0), (0.3, 0.24, 0.5), M["wood_light"]),
                                                  ((-0.16, 0.12, 0), (0.02, 0.16, 0.36), M["metal"])],
           "apt_radio_memory", "Осмотреть радио", model="radio")
RADIO_POINT = S.node("RadioPoint", "Marker3D", ".", {"transform": tf((6.0, 1.0, 7.1))})

# Часы: в REALITY 03:17, в MEMORY — вечер.
living_clock = prop(FURN, "LivingClock", (0.0, 1.9, 7.4), [((0.02, 0, 0), (0.04, 0.4, 0.4), M["clock_face"])],
                    collide=False)
r_digits = reality_group(living_clock, "RealityDigits", REALITY)
label(r_digits, "Digits", (0.045, 0, 0), "03:17", yaw=90, size=48, pixel=0.003)
m_digits = reality_group(living_clock, "MemoryDigits", MEMORY)
label(m_digits, "Digits", (0.045, 0, 0), "21:40", yaw=90, size=48, pixel=0.003, rgb=(1.0, 0.85, 0.5))
S.node("LivingClockTick", "AudioStreamPlayer3D", FURN, {"transform": tf((0.1, 1.9, 7.4)), "script": R_SOUND,
                                                         "stream": SND("sfx/clock_tick_loop.ogg"), "volume_db": "-14.0",
                                                         "unit_size": "2.0", "bus": '&"SFX"'})
examinable(MEM, "LivingClockMemory", (0.06, 1.9, 7.4), [((0, 0, 0), (0.04, 0.4, 0.4), M["clock_face"])],
           "apt_living_clock_memory", "Посмотреть на часы")

# Рисунок Лины (воспоминание memory_001) на журнальном столике.
S.node("DrawingFragment", None, ".", {"transform": tf((2.6, 0.75, 9.1)),
                                      "memory": RES("memories/memory_001_drawing.tres")}, instance=FRAGMENT)

# Семейная фотография над диваном (головоломка «Broken Photograph»), смотрит на север (-Z).
photo = S.node("PhotoFrame", "StaticBody3D", ".", {
    "transform": tf((2.6, 1.65, 10.97), 180), "script": PHOTO,
    "required_flags": 'Array[StringName]([&"photo_piece_a", &"photo_piece_b", &"photo_piece_c"])',
    "solved_flag": '&"photo_restored"',
    "incomplete_dialogue": DLG("apt_photo_incomplete"), "partial_dialogue": DLG("apt_photo_partial"),
    "solved_dialogue": DLG("apt_photo_solved"), "reread_dialogue": DLG("apt_photo_reread")})
mesh(photo, "Frame", (0, 0, 0), (0.7, 0.54, 0.04), M["wood_dark"])
S.node("Collision", "CollisionShape3D", photo, {"shape": box_shape((0.7, 0.54, 0.06))})
torn = S.node("TornPhoto", "Node3D", photo)
# Снимок с тремя дырами там, где не хватает обрывков (tools/prepare_photos.py).
picture(torn, "Photo", (0, 0, 0.022), (0.6, 0.44), "family_photo_torn.jpg")
restored = S.node("RestoredPhoto", "Node3D", photo, {"visible": "false"})
picture(restored, "Photo", (0, 0, 0.022), (0.6, 0.44), "family_photo_restored.jpg")
# The First Visitor: после ключа на снимке появляется тёмная фигура; после встречи она исчезает со снимка.
vis_a = flag_group(restored, "UntilVisited", "first_visitor_done", when_set=False)
vis_b = flag_group(vis_a, "AfterKey", "lina_key", when_set=True)
mesh(vis_b, "Visitor", (0.2, 0.0, 0.025), (0.07, 0.36, 0.003), M["sil_visitor"])

area(".", "PhotoVisitorAnomaly", (2.6, 1.0, 9.6), (3.0, 2.0, 2.4), ANOMALY, {
    "played_flag": '&"apt_photo_visitor_seen"', "required_flag": '&"lina_key"',
    "dialogue": DLG("apt_photo_visitor"), "dialogue_delay": "0.0"})

mesh(REAL, "LivingDebris1", (4.4, 0.05, 8.0), (0.5, 0.1, 0.4), M["debris"], yaw=20)
mesh(REAL, "LivingDebris2", (1.3, 0.03, 7.0), (0.3, 0.06, 0.6), M["paper"], yaw=-30)
mesh(MEM, "LivingRug", (2.6, 0.005, 9.1), (2.6, 0.01, 1.8), M["rug"])
prop(MEM, "Flowers", (2.95, 0.45, 9.0), [((0, 0.1, 0), (0.1, 0.2, 0.1), M["ceramic"]),
                                        ((0, 0.28, 0), (0.18, 0.14, 0.18), M["toy_yellow"])], collide=False)

# Аномалия: радио включается само (Лина зовёт папу).
area(".", "RadioAnomaly", (3.0, 1.0, 5.3), (1.8, 2.0, 1.2), ANOMALY, {
    "played_flag": '&"apt_radio_played"', "sound": SND("sfx/radio_static.wav"),
    "sound_volume_db": "2.0", "dialogue": DLG("apt_radio_voice"), "dialogue_delay": "1.2"})

# ================================================================================================
# Кухня (x 6.6..11, z 6.2..11): копилка с ключом (MEMORY), обрывок A (REALITY).
# ================================================================================================
prop(FURN, "Counters", (10.7, 0, 8.8), [((0, 0.45, 0), (0.6, 0.9, 3.4), M["white"]),
                                       ((0, 0.92, 0), (0.64, 0.04, 3.44), M["wood_light"]),
                                       ((-0.1, 1.75, 0), (0.4, 0.7, 3.4), M["white"])], model="kitchen_counters")
examinable(FURN, "Fridge", (10.65, 0, 6.75), [((0, 0.9, 0), (0.65, 1.8, 0.65), M["ceramic"])],
           "apt_fridge", "Открыть холодильник", model="fridge")
prop(FURN, "KitchenTable", (8.8, 0, 8.9), [((0, 0.74, 0), (1.2, 0.04, 0.9), M["wood_light"]),
                                          ((-0.55, 0.36, -0.4), (0.05, 0.72, 0.05), M["wood_dark"]),
                                          ((0.55, 0.36, -0.4), (0.05, 0.72, 0.05), M["wood_dark"]),
                                          ((-0.55, 0.36, 0.4), (0.05, 0.72, 0.05), M["wood_dark"]),
                                          ((0.55, 0.36, 0.4), (0.05, 0.72, 0.05), M["wood_dark"])],
     model="kitchen_table")
for i, (x, z, yaw) in enumerate([(8.8, 8.15, 0), (8.8, 9.65, 180)]):
    prop(MEM, f"KitchenChair{i}", (x, 0, z), CHAIR_SHAPE, yaw=yaw, model="chair")
# REALITY: один стул опрокинут.
prop(REAL, "KitchenChairFallen", (7.7, 0, 9.4), [((0, 0.22, 0), (0.42, 0.44, 0.9), None)], yaw=70,
     model="chair_fallen")
kitchen_clock = examinable(REAL, "KitchenClock", (6.6, 1.9, 10.0), [((0.02, 0, 0), (0.04, 0.34, 0.34), M["clock_face"])],
                           "apt_kitchen_clock", "Посмотреть на часы")
label(kitchen_clock, "Digits", (0.045, 0, 0), "03:17", yaw=90, size=44, pixel=0.003)
mesh(MEM, "TableCloth", (8.8, 0.765, 8.9), (1.25, 0.01, 0.95), M["white"])

piece_a = S.node("PhotoPieceA", None, REAL, {"transform": tf((7.95, 0.03, 9.05), -40), "item_flag": '&"photo_piece_a"',
                                             "display_name": '"обрывок фотографии"',
                                             "pickup_dialogue": DLG("apt_piece_a")}, instance=PICKUP)
mesh(piece_a, "Mesh", (0, 0, 0), (0.13, 0.006, 0.1), M["paper"])

# Полка с копилкой на южной стене.
prop(FURN, "PiggyShelf", (8.0, 1.35, 10.85), [((0, 0, 0), (0.8, 0.04, 0.3), M["wood_dark"])], collide=False,
     model="wall_shelf")
piggy_mem = S.node("PiggyMemory", "Node3D", MEM)
before = flag_group(piggy_mem, "BeforePhoto", "photo_restored", when_set=False)
examinable(before, "PiggyBank", (8.0, 1.37, 10.85), [
    ((0, 0.08, 0), (0.2, 0.15, 0.12), M["piggy"]), ((0.11, 0.13, 0), (0.06, 0.06, 0.06), M["piggy"])],
    "apt_piggy_early", "Осмотреть копилку", yaw=180, model="piggy_bank")
after = flag_group(piggy_mem, "AfterPhoto", "photo_restored", when_set=True)
key = S.node("PiggyKey", None, after, {"transform": tf((8.0, 1.45, 10.85)), "item_flag": '&"lina_key"',
                                       "display_name": '"ключ — разбить копилку"',
                                       "pickup_dialogue": DLG("apt_piggy_key")}, instance=PICKUP)
S.node("Model", "Node3D", key, {"transform": tf((0, -0.08, 0), 180)})
S.node("Mesh", None, f"{key}/Model", instance=MODEL("piggy_bank"))
examinable(REAL, "PiggyShards", (8.0, 0, 10.7), [((0, 0.02, 0), (0.25, 0.03, 0.2), M["piggy"]),
                                                  ((0.2, 0.015, -0.1), (0.08, 0.02, 0.06), M["piggy"])],
           "apt_piggy_shards", "Осмотреть осколки")

# Аномалия: дверь спальни захлопывается, когда игрок впервые заходит на кухню.
area(".", "DoorSlamAnomaly", (8.8, 1.0, 7.2), (3.0, 2.0, 1.6), ANOMALY, {
    "played_flag": '&"apt_door_slammed"', "slam_sound": SND("sfx/door_slam.wav"),
    "dialogue": DLG("apt_door_slam"), "dialogue_delay": "1.0"})

# ================================================================================================
# Ванная (x 4.0..6.2, z 0..4.4): обрывок B (MEMORY), надпись на зеркале.
# ================================================================================================
examinable(FURN, "Bathtub", (5.1, 0, 0.5), [((0, 0.28, 0), (2.0, 0.56, 0.8), M["ceramic"])],
           "apt_bathtub", "Осмотреть ванну", model="bathtub")
prop(FURN, "Sink", (5.95, 0, 2.5), [((0, 0.8, 0), (0.45, 0.15, 0.55), M["ceramic"]),
                                    ((0.1, 0.4, 0), (0.15, 0.8, 0.15), M["ceramic"])], model="sink_pedestal")
prop(FURN, "Toilet", (4.35, 0, 3.4), [((0, 0.22, 0), (0.4, 0.44, 0.6), M["ceramic"]),
                                      ((-0.12, 0.6, 0), (0.15, 0.4, 0.5), M["ceramic"])], model="toilet")
mirror = examinable(FURN, "Mirror", (6.18, 1.6, 2.5), [((0, 0, 0), (0.03, 0.6, 0.5), M["mirror"])],
                    "apt_mirror", "Посмотреть в зеркало", model="mirror")
msg_flag = flag_group(".", "MirrorMessage", "photo_restored", when_set=True)
msg_real = reality_group(msg_flag, "RealityOnly", REALITY)
label(msg_real, "Text", (6.14, 1.62, 2.5), "ТЫ ОПЯТЬ ЗАБЫЛ", yaw=-90, size=36, pixel=0.0018, rgb=(0.8, 0.85, 0.9))
examine_zone(msg_real, "MirrorMessageLook", (6.1, 1.6, 2.5), (0.04, 0.6, 0.5), "apt_mirror_message",
             "Посмотреть в зеркало")
mesh(REAL, "BathDebris", (4.6, 0.03, 2.0), (0.3, 0.06, 0.2), M["debris"])
piece_b = S.node("PhotoPieceB", None, MEM, {"transform": tf((5.9, 0.9, 2.45), 15), "item_flag": '&"photo_piece_b"',
                                            "display_name": '"обрывок фотографии"',
                                            "pickup_dialogue": DLG("apt_piece_b")}, instance=PICKUP)
mesh(piece_b, "Mesh", (0, 0, 0), (0.13, 0.006, 0.1), M["paper"])
mesh(MEM, "Towel", (4.02, 1.3, 1.6), (0.04, 0.6, 0.4), M["fabric_blue"])

# ================================================================================================
# Комната Лины (x 6.4..11, z 0..4.4): музыкальная шкатулка, шкаф-укрытие, The First Visitor.
# ================================================================================================
prop(FURN, "LinaBed", (10.3, 0, 1.2), [((0, 0.18, 0), (1.1, 0.36, 1.9), M["wood_light"]),
                                      ((0, 0.42, 0.1), (1.0, 0.12, 1.7), M["fabric_pink"]),
                                      ((0, 0.5, -0.75), (0.6, 0.1, 0.3), M["white"])], model="bed_single_kid")
prop(FURN, "LinaNightstand", (9.35, 0, 0.45), [((0, 0.25, 0), (0.45, 0.5, 0.4), M["wood_light"])],
     model="nightstand_small")
desk = examinable(FURN, "LinaDesk", (6.8, 0, 1.6), [((0, 0.6, 0), (0.6, 0.04, 1.2), M["wood_light"]),
                                                    ((-0.25, 0.3, 0), (0.1, 0.6, 1.2), M["wood_light"])],
                  "apt_drawings", "Посмотреть рисунки", model="kid_desk")
picture(desk, "Drawings", (0.05, 0.625, 0.1), (0.4, 0.3), "drawing_papa_lina.png", yaw=98, pitch=-90)
picture(desk, "Drawings2", (0.1, 0.629, -0.2), (0.38, 0.285), "drawing_lina_house.png", yaw=76, pitch=-90)
examinable(FURN, "Toys", (10.2, 0, 3.6), [((0, 0.15, 0), (0.3, 0.3, 0.3), M["toy_blue"]),
                                          ((0.35, 0.1, 0.05), (0.2, 0.2, 0.2), M["toy_yellow"]),
                                          ((-0.3, 0.18, 0), (0.22, 0.36, 0.18), M["teddy"])],
           "apt_toys", "Осмотреть игрушки", model="toys")
mesh(MEM, "LinaRug", (8.6, 0.005, 2.4), (2.0, 0.01, 1.4), M["fabric_pink"])
mesh(REAL, "LinaDebris", (8.0, 0.03, 3.0), (0.4, 0.06, 0.3), M["paper"], yaw=60)
S.node("MusicBoxFragment", None, ".", {"transform": tf((9.35, 0.72, 0.45)),
                                       "memory": RES("memories/memory_002_music_box.tres")}, instance=FRAGMENT)
S.node("LinaWardrobe", None, ".", {"transform": tf((8.0, 0, 0.35))}, instance=WARDROBE)
area(".", "LinaRoomEnter", (7.2, 1.0, 3.5), (1.4, 2.0, 0.8), DLG_TRIGGER, {
    "dialogue": DLG("apt_lina_room_enter"), "played_flag": '&"apt_lina_room_entered"'})
area(".", "HintHide", (8.6, 1.0, 1.2), (2.6, 2.0, 1.6), HINT_TRIGGER, {
    "hint_text": '"Шкаф: {interact} — спрятаться"', "shown_flag": '&"hint_hide"', "duration": "4.0"})

# Невидимая стена в проёме комнаты Лины на время The First Visitor (The Hollow проходит, игрок — нет).
barrier = S.node("EventBarrier", "StaticBody3D", ".", {"transform": tf((7.2, 1.1, 4.5))})
S.node("Collision", "CollisionShape3D", barrier, {"shape": box_shape((1.0, 2.2, 0.2))})

S.node("Hollow", None, ".", {"transform": tf((10.3, 0, 5.3))}, instance=HOLLOW)
ev = S.node("FirstVisitorEvent", "Node3D", ".", {
    "script": VISITOR, "trigger_memory_id": '&"memory_002"', "done_flag": '&"first_visitor_done"',
    "hollow": 'NodePath("../Hollow")', "hiding_spot": 'NodePath("../LinaWardrobe")',
    "room_light": f'NodePath("../{LINA_LIGHT}")', "main_light": f'NodePath("../{CORRIDOR_LIGHT}")',
    "player_barrier": 'NodePath("../EventBarrier")', "room_door": f'NodePath("../{LINA_DOOR}")',
    "extra_lights": f'[NodePath("../{LIVING_LIGHT}"), NodePath("../{KITCHEN_LIGHT}")]',
    "warning_dialogue": RES("dialogues/visitor_warning.tres"),
    "after_dialogue": RES("dialogues/visitor_after.tres")},
    node_paths=["hollow", "hiding_spot", "room_light", "main_light", "player_barrier", "room_door", "extra_lights"])
S.node("SpawnPoint", "Marker3D", ev, {"transform": tf((10.3, 0, 5.3))})
S.node("DoorwayOuter", "Marker3D", ev, {"transform": tf((7.2, 0, 5.25))})
S.node("DoorwayInner", "Marker3D", ev, {"transform": tf((7.2, 0, 3.75))})
S.node("MusicBoxPoint", "Marker3D", ev, {"transform": tf((9.35, 0.8, 0.45))})

# ================================================================================================
# Подъезд: площадка, марш вниз с перилами, пролёт, полуэтаж с окном. Элиас уходит вниз — в школу:
# на площадке он говорит последнюю реплику, переход начинается сам, пока он спускается по лестнице.
# ================================================================================================
import level_kit as _lk
STAIR = S.node("Stairwell", "Node3D")
SW = {"paint": mat("stair_paint", (0.17, 0.3, 0.25), 0.55, texture="worn_plaster_wall"),
      "rail": mat("stair_rail", (0.1, 0.1, 0.11), 0.45, metal=0.6, detail="metal_wear"),
      "hand": M["wood_dark"], "step": M["landing"], "wall": M["landing_wall"], "pit": M["dark_void"],
      "edge": mat("stair_edge", (0.28, 0.28, 0.29), 0.5, metal=0.5)}
SWR = (SW["wall"], SW["wall"])
YD, YU = -1.65, 1.65                       # полуэтажи: нижний (куда идёт Элиас) и верхний
_lk.TRIM = False
for x0, x1, y0, y1, z0, z1 in [
        (11.2, 18.3, -3.6, 4.4, 3.2, 3.4), (11.2, 18.3, -3.6, 4.4, 7.0, 7.2),           # север, юг
        (18.1, 18.3, -3.6, 4.4, 3.4, 4.6), (18.1, 18.3, -3.6, 4.4, 5.8, 7.0),           # восток (окно)
        (18.1, 18.3, -3.6, -0.85, 4.6, 5.8), (18.1, 18.3, 0.35, 4.4, 4.6, 5.8),
        (13.15, 13.3, H, 4.4, 3.4, 7.0), (13.1, 13.3, -3.6, -0.12, 4.7, 5.7)]:          # над и под площадкой
    wall_box(STAIR, x0, x1, y0, y1, z0, z1, reality=SWR)
_lk.TRIM = True
# Покраска нижней части стен (тёмно-зелёная до 1.4 м над ступенями/площадками) с тёмной полосой.
for k, (c, sz) in enumerate([((12.2, 0.7, 3.41), (2.0, 1.4, 0.01)), ((12.2, 0.7, 6.99), (2.0, 1.4, 0.01)),
                             ((17.3, YD + 0.7, 3.41), (1.6, 1.4, 0.01)), ((17.3, YD + 0.7, 6.99), (1.6, 1.4, 0.01)),
                             ((18.09, YD + 0.7, 4.0), (0.01, 1.4, 1.2)), ((18.09, YD + 0.7, 6.4), (0.01, 1.4, 1.2)),
                             ((17.3, YU + 0.7, 3.41), (1.6, 1.4, 0.01)), ((17.3, YU + 0.7, 6.99), (1.6, 1.4, 0.01))]):
    mesh(STAIR, f"Paint{k}", c, sz, SW["paint"])
SLOPE_PAINT = []   # наклонные полосы покраски вдоль маршей: строятся после _beam (ниже)
# Полы, потолки, пролёт.
solid(STAIR, "LandingFloor", (12.15, -0.05, 5.2), (2.1, 0.1, 3.6), SW["step"], extra={"metadata/surface": '&"concrete"'})
solid(STAIR, "LandingCeiling", (12.2, H + 0.05, 5.2), (2.0, 0.1, 3.6), SW["wall"])
solid(STAIR, "LowerLanding", (17.3, YD - 0.05, 5.2), (1.6, 0.1, 3.6), SW["step"], extra={"metadata/surface": '&"concrete"'})
solid(STAIR, "UpperLanding", (17.3, YU - 0.1, 5.2), (1.6, 0.2, 3.6), SW["step"])
solid(STAIR, "StairCeiling", (15.7, 4.45, 5.2), (4.8, 0.1, 3.6), SW["wall"])
reverb_zone(STAIR, "StairEcho", (15.7, 1.0, 5.2), (6.0, 7.0, 3.6), room_size=0.7, wet=0.24, damping=0.3)
mesh(STAIR, "Pit", (14.85, -3.5, 5.2), (3.5, 0.02, 1.0), SW["pit"])
stairs(STAIR, "FlightDown", (13.2, 0.0, 4.05), 90, 1.3, 11, 0.15, 0.3, SW["step"], edge=SW["edge"], soffit=True)
stairs(STAIR, "FlightUp", (13.2, 0.0, 6.35), 90, 1.3, 11, -0.15, 0.3, SW["step"], edge=SW["edge"], collide=False, soffit=True)
stairs(STAIR, "FlightBelow", (16.5, YD, 6.35), -90, 1.3, 11, 0.15, 0.3, SW["step"], edge=SW["edge"], collide=False, soffit=True)


def _beam(name, a, b, size, material):
    """Брусок от точки a до точки b (перила вдоль марша): длина по локальной Z."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    yaw = math.degrees(math.atan2(dx, dz))
    pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    S.node(name, "MeshInstance3D", STAIR, {"transform": tf(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2),
                                                           yaw, pitch),
                                          "mesh": box_mesh((size[0], size[1], ln), material)})


# Покраска вдоль маршей — наклонная полоса (верх идёт параллельно ступеням).
for k, (z, dy) in enumerate(((3.405, -1.65), (6.995, 1.65))):
    cos = 3.3 / math.hypot(3.3, 1.65)
    _beam(f"PaintSlope{k}", (13.2, 0.55, z), (16.5, 0.55 + dy, z), (0.01, 1.7 * cos), SW["paint"])
# Перила: поручень на стойках вдоль пролёта (марш вниз, марш вверх, площадки).
RAILS = [((13.2, 0.0, 4.72), (16.5, YD, 4.72)), ((13.2, 0.0, 5.68), (16.5, YU, 5.68)),
         ((13.22, 0.0, 4.72), (13.22, 0.0, 5.68)), ((16.48, YD, 4.72), (16.48, YD, 5.68)),
         ((16.48, YU, 4.72), (16.48, YU, 5.68)), ((16.5, YD, 5.68), (13.2, YD - 1.65, 5.68))]
for k, (a, b) in enumerate(RAILS):
    _beam(f"Handrail{k}", (a[0], a[1] + 0.92, a[2]), (b[0], b[1] + 0.92, b[2]), (0.06, 0.05), SW["hand"])
    _beam(f"RailBar{k}", (a[0], a[1] + 0.2, a[2]), (b[0], b[1] + 0.2, b[2]), (0.025, 0.025), SW["rail"])
    n = max(2, int(math.dist(a, b) / 0.15))
    for i in range(n + 1):
        t = i / n
        x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
        y = a[1] + (b[1] - a[1]) * t
        if a[1] != b[1]:                   # на марше стойка стоит на своей ступени
            y = a[1] + (b[1] - a[1]) * math.ceil(t * 11 - 1e-6) / 11
        mesh(STAIR, f"Baluster{k}_{i}", (x, y + 0.46, z), (0.018, 0.92 + (a[1] + (b[1] - a[1]) * t - y), 0.018),
             SW["rail"])
# Невидимые ограждения: через перила в пролёт не перешагнуть и не перепрыгнуть.
for k, (c, sz) in enumerate([((14.85, -0.1, 4.71), (3.4, 3.4, 0.06)), ((13.22, 0.8, 5.2), (0.06, 1.6, 1.0)),
                             ((16.48, YD + 0.8, 5.2), (0.06, 1.6, 1.0)), ((14.85, YD + 0.8, 6.35), (3.4, 4.8, 1.3)),
                             ((13.45, 1.1, 6.35), (0.5, 2.2, 1.3))]):
    b = S.node(f"Guard{k}", "StaticBody3D", STAIR, {"transform": tf(c)})
    S.node("Collision", "CollisionShape3D", b, {"shape": box_shape(sz)})
# Окно полуэтажа: лунный свет / закат, рама, подоконник, батарея.
mesh(STAIR, "WinGlass", (18.24, -0.25, 5.2), (0.02, 1.2, 1.2), M["window_r"], reality=(M["window_r"], M["window_m"]))
for k, (c, sz) in enumerate([((18.1, -0.25, 5.2), (0.05, 1.2, 0.05)), ((18.1, -0.25, 5.2), (0.05, 0.05, 1.2)),
                             ((18.12, -0.25, 4.62), (0.06, 1.2, 0.06)), ((18.12, -0.25, 5.78), (0.06, 1.2, 0.06))]):
    mesh(STAIR, f"WinFrame{k}", c, sz, M["wood_dark"])
mesh(STAIR, "WinSill", (17.98, -0.87, 5.2), (0.28, 0.05, 1.4), M["wood_dark"])
prop(STAIR, "Radiator", (18.0, YD, 5.2), [], yaw=-90, collide=False, model="radiator")
deco(STAIR, "SillPlant", "planter_pot_clay", (17.98, -0.845, 4.75), scale=0.8)
deco(STAIR, "SillCan", "russian_food_cans_01", (17.98, -0.845, 5.6), yaw=30, scale=0.8)
deco(REAL, "LowerTrash", "trashbag", (17.6, YD, 3.75), yaw=40, collide=(0.5, 0.5, 0.45))
# Площадка: соседская дверь с ковриком, щиток, лампочка; на марше вверх — коробки и санки соседей.
NEIGHBOR = examinable(STAIR, "NeighborDoor", (11.72, 0, 3.48), [((0, 1.05, 0.48), (0.08, 2.1, 0.9), None)],
                      write_dialogue("apartment", "apt_neighbors", [("Элиас", "Соседи. Свет за дверью не горит уже много лет."),
                                                                    ("Элиас", "Или мне так кажется.")]),
                      "Постучать", yaw=90, model="door_panel")
mesh(STAIR, "NeighborFrame", (12.2, 1.08, 3.41), (1.1, 2.2, 0.02), M["wood_dark"])
mesh(STAIR, "NeighborMat", (12.2, 0.006, 3.85), (0.8, 0.012, 0.5), mat("door_mat", (0.25, 0.16, 0.1), 1.0))
mesh(STAIR, "ElbaMat", (11.65, 0.006, 5.3), (0.5, 0.012, 0.8), mat("door_mat", (0.25, 0.16, 0.1), 1.0))
deco(STAIR, "Panel", "utility_box_01", (12.95, 1.35, 6.98), yaw=180, scale=0.8)
deco(STAIR, "UpBoxes", "cardboard_box_01", (13.36, 0.15, 6.05), yaw=8, scale=0.8)
deco(STAIR, "UpBoxes2", "cardboard_box_01", (13.66, 0.3, 6.6), yaw=-20, scale=0.75)
deco(STAIR, "UpCrate", "wooden_crate_01", (13.97, 0.45, 6.15), yaw=14, scale=0.6)
deco(STAIR, "OldSuitcase", "vintage_suitcase", (11.6, 0.0, 6.7), yaw=95)
S.node("BulbWire", "MeshInstance3D", STAIR, {"transform": tf((12.2, H - 0.12, 5.2)),
                                              "mesh": box_mesh((0.01, 0.24, 0.01), SW["rail"])})
S.node("Bulb", "MeshInstance3D", STAIR, {"transform": tf((12.2, H - 0.28, 5.2)), "mesh": S.sub(
    "SphereMesh", {"radius": "0.045", "height": "0.09", "material": mat("bulb", (1.0, 0.85, 0.6), 1.0,
                                                                        emission=(1.0, 0.8, 0.5), energy=3.0)})})
S.node("LandingLight", "OmniLight3D", LIGHTS, {"transform": tf((12.2, H - 0.4, 5.2)),
                                               "light_color": color(1.0, 0.82, 0.6), "light_energy": "1.2",
                                               "omni_range": "6.0", "shadow_enabled": "true"})
# Лампа на нижнем полуэтаже: марш вниз не тонет в темноте.
mesh(STAIR, "LowerLamp", (18.1, YD + 1.35, 4.0), (0.08, 0.12, 0.25), mat("bulb_wall", (1.0, 0.85, 0.6), 1.0,
                                                                       emission=(1.0, 0.8, 0.5), energy=2.5))
S.node("LowerLight", "OmniLight3D", LIGHTS, {"transform": tf((17.8, YD + 1.3, 4.0)),
                                             "light_color": color(1.0, 0.8, 0.55), "light_energy": "0.8",
                                             "omni_range": "5.0"})
S.node("WindowLight", "OmniLight3D", LIGHTS, {"transform": tf((17.5, -0.2, 5.2)),
                                              "light_color": color(0.6, 0.7, 0.95), "light_energy": "0.6",
                                              "omni_range": "5.5"})
# Зоны: на площадке — последняя реплика, на марше вниз — переход (Элиас идёт дальше, экран лишь моргает).
leave = S.node("LeaveTrigger", "Area3D", ".", {"transform": tf((12.3, 1.0, 5.2)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", leave, {"shape": box_shape((1.6, 2.0, 3.4))})
end = S.node("EndTrigger", "Area3D", ".", {"transform": tf((14.9, -0.3, 4.05)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", end, {"shape": box_shape((1.2, 2.6, 1.3))})

# ================================================================================================
# Декорации: модели Poly Haven (CC0, assets/models/polyhaven/CREDITS.md). Следы жизни в квартире.
# ================================================================================================
DECO = S.node("Decor", "Node3D")
# Спальня: очки и фото на тумбочке, коробка на шкафу.
deco(DECO, "Spectacles", "round_spectacles", (1.98, 0.56 + 0.023, 0.55), yaw=200)
deco(DECO, "BedsideFrame", "standing_picture_frame_01", (2.32, 0.56, 0.34), yaw=-153)   # лицом к кровати
deco(DECO, "WardrobeBox", "cardboard_box_01", (3.35, 2.0, 1.45), yaw=88)
deco(DECO, "BedroomBox", "cardboard_box_01", (0.32, 0, 3.95), yaw=12, scale=0.9, collide=(0.4, 0.32, 0.5))
# Гостиная: подушки на диване, ваза на серванте рядом с радио.
deco(DECO, "SofaPillows", "throw_pillows_01", (2.6, 0.44, 10.5), yaw=180)
deco(DECO, "SideboardVase", "ceramic_vase_01", (6.05, 0.8, 7.5), scale=0.75)
deco(MEM, "LivingFrame", "standing_picture_frame_02", (6.05, 0.8, 6.75), yaw=180)   # лицом в комнату
# Кухня: на столешнице чайник, кастрюля, консервы, средство; на столе — разное в двух реальностях.
deco(DECO, "Kettle", "vintage_electric_kettle", (10.72, 0.9, 9.7), yaw=-90, scale=0.85)
deco(DECO, "EnamelPot", "pot_enamel_01", (10.7, 0.9, 8.45), yaw=-75)
deco(DECO, "FoodCans", "russian_food_cans_01", (10.78, 0.9, 10.25), yaw=-100)
deco(DECO, "CleanerKitchen", "multi_cleaner_bottle", (10.85, 0.9, 7.35), yaw=-120)
deco(MEM, "TeaSet", "tea_set_01", (8.8, 0.77, 8.9), yaw=8, scale=0.75)
deco(REAL, "TableJug", "jug_01", (8.45, 0.76, 8.7), yaw=40)
deco(REAL, "StaleCroissant", "croissant", (9.15, 0.76, 9.15), yaw=-30)
deco(REAL, "DryLemon", "lemon", (9.0, 0.76 + 0.052, 8.6), pitch=80)
deco(REAL, "KitchenTrash", "trashbag", (7.0, 0, 10.55), yaw=25, collide=(0.5, 0.55, 0.45))
# Ванная: уточка на бортике ванны, бутылка у унитаза.
deco(DECO, "RubberDuck", "rubber_duck_toy", (5.85, 0.56, 0.5), yaw=-40, scale=0.45)
deco(DECO, "CleanerBath", "multi_cleaner_bottle", (4.15, 0, 4.15), yaw=30)
# Комната Лины: кассетный плеер на тумбочке, канцелярия на столе.
deco(DECO, "CassettePlayer", "portable_cassette_player", (9.35, 0.5 + 0.056, 0.5), yaw=200)
deco(DECO, "Stationery", "stationery_supplies", (6.72, 0.62 + 0.074, 2.0), yaw=90)
# Коридор: резиновые сапоги у обувной полки.
deco(DECO, "Boots", "rubber_boots", (8.75, 0, 5.78), yaw=180, scale=0.75)

# Подключения сигналов.
S.nodes.append('[connection signal="body_entered" from="EndTrigger" to="." method="_on_end_trigger_body_entered"]')
S.nodes.append('[connection signal="body_entered" from="LeaveTrigger" to="." method="_on_leave_trigger_body_entered"]')

# sound_source для радио и путь до двери спальни для «хлопка» задаются через NodePath.
for i, n in enumerate(S.nodes):
    if n.startswith('[node name="RadioAnomaly"'):
        head, rest = n.split("\n", 1)
        head = head[:-1] + ' node_paths=PackedStringArray("sound_source")]'
        S.nodes[i] = head + "\n" + rest + '\nsound_source = NodePath("../RadioPoint")'
    if n.startswith('[node name="DoorSlamAnomaly"'):
        head, rest = n.split("\n", 1)
        head = head[:-1] + ' node_paths=PackedStringArray("door_to_slam")]'
        S.nodes[i] = head + "\n" + rest + f'\ndoor_to_slam = NodePath("../{BEDROOM_DOOR}")'

S.write(OUT)
print(f"written {OUT}: {len(S.ext)} ext, {len(S.subs)} sub, {len(S.nodes)} nodes")
