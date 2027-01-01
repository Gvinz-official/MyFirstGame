#!/usr/bin/env python3
"""Общий набор для генераторов уровней (tools/build_apartment.py, tools/build_school.py).

Запись сцены .tscn, материалы assets/materials/*.tres, стены с проёмами, мебель из коробок или моделей
и стандартные компоненты проекта (осмотр, зоны, группы реальностей).
Координаты: X — восток, Z — юг, Y — вверх; пол на y = 0.
Высота потолка H по умолчанию 2.7; уровень может поменять её через set_height() до постройки стен.
"""
import math
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

H = 2.7          # высота потолка
T = 0.2          # толщина стен
DOOR_W = 1.0     # ширина дверного проёма
DOOR_H = 2.15    # высота дверного проёма
WALL_OVERLAP = 0.1  # насколько стены заходят в пол и потолок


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
R_SOUND = SCR("audio/reality_sound.gd")
FLAG_VIS = SCR("puzzles/flag_visibility.gd")
EXAMINE = SCR("interactables/examinable.gd")
DLG_TRIGGER = SCR("interactables/dialogue_trigger.gd")
HINT_TRIGGER = SCR("interactables/hint_trigger.gd")
ANOMALY = SCR("interactables/anomaly_trigger.gd")
PHOTO = SCR("puzzles/photo_frame_puzzle.gd")
VISITOR = SCR("horror/first_visitor_event.gd")

DOOR = SCN("interactables/door.tscn")
PICKUP = SCN("interactables/pickup_item.tscn")
FRAGMENT = SCN("interactables/memory_fragment.tscn")
WARDROBE = SCN("interactables/wardrobe.tscn")
HOLLOW = SCN("horror/hollow.tscn")

REALITY, MEMORY = 0, 1


# --- Материалы ----------------------------------------------------------------------------------
# Текстуры Poly Haven (CC0): имя набора -> размер узора в метрах (из каталога Poly Haven).
# Имя набора -> (размер узора в метрах, разрешение цвета и нормалей). Шероховатость всегда 1K.
TEXTURES = {
    # Первые наборы (1K).
    "wood_floor_worn": (2.0, "1k"), "beige_wall_001": (3.0, "1k"), "white_plaster_02": (1.0, "1k"),
    "floor_tiles_06": (1.5, "1k"), "dark_wood": (2.0, "1k"), "wood_table_001": (1.5, "1k"),
    # Большие поверхности (2K).
    "herringbone_parquet": (3.4, "2k"), "beige_wall_002": (3.0, "2k"), "white_stucco": (2.0, "2k"),
    "interior_tiles": (1.9, "2k"), "worn_tile_floor": (2.0, "2k"), "terrazzo_tiles": (2.0, "2k"),
    "laminate_floor_02": (1.7, "2k"), "plastered_wall": (2.0, "2k"),
    # Мебель, ткани, металл (1K).
    "concrete_floor_worn_001": (3.0, "1k"), "worn_plaster_wall": (1.8, "1k"),
    "american_walnut_veneer": (1.0, "1k"), "oak_veneer_01": (1.83, "1k"),
    "velour_velvet": (0.28, "1k"), "rough_linen": (0.27, "1k"), "cotton_jersey": (0.26, "1k"),
    "caban": (0.27, "1k"), "wool_boucle": (0.35, "1k"), "poly_wool_herringbone": (0.27, "1k"),
    "brown_leather": (0.4, "1k"), "painted_metal_shutter": (2.0, "1k"),
    # Центральная площадь.
    "cobblestone_pavement": (2.5, "2k"), "patterned_paving": (2.0, "2k"), "plaster_brick_01": (2.7, "2k"),
    "painted_plaster_wall": (2.0, "2k"), "asphalt_02": (3.0, "1k"), "dark_brick_wall": (1.05, "1k"),
    "granite_tile": (2.3, "1k"), "rusty_metal_02": (1.0, "1k"), "green_metal_rust": (1.0, "1k"),
    "grey_roof_tiles": (3.0, "1k"),
    # Кора деревьев площади.
    "bark_brown_02": (1.0, "1k"),
}


