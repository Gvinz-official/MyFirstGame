#!/usr/bin/env python3
"""Модель The Hollow (assets/models/creatures/hollow.glb), процедурно в Blender.

Высокая исхудавшая фигура ~2.1 м: сутулая спина, наклонённая голова, руки до колен с длинными
пальцами, проступающие позвонки и рёбра, пустые глазницы и вытянутый рот. Тело строится
модификатором Skin по «скелету» из рёбер графа, затем сглаживается и покрывается неровностями.
Затенение в складках (AO) запекается в цвета вершин, как у мебели.

Запуск: python3 tools/blender/build_hollow.py  (нужен модуль bpy, см. README).
Координаты Blender: Z — вверх, лицо смотрит на +Y (в Godot это -Z, «вперёд»).
"""
import math
import os

import bpy
import bmesh
from mathutils import Vector

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "models", "creatures",
                                    "hollow.glb"))


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.world = bpy.data.worlds.new("World")
    sc.world.light_settings.distance = 0.12


def skin_body():
    """Граф «скелета»: точки (x, y, z, радиус) и рёбра между ними."""
    pts = {}
    edges = []

    def p(name, x, y, z, r):
        pts[name] = (Vector((x, y, z)), r)

    def chain(*names):
        for a, b in zip(names, names[1:]):
            edges.append((a, b))

    # Позвоночник: таз, узкая талия, впалая грудь, сутулые плечи, шея вперёд.
    p("pelvis", 0, 0, 0.98, 0.12)
    p("waist", 0, 0.01, 1.16, 0.085)
    p("chest", 0, 0.04, 1.38, 0.13)
    p("upchest", 0, 0.1, 1.56, 0.125)
    p("neck0", 0, 0.2, 1.66, 0.055)
    p("neck1", 0.01, 0.28, 1.73, 0.04)
    p("neck2", 0.03, 0.33, 1.78, 0.038)
    chain("pelvis", "waist", "chest", "upchest", "neck0", "neck1", "neck2")
    # Ноги: худые, колени чуть внутрь, ступни длинные.
    for s, kx in ((1, 0.12), (-1, 0.1)):
        n = "L" if s > 0 else "R"
        p(f"hip{n}", 0.1 * s, 0, 0.95, 0.065)
        p(f"thigh{n}", 0.115 * s, 0.02, 0.75, 0.045)
        p(f"knee{n}", kx * s, 0.06, 0.52, 0.044)
        p(f"shin{n}", 0.125 * s, 0.02, 0.3, 0.03)
        p(f"ankle{n}", 0.13 * s, -0.02, 0.07, 0.026)
        p(f"heel{n}", 0.13 * s, -0.04, 0.025, 0.03)
        p(f"toe{n}", 0.135 * s, 0.17, 0.02, 0.022)
        chain("pelvis", f"hip{n}", f"thigh{n}", f"knee{n}", f"shin{n}", f"ankle{n}", f"heel{n}")
        chain(f"ankle{n}", f"toe{n}")
    # Руки: острые плечи, локти назад, кисти ниже колен, четыре длинных пальца и большой.
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        drop = 0.0 if s > 0 else 0.05            # асимметрия: одна рука висит ниже
        p(f"clav{n}", 0.1 * s, 0.13, 1.58, 0.04)
        p(f"shoulder{n}", 0.21 * s, 0.11, 1.57, 0.048)
        p(f"arm{n}", 0.25 * s, 0.08, 1.36, 0.028)
        p(f"elbow{n}", 0.27 * s, 0.04, 1.14, 0.032)
        p(f"fore{n}", 0.29 * s, 0.1, 0.9 - drop, 0.022)
        p(f"wrist{n}", 0.3 * s, 0.15, 0.68 - drop, 0.02)
        p(f"palm{n}", 0.305 * s, 0.17, 0.6 - drop, 0.03)
        chain("upchest", f"clav{n}", f"shoulder{n}", f"arm{n}", f"elbow{n}", f"fore{n}", f"wrist{n}", f"palm{n}")
        for f, (dx, dy, ln) in enumerate(((-0.03, 0.03, 0.2), (-0.01, 0.035, 0.24), (0.012, 0.03, 0.23),
                                          (0.032, 0.02, 0.19))):
            base = Vector((0.305 * s + dx * s, 0.17 + dy, 0.57 - drop))
            k1 = base + Vector((dx * 0.5 * s, 0.03, -ln * 0.45))
            k2 = k1 + Vector((dx * 0.3 * s, 0.05, -ln * 0.35))
            tip = k2 + Vector((0, 0.06, -ln * 0.22))      # кончики загнуты вперёд, как когти
            for j, (v, r) in enumerate(((base, 0.012), (k1, 0.01), (k2, 0.008), (tip, 0.004))):
                pts[f"f{n}{f}{j}"] = (v, r)
            chain(f"palm{n}", f"f{n}{f}0", f"f{n}{f}1", f"f{n}{f}2", f"f{n}{f}3")
        thumb = [Vector((0.28 * s, 0.2, 0.62 - drop)), Vector((0.27 * s, 0.25, 0.55 - drop)),
                 Vector((0.27 * s, 0.29, 0.5 - drop))]
        for j, v in enumerate(thumb):
            pts[f"t{n}{j}"] = (v, 0.011 - j * 0.003)
        chain(f"palm{n}", f"t{n}0", f"t{n}1", f"t{n}2")

    names = list(pts)
    mesh = bpy.data.meshes.new("HollowBody")
    mesh.from_pydata([pts[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in edges], [])
    obj = bpy.data.objects.new("HollowBody", mesh)
    bpy.context.scene.collection.objects.link(obj)
    skin = obj.modifiers.new("Skin", "SKIN")
    skin.use_smooth_shade = True
    skin.branch_smoothing = 0.6
    for i, n in enumerate(names):
        r = pts[n][1]
        obj.data.skin_vertices[0].data[i].radius = (r, r * 0.9)
    obj.data.skin_vertices[0].data[names.index("pelvis")].use_root = True
    obj.modifiers.new("Subsurf", "SUBSURF").levels = 2
    return obj


def apply_all(obj):
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.scene.objects:
        o.select_set(o == obj)
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def bumps(obj, strength, size, seed):
    """Неровная, «высохшая» кожа: шум по нормали."""
    tex = bpy.data.textures.new(f"Noise{seed}", "CLOUDS")
    tex.noise_scale = size
    tex.noise_depth = 3
    d = obj.modifiers.new("Displace", "DISPLACE")
    d.texture = tex
    d.strength = strength
    d.mid_level = 0.5
    apply_all(obj)


def add_uv_sphere(name, loc, scale, segs=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return o


def boolean_cut(target, cutter):
    mod = target.modifiers.new("Cut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    apply_all(target)
    bpy.data.objects.remove(cutter)


def build_head():
    """Вытянутый череп, наклонён вбок; пустые глазницы и вытянутый вниз рот."""
    head = add_uv_sphere("HollowHead", (0.0, 0.0, 0.0), (0.095, 0.11, 0.135), 32, 24)
    # Скулы и впалые щёки: сжать середину лица.
    for v in head.data.vertices:
        z = v.co.z
        if -0.06 < z < 0.02 and v.co.y > 0:
            v.co.x *= 0.86
        if z < -0.07:                      # длинная узкая челюсть
            v.co.x *= 0.8
            v.co.y *= 0.92
    for sx in (-1, 1):
        boolean_cut(head, add_uv_sphere("Eye", (0.036 * sx, 0.1, 0.025), (0.026, 0.03, 0.022), 16, 12))
    boolean_cut(head, add_uv_sphere("Mouth", (0.0, 0.1, -0.07), (0.022, 0.035, 0.06), 16, 12))
    bumps(head, 0.006, 0.05, 2)
    head.rotation_euler = (math.radians(12), math.radians(-24), math.radians(8))
    head.location = (0.045, 0.36, 1.86)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    return head


def build_details(body):
    """Позвонки и рёбра, проступающие под кожей."""
    parts = []
    # Позвонки лежат на спине: по каждой высоте ищем самую заднюю точку готового тела у оси.
    verts = [v.co.copy() for v in body.data.vertices]
    for i in range(11):
        z = 1.02 + i * 0.062
        near = [v.y for v in verts if abs(v.x) < 0.025 and abs(v.z - z) < 0.02]
        if not near:
            continue
        parts.append(add_uv_sphere(f"Vert{i}", (0, min(near) + 0.004, z), (0.015, 0.011, 0.014), 12, 8))
    for i in range(4):
        z = 1.5 - i * 0.055
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.118 - i * 0.004, minor_radius=0.006,
                                             major_segments=32, minor_segments=8,
                                             location=(0.0, 0.055 - i * 0.008, z))
            rib = bpy.context.active_object
            rib.scale = (1.0, 0.9, 1.0)
            rib.rotation_euler = (math.radians(-18), 0, 0)
            bpy.ops.object.transform_apply(scale=True, rotation=True)
            # Оставить только переднюю половину кольца со своей стороны.
            bm = bmesh.new()
            bm.from_mesh(rib.data)
            gone = [v for v in bm.verts if v.co.x * sx < 0.025 or v.co.y < 0.03]
            bmesh.ops.delete(bm, geom=gone, context="VERTS")
            bm.to_mesh(rib.data)
            bm.free()
            parts.append(rib)
    for sx in (-1, 1):                          # пустые зрачки: крошечные точки глубоко в глазницах
        parts.append(add_uv_sphere(f"Pupil{sx}", (0.0, 0.0, 0.0), (0.006, 0.006, 0.006), 10, 8))
    return parts


def bake_ao(obj):
    for o in bpy.context.scene.objects:
        o.select_set(o == obj)
    bpy.context.view_layer.objects.active = obj
    attr = obj.data.color_attributes.new("AO", "BYTE_COLOR", "POINT")
    obj.data.color_attributes.active_color = attr
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    for d in attr.data:
        c = max(0.08, 1.0 - (1.0 - d.color[0]) * 1.3)
        d.color = (c, c, c, 1.0)


def main():
    clear()
    body = skin_body()
    apply_all(body)
    bumps(body, 0.008, 0.08, 1)
    head = build_head()
    details = build_details(body)
    # Зрачки — в глазницах уже наклонённой головы: ставим по положению вырезов.
    eye_centers = []
    for sx in (-1, 1):
        local = Vector((0.036 * sx, 0.085, 0.025))
        rot = head.matrix_world.to_3x3()
        from mathutils import Euler
        m = Euler((math.radians(12), math.radians(-24), math.radians(8))).to_matrix()
        eye_centers.append(m @ local + Vector((0.045, 0.36, 1.86)))
    pupils = [d for d in details if d.name.startswith("Pupil")]
    for pupil, c in zip(pupils, eye_centers):
        pupil.location = c
        bpy.context.view_layer.objects.active = pupil
        for o in bpy.context.scene.objects:
            o.select_set(o == pupil)
        bpy.ops.object.transform_apply(location=True)
    skin_mat = bpy.data.materials.new("hollow_skin")
    eye_mat = bpy.data.materials.new("hollow_eyes")
    for o in [body, head] + details:
        o.data.materials.clear()
        o.data.materials.append(eye_mat if o.name.startswith("Pupil") else skin_mat)
    for o in bpy.context.scene.objects:
        o.select_set(o in [body, head] + details)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = "Hollow"
    for poly in body.data.polygons:
        poly.use_smooth = True
    bake_ao(body)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o == body)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_vertex_color="ACTIVE",
                              export_materials="EXPORT", export_animations=False)
    tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
    print(f"hollow.glb: {tris} tris, height {max(v.co.z for v in body.data.vertices):.2f} m")


if __name__ == "__main__":
    main()
