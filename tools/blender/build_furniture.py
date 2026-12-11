#!/usr/bin/env python3
"""Процедурные модели мебели квартиры: Blender (модуль bpy) -> assets/models/furniture/*.glb.

Запуск: python3 tools/blender/build_furniture.py
Нужен модуль Blender для Python (pip install bpy, версия под ваш Python; проверено на Blender 5.3).
В проект bpy не входит: это инструмент разработки, как и tools/build_apartment.py.

Все размеры заданы в координатах Godot (X — вправо, Y — вверх, Z — к зрителю) в метрах.
Начало координат модели — центр её «следа» на полу (как у prop() в build_apartment.py),
поэтому коллизии в сцене остаются простыми коробками и совпадают с моделью.

Имена материалов в Blender совпадают с файлами assets/materials/<имя>.tres: при импорте Godot
подставляет эти внешние материалы (см. set_external_materials() ниже), так что текстуры и оттенки
задаются в одном месте — в build_apartment.py.

Лицензия: модели создаются этим скриптом и принадлежат проекту, сторонних ассетов здесь нет.
"""
import math
import os
import sys

import bpy  # noqa: I001 — bpy должен импортироваться первым, он подключает bmesh и mathutils
import bmesh
from mathutils import Matrix, Vector

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT_DIR = os.path.join(ROOT, "assets", "models", "furniture")

# Цвета только для превью в Blender: в игре материалы заменяются файлами .tres.
PREVIEW = {
    "wood_dark": (0.25, 0.15, 0.1), "wood_light": (0.6, 0.45, 0.3), "wood_door": (0.3, 0.2, 0.14),
    "fabric_red": (0.45, 0.18, 0.18), "fabric_blue": (0.22, 0.27, 0.37), "fabric_pink": (0.8, 0.5, 0.6),
    "white": (0.78, 0.78, 0.76), "ceramic": (0.86, 0.87, 0.85), "metal": (0.55, 0.56, 0.58),
    "chrome": (0.8, 0.8, 0.82), "black": (0.04, 0.04, 0.05), "paper": (0.85, 0.82, 0.74),
    "mirror": (0.16, 0.18, 0.21), "clock_face": (0.06, 0.06, 0.07), "piggy": (0.95, 0.62, 0.7),
    "toy_yellow": (0.9, 0.75, 0.2), "toy_blue": (0.25, 0.45, 0.8), "teddy": (0.55, 0.38, 0.22),
    "book_green": (0.2, 0.32, 0.22), "book_beige": (0.7, 0.62, 0.48),
}


def g2b(v):
    """Godot (x, y, z) -> Blender (x, -z, y). Экспортёр glTF вернёт обратно в Y-up."""
    return Vector((v[0], -v[2], v[1]))