MAT_DIR = os.path.join(ROOT, "assets", "materials")


# Наборы только для рельефа и шероховатости (цвет материала остаётся своим): имя -> размер узора в метрах.
DETAIL = {"metal_wear": 0.35}


def mat(name, rgb, rough=0.85, metal=0.0, emission=None, energy=1.0, unshaded=False, texture=None, world=True,
        vcol=True, normal_scale=1.0, detail=None):
    """Пишет материал в assets/materials/<name>.tres и возвращает ссылку на него.
    Общие файлы нужны, чтобы модели из Blender (tools/blender/) использовали те же материалы.
    texture — набор из TEXTURES. Наложение мировое трипланарное: у коробок нет своей UV-развёртки,
    а так узор идёт непрерывно через соседние сегменты и не растягивается. rgb для текстурного
    материала — оттенок (REALITY холоднее и темнее, MEMORY теплее).
    vcol: цвет вершин умножается на цвет материала — так модели из Blender несут запечённое затенение (AO);
    у коробок и стен цвета вершин нет, для них ничего не меняется."""
    ext = []
    props = {"albedo_color": color(*rgb), "roughness": f(rough)}
    if texture:
        size_m, res = TEXTURES[texture]

        def t(kind):
            ext.append(f"res://assets/textures/{texture}/{texture}_{kind}_{'1k' if kind == 'rough' else res}.jpg")
            return f'ExtResource("{len(ext)}")'
        scale = 1.0 / size_m
        props.update({
            "albedo_texture": t("diff"),
            "roughness": "1.0", "roughness_texture": t("rough"),
            "normal_enabled": "true", "normal_scale": f(normal_scale), "normal_texture": t("nor_gl"),
            "uv1_scale": vec3(scale, scale, scale),
            "uv1_triplanar": "true", "uv1_world_triplanar": "true" if world else "false",
        })
    if detail:
        # Своя бесшовная текстура износа (tools/generate_metal_wear.py): шероховатость в канале R
        # умножается на заданную шероховатость, нормали дают мелкие царапины. Цвет не меняется.
        scale = 1.0 / DETAIL[detail]
        for kind, key in (("rough", "roughness_texture"), ("nor_gl", "normal_texture")):
            ext.append(f"res://assets/textures/{detail}/{detail}_{kind}_1k.png")
            props[key] = f'ExtResource("{len(ext)}")'
        props["roughness"] = f(min(1.0, rough * 2.0))
        props.update({"normal_enabled": "true", "normal_scale": f(normal_scale),
                      "uv1_scale": vec3(scale, scale, scale),
                      "uv1_triplanar": "true", "uv1_world_triplanar": "true" if world else "false"})
    if vcol:
        props["vertex_color_use_as_albedo"] = "true"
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
    "wall_r": mat("wall_r", (0.52, 0.55, 0.6), texture="beige_wall_002"),
    "wall_m": mat("wall_m", (1.0, 0.9, 0.78), texture="beige_wall_002"),
    "wall_lina_m": mat("wall_lina_m", (1.0, 0.84, 0.9), texture="beige_wall_002"),
    "ceil_r": mat("ceil_r", (0.4, 0.42, 0.46), texture="white_stucco", normal_scale=0.5),
    "ceil_m": mat("ceil_m", (0.97, 0.93, 0.86), texture="white_stucco", normal_scale=0.5),
    "wood_floor_r": mat("wood_floor_r", (0.45, 0.45, 0.48), texture="herringbone_parquet"),
    "wood_floor_m": mat("wood_floor_m", (1.0, 0.9, 0.8), texture="herringbone_parquet"),
    "tile_r": mat("tile_r", (0.5, 0.53, 0.57), texture="interior_tiles"),
    "tile_m": mat("tile_m", (1.0, 1.0, 0.97), texture="interior_tiles"),
    "wood_dark": mat("wood_dark", (0.75, 0.66, 0.6), texture="american_walnut_veneer"),
    "wood_light": mat("wood_light", (1.0, 0.96, 0.9), texture="oak_veneer_01"),
    "fabric_blue": mat("fabric_blue", (0.42, 0.5, 0.68), texture="caban"),
    "fabric_red": mat("fabric_red", (0.75, 0.32, 0.3), texture="velour_velvet"),
    "fabric_pink": mat("fabric_pink", (1.0, 0.72, 0.8), texture="cotton_jersey"),
    "linen": mat("linen", (0.95, 0.93, 0.88), texture="rough_linen"),
    "upholstery": mat("upholstery", (0.8, 0.6, 0.5), texture="poly_wool_herringbone"),
    "leather": mat("leather", (0.85, 0.75, 0.7), texture="brown_leather"),
    "white": mat("white", (0.68, 0.67, 0.64), 0.55),
    "trim": mat("trim", (0.7, 0.68, 0.64), 0.6),
    "metal": mat("metal", (0.55, 0.56, 0.58), 0.35, metal=0.6, detail="metal_wear"),
    "black": mat("black", (0.04, 0.04, 0.05), 0.6),
    "paper": mat("paper", (0.85, 0.82, 0.74), 0.9, emission=(0.35, 0.33, 0.28), energy=0.35),
    "photo": mat("photo", (0.55, 0.5, 0.42), 0.6),
    "photo_dark": mat("photo_dark", (0.08, 0.07, 0.07), 0.9),
    "sil_adult": mat("sil_adult", (0.25, 0.22, 0.2), 0.8),
    "sil_child": mat("sil_child", (0.75, 0.45, 0.4), 0.8),
    "sil_visitor": mat("sil_visitor", (0.02, 0.02, 0.025), 1.0),
    "window_r": mat("window_r", (0.1, 0.13, 0.2), 0.2, emission=(0.22, 0.3, 0.45), energy=0.7),
    "window_m": mat("window_m", (0.3, 0.2, 0.12), 0.2, emission=(0.95, 0.55, 0.3), energy=0.8),
    "glass": mat("glass", (0.6, 0.7, 0.75), 0.05, metal=0.3),
    "mirror": mat("mirror", (0.16, 0.18, 0.21), 0.3, metal=0.7),
    "clock_face": mat("clock_face", (0.06, 0.06, 0.07), 0.6),
    "ceramic": mat("ceramic", (0.86, 0.87, 0.85), 0.2),
    "piggy": mat("piggy", (0.95, 0.62, 0.7), 0.35),
    "toy_yellow": mat("toy_yellow", (0.9, 0.75, 0.2), 0.6),
    "toy_blue": mat("toy_blue", (0.25, 0.45, 0.8), 0.6),
    "teddy": mat("teddy", (0.75, 0.55, 0.38), texture="wool_boucle"),
    "lamp_shade": mat("lamp_shade", (0.9, 0.82, 0.6), 0.9, emission=(1.0, 0.8, 0.5), energy=0.6),
    "debris": mat("debris", (0.32, 0.3, 0.28), texture="concrete_floor_worn_001"),
    "rug": mat("rug", (0.7, 0.32, 0.25), texture="wool_boucle"),
    "landing": mat("landing", (0.45, 0.45, 0.47), texture="concrete_floor_worn_001"),
    "landing_wall": mat("landing_wall", (0.5, 0.52, 0.5), texture="worn_plaster_wall"),
    "dark_void": mat("dark_void", (0.0, 0.0, 0.0), 1.0, unshaded=True),
    # Только для моделей из tools/blender/: двери двигаются, поэтому у них узор в координатах объекта.
    "wood_door": mat("wood_door", (0.7, 0.62, 0.56), texture="american_walnut_veneer", world=False),
    "chrome": mat("chrome", (0.78, 0.79, 0.8), 0.15, metal=0.95, detail="metal_wear", normal_scale=0.4),
    "brass": mat("brass", (0.78, 0.6, 0.3), 0.3, metal=0.9, detail="metal_wear", normal_scale=0.6),
    "book_green": mat("book_green", (0.2, 0.32, 0.22), 0.8),
    "book_beige": mat("book_beige", (0.7, 0.62, 0.48), 0.85),
    "radiator": mat("radiator", (0.82, 0.82, 0.8), 0.45, metal=0.2, detail="metal_wear", normal_scale=0.5),
    # Тень под мебелью: чёрная, прозрачность берётся из цвета вершин (запечена в Blender).
    "contact_shadow": S.ext_res("Material", "res://assets/materials/contact_shadow.tres"),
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


