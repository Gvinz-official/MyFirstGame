#!/usr/bin/env python3
"""Модель The Hollow (assets/models/creatures/hollow.glb), процедурно в Blender — по концепт-арту автора.

Очень высокая (≈2.7 м в рост, ≈2.55 м с сутулостью) истощённая фигура: тонкие конечности с узловатыми
коленями и локтями, руки ниже колен с длинными когтями, сквозные дыры в грудной клетке и рёбра,
проступающий позвоночник, безликая голова под капюшоном-лоскутом (на месте лица — пустота),
рваные полосы ткани/кожи на поясе, груди и руках, свисающие нити.

Тело — модификатор Skin по графу «скелета», затем сглаживание, шум и вырезы. Лоскуты и нити —
отдельные полосы и трубки (материал hollow_cloth, в Godot раскачиваются шейдером по UV.y).
Затенение (AO) запекается в цвета вершин.

Запуск: python3 tools/blender/build_hollow.py  (нужен модуль bpy, см. README).
Координаты Blender: Z — вверх, лицо смотрит на +Y (в Godot это -Z, «вперёд»).
"""
import math
import os
import random

import bpy
import bmesh  # noqa: E402 — доступен только после импорта bpy
from mathutils import Euler, Vector
from mathutils.kdtree import KDTree

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "models", "creatures",
                                    "hollow.glb"))
RNG = random.Random(317)

# Точки позвоночника (y, z, радиус) — общие для тела, позвонков, рёбер и лоскутов.
SPINE = [(0.0, 1.25, 0.1), (0.01, 1.45, 0.062), (0.05, 1.7, 0.12), (0.1, 1.92, 0.11), (0.16, 2.02, 0.045)]
HEAD_POS = Vector((0.03, 0.33, 2.22))
HEAD_ROT = Euler((math.radians(22), math.radians(-6), math.radians(10)))


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.world = bpy.data.worlds.new("World")
    sc.world.light_settings.distance = 0.12


def select_only(obj):
    for o in bpy.context.scene.objects:
        o.select_set(o == obj)
    bpy.context.view_layer.objects.active = obj