class Model:
    """Одна модель = один меш с несколькими материалами."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []
        self._tmp = bpy.data.meshes.new("tmp")

    def _mat_index(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _add(self, part, mat, bevel=0.0, seg=2, rot=(0, 0, 0), pos=(0, 0, 0)):
        """part — временный bmesh в координатах Godot с центром в 0; rot — градусы (x, y, z) Godot."""
        idx = self._mat_index(mat)
        for fc in part.faces:
            fc.material_index = idx
        if bevel > 0:
            bmesh.ops.bevel(part, geom=list(part.edges) + list(part.verts), offset=bevel, segments=seg,
                            profile=0.5, affect="EDGES", clamp_overlap=True)
        rx, ry, rz = (math.radians(a) for a in rot)
        # Поворот в Godot: Y (yaw), затем X, затем Z. Переводим оси в Blender: Gx=Bx, Gy=Bz, Gz=-By.
        m = (Matrix.Rotation(ry, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(-rz, 4, "Y"))
        bmesh.ops.transform(part, matrix=m, verts=part.verts)
        bmesh.ops.translate(part, vec=g2b(pos), verts=part.verts)
        part.to_mesh(self._tmp)
        part.free()
        self.bm.from_mesh(self._tmp)

    # --- Примитивы ---------------------------------------------------------------------------
    def box(self, pos, size, mat, bevel=0.006, seg=2, rot=(0, 0, 0)):
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1.0)
        bmesh.ops.scale(part, vec=Vector((size[0], size[2], size[1])), verts=part.verts)
        b = min(bevel, min(size) * 0.45)
        self._add(part, mat, b, seg, rot, pos)

    def cyl(self, pos, radius, height, mat, seg=14, rot=(0, 0, 0), radius_top=None, bevel=0.0):
        """Цилиндр вдоль оси Y Godot."""
        part = bmesh.new()
        bmesh.ops.create_cone(part, cap_ends=True, cap_tris=False, segments=seg, radius1=radius,
                              radius2=radius if radius_top is None else radius_top, depth=height)
        self._add(part, mat, min(bevel, radius * 0.4), 2, rot, pos)

    def ellipsoid(self, pos, radii, mat, seg=14, rot=(0, 0, 0)):
        part = bmesh.new()
        bmesh.ops.create_uvsphere(part, u_segments=seg, v_segments=max(6, seg // 2), radius=1.0)
        bmesh.ops.scale(part, vec=Vector((radii[0], radii[2], radii[1])), verts=part.verts)
        self._add(part, mat, 0.0, 2, rot, pos)

    def cushion(self, pos, size, mat, soft=0.35, rot=(0, 0, 0)):
        """Мягкая подушка: коробка с сильно скруглёнными кромками."""
        self.box(pos, size, mat, bevel=min(size) * soft, seg=3, rot=rot)

    def basin(self, pos, size, mat, wall=0.05, depth=None, bevel=0.02, inner_mat=None):
        """Ёмкость (ванна, раковина): коробка с углублением сверху."""
        depth = size[1] - wall if depth is None else depth
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1.0)
        bmesh.ops.scale(part, vec=Vector((size[0], size[2], size[1])), verts=part.verts)
        b = min(bevel, wall * 0.45)
        bmesh.ops.bevel(part, geom=list(part.edges) + list(part.verts), offset=b, segments=2,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
        top = max(part.faces, key=lambda fc: fc.calc_center_median().z)
        ret = bmesh.ops.inset_individual(part, faces=[top], thickness=wall, depth=0.0)
        inner = top
        ext = bmesh.ops.extrude_face_region(part, geom=[inner])
        new_verts = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.delete(part, geom=[inner], context="FACES")
        bmesh.ops.translate(part, vec=Vector((0, 0, -depth)), verts=new_verts)
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        idx = self._mat_index(mat)
        in_idx = self._mat_index(inner_mat or mat)
        for fc in part.faces:
            fc.material_index = idx
        new_set = set(new_verts)
        for fc in part.faces:
            if any(v in new_set for v in fc.verts):
                fc.material_index = in_idx
        bmesh.ops.translate(part, vec=g2b(pos), verts=part.verts)
        part.to_mesh(self._tmp)
        part.free()
        self.bm.from_mesh(self._tmp)

    # --- Составные детали -----------------------------------------------------------------------
    def legs(self, xs, zs, height, mat, size=0.045, y0=0.0, taper=0.75, round_legs=False):
        for x in xs:
            for z in zs:
                if round_legs:
                    self.cyl((x, y0 + height / 2, z), size / 2, height, mat, seg=10, radius_top=size / 2,
                             rot=(0, 0, 0))
                else:
                    self.box((x, y0 + height / 2, z), (size, height, size), mat, bevel=0.004)

    def tapered_legs(self, xs, zs, height, mat, r_top=0.022, r_bottom=0.014, y0=0.0):
        for x in xs:
            for z in zs:
                part = bmesh.new()
                bmesh.ops.create_cone(part, cap_ends=True, cap_tris=False, segments=8, radius1=r_bottom,
                                      radius2=r_top, depth=height)
                self._add(part, mat, 0.0, 2, (0, 0, 0), (x, y0 + height / 2, z))

    def knob(self, pos, mat="metal", r=0.014, axis="z"):
        rot = (90, 0, 0) if axis == "z" else (0, 0, 90)
        self.cyl(pos, r, 0.02, mat, seg=10, rot=rot, bevel=0.004)

    def bar_handle(self, pos, length, mat="metal", axis="y", facing="z"):
        """Скоба-ручка: стойки и перекладина. axis — вдоль какой оси идёт ручка, facing — куда смотрит фасад."""
        sign = 1 if facing[0] != "-" else -1
        fa = facing[-1]
        off = 0.025 * sign
        if fa == "z":
            stand = (0.012, 0.012, 0.03)
            bar_pos = (pos[0], pos[1], pos[2] + off)
        else:
            stand = (0.03, 0.012, 0.012)
            bar_pos = (pos[0] + off, pos[1], pos[2])
        if axis == "y":
            bar = (0.014, length, 0.014)
            ends = [(0, -length / 2 + 0.01, 0), (0, length / 2 - 0.01, 0)]
        elif axis == "x":
            bar = (length, 0.014, 0.014)
            ends = [(-length / 2 + 0.01, 0, 0), (length / 2 - 0.01, 0, 0)]
        else:
            bar = (0.014, 0.014, length)
            ends = [(0, 0, -length / 2 + 0.01), (0, 0, length / 2 - 0.01)]
        self.box(bar_pos, bar, mat, bevel=0.005)
        for e in ends:
            sp = [pos[i] + e[i] for i in range(3)]
            if fa == "z":
                sp[2] += off / 2
            else:
                sp[0] += off / 2
            self.box(tuple(sp), stand, mat, bevel=0.003)

    def panel_front(self, center, size, mat, facing="z", inset=0.012, frame=0.045):
        """Филёнчатый фасад: рамка и утопленная филёнка. size = (ширина, высота) фасада."""
        w, h = size
        sign = 1 if facing[0] != "-" else -1
        fa = facing[-1]

        def put(dx, dy, sw, sh, depth, out):
            if fa == "z":
                self.box((center[0] + dx, center[1] + dy, center[2] + sign * out), (sw, sh, depth), mat, bevel=0.003)
            else:
                self.box((center[0] + sign * out, center[1] + dy, center[2] + dx), (depth, sh, sw), mat, bevel=0.003)
        put(0, 0, w, h, 0.016, 0.0)                              # основа
        put(0, h / 2 - frame / 2, w, frame, 0.012, 0.012)        # верх рамки
        put(0, -h / 2 + frame / 2, w, frame, 0.012, 0.012)       # низ
        put(-w / 2 + frame / 2, 0, frame, h, 0.012, 0.012)       # лево
        put(w / 2 - frame / 2, 0, frame, h, 0.012, 0.012)        # право
        put(0, 0, w - frame * 2 - 0.03, h - frame * 2 - 0.03, 0.01, 0.008 + inset * 0.2)  # филёнка

    # --- Экспорт -----------------------------------------------------------------------------------
    def export(self):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # Простая кубическая UV-развёртка (метр = 1 UV): нужна Godot для касательных (normal map).
        uv = bm.loops.layers.uv.new("UVMap")
        for fc in bm.faces:
            n = fc.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for loop in fc.loops:
                co = loop.vert.co
                loop[uv].uv = (co.y, co.z) if ax == 0 else (co.x, co.z) if ax == 1 else (co.x, co.y)
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth = True
        mesh.set_sharp_from_angle(angle=math.radians(40))
        for name in self.mats:
            m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
            m.diffuse_color = (*PREVIEW.get(name, (0.5, 0.5, 0.5)), 1.0)
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        for o in bpy.context.scene.objects:
            o.select_set(o == obj)
        bpy.context.view_layer.objects.active = obj
        path = os.path.join(OUT_DIR, f"{self.name}.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=True, export_texcoords=True, export_normals=True,
                                  export_materials="EXPORT", export_extras=False, export_animations=False)
        tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
        bpy.data.objects.remove(obj)
        print(f"  {self.name}.glb  {tris} tris  materials: {', '.join(self.mats)}")
        return tris


MODELS = {}


def model(fn):
    MODELS[fn.__name__] = fn
    return fn


# ================================================================================================
# Спальня
# ================================================================================================
@model
def bed_double(m: Model):
    """Кровать Элиаса: след 1.5 x 2.1, изголовье на -Z."""
    W, L = 1.5, 2.1
    # Царги рамы и ножки.
    m.legs([-W / 2 + 0.05, W / 2 - 0.05], [-L / 2 + 0.05, L / 2 - 0.05], 0.12, "wood_dark", size=0.07)
    m.box((0, 0.22, L / 2 - 0.025), (W, 0.2, 0.05), "wood_dark", bevel=0.01)
    m.box((-W / 2 + 0.025, 0.22, 0), (0.05, 0.2, L), "wood_dark", bevel=0.01)
    m.box((W / 2 - 0.025, 0.22, 0), (0.05, 0.2, L), "wood_dark", bevel=0.01)
    m.box((0, 0.17, 0), (W - 0.1, 0.03, L - 0.1), "wood_dark", bevel=0.0)
    # Изголовье: стойки, панель с филёнкой.
    for x in (-W / 2 + 0.04, W / 2 - 0.04):
        m.box((x, 0.5, -L / 2 + 0.04), (0.08, 1.0, 0.08), "wood_dark", bevel=0.012)
        m.cyl((x, 1.02, -L / 2 + 0.04), 0.045, 0.04, "wood_dark", bevel=0.01)
    m.panel_front((0, 0.68, -L / 2 + 0.04), (W - 0.16, 0.5), "wood_dark", facing="z")
    # Изножье.
    m.box((0, 0.38, L / 2 - 0.03), (W, 0.16, 0.06), "wood_dark", bevel=0.015)
    # Матрас, простыня, подушка, скомканное одеяло.
    m.cushion((0, 0.4, 0.02), (W - 0.1, 0.16, L - 0.12), "white", soft=0.25)
    m.cushion((-0.3, 0.53, -0.78), (0.55, 0.12, 0.36), "white", soft=0.45, rot=(0, 4, 0))
    m.cushion((0.3, 0.53, -0.8), (0.55, 0.12, 0.36), "white", soft=0.45, rot=(0, -3, 0))
    m.cushion((0, 0.51, 0.3), (W - 0.04, 0.07, 1.35), "fabric_blue", soft=0.4)
    m.cushion((0.05, 0.56, -0.32), (W - 0.12, 0.1, 0.3), "fabric_blue", soft=0.5, rot=(0, 2, 0))
    m.box((W / 2 - 0.01, 0.38, 0.3), (0.03, 0.28, 1.3), "fabric_blue", bevel=0.012)   # свисающий край
    m.box((-W / 2 + 0.01, 0.38, 0.3), (0.03, 0.28, 1.3), "fabric_blue", bevel=0.012)


@model
def nightstand(m: Model):
    """Тумбочка 0.5 x 0.56 x 0.4, фасад на +Z."""
    W, H, D = 0.5, 0.56, 0.4
    m.tapered_legs([-W / 2 + 0.05, W / 2 - 0.05], [-D / 2 + 0.05, D / 2 - 0.05], 0.1, "wood_dark")
    m.box((0, 0.1 + (H - 0.1 - 0.03) / 2, -0.01), (W - 0.02, H - 0.13, D - 0.02), "wood_dark", bevel=0.006)
    m.box((0, H - 0.015, 0), (W, 0.03, D), "wood_dark", bevel=0.01)
    for y, h in ((0.43, 0.13), (0.24, 0.22)):
        m.box((0, y, D / 2 - 0.01), (W - 0.06, h, 0.02), "wood_dark", bevel=0.005)
        m.knob((0, y, D / 2 + 0.005), "metal")


@model
def nightstand_small(m: Model):
    """Тумбочка Лины 0.45 x 0.5 x 0.4, фасад на +Z."""
    W, H, D = 0.45, 0.5, 0.4
    m.box((0, 0.03, 0), (W - 0.04, 0.06, D - 0.04), "wood_light", bevel=0.004)
    m.box((0, 0.06 + (H - 0.09) / 2, 0), (W - 0.02, H - 0.09, D - 0.02), "wood_light", bevel=0.006)
    m.box((0, H - 0.015, 0), (W, 0.03, D), "wood_light", bevel=0.012)
    m.box((0, 0.37, D / 2 - 0.005), (W - 0.06, 0.12, 0.02), "toy_blue", bevel=0.006)
    m.knob((0, 0.37, D / 2 + 0.01), "toy_yellow", r=0.018)
    m.box((0, 0.17, D / 2 - 0.005), (W - 0.06, 0.2, 0.02), "wood_light", bevel=0.006)
    m.knob((0, 0.17, D / 2 + 0.01), "toy_yellow", r=0.018)


def _wardrobe(m: Model, W, H, D, mat, facing):
    """Шкаф: корпус, цоколь, карниз, две филёнчатые двери с ручками. W — ширина фасада, D — глубина."""
    def P(x, y, z):          # локальные (x — вдоль фасада, z — к фасаду) -> модель
        return (x, y, z) if facing == "z" else (-z, y, x)

    def S(w, h, d):
        return (w, h, d) if facing == "z" else (d, h, w)
    m.box(P(0, 0.04, -0.01), S(W - 0.04, 0.08, D - 0.06), mat, bevel=0.004)                # цоколь
    m.box(P(0, (H - 0.08) / 2 + 0.08, -0.01), S(W - 0.02, H - 0.14, D - 0.04), mat, bevel=0.004)
    m.box(P(0, H - 0.03, 0), S(W + 0.04, 0.06, D + 0.02), mat, bevel=0.012)                # карниз
    m.box(P(0, H - 0.075, 0.005), S(W, 0.03, D), mat, bevel=0.008)
    dw = (W - 0.05) / 2
    for side in (-1, 1):
        x = side * (dw / 2 + 0.01)
        c = P(x, 0.08 + (H - 0.2) / 2, D / 2 - 0.02)
        m.panel_front(c, (dw, H - 0.22), mat, facing="z" if facing == "z" else "-x")
        hp = P(side * 0.05, 1.0, D / 2)
        m.bar_handle(hp, 0.16, "metal", axis="y", facing="z" if facing == "z" else "-x")


@model
def wardrobe_tall(m: Model):
    """Шкаф спальни: 0.8 (X) x 2.0 x 1.4 (Z), фасад на -X."""
    _wardrobe(m, 1.4, 2.0, 0.8, "wood_dark", facing="-x")


@model
def chair(m: Model):
    """Стул: сиденье на 0.45, спинка на -Z."""
    S = 0.42
    m.tapered_legs([-S / 2 + 0.03, S / 2 - 0.03], [S / 2 - 0.03], 0.43, "wood_light", r_top=0.02, r_bottom=0.015)
    for x in (-S / 2 + 0.03, S / 2 - 0.03):                                   # задние ножки до верха спинки
        m.box((x, 0.47, -S / 2 + 0.03), (0.036, 0.94, 0.036), "wood_light", bevel=0.008, rot=(-4, 0, 0))
    for z in (-S / 2 + 0.03, S / 2 - 0.03):                                   # проножки
        m.box((0, 0.15, z), (S - 0.06, 0.02, 0.02), "wood_light", bevel=0.004)
    m.box((0, 0.435, 0), (S, 0.035, S), "wood_light", bevel=0.01)
    m.cushion((0, 0.465, 0.01), (S - 0.05, 0.03, S - 0.06), "fabric_red", soft=0.45)
    m.box((0, 0.84, -S / 2 + 0.035), (S - 0.04, 0.12, 0.025), "wood_light", bevel=0.008, rot=(-4, 0, 0))
    for x in (-0.09, 0, 0.09):
        m.box((x, 0.64, -S / 2 + 0.04), (0.03, 0.28, 0.018), "wood_light", bevel=0.005, rot=(-4, 0, 0))


@model
def chair_fallen(m: Model):
    """Опрокинутый стул (на спинке), след примерно 0.45 x 0.95."""
    tmp = Model("_tmp")
    chair(tmp)
    # Повернуть стул на спинку: вокруг X на -90°, чтобы спинка легла на пол к -Z... затем поднять.
    rot = Matrix.Rotation(math.radians(-90), 4, "X")
    bmesh.ops.transform(tmp.bm, matrix=rot, verts=tmp.bm.verts)
    zs = [v.co.z for v in tmp.bm.verts]
    bmesh.ops.translate(tmp.bm, vec=Vector((0, 0, -min(zs))), verts=tmp.bm.verts)
    ys = [v.co.y for v in tmp.bm.verts]
    bmesh.ops.translate(tmp.bm, vec=Vector((0, -(max(ys) + min(ys)) / 2, 0)), verts=tmp.bm.verts)
    m.bm.free()
    m.bm, m.mats = tmp.bm, tmp.mats


# ================================================================================================
# Коридор
# ================================================================================================
@model
def coat_rack(m: Model):
    """Вешалка-стойка с пальто (пальто на +Z)."""
    for a in (0, 120, 240):
        m.box((0.13 * math.sin(math.radians(a)), 0.03, 0.13 * math.cos(math.radians(a))), (0.04, 0.03, 0.28),
              "wood_dark", bevel=0.008, rot=(0, a, 0))
    m.cyl((0, 0.06, 0), 0.04, 0.06, "wood_dark", seg=12)
    m.cyl((0, 0.92, 0), 0.02, 1.7, "wood_dark", seg=10)
    m.ellipsoid((0, 1.79, 0), (0.035, 0.035, 0.035), "wood_dark", seg=10)
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        m.box((0.07 * math.sin(r), 1.68, 0.07 * math.cos(r)), (0.016, 0.016, 0.12), "wood_dark", bevel=0.005,
              rot=(-35, a, 0))
    # Пальто: плечи, тело, рукав.
    m.cushion((0, 1.55, 0.08), (0.42, 0.14, 0.14), "fabric_blue", soft=0.45)
    m.box((0, 1.15, 0.1), (0.44, 0.75, 0.1), "fabric_blue", bevel=0.04, seg=3, rot=(-6, 0, 0))
    m.box((0.2, 1.2, 0.12), (0.09, 0.6, 0.09), "fabric_blue", bevel=0.035, seg=3, rot=(-4, 0, 6))
    m.box((0, 1.6, 0.06), (0.16, 0.07, 0.08), "fabric_blue", bevel=0.025, seg=3)        # воротник


@model
def shoe_shelf(m: Model):
    """Обувная полка 0.8 x 0.4 x 0.25 с обувью."""
    W, H, D = 0.8, 0.4, 0.25
    for x in (-W / 2 + 0.015, W / 2 - 0.015):
        m.box((x, H / 2, 0), (0.03, H, D), "wood_light", bevel=0.006)
    for y in (0.04, 0.2, H - 0.015):
        m.box((0, y, 0), (W - 0.03, 0.025, D), "wood_light", bevel=0.005)
    for i, (x, y, mat) in enumerate([(-0.25, 0.07, "black"), (-0.12, 0.07, "black"), (0.12, 0.23, "fabric_red"),
                                     (0.24, 0.23, "fabric_red"), (0.05, 0.07, "teddy")]):
        m.cushion((x, y + 0.03, 0.0), (0.09, 0.06, 0.22), mat, soft=0.4)
        m.cushion((x, y + 0.06, -0.06), (0.08, 0.07, 0.09), mat, soft=0.4)


# ================================================================================================
# Гостиная
# ================================================================================================
@model
def sofa(m: Model):
    """Диван 2.2 x 0.9, спинка на +Z."""
    W, D = 2.2, 0.9
    m.legs([-W / 2 + 0.1, W / 2 - 0.1], [-D / 2 + 0.1, D / 2 - 0.1], 0.08, "wood_dark", size=0.05, round_legs=True)
    m.box((0, 0.2, 0.02), (W - 0.04, 0.24, D - 0.04), "fabric_red", bevel=0.04, seg=3)       # основание
    m.box((0, 0.55, D / 2 - 0.1), (W, 0.6, 0.2), "fabric_red", bevel=0.06, seg=3)           # спинка
    for x in (-W / 2 + 0.1, W / 2 - 0.1):                                                   # подлокотники
        m.box((x, 0.38, 0), (0.2, 0.5, D), "fabric_red", bevel=0.07, seg=3)
    for x in (-0.45, 0.45):                                                                 # сиденья
        m.cushion((x, 0.38, -0.06), (0.88, 0.14, 0.66), "fabric_red", soft=0.35)
        m.cushion((x, 0.6, D / 2 - 0.24), (0.86, 0.42, 0.16), "fabric_red", soft=0.4, rot=(-12, 0, 0))
    m.cushion((-0.8, 0.55, -0.05), (0.32, 0.3, 0.12), "fabric_blue", soft=0.5, rot=(-20, 15, 8))   # декоративная


@model
def coffee_table(m: Model):
    """Журнальный стол: столешница 1.2 x 0.7 на высоте 0.42-0.445, нижняя полка."""
    m.box((0, 0.4225, 0), (1.2, 0.045, 0.7), "wood_light", bevel=0.012)
    m.box((0, 0.375, 0), (1.08, 0.05, 0.58), "wood_dark", bevel=0.004)
    m.tapered_legs([-0.52, 0.52], [-0.28, 0.28], 0.35, "wood_dark", r_top=0.024, r_bottom=0.016)
    m.box((0, 0.1, 0), (1.04, 0.02, 0.52), "wood_dark", bevel=0.005)
    m.box((-0.25, 0.135, 0.05), (0.3, 0.05, 0.22), "book_green", bevel=0.004, rot=(0, 8, 0))   # журналы
    m.box((-0.22, 0.17, 0.04), (0.28, 0.02, 0.2), "paper", bevel=0.003, rot=(0, -5, 0))


@model
def tv_stand(m: Model):
    """Тумба 0.5 (X) x 0.5 x 1.6 (Z) у западной стены, фасад и экран на +X; телевизор на ножке."""
    m.box((0, 0.03, 0), (0.44, 0.06, 1.54), "wood_dark", bevel=0.004)
    m.box((-0.01, 0.27, 0), (0.48, 0.42, 1.58), "wood_dark", bevel=0.006)
    m.box((0, 0.495, 0), (0.5, 0.03, 1.6), "wood_dark", bevel=0.01)
    for z in (-0.39, 0.39):
        m.panel_front((0.24, 0.27, z), (0.74, 0.36), "wood_dark", facing="x", frame=0.035)
        m.knob((0.265, 0.27, z - 0.3 * (1 if z > 0 else -1)), "metal", axis="x")
    # Телевизор.
    m.box((0, 0.515, 0), (0.22, 0.012, 0.36), "black", bevel=0.004)
    m.box((-0.02, 0.6, 0), (0.05, 0.16, 0.06), "black", bevel=0.01)
    m.box((0, 0.97, 0), (0.07, 0.56, 0.98), "black", bevel=0.012)
    m.box((0.036, 0.975, 0), (0.004, 0.5, 0.92), "clock_face", bevel=0.0)


@model
def bookshelf(m: Model):
    """Книжный шкаф 0.9 x 1.9 x 0.4, фасад на -Z, полки с книгами."""
    W, H, D = 0.9, 1.9, 0.4
    for x in (-W / 2 + 0.015, W / 2 - 0.015):
        m.box((x, H / 2, 0), (0.03, H, D), "wood_dark", bevel=0.005)
    m.box((0, H / 2, D / 2 - 0.006), (W, H, 0.012), "wood_dark", bevel=0.0)
    m.box((0, 0.04, 0), (W - 0.03, 0.08, D), "wood_dark", bevel=0.004)
    m.box((0, H - 0.015, 0), (W + 0.03, 0.03, D + 0.02), "wood_dark", bevel=0.008)
    shelves = [0.08, 0.5, 0.92, 1.34]
    for y in shelves[1:]:
        m.box((0, y, 0), (W - 0.03, 0.022, D - 0.02), "wood_dark", bevel=0.004)
    import random
    rnd = random.Random(7)
    mats = ["fabric_red", "fabric_blue", "book_green", "book_beige", "wood_light", "black"]
    for si, y in enumerate(shelves):
        x = -W / 2 + 0.04
        limit = W / 2 - 0.04 - (0.2 if si == 2 else 0)
        while x < limit - 0.03:
            t = rnd.uniform(0.022, 0.05)
            h = rnd.uniform(0.2, 0.3)
            d = rnd.uniform(0.17, 0.24)
            tilt = 0
            if rnd.random() < 0.08 and x + h < limit:
                tilt = 1
            if tilt:
                m.box((x + h / 2, y + 0.011 + t / 2, -0.02), (h, t, d), rnd.choice(mats), bevel=0.003)
                x += h + 0.01
            else:
                m.box((x + t / 2, y + 0.011 + h / 2, -0.03 + rnd.uniform(-0.01, 0.01)), (t, h, d), rnd.choice(mats),
                      bevel=0.003)
                x += t + 0.002
    # Рамка с фотографией и ваза на третьей полке.
    m.box((W / 2 - 0.13, 0.92 + 0.011 + 0.1, 0.0), (0.15, 0.2, 0.02), "wood_light", bevel=0.004, rot=(8, 0, 0))
    m.box((W / 2 - 0.13, 0.92 + 0.011 + 0.1, -0.012), (0.11, 0.15, 0.004), "paper", bevel=0.0, rot=(8, 0, 0))


@model
def sideboard(m: Model):
    """Комод под радио: 0.6 (X) x 0.8 x 1.0 (Z) у восточной стены, фасад на -X."""
    m.tapered_legs([-0.24, 0.24], [-0.44, 0.44], 0.12, "wood_dark")
    m.box((0.01, 0.12 + 0.33, 0), (0.56, 0.66, 0.98), "wood_dark", bevel=0.006)
    m.box((0, 0.785, 0), (0.62, 0.03, 1.02), "wood_dark", bevel=0.01)
    m.box((-0.285, 0.67, 0), (0.02, 0.13, 0.92), "wood_dark", bevel=0.005)
    m.bar_handle((-0.295, 0.67, 0), 0.14, "metal", axis="z", facing="-x")
    for z in (-0.235, 0.235):
        m.panel_front((-0.28, 0.37, z), (0.44, 0.44), "wood_dark", facing="-x", frame=0.035)
        m.knob((-0.3, 0.37, z - 0.17 * (1 if z > 0 else -1)), "metal", axis="x")


@model
def radio(m: Model):
    """Старое ламповое радио 0.3 (X) x 0.24 x 0.5 (Z), динамик на -X."""
    m.box((0, 0.12, 0), (0.3, 0.24, 0.5), "wood_light", bevel=0.03, seg=3)
    m.box((-0.15, 0.135, -0.08), (0.012, 0.15, 0.26), "metal", bevel=0.004)          # решётка динамика
    for i in range(6):
        m.box((-0.158, 0.075 + i * 0.024, -0.08), (0.006, 0.006, 0.25), "wood_dark", bevel=0.0)
    m.box((-0.152, 0.16, 0.14), (0.008, 0.07, 0.14), "paper", bevel=0.002)           # шкала
    m.box((-0.157, 0.16, 0.12), (0.004, 0.06, 0.004), "fabric_red", bevel=0.0)
    for z in (0.1, 0.18):
        m.cyl((-0.16, 0.08, z), 0.018, 0.03, "black", seg=12, rot=(0, 0, 90), bevel=0.004)
    m.cyl((0.08, 0.25, 0.18), 0.004, 0.3, "metal", seg=6, rot=(0, 0, -30))           # антенна
    m.legs([-0.1, 0.1], [-0.2, 0.2], 0.012, "black", size=0.03)


# ================================================================================================
# Кухня
# ================================================================================================
@model
def kitchen_counters(m: Model):
    """Кухонный гарнитур: 0.6 (X) x 3.4 (Z) у восточной стены, фасады на -X; мойка, плита, верхние шкафы."""
    L = 3.4
    m.box((0.02, 0.05, 0), (0.54, 0.1, L), "black", bevel=0.0)                        # цоколь
    m.box((0.02, 0.48, 0), (0.56, 0.76, L - 0.02), "white", bevel=0.004)
    n = 6
    cw = (L - 0.02) / n
    for i in range(n):
        z = -L / 2 + 0.01 + cw * (i + 0.5)
        if i in (1, 4):                                                              # ящики
            for y, h in ((0.75, 0.18), (0.53, 0.22), (0.27, 0.26)):
                m.box((-0.27, y, z), (0.02, h - 0.01, cw - 0.01), "white", bevel=0.004)
                m.bar_handle((-0.285, y + h / 2 - 0.05, z), 0.14, "chrome", axis="z", facing="-x")
        else:
            m.box((-0.27, 0.49, z), (0.02, 0.76, cw - 0.01), "white", bevel=0.004)
            m.bar_handle((-0.285, 0.75, z + cw / 2 - 0.06), 0.12, "chrome", axis="y", facing="-x")
    # Столешница с мойкой и плитой.
    m.box((0, 0.92, 0), (0.64, 0.04, L + 0.04), "wood_light", bevel=0.008)
    m.basin((-0.02, 0.89, -0.75), (0.44, 0.1, 0.5), "chrome", wall=0.02, depth=0.08, bevel=0.01)
    m.cyl((0.2, 1.05, -0.75), 0.016, 0.22, "chrome", seg=10)
    m.box((0.12, 1.15, -0.75), (0.17, 0.022, 0.022), "chrome", bevel=0.008)
    m.box((-0.01, 0.945, 0.85), (0.56, 0.012, 0.58), "black", bevel=0.004)          # варочная панель
    for dx in (-0.12, 0.12):
        for dz in (-0.13, 0.13):
            m.cyl((-0.01 + dx, 0.953, 0.85 + dz), 0.085 if dz < 0 else 0.065, 0.006, "metal", seg=16)
            m.cyl((-0.01 + dx, 0.958, 0.85 + dz), 0.04, 0.006, "black", seg=12)
    for k in range(4):
        m.cyl((-0.28, 0.82, 0.68 + k * 0.11), 0.016, 0.03, "black", seg=10, rot=(0, 0, 90))
    m.box((-0.27, 0.45, 0.85), (0.02, 0.5, 0.52), "black", bevel=0.006)               # духовка
    m.box((-0.282, 0.45, 0.85), (0.004, 0.32, 0.4), "clock_face", bevel=0.0)
    m.bar_handle((-0.29, 0.66, 0.85), 0.38, "chrome", axis="z", facing="-x")
    # Фартук и верхние шкафы (в старой сцене: центр 1.75, глубина 0.4, высота 0.7).
    m.box((0.29, 1.21, 0), (0.02, 0.54, L), "ceramic", bevel=0.0)
    m.box((0.1, 1.75, 0), (0.38, 0.68, L - 0.02), "white", bevel=0.005)
    m.box((0.1, 2.1, 0), (0.42, 0.03, L + 0.02), "white", bevel=0.006)
    for i in range(n):
        z = -L / 2 + 0.01 + cw * (i + 0.5)
        m.panel_front((-0.1, 1.75, z), (cw - 0.015, 0.64), "white", facing="-x", frame=0.03)
        m.bar_handle((-0.13, 1.5, z + cw / 2 - 0.06), 0.1, "chrome", axis="y", facing="-x")
    m.box((0.05, 1.4, 0.85), (0.3, 0.02, 0.56), "metal", bevel=0.004)                 # вытяжка


@model
def fridge(m: Model):
    """Холодильник 0.65 x 1.8 x 0.65, двери на -X."""
    m.box((0.01, 0.9, 0), (0.63, 1.76, 0.65), "ceramic", bevel=0.035, seg=3)
    m.box((0, 0.02, 0), (0.6, 0.04, 0.6), "black", bevel=0.0)
    m.box((-0.31, 1.42, 0), (0.03, 0.7, 0.63), "ceramic", bevel=0.02, seg=3)
    m.box((-0.31, 0.6, 0), (0.03, 1.08, 0.63), "ceramic", bevel=0.02, seg=3)
    m.bar_handle((-0.33, 1.25, 0.24), 0.22, "chrome", axis="y", facing="-x")
    m.bar_handle((-0.33, 0.95, 0.24), 0.3, "chrome", axis="y", facing="-x")
    m.box((-0.33, 1.6, -0.1), (0.004, 0.08, 0.06), "paper", bevel=0.0, rot=(0, 0, 0))   # записка на магните
    m.box((-0.334, 1.63, -0.1), (0.008, 0.02, 0.02), "fabric_red", bevel=0.004)


@model
def kitchen_table(m: Model):
    """Кухонный стол: столешница 1.2 x 0.9 на 0.72-0.76."""
    m.box((0, 0.74, 0), (1.2, 0.04, 0.9), "wood_light", bevel=0.012)
    m.box((0, 0.67, -0.4), (1.04, 0.09, 0.025), "wood_dark", bevel=0.004)
    m.box((0, 0.67, 0.4), (1.04, 0.09, 0.025), "wood_dark", bevel=0.004)
    m.box((-0.535, 0.67, 0), (0.025, 0.09, 0.76), "wood_dark", bevel=0.004)
    m.box((0.535, 0.67, 0), (0.025, 0.09, 0.76), "wood_dark", bevel=0.004)
    m.tapered_legs([-0.53, 0.53], [-0.39, 0.39], 0.72, "wood_dark", r_top=0.028, r_bottom=0.018)


@model
def wall_shelf(m: Model):
    """Полка 0.8 x 0.04 x 0.3 на кронштейнах (центр полки — в начале координат)."""
    m.box((0, 0, 0), (0.8, 0.035, 0.3), "wood_dark", bevel=0.006)
    for x in (-0.28, 0.28):
        m.box((x, -0.08, 0.13), (0.02, 0.13, 0.02), "metal", bevel=0.003)
        m.box((x, -0.02, 0.03), (0.02, 0.02, 0.2), "metal", bevel=0.003)
        m.box((x, -0.06, 0.07), (0.015, 0.015, 0.16), "metal", bevel=0.003, rot=(-45, 0, 0))


@model
def piggy_bank(m: Model):
    """Копилка-свинка: тело 0.2 x 0.15 x 0.12, пятачок на +X."""
    m.ellipsoid((0, 0.08, 0), (0.1, 0.07, 0.065), "piggy", seg=18)
    m.cyl((0.1, 0.085, 0), 0.026, 0.03, "piggy", seg=12, rot=(0, 0, 90), bevel=0.006)
    for z in (-0.007, 0.007):
        m.cyl((0.116, 0.085, z), 0.005, 0.004, "black", seg=8, rot=(0, 0, 90))
    for z in (-0.03, 0.03):
        m.box((0.06, 0.14, z), (0.03, 0.035, 0.008), "piggy", bevel=0.003, rot=(0, 0, -20))   # уши
        m.ellipsoid((0.085, 0.105, z * 0.9), (0.006, 0.006, 0.006), "black", seg=8)          # глаза
    for x in (-0.05, 0.05):
        for z in (-0.035, 0.035):
            m.cyl((x, 0.018, z), 0.016, 0.036, "piggy", seg=10)
    m.box((-0.01, 0.15, 0), (0.05, 0.004, 0.006), "black", bevel=0.0)                         # щель
    m.cyl((-0.105, 0.1, 0), 0.006, 0.03, "piggy", seg=6, rot=(0, 0, 60))                       # хвостик


# ================================================================================================
# Ванная
# ================================================================================================
@model
def bathtub(m: Model):
    """Ванна 2.0 x 0.56 x 0.8 на ножках."""
    m.basin((0, 0.33, 0), (1.96, 0.46, 0.78), "ceramic", wall=0.06, depth=0.38, bevel=0.04)
    for x in (-0.85, 0.85):
        for z in (-0.3, 0.3):
            m.ellipsoid((x, 0.06, z), (0.04, 0.06, 0.04), "chrome", seg=10)
    m.cyl((-0.92, 0.66, 0), 0.02, 0.12, "chrome", seg=10)
    m.box((-0.86, 0.7, 0), (0.14, 0.022, 0.022), "chrome", bevel=0.008)
    for z in (-0.07, 0.07):
        m.cyl((-0.92, 0.62, z), 0.022, 0.03, "chrome", seg=10)


@model
def sink_pedestal(m: Model):
    """Раковина на тумбе-ножке: 0.45 (X) x 0.55 (Z), чаша на высоте ~0.8, стена на +X."""
    m.basin((0, 0.8, 0), (0.45, 0.15, 0.55), "ceramic", wall=0.04, depth=0.11, bevel=0.03)
    m.cyl((0.08, 0.38, 0), 0.07, 0.76, "ceramic", seg=16, radius_top=0.05)
    m.cyl((0.18, 0.93, 0), 0.016, 0.12, "chrome", seg=10)
    m.box((0.12, 0.98, 0), (0.12, 0.02, 0.02), "chrome", bevel=0.008)
    for z in (-0.08, 0.08):
        m.cyl((0.19, 0.9, z), 0.02, 0.03, "chrome", seg=10)


@model
def toilet(m: Model):
    """Унитаз: бачок у стены (-X), чаша на +X, след 0.4 x 0.6 по старой коллизии."""
    m.cyl((0.05, 0.19, 0), 0.13, 0.38, "ceramic", seg=16, radius_top=0.17)
    m.basin((0.06, 0.37, 0), (0.42, 0.06, 0.36), "ceramic", wall=0.03, depth=0.05, bevel=0.025)
    m.box((0.07, 0.41, 0), (0.44, 0.025, 0.38), "white", bevel=0.012)                 # сиденье
    m.box((-0.13, 0.6, 0), (0.16, 0.36, 0.46), "ceramic", bevel=0.03, seg=3)          # бачок
    m.box((-0.13, 0.8, 0), (0.18, 0.03, 0.48), "ceramic", bevel=0.012)
    m.cyl((-0.13, 0.82, 0), 0.02, 0.01, "chrome", seg=10)


@model
def mirror(m: Model):
    """Зеркало 0.03 (X) x 0.6 x 0.5 на стене, лицом на -X, с полочкой."""
    m.box((0.005, 0, 0), (0.025, 0.64, 0.54), "wood_light", bevel=0.008)
    m.box((-0.01, 0, 0), (0.006, 0.56, 0.46), "mirror", bevel=0.0)
    m.box((-0.04, -0.34, 0), (0.1, 0.015, 0.44), "ceramic", bevel=0.004)


# ================================================================================================
# Комната Лины
# ================================================================================================
@model
def bed_single_kid(m: Model):
    """Кровать Лины: 1.1 x 1.9, изголовье на -Z, розовое покрывало."""
    W, L = 1.1, 1.9
    m.box((0, 0.17, 0), (W, 0.22, L), "wood_light", bevel=0.02)
    for z, h in ((-L / 2 + 0.03, 0.85), (L / 2 - 0.03, 0.55)):
        m.box((0, h / 2, z), (W, h, 0.06), "wood_light", bevel=0.03, seg=3)
        for x in (-W / 2 + 0.04, W / 2 - 0.04):
            m.ellipsoid((x, h + 0.02, z), (0.045, 0.045, 0.045), "wood_light", seg=10)
    # Вырезанное «сердечко» на изголовье.
    m.ellipsoid((-0.05, 0.62, -L / 2 + 0.065), (0.06, 0.06, 0.01), "fabric_pink", seg=12)
    m.ellipsoid((0.05, 0.62, -L / 2 + 0.065), (0.06, 0.06, 0.01), "fabric_pink", seg=12)
    m.box((0, 0.57, -L / 2 + 0.065), (0.1, 0.1, 0.02), "fabric_pink", bevel=0.004, rot=(0, 0, 45))
    m.cushion((0, 0.33, 0.02), (W - 0.1, 0.13, L - 0.14), "white", soft=0.3)
    m.cushion((0, 0.43, -0.7), (0.6, 0.1, 0.3), "white", soft=0.45)
    m.cushion((0, 0.41, 0.15), (W - 0.04, 0.06, 1.35), "fabric_pink", soft=0.4)
    for x in (-W / 2 + 0.01, W / 2 - 0.01):
        m.box((x, 0.3, 0.15), (0.025, 0.22, 1.3), "fabric_pink", bevel=0.01)
    # Плюшевый заяц на подушке.
    m.ellipsoid((0.25, 0.52, -0.68), (0.07, 0.09, 0.06), "white", seg=12)
    m.ellipsoid((0.25, 0.64, -0.68), (0.055, 0.055, 0.05), "white", seg=12)
    for dx in (-0.02, 0.02):
        m.ellipsoid((0.25 + dx, 0.73, -0.69), (0.014, 0.05, 0.01), "fabric_pink", seg=8)


@model
def kid_desk(m: Model):
    """Детский стол: столешница 0.6 (X) x 1.2 (Z) на 0.6, у западной стены, с ящиком и стаканом карандашей."""
    m.box((0, 0.6, 0), (0.6, 0.04, 1.2), "wood_light", bevel=0.012)
    m.box((-0.25, 0.3, 0.4), (0.05, 0.58, 0.36), "wood_light", bevel=0.006)          # тумба-ножка
    for z in (-0.55,):
        for x in (-0.25, 0.25):
            m.box((x, 0.29, z), (0.04, 0.58, 0.04), "wood_light", bevel=0.006)
    m.box((0.25, 0.29, 0.55), (0.04, 0.58, 0.04), "wood_light", bevel=0.006)
    m.box((-0.27, 0.3, -0.07), (0.02, 0.5, 1.0), "wood_light", bevel=0.004)         # задняя стенка (было 0.55x0.6x0.1)
    m.box((0.06, 0.52, 0.4), (0.48, 0.1, 0.34), "wood_light", bevel=0.005)
    m.box((0.305, 0.52, 0.4), (0.02, 0.08, 0.3), "toy_blue", bevel=0.005)
    m.knob((0.32, 0.52, 0.4), "toy_yellow", r=0.015, axis="x")
    m.cyl((-0.15, 0.68, -0.4), 0.04, 0.12, "toy_yellow", seg=12)                     # стакан
    for i, (dx, dz, mat) in enumerate([(-0.01, 0.0, "fabric_red"), (0.015, 0.01, "toy_blue"), (0.0, -0.015, "book_green")]):
        m.cyl((-0.15 + dx, 0.75, -0.4 + dz), 0.006, 0.18, mat, seg=6, rot=(8 * (i - 1), 0, 6 * (1 - i)))


@model
def toys(m: Model):
    """Игрушки на полу: кубики, мяч, плюшевый медведь (координаты как в старой сцене)."""
    for i, (x, y, z, a, mat) in enumerate([(0.0, 0.07, 0.0, 10, "toy_blue"), (0.05, 0.21, 0.02, 35, "toy_yellow"),
                                           (0.13, 0.07, -0.08, -15, "fabric_red"), (-0.08, 0.07, 0.12, 50, "toy_yellow")]):
        m.box((x, y, z), (0.14, 0.14, 0.14), mat, bevel=0.015, rot=(0, a, 0))
    m.ellipsoid((0.35, 0.1, 0.05), (0.1, 0.1, 0.1), "toy_blue", seg=16)
    # Медведь.
    T = (-0.3, 0, 0)
    m.ellipsoid((T[0], 0.11, 0), (0.1, 0.11, 0.08), "teddy", seg=14)
    m.ellipsoid((T[0], 0.27, 0.0), (0.075, 0.07, 0.07), "teddy", seg=14)
    m.ellipsoid((T[0], 0.255, 0.06), (0.03, 0.025, 0.025), "book_beige", seg=10)
    m.ellipsoid((T[0], 0.265, 0.085), (0.01, 0.008, 0.008), "black", seg=8)
    for dx in (-0.05, 0.05):
        m.ellipsoid((T[0] + dx, 0.33, 0), (0.028, 0.028, 0.018), "teddy", seg=10)
        m.ellipsoid((T[0] + dx * 0.5, 0.29, 0.06), (0.009, 0.009, 0.006), "black", seg=8)
        m.ellipsoid((T[0] + dx * 1.7, 0.14, 0.02), (0.03, 0.065, 0.03), "teddy", seg=10, rot=(0, 0, dx * 400))
        m.ellipsoid((T[0] + dx, 0.04, 0.06), (0.035, 0.035, 0.06), "teddy", seg=10)


# ================================================================================================
# Интерактивные сцены (door.tscn, wardrobe.tscn)
# ================================================================================================
@model
def door_panel(m: Model):
    """Полотно двери: 0.06 (X) x 2.1 x 0.96 (Z), петли в z = 0, ручки с обеих сторон у z = 0.85."""
    m.box((0, 1.05, 0.5), (0.04, 2.1, 0.94), "wood_door", bevel=0.006)
    for side in (-1, 1):
        x = side * 0.02
        for zc, yc, h in ((0.5, 1.55, 0.72), (0.5, 0.55, 0.72)):
            m.box((x + side * 0.004, yc, zc), (0.012, h + 0.08, 0.7), "wood_door", bevel=0.004)
            m.box((x + side * 0.008, yc, zc), (0.01, h, 0.62), "wood_door", bevel=0.006)
        m.box((x + side * 0.006, 1.0, 0.85), (0.008, 0.2, 0.05), "chrome", bevel=0.004)          # накладка
        m.cyl((x + side * 0.03, 1.02, 0.85), 0.008, 0.05, "chrome", seg=8, rot=(0, 0, 90))
        m.box((x + side * 0.05, 1.02, 0.8), (0.016, 0.016, 0.12), "chrome", bevel=0.006)         # ручка
        m.cyl((x + side * 0.008, 0.94, 0.85), 0.007, 0.006, "black", seg=8, rot=(0, 0, 90))      # скважина
    for y in (0.3, 1.8):
        m.cyl((0, y, 0.0), 0.012, 0.1, "chrome", seg=8)


@model
def wardrobe_hide(m: Model):
    """Шкаф-укрытие Лины: 1.0 x 2.0 x 0.6, фасад на +Z; внутри пусто (камера игрока внутри)."""
    W, H, D = 1.0, 2.0, 0.6
    mat = "wood_light"
    m.box((0, H / 2, -D / 2 + 0.015), (W, H, 0.03), mat, bevel=0.004)
    for x in (-W / 2 + 0.015, W / 2 - 0.015):
        m.box((x, H / 2, 0), (0.03, H, D), mat, bevel=0.004)
    m.box((0, H - 0.015, 0), (W, 0.03, D), mat, bevel=0.004)
    m.box((0, 0.05, 0), (W, 0.1, D), mat, bevel=0.004)
    m.box((0, H + 0.02, 0.005), (W + 0.04, 0.05, D + 0.03), mat, bevel=0.012)
    m.cyl((0, 1.75, 0), 0.012, W - 0.06, "metal", seg=8, rot=(0, 0, 90))                        # штанга
    for x, mat2 in ((-0.25, "fabric_pink"), (-0.1, "toy_yellow"), (0.22, "toy_blue")):          # одежда
        m.box((x, 1.72, 0), (0.06, 0.06, 0.36), "metal", bevel=0.004)
        m.box((x, 1.42, 0), (0.05, 0.56, 0.38), mat2, bevel=0.02, seg=3)
    dw = 0.485
    for side in (-1, 1):
        x = side * 0.2475
        m.panel_front((x, 1.02, D / 2 - 0.015), (dw, 1.86), mat, facing="z", frame=0.05)
        # Щели жалюзи в верхней филёнке, через них видно комнату.
        for k in range(7):
            m.box((x, 1.45 + k * 0.05, D / 2 - 0.006), (dw - 0.14, 0.014, 0.012), "black", bevel=0.0)
        m.knob((side * 0.05, 1.0, D / 2 + 0.002), "metal", r=0.016)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    only = set(sys.argv[1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    total = 0
    for name, fn in MODELS.items():
        if only and name not in only:
            continue
        m = Model(name)
        fn(m)
        m.name = name
        total += m.export()
    print(f"done: {total} tris")


if __name__ == "__main__":
    main()