def PH_MODEL(asset_id):
    """Модель Poly Haven (CC0), скачанная tools/fetch_polyhaven.py.
    "asset/variant" — предмет, вырезанный из набора tools/split_polyhaven.py."""
    if "/" in asset_id:
        asset_id, variant = asset_id.split("/")
        return S.ext_res("PackedScene", f"res://assets/models/polyhaven/{asset_id}/{asset_id}_{variant}.gltf")
    return S.ext_res("PackedScene", f"res://assets/models/polyhaven/{asset_id}/{asset_id}_1k.gltf")


def deco(parent, name, asset_id, pos, yaw=0.0, scale=1.0, pitch=0.0, collide=None):
    """Декорация Poly Haven: pos — точка, где стоит низ модели. collide — размер коробки коллизии
    (центр на половине высоты) для предметов на полу, иначе без коллизии."""
    path = S.node(name, "StaticBody3D" if collide else "Node3D", parent, {"transform": tf(pos, yaw, pitch)})
    model_props = {} if scale == 1.0 else {
        "transform": f"Transform3D({f(scale)}, 0, 0, 0, {f(scale)}, 0, 0, 0, {f(scale)}, 0, 0, 0)"}
    S.node("Model", None, path, model_props, instance=PH_MODEL(asset_id))
    if collide:
        S.node("Collision", "CollisionShape3D", path, {"transform": tf((0, collide[1] / 2, 0)),
                                                         "shape": box_shape(collide)})
    return path


