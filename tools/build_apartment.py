#!/usr/bin/env python3
"""Собирает черновую (greybox) сцену уровня «Квартира»: scenes/levels/apartment.tscn.

Одноразовый генератор: геометрия (стены с проёмами, полы, мебель-коробки) и расстановка
готовых компонентов проекта (двери, головоломки, аномалии, хоррор-сцена).
ВНИМАНИЕ: после ручных правок сцены в редакторе Godot этот скрипт не перезапускать —
он перезапишет файл целиком.

Координаты: X — восток, Z — юг, Y — вверх; пол на y = 0, потолок на y = 2.7.
"""
import math
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "scenes", "levels", "apartment.tscn")

H = 2.7          # высота потолка
T = 0.2          # толщина стен
DOOR_W = 1.0     # ширина дверного проёма
DOOR_H = 2.15    # высота дверного проёма


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def vec3(x, y, z):
    return f"Vector3({f(x)}, {f(y)}, {f(z)})"


def color(r, g, b, a=1.0):
    return f"Color({f(r)}, {f(g)}, {f(b)}, {f(a)})"


def tf(pos=(0, 0, 0), yaw=0.0, pitch=0.0):
    """Transform3D с поворотом yaw (вокруг Y) и pitch (вокруг X), базис записывается по строкам."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    # R = Ry * Rx
    rows = [
        [cy, sy * sp, sy * cp],
        [0.0, cp, -sp],
        [-sy, cy * sp, cy * cp],
    ]
    vals = [rows[r][c] for r in range(3) for c in range(3)] + list(pos)
    return "Transform3D(" + ", ".join(f(v) for v in vals) + ")"


class Scene:
    def __init__(self):
        self.ext = []        # (type, path, id)
        self.subs = []       # text blocks
        self.nodes = []      # text blocks
        self._ext_ids = {}
        self._sub_keys = {}
        self._n = 0

    def ext_res(self, typ, path):
        if path not in self._ext_ids:
            rid = f"{len(self.ext) + 1}_{os.path.splitext(os.path.basename(path))[0][:16]}"
            self._ext_ids[path] = rid
            self.ext.append((typ, path, rid))
        return f'ExtResource("{self._ext_ids[path]}")'

    def sub(self, typ, props, key=None):
        if key is not None and key in self._sub_keys:
            return self._sub_keys[key]
        self._n += 1
        rid = f"{typ}_{self._n}"
        block = [f'[sub_resource type="{typ}" id="{rid}"]'] + [f"{k} = {v}" for k, v in props.items()]
        self.subs.append("\n".join(block))
        ref = f'SubResource("{rid}")'
        if key is not None:
            self._sub_keys[key] = ref
        return ref

    def node(self, name, typ=None, parent=".", props=None, instance=None, groups=None, node_paths=None):
        head = f'[node name="{name}"'
        if typ:
            head += f' type="{typ}"'
        if parent is not None:
            head += f' parent="{parent}"'
        if node_paths:
            head += " node_paths=PackedStringArray(" + ", ".join(f'"{p}"' for p in node_paths) + ")"
        if groups:
            head += " groups=[" + ", ".join(f'"{g}"' for g in groups) + "]"
        if instance:
            head += f" instance={instance}"
        head += "]"
        lines = [head] + [f"{k} = {v}" for k, v in (props or {}).items()]
        self.nodes.append("\n".join(lines))
        if parent is None:
            return "."
        return name if parent == "." else f"{parent}/{name}"

    def write(self, path):
        load_steps = len(self.ext) + len(self.subs) + 1
        out = [f"[gd_scene load_steps={load_steps} format=3]", ""]
        for typ, p, rid in self.ext:
            out.append(f'[ext_resource type="{typ}" path="{p}" id="{rid}"]')
        out.append("")
        out += [s + "\n" for s in self.subs]
        out += [n + "\n" for n in self.nodes]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))


S = Scene()

# --- Внешние ресурсы ----------------------------------------------------------------------------
SCR = lambda p: S.ext_res("Script", f"res://scripts/{p}")
SCN = lambda p: S.ext_res("PackedScene", f"res://scenes/{p}")
RES = lambda p: S.ext_res("Resource", f"res://resources/{p}")
DLG = lambda name: RES(f"dialogues/apartment/{name}.tres")
SND = lambda p: S.ext_res("AudioStream", f"res://assets/audio/{p}")

R_VIS = SCR("reality/reality_visibility.gd")
R_MAT = SCR("reality/reality_material.gd")
R_LIGHT = SCR("reality/reality_light.gd")
R_ENV = SCR("reality/reality_environment.gd")
R_AMB = SCR("reality/reality_ambience.gd")
FLAG_VIS = SCR("puzzles/flag_visibility.gd")
EXAMINE = SCR("interactables/examinable.gd")
DLG_TRIGGER = SCR("interactables/dialogue_trigger.gd")
HINT_TRIGGER = SCR("interactables/hint_trigger.gd")
ANOMALY = SCR("interactables/anomaly_trigger.gd")
PHOTO = SCR("puzzles/photo_frame_puzzle.gd")
VISITOR = SCR("horror/first_visitor_event.gd")
LEVEL = SCR("levels/apartment.gd")

DOOR = SCN("interactables/door.tscn")
PICKUP = SCN("interactables/pickup_item.tscn")
FRAGMENT = SCN("interactables/memory_fragment.tscn")
WARDROBE = SCN("interactables/wardrobe.tscn")
HOLLOW = SCN("horror/hollow.tscn")

REALITY, MEMORY = 0, 1


# --- Материалы ----------------------------------------------------------------------------------
# Текстуры Poly Haven (CC0): имя набора -> размер узора в метрах (из каталога Poly Haven).
TEXTURES = {
    "wood_floor_worn": 2.0, "beige_wall_001": 3.0, "white_plaster_02": 1.0,
    "floor_tiles_06": 1.5, "dark_wood": 2.0, "wood_table_001": 1.5,
}


MAT_DIR = os.path.join(ROOT, "assets", "materials")


def mat(name, rgb, rough=0.85, metal=0.0, emission=None, energy=1.0, unshaded=False, texture=None, world=True):
    """Пишет материал в assets/materials/<name>.tres и возвращает ссылку на него.
    Общие файлы нужны, чтобы модели из Blender (tools/blender/) использовали те же материалы.
    texture — набор из TEXTURES. Наложение мировое трипланарное: у коробок нет своей UV-развёртки,
    а так узор идёт непрерывно через соседние сегменты и не растягивается. rgb для текстурного
    материала — оттенок (REALITY холоднее и темнее, MEMORY теплее)."""
    ext = []
    props = {"albedo_color": color(*rgb), "roughness": f(rough)}
    if texture:
        def t(kind):
            ext.append(f"res://assets/textures/{texture}/{texture}_{kind}_1k.jpg")
            return f'ExtResource("{len(ext)}")'
        scale = 1.0 / TEXTURES[texture]
        props.update({
            "albedo_texture": t("diff"),
            "roughness": "1.0", "roughness_texture": t("rough"),
            "normal_enabled": "true", "normal_texture": t("nor_gl"),
            "uv1_scale": vec3(scale, scale, scale),
            "uv1_triplanar": "true", "uv1_world_triplanar": "true" if world else "false",
        })
    if metal:
        props["metallic"] = f(metal)
    if emission:
        props["emission_enabled"] = "true"
        props["emission"] = color(*emission)
        props["emission_energy_multiplier"] = f(energy)
    if unshaded:
        props["shading_mode"] = "0"
    lines = [f'[gd_resource type="StandardMaterial3D" load_steps={len(ext) + 1} format=3]', ""]
    lines += [f'[ext_resource type="Texture2D" path="{p}" id="{i + 1}"]' for i, p in enumerate(ext)]
    lines += ["", "[resource]", f'resource_name = "{name}"'] + [f"{k} = {v}" for k, v in props.items()]
    os.makedirs(MAT_DIR, exist_ok=True)
    with open(os.path.join(MAT_DIR, f"{name}.tres"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return S.ext_res("Material", f"res://assets/materials/{name}.tres")


M = {
    "wall_r": mat("wall_r", (0.5, 0.53, 0.58), texture="beige_wall_001"),
    "wall_m": mat("wall_m", (1.0, 0.9, 0.76), texture="beige_wall_001"),
    "wall_lina_m": mat("wall_lina_m", (1.0, 0.82, 0.88), texture="beige_wall_001"),
    "ceil_r": mat("ceil_r", (0.38, 0.4, 0.44), texture="white_plaster_02"),
    "ceil_m": mat("ceil_m", (0.95, 0.9, 0.82), texture="white_plaster_02"),
    "wood_floor_r": mat("wood_floor_r", (0.42, 0.42, 0.45), texture="wood_floor_worn"),
    "wood_floor_m": mat("wood_floor_m", (1.0, 0.88, 0.76), texture="wood_floor_worn"),
    "tile_r": mat("tile_r", (0.45, 0.48, 0.52), texture="floor_tiles_06"),
    "tile_m": mat("tile_m", (1.0, 1.0, 0.97), texture="floor_tiles_06"),
    "wood_dark": mat("wood_dark", (0.62, 0.55, 0.5), texture="dark_wood"),
    "wood_light": mat("wood_light", (1.0, 0.95, 0.9), texture="wood_table_001"),
    "fabric_blue": mat("fabric_blue", (0.22, 0.27, 0.37), 0.95),
    "fabric_red": mat("fabric_red", (0.45, 0.18, 0.18), 0.95),
    "fabric_pink": mat("fabric_pink", (0.8, 0.5, 0.6), 0.95),
    "white": mat("white", (0.78, 0.78, 0.76), 0.5),
    "metal": mat("metal", (0.55, 0.56, 0.58), 0.35, metal=0.6),
    "black": mat("black", (0.04, 0.04, 0.05), 0.6),
    "paper": mat("paper", (0.85, 0.82, 0.74), 0.9, emission=(0.35, 0.33, 0.28), energy=0.35),
    "photo": mat("photo", (0.55, 0.5, 0.42), 0.6),
    "photo_dark": mat("photo_dark", (0.08, 0.07, 0.07), 0.9),
    "sil_adult": mat("sil_adult", (0.25, 0.22, 0.2), 0.8),
    "sil_child": mat("sil_child", (0.75, 0.45, 0.4), 0.8),
    "sil_visitor": mat("sil_visitor", (0.02, 0.02, 0.025), 1.0),
    "window_r": mat("window_r", (0.1, 0.13, 0.2), 0.2, emission=(0.22, 0.3, 0.45), energy=0.7),
    "window_m": mat("window_m", (0.3, 0.2, 0.12), 0.2, emission=(0.95, 0.55, 0.3), energy=0.8),
    "mirror": mat("mirror", (0.16, 0.18, 0.21), 0.3, metal=0.7),
    "clock_face": mat("clock_face", (0.06, 0.06, 0.07), 0.6),
    "ceramic": mat("ceramic", (0.86, 0.87, 0.85), 0.25),
    "piggy": mat("piggy", (0.95, 0.62, 0.7), 0.4),
    "toy_yellow": mat("toy_yellow", (0.9, 0.75, 0.2), 0.7),
    "toy_blue": mat("toy_blue", (0.25, 0.45, 0.8), 0.7),
    "teddy": mat("teddy", (0.55, 0.38, 0.22), 1.0),
    "lamp_shade": mat("lamp_shade", (0.9, 0.82, 0.6), 0.9, emission=(1.0, 0.8, 0.5), energy=0.6),
    "debris": mat("debris", (0.2, 0.19, 0.18), 1.0),
    "rug": mat("rug", (0.5, 0.2, 0.15), 1.0),
    "landing": mat("landing", (0.22, 0.22, 0.24), texture="white_plaster_02"),
    "dark_void": mat("dark_void", (0.0, 0.0, 0.0), 1.0, unshaded=True),
    # Только для моделей из tools/blender/: двери двигаются, поэтому у них узор в координатах объекта.
    "wood_door": mat("wood_door", (0.55, 0.47, 0.42), texture="dark_wood", world=False),
    "chrome": mat("chrome", (0.78, 0.79, 0.8), 0.18, metal=0.9),
    "book_green": mat("book_green", (0.2, 0.32, 0.22), 0.8),
    "book_beige": mat("book_beige", (0.7, 0.62, 0.48), 0.85),
}


def box_mesh(size, material):
    return S.sub("BoxMesh", {"material": material, "size": vec3(*size)}, key=("box", size, material))


def box_shape(size):
    return S.sub("BoxShape3D", {"size": vec3(*size)}, key=("shape", size))


def sphere_mesh(radius, material):
    return S.sub("SphereMesh", {"material": material, "radius": f(radius), "height": f(radius * 2),
                                "radial_segments": "16", "rings": "8"}, key=("sphere", radius, material))


def cyl_mesh(radius, height, material):
    return S.sub("CylinderMesh", {"material": material, "top_radius": f(radius), "bottom_radius": f(radius),
                                  "height": f(height), "radial_segments": "16"},
                 key=("cyl", radius, height, material))


def mesh(parent, name, pos, size, material, yaw=0.0, reality=None):
    """Визуальный меш-коробка без коллизии. reality=(mat_r, mat_m) — материал меняется по реальности."""
    props = {"transform": tf(pos, yaw), "mesh": box_mesh(size, material)}
    if reality:
        props["script"] = R_MAT
        props["reality_material"] = reality[0]
        props["memory_material"] = reality[1]
    return S.node(name, "MeshInstance3D", parent, props)


def solid(parent, name, center, size, material, reality=None, yaw=0.0, script=None, extra=None):
    """Статичное тело-коробка: меш + коллизия. Возвращает путь узла."""
    props = {"transform": tf(center, yaw)}
    if script:
        props["script"] = script
    props.update(extra or {})
    path = S.node(name, "StaticBody3D", parent, props)
    mesh(path, "Mesh", (0, 0, 0), size, material, reality=reality)
    S.node("Collision", "CollisionShape3D", path, {"shape": box_shape(size)})
    return path


def MODEL(name):
    """Модель из tools/blender/build_furniture.py."""
    return S.ext_res("PackedScene", f"res://assets/models/furniture/{name}.glb")


def prop(parent, name, pos, parts, yaw=0.0, collide=True, script=None, extra=None, model=None, pitch=0.0):
    """Предмет мебели: parts = [(offset, size, material), ...].
    Без model части рисуются коробками. С model рисуется модель, а parts задают только коллизию."""
    props = {"transform": tf(pos, yaw, pitch)}
    if script:
        props["script"] = script
    props.update(extra or {})
    path = S.node(name, "StaticBody3D" if collide else "Node3D", parent, props)
    if model:
        S.node("Model", None, path, instance=MODEL(model))
    for i, (off, size, material) in enumerate(parts):
        if not model:
            mesh(path, f"Part{i}", off, size, material)
        if collide:
            S.node(f"Shape{i}", "CollisionShape3D", path, {"transform": tf(off), "shape": box_shape(size)})
    return path


def examinable(parent, name, pos, parts, dialogue, prompt="Осмотреть", yaw=0.0, model=None):
    return prop(parent, name, pos, parts, yaw=yaw, script=EXAMINE, model=model,
                extra={"prompt": f'"{prompt}"', "dialogue": DLG(dialogue)})


def examine_zone(parent, name, center, size, dialogue, prompt="Осмотреть"):
    """Осматриваемая зона без видимого меша (например, окно): только коллизия для луча взаимодействия."""
    path = S.node(name, "StaticBody3D", parent, {"transform": tf(center), "script": EXAMINE,
                                                 "prompt": f'"{prompt}"', "dialogue": DLG(dialogue)})
    S.node("Collision", "CollisionShape3D", path, {"shape": box_shape(size)})
    return path


def label(parent, name, pos, text, yaw=0.0, size=48, rgb=(1, 0.2, 0.15), pixel=0.004, outline=0):
    return S.node(name, "Label3D", parent, {
        "transform": tf(pos, yaw), "pixel_size": f(pixel), "modulate": color(*rgb),
        "outline_size": str(outline), "text": f'"{text}"', "font_size": str(size),
    })


def reality_group(parent, name, state):
    return S.node(name, "Node3D", parent, {"script": R_VIS, "visible_in": str(state)})


def flag_group(parent, name, flag, when_set=True):
    return S.node(name, "Node3D", parent, {"script": FLAG_VIS, "flag": f'&"{flag}"',
                                           "visible_when_set": "true" if when_set else "false"})


def area(parent, name, center, size, script, extra, signal_to=None):
    props = {"transform": tf(center), "script": script}
    props.update(extra)
    path = S.node(name, "Area3D", parent, props)
    S.node("Shape", "CollisionShape3D", path, {"shape": box_shape(size)})
    return path


# --- Стены с проёмами -----------------------------------------------------------------------------
WALL_R = (M["wall_r"], M["wall_m"])
CEIL_R = (M["ceil_r"], M["ceil_m"])
WOOD_R = (M["wood_floor_r"], M["wood_floor_m"])
TILE_R = (M["tile_r"], M["tile_m"])

_wall_n = [0]


def wall_box(parent, x0, x1, y0, y1, z0, z1, reality=WALL_R):
    if x1 - x0 < 0.01 or y1 - y0 < 0.01 or z1 - z0 < 0.01:
        return
    _wall_n[0] += 1
    center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    size = (x1 - x0, y1 - y0, z1 - z0)
    solid(parent, f"W{_wall_n[0]:02d}", center, size, reality[0], reality=reality)


def wall_x(parent, z0, z1, x0, x1, openings=(), reality=WALL_R):
    """Стена вдоль оси X (между z0..z1). openings = [(a, b, y_bottom, y_top), ...] по X."""
    cur = x0
    for a, b, yb, yt in sorted(openings):
        wall_box(parent, cur, a, 0, H, z0, z1, reality)
        wall_box(parent, a, b, 0, yb, z0, z1, reality)
        wall_box(parent, a, b, yt, H, z0, z1, reality)
        cur = b
    wall_box(parent, cur, x1, 0, H, z0, z1, reality)


def wall_z(parent, x0, x1, z0, z1, openings=(), reality=WALL_R):
    """Стена вдоль оси Z (между x0..x1). openings = [(a, b, y_bottom, y_top), ...] по Z."""
    cur = z0
    for a, b, yb, yt in sorted(openings):
        wall_box(parent, x0, x1, 0, H, cur, a, reality)
        wall_box(parent, x0, x1, 0, yb, a, b, reality)
        wall_box(parent, x0, x1, yt, H, a, b, reality)
        cur = b
    wall_box(parent, x0, x1, 0, H, cur, z1, reality)


def door_gap(center, width=DOOR_W):
    return (center - width / 2, center + width / 2, 0.0, DOOR_H)


def window_gap(a, b):
    return (a, b, 0.9, 2.1)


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
])

# --- Окружение и звук ---------------------------------------------------------------------------
env_r = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.01, 0.01, 0.015),
    "ambient_light_source": "2", "ambient_light_color": color(0.3, 0.33, 0.42), "ambient_light_energy": "0.32",
    "tonemap_mode": "2", "fog_enabled": "true", "fog_light_color": color(0.04, 0.045, 0.06),
    "fog_density": "0.035",
})
env_m = S.sub("Environment", {
    "background_mode": "1", "background_color": color(0.05, 0.035, 0.025),
    "ambient_light_source": "2", "ambient_light_color": color(0.62, 0.5, 0.38), "ambient_light_energy": "0.55",
    "tonemap_mode": "2", "fog_enabled": "true", "fog_light_color": color(0.3, 0.22, 0.15),
    "fog_density": "0.01",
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
# Лестничная площадка за входной дверью.
wall_x(WALLS, 4.4, 4.6, 11 + T, 13.2, reality=(M["landing"], M["landing"]))
wall_x(WALLS, 6.0, 6.2, 11 + T, 13.2, reality=(M["landing"], M["landing"]))
wall_z(WALLS, 13.0, 13.2, 4.6, 6.0, reality=(M["landing"], M["landing"]))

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
    solid(FLOORS, f"{name}Floor", ((x0e + x1e) / 2, -0.05, (z0e + z1e) / 2), size_f, floor_mats[0], reality=floor_mats)
    solid(FLOORS, f"{name}Ceiling", ((x0e + x1e) / 2, H + 0.05, (z0e + z1e) / 2), size_f, CEIL_R[0], reality=CEIL_R)
solid(FLOORS, "LandingFloor", (12.1, -0.05, 5.3), (1.8, 0.1, 1.6), M["landing"])
solid(FLOORS, "LandingCeiling", (12.1, H + 0.05, 5.3), (1.8, 0.1, 1.6), M["landing"])
# Тёмный пролёт лестницы вниз: чёрная «пустота», в которую уходит площадка.
mesh(FLOORS, "StairVoid", (12.6, 0.006, 5.3), (0.7, 0.02, 1.2), M["dark_void"])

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
    mesh(WINDOWS, f"Sill{i}", (cx, 0.88, cz + (0.2 if cz < 0 else -0.2)), (w + 0.1, 0.04, 0.3), M["white"])

# --- Свет -----------------------------------------------------------------------------------------
LIGHTS = S.node("Lights", "Node3D")


def room_light(name, pos, rng, reality_energy, memory_energy, memory_rgb=(1.0, 0.8, 0.58)):
    path = S.node(name, "OmniLight3D", LIGHTS, {
        "transform": tf(pos), "light_color": color(0.7, 0.76, 0.95), "light_energy": f(reality_energy),
        "omni_range": f(rng), "script": R_LIGHT,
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
S.node("LandingLight", "OmniLight3D", LIGHTS, {"transform": tf((12.3, 2.3, 5.3)),
                                               "light_color": color(0.85, 0.9, 1.0), "light_energy": "0.5",
                                               "omni_range": "3.5"})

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
corridor_clock = prop(FURN, "CorridorClock", (6.0, 1.9, 4.63), [((0, 0, 0.02), (0.36, 0.36, 0.04), M["clock_face"])],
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
living_clock = prop(FURN, "LivingClock", (0.03, 1.9, 7.4), [((0.02, 0, 0), (0.04, 0.4, 0.4), M["clock_face"])],
                    collide=False)
r_digits = reality_group(living_clock, "RealityDigits", REALITY)
label(r_digits, "Digits", (0.045, 0, 0), "03:17", yaw=90, size=48, pixel=0.003)
m_digits = reality_group(living_clock, "MemoryDigits", MEMORY)
label(m_digits, "Digits", (0.045, 0, 0), "21:40", yaw=90, size=48, pixel=0.003, rgb=(1.0, 0.85, 0.5))
examinable(MEM, "LivingClockMemory", (0.08, 1.9, 7.4), [((0, 0, 0), (0.04, 0.4, 0.4), M["clock_face"])],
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
mesh(torn, "Photo", (0, 0, 0.022), (0.6, 0.44, 0.004), M["photo"])
mesh(torn, "HoleA", (-0.17, 0.08, 0.025), (0.16, 0.18, 0.003), M["photo_dark"], yaw=0)
mesh(torn, "HoleB", (0.16, -0.08, 0.025), (0.18, 0.14, 0.003), M["photo_dark"])
mesh(torn, "HoleC", (0.02, 0.12, 0.025), (0.12, 0.14, 0.003), M["photo_dark"])
restored = S.node("RestoredPhoto", "Node3D", photo, {"visible": "false"})
mesh(restored, "Photo", (0, 0, 0.022), (0.6, 0.44, 0.004), M["photo"])
mesh(restored, "Elias", (-0.08, -0.04, 0.026), (0.11, 0.3, 0.003), M["sil_adult"])
mesh(restored, "Lina", (0.05, -0.09, 0.026), (0.08, 0.2, 0.003), M["sil_child"])
mesh(restored, "PiggyBank", (0.05, -0.08, 0.028), (0.04, 0.035, 0.003), M["piggy"])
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
kitchen_clock = examinable(REAL, "KitchenClock", (6.63, 1.9, 10.0), [((0.02, 0, 0), (0.04, 0.34, 0.34), M["clock_face"])],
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
mirror = examinable(FURN, "Mirror", (6.17, 1.6, 2.5), [((0, 0, 0), (0.03, 0.6, 0.5), M["mirror"])],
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
mesh(MEM, "Towel", (4.05, 1.3, 1.6), (0.04, 0.6, 0.4), M["fabric_blue"])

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
mesh(desk, "Drawings", (0.05, 0.625, 0.1), (0.3, 0.008, 0.4), M["paper"], yaw=8)
mesh(desk, "Drawings2", (0.1, 0.63, -0.2), (0.28, 0.006, 0.38), M["paper"], yaw=-14)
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
# Финал: лестничная площадка за входной дверью.
# ================================================================================================
end = S.node("EndTrigger", "Area3D", ".", {"transform": tf((12.2, 1.0, 5.3)), "collision_layer": "0"})
S.node("Shape", "CollisionShape3D", end, {"shape": box_shape((1.2, 2.0, 1.2))})

# Подключения сигналов.
S.nodes.append('[connection signal="body_entered" from="EndTrigger" to="." method="_on_end_trigger_body_entered"]')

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