def apply_all(obj):
    select_only(obj)
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def spine_at(z):
    for (y0, z0, r0), (y1, z1, r1) in zip(SPINE, SPINE[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
    return SPINE[-1][0], SPINE[-1][2]


# ------------------------------------------------------------------------------------------------
# Тело
# ------------------------------------------------------------------------------------------------
def skin_body():
    pts, edges = {}, []

    def p(name, v, r):
        pts[name] = (Vector(v), r)

    def chain(*names):
        edges.extend(zip(names, names[1:]))

    for i, (y, z, r) in enumerate(SPINE):
        p(f"sp{i}", (0, y, z), r)
    p("neck1", (0.01, 0.24, 2.1), 0.034)
    p("neck2", (0.02, 0.29, 2.15), 0.032)
    chain(*[f"sp{i}" for i in range(len(SPINE))], "neck1", "neck2")

    for s in (1, -1):
        n = "L" if s > 0 else "R"
        # Ноги: длинные, тонкие, колени-узлы, ступни длинные с когтями.
        p(f"hip{n}", (0.095 * s, 0.0, 1.22), 0.06)
        p(f"thigh{n}", (0.105 * s, 0.02, 0.96), 0.05)
        p(f"knee{n}", (0.11 * s, 0.07, 0.69), 0.058)
        p(f"calf{n}", (0.113 * s, 0.025, 0.52), 0.04)
        p(f"shin{n}", (0.115 * s, 0.03, 0.34), 0.028)
        p(f"ankle{n}", (0.12 * s, -0.03, 0.1), 0.03)
        p(f"heel{n}", (0.12 * s, -0.075, 0.03), 0.03)
        p(f"foot{n}", (0.122 * s, 0.07, 0.03), 0.027)
        chain("sp0", f"hip{n}", f"thigh{n}", f"knee{n}", f"calf{n}", f"shin{n}", f"ankle{n}", f"heel{n}")
        chain(f"ankle{n}", f"foot{n}")
        for t, dx in enumerate((-0.035, -0.012, 0.012, 0.034)):
            a = Vector((0.122 * s + dx * s, 0.1, 0.025))
            b = a + Vector((dx * 0.6 * s, 0.07, -0.005))
            c = b + Vector((dx * 0.3 * s, 0.06, -0.01))
            tip = c + Vector((0, 0.05, -0.012))
            for j, (v, r) in enumerate(((a, 0.012), (b, 0.009), (c, 0.006), (tip, 0.0018))):
                pts[f"toe{n}{t}{j}"] = (v, r)
            chain(f"foot{n}", f"toe{n}{t}0", f"toe{n}{t}1", f"toe{n}{t}2", f"toe{n}{t}3")
        # Руки: острые плечи, узловатые локти, кисти ниже колен, длинные когти.
        drop = 0.0 if s > 0 else 0.06
        p(f"clav{n}", (0.1 * s, 0.12, 1.94), 0.032)
        p(f"shoulder{n}", (0.215 * s, 0.1, 1.91), 0.048)
        p(f"arm{n}", (0.255 * s, 0.06, 1.62), 0.033)
        p(f"elbow{n}", (0.275 * s, 0.02, 1.32), 0.04)
        p(f"fore{n}", (0.29 * s, 0.05, 1.15 - drop), 0.03)
        p(f"fore2{n}", (0.297 * s, 0.08, 0.95 - drop), 0.021)
        p(f"wrist{n}", (0.305 * s, 0.12, 0.74 - drop), 0.022)
        p(f"palm{n}", (0.31 * s, 0.14, 0.64 - drop), 0.028)
        chain("sp3", f"clav{n}", f"shoulder{n}", f"arm{n}", f"elbow{n}", f"fore{n}", f"fore2{n}", f"wrist{n}", f"palm{n}")
        for f, (dx, ln) in enumerate(((-0.032, 0.28), (-0.011, 0.33), (0.011, 0.32), (0.031, 0.27))):
            base = Vector((0.31 * s + dx * s, 0.15, 0.61 - drop))
            k1 = base + Vector((dx * 0.5 * s, 0.02, -ln * 0.35))
            k2 = k1 + Vector((dx * 0.3 * s, 0.04, -ln * 0.3))
            k3 = k2 + Vector((dx * 0.1 * s, 0.05, -ln * 0.2))
            tip = k3 + Vector((0, 0.06, -ln * 0.15))
            for j, (v, r) in enumerate(((base, 0.011), (k1, 0.0095), (k2, 0.008), (k3, 0.005), (tip, 0.0012))):
                pts[f"f{n}{f}{j}"] = (v, r)
            chain(f"palm{n}", f"f{n}{f}0", f"f{n}{f}1", f"f{n}{f}2", f"f{n}{f}3", f"f{n}{f}4")
        thumb = [Vector((0.285 * s, 0.18, 0.63 - drop)), Vector((0.275 * s, 0.23, 0.55 - drop)),
                 Vector((0.27 * s, 0.27, 0.48 - drop)), Vector((0.27 * s, 0.3, 0.43 - drop))]
        for j, v in enumerate(thumb):
            pts[f"t{n}{j}"] = (v, max(0.0015, 0.011 - j * 0.0035))
        chain(f"palm{n}", f"t{n}0", f"t{n}1", f"t{n}2", f"t{n}3")

    names = list(pts)
    mesh = bpy.data.meshes.new("HollowBody")
    mesh.from_pydata([pts[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in edges], [])
    obj = bpy.data.objects.new("HollowBody", mesh)
    bpy.context.scene.collection.objects.link(obj)
    skin = obj.modifiers.new("Skin", "SKIN")
    skin.use_smooth_shade = True
    skin.branch_smoothing = 0.5
    for i, n in enumerate(names):
        r = pts[n][1]
        obj.data.skin_vertices[0].data[i].radius = (r, r * 0.88)
    obj.data.skin_vertices[0].data[names.index("sp0")].use_root = True
    obj.modifiers.new("Subsurf", "SUBSURF").levels = 2
    apply_all(obj)
    return obj


def displace(obj, strength, size, seed):
    tex = bpy.data.textures.new(f"Noise{seed}", "CLOUDS")
    tex.noise_scale = size
    tex.noise_depth = 4
    d = obj.modifiers.new("Displace", "DISPLACE")
    d.texture = tex
    d.strength = strength
    d.mid_level = 0.5
    apply_all(obj)


def sphere(name, loc, scale, segs=20, rings=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return o


def boolean(target, cutter, op="DIFFERENCE"):
    mod = target.modifiers.new("Bool", "BOOLEAN")
    mod.operation = op
    mod.solver = "EXACT"
    mod.object = cutter
    apply_all(target)
    bpy.data.objects.remove(cutter)


def hollow_chest(body):
    """Сквозные провалы между рёбрами и в животе: в них видна темнота."""
    for i in range(5):
        z = 1.78 - i * 0.07
        y, r = spine_at(z)
        for sx in (-1, 1):
            boolean(body, sphere("Gap", (0.06 * sx, y + r * 0.75, z), (0.04, 0.05, 0.022), 14, 10))
    for (x, z, sx, sz) in ((0.0, 1.52, 0.045, 0.05), (0.04, 1.43, 0.025, 0.035), (-0.035, 1.47, 0.022, 0.03)):
        y, r = spine_at(z)
        boolean(body, sphere("Belly", (x, y + r * 0.7, z), (sx, 0.05, sz), 14, 10))


# ------------------------------------------------------------------------------------------------
# Голова
# ------------------------------------------------------------------------------------------------
def build_head():
    """Вытянутый безликий череп: на месте лица — глубокая впадина-пустота."""
    head = sphere("HollowHead", (0, 0, 0), (0.092, 0.115, 0.15), 32, 24)
    boolean(head, sphere("Void", (0.0, 0.1, -0.015), (0.068, 0.07, 0.105), 24, 16))
    displace(head, 0.005, 0.04, 2)
    head.rotation_euler = HEAD_ROT
    head.location = HEAD_POS
    select_only(head)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    return head


def build_void_fill():
    """Чёрная «пустота» в глубине впадины лица, чтобы лицо читалось тёмной дырой."""
    fill = sphere("VoidFill", (0.0, 0.058, -0.015), (0.058, 0.045, 0.092), 20, 14)
    fill.rotation_euler = HEAD_ROT
    fill.location = HEAD_POS
    select_only(fill)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    return fill


def build_hood():
    """Лоскут-капюшон: оболочка поверх черепа, открыта спереди; рваный край свисает вниз на шею и плечи."""
    hood = sphere("Hood", (0, 0, 0), (0.104, 0.128, 0.162), 32, 24)
    bm = bmesh.new()
    bm.from_mesh(hood.data)
    gone = [v for v in bm.verts if v.co.y > 0.04 and abs(v.co.x) < 0.074 and v.co.z > -0.12]   # открыть лицо
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(hood.data)
    bm.free()
    hood.rotation_euler = HEAD_ROT
    hood.location = HEAD_POS
    select_only(hood)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    # Уже в мире: всё, что ниже середины головы, свисает отвесно вниз рваным краем (на шею и плечи).
    cz = HEAD_POS.z
    for v in hood.data.vertices:
        if v.co.z < cz - 0.02:
            rel = v.co - HEAD_POS
            ang = math.atan2(rel.x, rel.y)
            jag = 0.5 + 0.5 * math.sin(ang * 7.0 + 1.3) * math.sin(ang * 3.0)
            depth = (cz - 0.02 - v.co.z)
            pull = depth * (0.9 + 0.9 * jag + RNG.uniform(0, 0.4))
            v.co.z -= pull
            v.co.x = HEAD_POS.x + rel.x * (1.0 + pull * 1.4)
            v.co.y = HEAD_POS.y + rel.y * (1.0 + pull * 0.6) - pull * 0.6     # к спине, по сутулой шее
    bm = bmesh.new()
    bm.from_mesh(hood.data)
    holes = [f for f in bm.faces if RNG.random() < 0.05]
    bmesh.ops.delete(bm, geom=holes, context="FACES")
    bm.to_mesh(hood.data)
    bm.free()
    sol = hood.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.004
    apply_all(hood)
    displace(hood, 0.007, 0.035, 3)
    return hood


# ------------------------------------------------------------------------------------------------
# Позвонки и рёбра
# ------------------------------------------------------------------------------------------------
def build_bones(body):
    parts = []
    verts = [v.co.copy() for v in body.data.vertices]
    for i in range(16):
        z = 1.24 + i * 0.05
        near = [v.y for v in verts if abs(v.x) < 0.02 and abs(v.z - z) < 0.018]
        if near:
            parts.append(sphere(f"Vert{i}", (0, min(near) + 0.006, z), (0.016, 0.012, 0.015), 12, 8))
    for i in range(6):
        z = 1.84 - i * 0.06
        y, r = spine_at(z)
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.86, minor_radius=0.0065,
                                             major_segments=36, minor_segments=8, location=(0.0, y, z))
            rib = bpy.context.active_object
            rib.rotation_euler = (math.radians(-14), 0, 0)
            bpy.ops.object.transform_apply(rotation=True)
            bm = bmesh.new()
            bm.from_mesh(rib.data)
            gone = [v for v in bm.verts if v.co.x * sx < 0.018 or v.co.y < y + r * 0.1]
            bmesh.ops.delete(bm, geom=gone, context="VERTS")
            bm.to_mesh(rib.data)
            bm.free()
            parts.append(rib)
    return parts


# ------------------------------------------------------------------------------------------------
# Лоскуты и нити
# ------------------------------------------------------------------------------------------------
def ribbon(bm, top, down, out, length, width, segs=10, sway=0.02):
    """Рваная полоса: сверху крепится к телу, вниз сужается и рвётся. UV.y = 0 у крепления, 1 внизу."""
    uv = bm.loops.layers.uv.verify()
    side = down.cross(out).normalized()
    rows = []
    for k in range(segs + 1):
        t = k / segs
        c = top + down * (length * t) + out * (math.sin(t * 2.3 + top.x * 9) * sway * t)
        c += out * (0.012 * t * t)
        w = width * (1.0 - 0.45 * t) * (0.8 + 0.4 * RNG.random())
        twist = math.sin(t * 3.0 + top.z * 13) * 0.25 * t
        sd = (side * math.cos(twist) + out * math.sin(twist)).normalized()
        rows.append((bm.verts.new(c - sd * w * 0.5), bm.verts.new(c + sd * w * 0.5), t))
    # Рваный низ: последние ряды местами выпадают.
    cut = RNG.randint(max(1, segs - 3), segs)
    for k in range(segs):
        (a0, b0, t0), (a1, b1, t1) = rows[k], rows[k + 1]
        if k >= cut and RNG.random() < 0.5:
            continue
        fc = bm.faces.new((a0, b0, b1, a1))
        for loop, (u, v) in zip(fc.loops, ((0, t0), (1, t0), (1, t1), (0, t1))):
            loop[uv].uv = (u, v)


def strand(bm, a, b, sag, segs=16, radius=0.0016):
    uv = bm.loops.layers.uv.verify()
    pts = []
    for k in range(segs + 1):
        t = k / segs
        pts.append((a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t))), t))
    rings = []
    for k, (p, t) in enumerate(pts):
        d = (pts[min(k + 1, segs)][0] - pts[max(k - 1, 0)][0]).normalized()
        n1 = d.cross(Vector((0, 0, 1)))
        if n1.length < 1e-4:
            n1 = Vector((1, 0, 0))
        n1.normalize()
        n2 = d.cross(n1).normalized()
        ring = [bm.verts.new(p + (n1 * math.cos(j * math.tau / 4) + n2 * math.sin(j * math.tau / 4)) * radius)
                for j in range(4)]
        rings.append((ring, t))
    for (r0, t0), (r1, t1) in zip(rings, rings[1:]):
        for j in range(4):
            fc = bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
            for loop, v in zip(fc.loops, (t0, t0, t1, t1)):
                loop[uv].uv = (0.5, v * 0.6)