PLANT_KINDS = [  # (модель, масштаб растения, в глиняном горшке)
    ("pachira_aquatica_01/a", 1.0, True),
    ("anthurium_botany_01/a", 1.25, True),
    ("pachira_aquatica_01/c", 1.0, True),
    ("pachira_aquatica_01/b", 1.4, True),
    ("anthurium_botany_01/c", 1.45, True),
    ("pachira_aquatica_01/d", 0.8, True),
]
_plant_counter = [0]


def potted_plant(parent, name, pos, kind=None, yaw=None, size=1.0):
    """Комнатное растение в горшке. Без kind виды чередуются, чтобы рядом не стояли одинаковые."""
    if kind is None:
        kind = _plant_counter[0] % len(PLANT_KINDS)
        _plant_counter[0] += 1
    model, scale, in_pot = PLANT_KINDS[kind]
    if yaw is None:
        yaw = (_plant_counter[0] * 67) % 360
    path = S.node(name, "StaticBody3D", parent, {"transform": tf(pos, yaw)})
    base = 0.0
    if in_pot:
        ps = 2.0 * size
        S.node("Pot", None, path, {"transform": f"Transform3D({f(ps)}, 0, 0, 0, {f(ps)}, 0, 0, 0, {f(ps)}, 0, 0, 0)"},
               instance=PH_MODEL("planter_pot_clay"))
        base = 0.40 * size
    sc = scale * size
    S.node("Model", None, path, {"transform": f"Transform3D({f(sc)}, 0, 0, 0, {f(sc)}, 0, 0, 0, {f(sc)}, 0, {f(base)}, 0)"},
           instance=PH_MODEL(model))
    S.node("Collision", "CollisionShape3D", path, {"transform": tf((0, 0.4, 0)), "shape": box_shape((0.55, 0.8, 0.55))})
    return path


def fog_layers(parent, name, center, width, height, yaw, colors, count=5, spacing=1.6, alpha=0.32):
    """Мягкая стена тумана: несколько полупрозрачных слоёв один за другим (вдоль взгляда по yaw),
    сверху каждый слой растворяется. colors = (цвет в REALITY, цвет в MEMORY), (r, g, b).
    Вблизи туман не кажется плоской стеной, а вдали полностью закрывает конец уровня."""
    root = S.node(name, "Node3D", parent, {"transform": tf(center, yaw)})
    for state, (r, g, b) in zip((REALITY, MEMORY), colors):
        grp = reality_group(root, ("Reality", "Memory")[state], state)
        grad = S.sub("Gradient", {"offsets": "PackedFloat32Array(0, 0.55, 1)",
                                  "colors": f"PackedColorArray({f(r)}, {f(g)}, {f(b)}, 0, {f(r)}, {f(g)}, {f(b)}, 1, "
                                            f"{f(r)}, {f(g)}, {f(b)}, 1)"})
        tex = S.sub("GradientTexture2D", {"gradient": grad, "fill_from": "Vector2(0, 0)", "fill_to": "Vector2(0, 1)",
                                          "width": "4", "height": "64"})
        for k in range(count):
            a = min(1.0, alpha * (1.0 + k * 0.35))
            m = S.sub("StandardMaterial3D", {"transparency": "1", "shading_mode": "0", "cull_mode": "2",
                                             "albedo_color": color(1, 1, 1, a), "albedo_texture": tex,
                                             "disable_receive_shadows": "true"})
            S.node(f"Layer{k}", "MeshInstance3D", grp, {
                "transform": tf((0, 0, -k * spacing)), "cast_shadow": "0",
                "mesh": S.sub("QuadMesh", {"size": f"Vector2({f(width)}, {f(height)})", "material": m})})
    return root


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


def _dlg(dialogue):
    """Имя диалога квартиры или уже готовая ссылка ExtResource(...)."""
    return dialogue if dialogue.startswith("ExtResource(") else DLG(dialogue)


def examinable(parent, name, pos, parts, dialogue, prompt="Осмотреть", yaw=0.0, model=None):
    return prop(parent, name, pos, parts, yaw=yaw, script=EXAMINE, model=model,
                extra={"prompt": f'"{prompt}"', "dialogue": _dlg(dialogue)})


def examine_zone(parent, name, center, size, dialogue, prompt="Осмотреть"):
    """Осматриваемая зона без видимого меша (например, окно): только коллизия для луча взаимодействия."""
    path = S.node(name, "StaticBody3D", parent, {"transform": tf(center), "script": EXAMINE,
                                                 "prompt": f'"{prompt}"', "dialogue": _dlg(dialogue)})
    S.node("Collision", "CollisionShape3D", path, {"shape": box_shape(size)})
    return path


def picture_mat(image, rough=0.75, emission=0.0):
    """Материал картинки (рисунок, фото): своя UV, без трипланарного наложения."""
    props = {"albedo_texture": S.ext_res("Texture2D", f"res://assets/textures/pictures/{image}"),
             "roughness": f(rough)}
    if emission:
        props.update({"emission_enabled": "true", "emission_texture": props["albedo_texture"],
                      "emission_energy_multiplier": f(emission)})
    return S.sub("StandardMaterial3D", props, key=("pic", image, rough, emission))


def picture(parent, name, pos, size, image, yaw=0.0, pitch=0.0, emission=0.0):
    """Плоская картинка (QuadMesh, лицом к +Z узла). pitch=-90 — лежит на столе лицом вверх."""
    mesh_res = S.sub("QuadMesh", {"material": picture_mat(image, emission=emission), "size": f"Vector2({f(size[0])}, {f(size[1])})"},
                     key=("quad", size, image, emission))
    return S.node(name, "MeshInstance3D", parent, {"transform": tf(pos, yaw, pitch), "mesh": mesh_res})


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


TRIM = True          # плинтусы, карнизы, наличники и подоконники вдоль стен


def _faces(x0, x1, z0, z1):
    """Две длинные грани стены: (ось вдоль стены, координата грани, знак нормали)."""
    if x1 - x0 >= z1 - z0:
        return "x", [(z0, -1), (z1, 1)]
    return "z", [(x0, -1), (x1, 1)]