def build_cloth():
    bm = bmesh.new()
    # Пояс: юбка из лоскутов до колен.
    for i in range(14):
        a = (i / 14.0) * math.tau + RNG.uniform(-0.1, 0.1)
        r = 0.155 + RNG.uniform(0, 0.02)
        top = Vector((math.sin(a) * r, math.cos(a) * r * 0.9 + 0.005, 1.3 + RNG.uniform(-0.03, 0.03)))
        out = Vector((math.sin(a), math.cos(a), 0)).normalized()
        down = (Vector((0, 0, -1)) + out * 0.12).normalized()
        length = RNG.uniform(0.35, 0.65) * (0.7 + 0.5 * abs(math.cos(a)))
        ribbon(bm, top, down, out, length, RNG.uniform(0.05, 0.09), segs=10, sway=0.03)
    # Грудь и плечи: лоскуты кожи поверх рёбер (и пара — на спине).
    for i in range(14):
        z = RNG.uniform(1.75, 1.95)
        y, r = spine_at(z)
        a = RNG.uniform(-1.2, 1.2) + (math.pi if i % 4 == 3 else 0.0)
        top = Vector((math.sin(a) * r * 1.05, y + math.cos(a) * r * 1.05, z))
        out = Vector((math.sin(a), math.cos(a), 0)).normalized()
        down = (Vector((0, 0, -1)) + out * 0.08).normalized()
        ribbon(bm, top, down, out, RNG.uniform(0.15, 0.4), RNG.uniform(0.03, 0.07), segs=8, sway=0.02)
    # Спина: длинные полосы вдоль позвоночника.
    for dx in (-0.05, 0.04):
        ribbon(bm, Vector((dx, 0.0, 1.98)), Vector((0, -0.12, -1)).normalized(), Vector((0, -1, 0)), 0.75, 0.07,
               segs=14, sway=0.02)
    # Руки: обрывки на плечах, предплечьях и запястьях.
    for s in (1, -1):
        drop = 0.0 if s > 0 else 0.06
        for (x, y, z, ln) in ((0.24, 0.08, 1.75, 0.3), (0.27, 0.03, 1.4, 0.25), (0.29, 0.06, 1.1 - drop, 0.22),
                              (0.3, 0.11, 0.86 - drop, 0.2)):
            ribbon(bm, Vector((x * s + 0.02 * s, y, z)), Vector((0, 0, -1)), Vector((s, 0.2, 0)).normalized(),
                   ln * RNG.uniform(0.8, 1.2), RNG.uniform(0.025, 0.05), segs=8, sway=0.02)
    # Нити: тонкие трубки, свисающие с капюшона на плечи и руки.
    for i in range(26):
        a = RNG.uniform(-math.pi, math.pi)
        start = HEAD_POS + Vector((math.sin(a) * 0.1, math.cos(a) * 0.1 - 0.02, RNG.uniform(-0.02, 0.1)))
        end = Vector((RNG.uniform(-0.32, 0.32), RNG.uniform(-0.05, 0.2), RNG.uniform(1.55, 1.95)))
        strand(bm, start, end, RNG.uniform(0.05, 0.25))
    return bm