def _trim_strip(parent, name, axis, face, sign, a, b, y, h, depth):
    """Планка вдоль стены от a до b на высоте y (центр), выступает на depth от грани."""
    if b - a < 0.03:
        return
    off = face + sign * depth / 2
    if axis == "x":
        mesh(parent, name, ((a + b) / 2, y, off), (b - a, h, depth), M["trim"])
    else:
        mesh(parent, name, (off, y, (a + b) / 2), (depth, h, b - a), M["trim"])


def wall_box(parent, x0, x1, y0, y1, z0, z1, reality=WALL_R):
    if x1 - x0 < 0.01 or y1 - y0 < 0.01 or z1 - z0 < 0.01:
        return
    _wall_n[0] += 1
    n = _wall_n[0]
    # Стена заходит на 10 см в пол и в потолок: иначе на стыке (край к краю) на части видеокарт
    # видна тонкая щель, а за ней — фон уровня (светлые «светящиеся» линии в MEMORY).
    gy0 = y0 - WALL_OVERLAP if y0 <= 0.001 else y0
    gy1 = y1 + WALL_OVERLAP if abs(y1 - H) < 0.001 else y1
    center = ((x0 + x1) / 2, (gy0 + gy1) / 2, (z0 + z1) / 2)
    size = (x1 - x0, gy1 - gy0, z1 - z0)
    solid(parent, f"W{n:02d}", center, size, reality[0], reality=reality)
    if not TRIM or min(x1 - x0, z1 - z0) > 0.4:
        return
    axis, faces = _faces(x0, x1, z0, z1)
    a, b = (x0, x1) if axis == "x" else (z0, z1)
    for k, (face, sign) in enumerate(faces):
        if y0 <= 0.001:
            _trim_strip(parent, f"W{n:02d}Skirt{k}", axis, face, sign, a, b, 0.045, 0.09, 0.014)
        if abs(y1 - H) < 0.001:
            _trim_strip(parent, f"W{n:02d}Cornice{k}", axis, face, sign, a, b, H - 0.035, 0.07, 0.03)


def _opening_trim(parent, axis, z0, z1, a, b, yb, yt):
    """Наличники проёма с двух сторон стены; у окна ещё подоконник."""
    if not TRIM:
        return
    _wall_n[0] += 1
    n = _wall_n[0]
    w = 0.07
    for k, (face, sign) in enumerate([(z0, -1), (z1, 1)]):
        def strip(name, pa, pb, y, h, depth=0.02):
            _trim_strip(parent, f"O{n:02d}{name}{k}", axis, face, sign, pa, pb, y, h, depth)
        bottom = max(yb, 0.0)
        strip("L", a - w, a, (bottom + yt + w) / 2, yt + w - bottom)
        strip("R", b, b + w, (bottom + yt + w) / 2, yt + w - bottom)
        strip("Top", a - w, b + w, yt + w / 2, w)
        if yb > 0.01:
            strip("Sill", a - w - 0.03, b + w + 0.03, yb - 0.02, 0.04, depth=0.2)
            strip("Apron", a - w, b + w, yb - 0.07, 0.08, depth=0.016)


def _door_light_stops(parent, axis, w0, w1, a, b, yt):
    """Невидимые «притворы» дверного проёма: только отбрасывают тень (cast_shadow = SHADOWS_ONLY).
    Полотно двери уже проёма (щели 2 см по бокам и 5 см сверху), и свет из освещённой комнаты
    проходил в щели закрытой двери: на стене напротив появлялась светлая рамка «из ниоткуда».
    Без коллизии и невидимы, поэтому не мешают двери открываться."""
    _wall_n[0] += 1
    n = _wall_n[0]
    s, t = 0.06, 0.09
    parts = [(a, a + s, 0.0, yt), (b - s, b, 0.0, yt), (a, b, yt - t, yt)]
    for k, (p0, p1, y0, y1) in enumerate(parts):
        if axis == "x":
            center, size = ((p0 + p1) / 2, (y0 + y1) / 2, (w0 + w1) / 2), (p1 - p0, y1 - y0, w1 - w0)
        else:
            center, size = ((w0 + w1) / 2, (y0 + y1) / 2, (p0 + p1) / 2), (w1 - w0, y1 - y0, p1 - p0)
        S.node(f"DoorStop{n:02d}_{k}", "MeshInstance3D", parent, {
            "transform": tf(center), "cast_shadow": "3",
            "mesh": S.sub("BoxMesh", {"size": vec3(*size)}, key=("stop", size))})


def wall_x(parent, z0, z1, x0, x1, openings=(), reality=WALL_R):
    """Стена вдоль оси X (между z0..z1). openings = [(a, b, y_bottom, y_top), ...] по X."""
    cur = x0
    for a, b, yb, yt in sorted(openings):
        wall_box(parent, cur, a, 0, H, z0, z1, reality)
        wall_box(parent, a, b, 0, yb, z0, z1, reality)
        wall_box(parent, a, b, yt, H, z0, z1, reality)
        if z1 - z0 <= 0.4:
            _opening_trim(parent, "x", z0, z1, a, b, yb, yt)
        if yb <= 0.001 and abs(yt - DOOR_H) < 0.001:
            _door_light_stops(parent, "x", z0, z1, a, b, yt)
        cur = b
    wall_box(parent, cur, x1, 0, H, z0, z1, reality)


def wall_z(parent, x0, x1, z0, z1, openings=(), reality=WALL_R):
    """Стена вдоль оси Z (между x0..x1). openings = [(a, b, y_bottom, y_top), ...] по Z."""
    cur = z0
    for a, b, yb, yt in sorted(openings):
        wall_box(parent, x0, x1, 0, H, cur, a, reality)
        wall_box(parent, x0, x1, 0, yb, a, b, reality)
        wall_box(parent, x0, x1, yt, H, a, b, reality)
        if x1 - x0 <= 0.4:
            _opening_trim(parent, "z", x0, x1, a, b, yb, yt)
        if yb <= 0.001 and abs(yt - DOOR_H) < 0.001:
            _door_light_stops(parent, "z", x0, x1, a, b, yt)
        cur = b
    wall_box(parent, x0, x1, 0, H, cur, z1, reality)


def door_gap(center, width=DOOR_W):
    return (center - width / 2, center + width / 2, 0.0, DOOR_H)


def window_gap(a, b):
    return (a, b, 0.9, 2.1)


def set_height(h):
    """Высота потолка для wall_x / wall_z этого уровня."""
    global H
    H = h