# ------------------------------------------------------------------------------------------------
# Туника, жилы, сетка волокон на капюшоне
# ------------------------------------------------------------------------------------------------
def build_tunic():
    """Длинная рваная туника от подмышек до колен: глубокий вырез на груди (видны рёбра),
    ниже пояса распадается на полосы, рваный подол, дыры. UV.y = 0 выше пояса, к подолу растёт до 1."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    cols, z_top, z_bot, step = 44, 1.86, 0.5, 0.04
    rows = int((z_top - z_bot) / step) + 1
    hem = [0.62 + 0.18 * (0.5 + 0.5 * math.sin(c * 0.9) * math.sin(c * 0.37 + 1.0)) + RNG.uniform(0, 0.08)
           for c in range(cols)]
    slit = [RNG.random() < 0.3 for c in range(cols)]
    grid = []
    for k in range(rows):
        z = z_top - k * step
        if z >= 1.25:
            y, rad = spine_at(z)
            rad = rad * 1.18 + 0.012
        else:
            t = (1.25 - z) / 0.75
            y, rad = 0.1 + 0.02 * t, 0.13 + 0.06 * t
        row = []
        for c in range(cols):
            a = c / cols * math.tau
            fold = 1.0 + 0.07 * math.sin(a * 9.0 + z * 4.0) * (min(1.0, (1.4 - z) * 2.0) if z < 1.4 else 0.15)
            row.append(bm.verts.new((math.sin(a) * rad * 1.08 * fold, y + math.cos(a) * rad * fold, z)))
        grid.append((row, z))
    for k in range(rows - 1):
        (r0, z0), (r1, z1) = grid[k], grid[k + 1]
        for c in range(cols):
            a = c / cols * math.tau
            if z1 > 1.42 and math.cos(a) > 0.93 - (z1 - 1.42) * 0.9:     # V-вырез на груди
                continue
            if z1 < hem[c] or (z1 < 1.12 and slit[c]) or RNG.random() < 0.05:   # подол, разрезы, дыры
                continue
            c1 = (c + 1) % cols
            fc = bm.faces.new((r0[c], r0[c1], r1[c1], r1[c]))
            v0, v1 = (max(0.0, min(1.0, (1.3 - zz) / 0.7)) for zz in (z0, z1))
            for loop, (u, v) in zip(fc.loops, ((c / cols, v0), ((c + 1) / cols, v0), ((c + 1) / cols, v1),
                                               (c / cols, v1))):
                loop[uv].uv = (u, v)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    mesh = bpy.data.meshes.new("Tunic")
    bm.to_mesh(mesh)
    bm.free()
    tunic = bpy.data.objects.new("Tunic", mesh)
    bpy.context.scene.collection.objects.link(tunic)
    sol = tunic.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.003
    apply_all(tunic)
    displace(tunic, 0.008, 0.05, 5)
    return tunic


def sinew(bm, a, b, out, bulge, segs=6, radius=0.0025):
    """Жила: тонкая трубка между двумя точками поверхности, слегка выгнутая наружу."""
    uv = bm.loops.layers.uv.verify()
    pts = [(a.lerp(b, k / segs) + out * (bulge * 4 * (k / segs) * (1 - k / segs)), k / segs)
           for k in range(segs + 1)]
    rings = []
    for k, (p, t) in enumerate(pts):
        d = (pts[min(k + 1, segs)][0] - pts[max(k - 1, 0)][0]).normalized()
        n1 = d.cross(out)
        if n1.length < 1e-4:
            n1 = d.orthogonal()
        n1.normalize()
        n2 = d.cross(n1).normalized()
        rr = radius * (0.5 + 0.5 * math.sin(math.pi * t))
        rings.append(([bm.verts.new(p + (n1 * math.cos(j * math.tau / 4) + n2 * math.sin(j * math.tau / 4)) * rr)
                       for j in range(4)], t))
    for (r0, t0), (r1, t1) in zip(rings, rings[1:]):
        for j in range(4):
            fc = bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
            for loop in fc.loops:
                loop[uv].uv = (0.5, 0.0)


def surface_strands(obj, count, down, length, offset, bulge, radius, outward_from=None, seed=0):
    """Волокна по поверхности: от случайной вершины к соседней примерно в направлении down
    (или в случайном, если down = None)."""
    rng = random.Random(seed)
    verts = obj.data.vertices
    kd = KDTree(len(verts))
    for i, v in enumerate(verts):
        kd.insert(v.co, i)
    kd.balance()
    bm = bmesh.new()
    made, tries = 0, 0
    while made < count and tries < count * 30:
        tries += 1
        v = verts[rng.randrange(len(verts))]
        n = v.normal.copy()
        if outward_from is not None and n.dot(v.co - outward_from) < 0:
            continue
        ln = rng.uniform(*length)
        d = down if down is not None else Vector((rng.uniform(-1, 1), rng.uniform(-1, 1),
                                                  rng.uniform(-1, 1))).normalized()
        co, idx, dist = kd.find(v.co + d * ln)
        if dist > ln * 0.35 or (v.co - co).length < ln * 0.5:
            continue
        w = verts[idx]
        if w.normal.dot(n) < 0.3:
            continue
        out = (n + w.normal).normalized()
        sinew(bm, v.co + n * offset, w.co + w.normal * offset, out, bulge * rng.uniform(0.5, 1.5),
              radius=radius * rng.uniform(0.7, 1.3))
        made += 1
    mesh = bpy.data.meshes.new(obj.name + "Strands")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(obj.name + "Strands", mesh)
    bpy.context.scene.collection.objects.link(o)
    print(f"{o.name}: {made} strands")
    return o


# ------------------------------------------------------------------------------------------------
def bake_ao(obj):
    select_only(obj)
    attr = obj.data.color_attributes.new("AO", "BYTE_COLOR", "POINT")
    obj.data.color_attributes.active_color = attr
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    for d in attr.data:
        c = max(0.05, 1.0 - (1.0 - d.color[0]) * 1.4)
        d.color = (c, c, c, 1.0)


def main():
    clear()
    body = skin_body()
    displace(body, 0.007, 0.06, 1)
    hollow_chest(body)
    head = build_head()
    hood = build_hood()
    bones = build_bones(body)
    tunic = build_tunic()
    sinews = surface_strands(body, 320, Vector((0, 0, -1)), (0.07, 0.22), 0.002, 0.006, 0.0028, seed=11)
    hood_net = surface_strands(hood, 160, None, (0.04, 0.09), 0.003, 0.004, 0.0018, outward_from=HEAD_POS, seed=12)
    cloth_mesh = bpy.data.meshes.new("Cloth")
    bm = build_cloth()
    bm.to_mesh(cloth_mesh)
    bm.free()
    cloth = bpy.data.objects.new("Cloth", cloth_mesh)
    bpy.context.scene.collection.objects.link(cloth)
    displace(cloth, 0.006, 0.05, 4)

    skin_mat = bpy.data.materials.new("hollow_skin")
    cloth_mat = bpy.data.materials.new("hollow_cloth")
    void_fill = build_void_fill()
    parts = [body, head, hood, cloth, void_fill, tunic, sinews, hood_net] + bones
    for o in parts:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.data.materials.clear()
        o.data.materials.append(cloth_mat if o in (hood, cloth, void_fill, tunic, hood_net) else skin_mat)
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = "Hollow"
    for poly in body.data.polygons:
        poly.use_smooth = True
    bake_ao(body)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    select_only(body)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_texcoords=True,
                              export_vertex_color="ACTIVE", export_materials="EXPORT", export_animations=False)
    tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
    top = max(v.co.z for v in body.data.vertices)
    print(f"hollow.glb: {tris} tris, top {top:.2f} m")


if __name__ == "__main__":
    main()