def write_dialogue(folder, dialogue_id, lines):
    """Пишет resources/dialogues/<folder>/<dialogue_id>.tres.
    lines — [(говорящий, текст) или (говорящий, текст, длительность)]; пустой говорящий — ремарка."""
    out = [f'[gd_resource type="Resource" script_class="DialogueData" load_steps={len(lines) + 3} format=3]', "",
           '[ext_resource type="Script" path="res://scripts/dialogue/dialogue_line.gd" id="1_line"]',
           '[ext_resource type="Script" path="res://scripts/dialogue/dialogue_data.gd" id="2_data"]', ""]
    for i, line in enumerate(lines):
        speaker, text = line[0], line[1]
        out += [f'[sub_resource type="Resource" id="Line_{i}"]', 'script = ExtResource("1_line")',
                f'speaker = "{speaker}"', f'text = "{text}"']
        if len(line) > 2:
            out.append(f"duration = {f(line[2])}")
        out.append("")
    refs = ", ".join(f'SubResource("Line_{i}")' for i in range(len(lines)))
    out += ["[resource]", 'script = ExtResource("2_data")', f'dialogue_id = &"{dialogue_id}"',
            f'lines = Array[ExtResource("1_line")]([{refs}])', ""]
    path = os.path.join(ROOT, "resources", "dialogues", folder)
    os.makedirs(path, exist_ok=True)
    with open(os.path.join(path, f"{dialogue_id}.tres"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return S.ext_res("Resource", f"res://resources/dialogues/{folder}/{dialogue_id}.tres")


EMOTIONS = {"neutral": 0, "love": 1, "joy": 2, "grief": 3, "guilt": 4, "fear": 5, "anger": 6, "confusion": 7}


def write_memory(file_name, memory_id, title, description, emotion, owner, tags, cost, events=()):
    """Пишет resources/memories/<file_name>.tres (MemoryData) и возвращает ссылку на него."""
    tags_s = ", ".join(f'"{t}"' for t in tags)
    events_s = ", ".join(f'&"{e}"' for e in events)
    text = "\n".join([
        '[gd_resource type="Resource" script_class="MemoryData" load_steps=2 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/memory/memory_data.gd" id="1_data"]', "",
        "[resource]", 'script = ExtResource("1_data")', f'memory_id = &"{memory_id}"', f'title = "{title}"',
        f'description = "{description}"', f"emotion = {EMOTIONS[emotion]}", f'owner_name = "{owner}"',
        f"tags = PackedStringArray({tags_s})", f"sacrifice_cost = {cost}",
        f"linked_events = Array[StringName]([{events_s}])", ""])
    with open(os.path.join(ROOT, "resources", "memories", f"{file_name}.tres"), "w", encoding="utf-8") as fh:
        fh.write(text)
    return S.ext_res("Resource", f"res://resources/memories/{file_name}.tres")


def stairs(parent, name, top, yaw, width, steps, rise, tread, material, edge=None, collide=True, soffit=False):
    """Лестничный марш. top — середина верхнего края марша на уровне пола площадки (x, y, z);
    марш идёт по направлению yaw (локальная +Z узла: (sin yaw, 0, cos yaw)), rise > 0 — вниз, rise < 0 — вверх.
    Ступени — видимые коробки до низа марша; ходит игрок по невидимому пандусу по линии носков ступеней
    (у CharacterBody3D нет «шага вверх», а по пандусу 27° он идёт и вниз, и вверх).
    soffit=True — ступени лежат на наклонной плите, как в настоящем подъезде (снизу гладкий скат),
    а не стоят сплошными столбами до низа марша."""
    path = S.node(name, "Node3D", parent, {"transform": tf(top, yaw)})
    run = steps * tread
    low = min(0.0, -steps * rise) - 0.25
    for i in range(steps):
        y_top = -(i + 1) * rise if rise > 0 else -(i + 1) * rise
        y0 = low
        if soffit:
            y0 = min(-i * rise, -(i + 1) * rise) - 0.12
        h = y_top - y0
        mesh(path, f"Step{i}", (0, y0 + h / 2, (i + 0.5) * tread), (width, h, tread), material)
        if edge is not None:
            mesh(path, f"Nose{i}", (0, y_top - 0.015, i * tread + 0.02), (width, 0.035, 0.045), edge)
    if soffit:
        ln = math.hypot(run, steps * rise)
        px, py = -rise / math.hypot(rise, tread), -tread / math.hypot(rise, tread)   # (z, y) вниз от линии
        th = 0.18
        S.node(f"Soffit", "MeshInstance3D", path, {
            "transform": tf((0, -steps * rise / 2 + py * th / 2, run / 2 + px * th / 2), 0,
                            math.degrees(math.atan2(rise, tread))),
            "mesh": box_mesh((width, th, ln + 0.1), material)})
    if collide:
        ang = math.degrees(math.atan2(rise, tread))
        length = math.hypot(run, steps * rise) + 0.3
        body = S.node(f"{name}Ramp", "StaticBody3D", path, {
            "transform": tf((0, -steps * rise / 2 - 0.1 * math.cos(math.radians(ang)), run / 2), 0, ang),
            "metadata/surface": '&"concrete"'})
        S.node("Collision", "CollisionShape3D", body, {"shape": box_shape((width, 0.2, length))})
    return path


def reverb_zone(parent, name, center, size, room_size=0.7, wet=0.22, damping=0.5):
    """Зона эха (scripts/audio/reverb_zone.gd): пока игрок внутри, на шине SFX звучит реверберация."""
    zone = S.node(name, "Area3D", parent, {"transform": tf(center), "script": SCR("audio/reverb_zone.gd"),
                                          "room_size": f(room_size), "wet": f(wet), "damping": f(damping)})
    S.node("Shape", "CollisionShape3D", zone, {"shape": box_shape(size)})
    return zone
