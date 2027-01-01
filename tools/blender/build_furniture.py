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
import random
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


STEP = 0.14          # максимальная длина ребра на плоских гранях: нужна для запекания AO в цвета вершин
AO_STRENGTH = 0.8    # 0 — без AO, 1 — полное затенение из Cycles
SHADOW_ALPHA = 0.6  # максимальная плотность контактной тени на полу
AO_MIN = 0.42        # самый тёмный цвет вершины: без чёрных полос в местах стыка деталей


def _slice(part, dims, step=STEP, axes=(0, 1, 2)):
    """Нарезает bmesh плоскостями (в осях Blender), чтобы на больших гранях были вершины для AO."""
    for axis in axes:
        d = dims[axis]
        n = int(d / step)
        if n < 1:
            continue
        for k in range(1, n + 1):
            co = [0.0, 0.0, 0.0]
            co[axis] = -d / 2 + d * k / (n + 1)
            no = [0.0, 0.0, 0.0]
            no[axis] = 1.0
            bmesh.ops.bisect_plane(part, geom=list(part.verts) + list(part.edges) + list(part.faces),
                                   plane_co=Vector(co), plane_no=Vector(no))


def _bevel(part, offset, seg):
    if offset <= 0:
        return
    edges = [e for e in part.edges if e.is_manifold and e.calc_face_angle(0) > 0.6]
    if edges:
        bmesh.ops.bevel(part, geom=edges, offset=offset, segments=seg, profile=0.5, affect="EDGES",
                        clamp_overlap=True)


def _shell(part, thick, inside):
    """Лист ткани -> тонкая оболочка. Лицевая сторона смотрит от точки inside (под тканью / за шторой).
    Делается вручную: bmesh.ops.solidify и пересчёт нормалей путаются на складках."""
    inside = Vector(inside)
    for fc in part.faces:
        if fc.normal.dot(fc.calc_center_median() - inside) < 0:
            fc.normal_flip()
    part.normal_update()
    top_faces = list(part.faces)
    back = {v: part.verts.new(v.co - v.normal * thick) for v in list(part.verts)}
    for fc in top_faces:
        part.faces.new([back[v] for v in reversed(fc.verts)])
    for e in [e for e in part.edges if e.is_boundary and e.verts[0] in back and e.verts[1] in back]:
        lf = e.link_faces[0]
        a, b = e.verts
        # Порядок как в лицевой грани, чтобы бортик смотрел наружу.
        loop = next(lp for lp in lf.loops if lp.edge == e)
        if loop.vert != a:
            a, b = b, a
        part.faces.new((b, a, back[a], back[b]))


class Model:
    """Одна модель = один меш с несколькими материалами."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []
        self._tmp = bpy.data.meshes.new("tmp")
        self.floor_shadow = True      # контактная тень под предметом (плоскость на y = 0)

    def _mat_index(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _place(self, part, mat, rot=(0, 0, 0), pos=(0, 0, 0)):
        idx = self._mat_index(mat)
        for fc in part.faces:
            fc.material_index = idx
        rx, ry, rz = (math.radians(a) for a in rot)
        # Поворот в Godot: Y (yaw), затем X, затем Z. Переводим оси в Blender: Gx=Bx, Gy=Bz, Gz=-By.
        m = (Matrix.Rotation(ry, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(-rz, 4, "Y"))
        bmesh.ops.transform(part, matrix=m, verts=part.verts)
        bmesh.ops.translate(part, vec=g2b(pos), verts=part.verts)
        part.to_mesh(self._tmp)
        part.free()
        self.bm.from_mesh(self._tmp)

    def _add(self, part, mat, bevel=0.0, seg=3, rot=(0, 0, 0), pos=(0, 0, 0)):
        """part — временный bmesh в координатах Godot с центром в 0; rot — градусы (x, y, z) Godot."""
        _bevel(part, bevel, seg)
        self._place(part, mat, rot, pos)

    # --- Примитивы ---------------------------------------------------------------------------
    def box(self, pos, size, mat, bevel=0.006, seg=3, rot=(0, 0, 0)):
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1.0)
        dims = (size[0], size[2], size[1])
        bmesh.ops.scale(part, vec=Vector(dims), verts=part.verts)
        _bevel(part, min(bevel, min(size) * 0.45), seg)
        _slice(part, dims)
        self._place(part, mat, rot, pos)

    def cyl(self, pos, radius, height, mat, seg=20, rot=(0, 0, 0), radius_top=None, bevel=0.0):
        """Цилиндр вдоль оси Y Godot."""
        part = bmesh.new()
        bmesh.ops.create_cone(part, cap_ends=True, cap_tris=False, segments=seg, radius1=radius,
                              radius2=radius if radius_top is None else radius_top, depth=height)
        _bevel(part, min(bevel, radius * 0.4), 2)
        _slice(part, (1, 1, height), axes=(2,))
        self._place(part, mat, rot, pos)

    def ellipsoid(self, pos, radii, mat, seg=18, rot=(0, 0, 0)):
        part = bmesh.new()
        bmesh.ops.create_uvsphere(part, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0)
        bmesh.ops.scale(part, vec=Vector((radii[0], radii[2], radii[1])), verts=part.verts)
        self._place(part, mat, rot, pos)

    def torus(self, pos, r_major, r_minor, mat, seg=24, seg_minor=8, rot=(0, 0, 0)):
        """Тор в плоскости XZ Godot (кольцо, ручка-полукольцо — через часть дуги не делаем)."""
        part = bmesh.new()
        verts = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring = []
            for j in range(seg_minor):
                b = 2 * math.pi * j / seg_minor
                r = r_major + r_minor * math.cos(b)
                ring.append(part.verts.new((r * math.cos(a), r * math.sin(a), r_minor * math.sin(b))))
            verts.append(ring)
        for i in range(seg):
            for j in range(seg_minor):
                a, b = verts[i][j], verts[(i + 1) % seg][j]
                c, d = verts[(i + 1) % seg][(j + 1) % seg_minor], verts[i][(j + 1) % seg_minor]
                part.faces.new((a, b, c, d))
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        self._place(part, mat, rot, pos)

    def cushion(self, pos, size, mat, soft=0.35, rot=(0, 0, 0)):
        """Плотная подушка (сиденье, матрас): коробка с сильно скруглёнными кромками."""
        self.box(pos, size, mat, bevel=min(size) * soft, seg=4, rot=rot)

    def pillow(self, pos, size, mat, puff=0.7, rot=(0, 0, 0), seed=0, cuts=9):
        """Подушка/мягкий элемент: края сходятся к шву, центр «надут», лёгкие неровности."""
        rnd = random.Random(seed)
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1.0)
        bmesh.ops.subdivide_edges(part, edges=list(part.edges), cuts=cuts, use_grid_fill=True)
        for v in part.verts:
            x, y, z = v.co.x * 2, v.co.y * 2, v.co.z * 2          # -1..1
            fx = 1 - abs(x) ** 3
            fy = 1 - abs(y) ** 3
            k = (1 - puff) + puff * max(0.0, fx * fy) ** 0.6
            v.co.z *= k
            v.co.x *= 1 - 0.06 * (1 - abs(z)) * abs(y) ** 2      # талия по краям
            v.co.y *= 1 - 0.06 * (1 - abs(z)) * abs(x) ** 2
        for v in part.verts:
            v.co.z += rnd.uniform(-1, 1) * 0.04 * (1 - abs(v.co.x * 2)) * (1 - abs(v.co.y * 2))
        bmesh.ops.scale(part, vec=Vector((size[0], size[2], size[1])), verts=part.verts)
        self._place(part, mat, rot, pos)

    def drape(self, pos, size, mat, drop=(0.2, 0.2, 0.0, 0.2), thick=0.02, res=0.035, wrinkle=0.01, fold=0.02,
              seed=1, round_r=0.05, max_drop=None, rot=(0, 0, 0)):
        """Ткань, накинутая на прямоугольник size = (ширина X, длина Z) с верхом в pos.
        drop = свисание по сторонам (-X, +X, -Z, +Z). Сначала сетка, потом изгиб через край и складки."""
        rnd = random.Random(seed)
        w, l = size
        x0, x1 = -w / 2 - drop[0], w / 2 + drop[1]
        z0, z1 = -l / 2 - drop[2], l / 2 + drop[3]
        nx = max(2, int((x1 - x0) / res))
        nz = max(2, int((z1 - z0) / res))
        part = bmesh.new()
        grid = []
        ph = [rnd.uniform(0, 6.28) for _ in range(6)]
        for i in range(nx + 1):
            row = []
            for j in range(nz + 1):
                gx = x0 + (x1 - x0) * i / nx
                gz = z0 + (z1 - z0) * j / nz

                def bend(c, half):
                    s = abs(c) - half
                    if s <= 0:
                        return c, 0.0, 0.0
                    sg = 1 if c > 0 else -1
                    arc = round_r * math.pi / 2
                    if s < arc:
                        a = s / round_r
                        return sg * (half + round_r * math.sin(a)), -round_r * (1 - math.cos(a)), 0.0
                    hang = s - arc
                    return sg * (half + round_r), -round_r - hang, hang
                bx, by_x, hx = bend(gx, w / 2)
                bz, by_z, hz = bend(gz, l / 2)
                y = min(by_x, by_z)
                if max_drop is not None:
                    y = max(y, -max_drop)
                hang = max(hx, hz)
                # Складки: на свисающей части — вертикальные волны, сверху — мягкие бугры.
                top = 1.0 if hang == 0 else 0.0
                y += top * wrinkle * (math.sin(gx * 9 + ph[0]) * math.sin(gz * 7 + ph[1])
                                      + 0.5 * math.sin(gx * 23 + gz * 17 + ph[2]))
                if hx > 0:
                    bx += (1 if gx > 0 else -1) * fold * min(1, hx / 0.12) * math.sin(gz * 26 + ph[3])
                if hz > 0:
                    bz += (1 if gz > 0 else -1) * fold * min(1, hz / 0.12) * math.sin(gx * 26 + ph[4])
                row.append(part.verts.new((bx, -bz, y)))
            grid.append(row)
        for i in range(nx):
            for j in range(nz):
                part.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        _shell(part, thick, (0, 0, -0.6))
        self._place(part, mat, rot, pos)

    def curtain(self, pos, width, height, mat, folds=7, depth=0.045, gather=0.6, seed=3):
        """Штора в плоскости XY Godot, складки по Z; верх собран сильнее, низ свободнее."""
        rnd = random.Random(seed)
        nx, ny = folds * 8, max(6, int(height / 0.08))
        part = bmesh.new()
        grid = []
        ph = rnd.uniform(0, 6.28)
        for i in range(nx + 1):
            row = []
            u = i / nx
            for j in range(ny + 1):
                v = j / ny                                   # 0 — низ, 1 — верх
                x = (u - 0.5) * width * (gather + (1 - gather) * (1 - v) * 0.9 + (1 - gather) * 0.1)
                amp = depth * (0.7 + 0.3 * v)
                z = amp * math.sin(u * folds * 2 * math.pi + ph) + 0.004 * math.sin(u * 61 + v * 9)
                y = v * height - 0.01 * math.sin(u * folds * 2 * math.pi) * (1 - v)
                row.append(part.verts.new((x, -z, y)))
            grid.append(row)
        for i in range(nx):
            for j in range(ny):
                part.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        _shell(part, 0.006, (0, 1.0, height / 2))      # «внутри» = со стороны стены (-Z Godot = +Y Blender)
        self._place(part, mat, (0, 0, 0), pos)

    def basin(self, pos, size, mat, wall=0.05, depth=None, bevel=0.02, inner_mat=None):
        """Ёмкость (ванна, раковина): скруглённая коробка с углублением сверху."""
        depth = size[1] - wall if depth is None else depth
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1.0)
        bmesh.ops.scale(part, vec=Vector((size[0], size[2], size[1])), verts=part.verts)
        b = min(bevel, wall * 0.45)
        bmesh.ops.bevel(part, geom=list(part.edges), offset=b, segments=3,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
        top = max(part.faces, key=lambda fc: fc.calc_center_median().z)
        bmesh.ops.inset_individual(part, faces=[top], thickness=wall, depth=0.0)
        inner = top
        ext = bmesh.ops.extrude_face_region(part, geom=[inner])
        new_verts = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.delete(part, geom=[inner], context="FACES")
        bmesh.ops.translate(part, vec=Vector((0, 0, -depth)), verts=new_verts)
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        idx = self._mat_index(mat)
        in_idx = self._mat_index(inner_mat or mat)
        new_set = set(new_verts)
        for fc in part.faces:
            fc.material_index = in_idx if any(v in new_set for v in fc.verts) else idx
        _slice(part, (size[0], size[2], size[1]))
        bmesh.ops.translate(part, vec=g2b(pos), verts=part.verts)
        part.to_mesh(self._tmp)
        part.free()
        self.bm.from_mesh(self._tmp)

    def screw(self, pos, axis="z", mat="chrome", r=0.005):
        rot = (90, 0, 0) if axis == "z" else (0, 0, 90) if axis == "x" else (0, 0, 0)
        self.cyl(pos, r, 0.003, mat, seg=8, rot=rot)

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
    def _add_shadow_plane(self, bm):
        """Сетка на полу под предметом: после запекания AO её затенение станет прозрачностью тени."""
        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        if min(zs) > 0.03:                     # предмет не стоит на y = 0 (висит на стене)
            return None
        pad = 0.25
        x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
        self._shadow_rect = (x0, x1, y0, y1, pad)
        nx, ny = max(2, int((x1 - x0) / 0.05)), max(2, int((y1 - y0) / 0.05))
        idx = self._mat_index("contact_shadow")
        first = len(bm.verts)
        grid = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0.002)) for j in range(ny + 1)]
                for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                fc = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
                fc.material_index = idx
        return first

    def export(self):
        bm = self.bm
        # Нормали не пересчитываются для всего меша: детали пересекаются, и общий пересчёт
        # переворачивает грани (например, верх одеяла внутри матраса). Каждая деталь уже ориентирована.
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
        bm.verts.ensure_lookup_table()
        shadow_from = self._add_shadow_plane(bm) if self.floor_shadow else None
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
        # Запекание ambient occlusion (Cycles) в цвета вершин: в Godot материал умножает альбедо на цвет.
        # Предмет — короткий радиус (углы, щели); тень на полу — длинный (мягкое пятно под мебелью).
        attr = mesh.color_attributes.new("AO", "BYTE_COLOR", "POINT")
        mesh.color_attributes.active_color = attr
        shadow_verts = set()
        if shadow_from is not None:
            sidx = self.mats.index("contact_shadow")
            for p in mesh.polygons:
                if p.material_index == sidx:
                    shadow_verts.update(p.vertices)
        world = bpy.context.scene.world.light_settings
        world.distance = 0.35
        bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
        near = [d.color[0] for d in attr.data]
        far = near
        if shadow_verts:
            world.distance = 1.0
            bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
            far = [d.color[0] for d in attr.data]
        raw = sorted(near[i] for i in range(len(near)) if i not in shadow_verts)
        self.ao_info = f"AO p10/p50/p90 {raw[len(raw) // 10]:.2f}/{raw[len(raw) // 2]:.2f}/{raw[len(raw) * 9 // 10]:.2f}"
        for i, d in enumerate(attr.data):
            if i in shadow_verts:
                # К краю плоскости тень плавно уходит в ноль: иначе под мебелью видны тёмные квадраты.
                co = mesh.vertices[i].co
                x0, x1, y0, y1, pad = self._shadow_rect
                edge = min(co.x - x0, x1 - co.x, co.y - y0, y1 - co.y) / pad
                fade = max(0.0, min(1.0, edge)) ** 2 * (3.0 - 2.0 * max(0.0, min(1.0, edge)))
                d.color = (1.0, 1.0, 1.0, min(1.0, (1.0 - far[i]) * SHADOW_ALPHA * 1.4) * fade)
            else:
                c = max(AO_MIN, 1.0 - (1.0 - near[i]) * AO_STRENGTH)
                d.color = (c, c, c, 1.0)
        path = os.path.join(OUT_DIR, f"{self.name}.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=True, export_texcoords=True, export_normals=True,
                                  export_vertex_color="ACTIVE", export_materials="EXPORT", export_extras=False,
                                  export_animations=False)
        tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
        bpy.data.objects.remove(obj)
        print(f"  {self.name}.glb  {tris} tris  {self.ao_info}  materials: {', '.join(self.mats)}", flush=True)
        return tris


def setup_bake():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.light_settings.distance = 0.35     # радиус AO: мягкие тени в углах, без затемнения всего предмета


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
    m.cushion((0, 0.39, 0.02), (W - 0.1, 0.18, L - 0.12), "linen", soft=0.22)          # матрас
    for y in (0.3, 0.48):                                                              # кант матраса
        m.box((0, y, L / 2 - 0.1), (W - 0.12, 0.012, 0.012), "linen", bevel=0.005)
    m.pillow((-0.33, 0.54, -0.8), (0.6, 0.15, 0.4), "linen", rot=(-8, 5, 0), seed=1)
    m.pillow((0.32, 0.54, -0.82), (0.6, 0.15, 0.4), "linen", rot=(-6, -4, 0), seed=2)
    # Одеяло откинуто: накинуто на матрас, свисает по бокам и в ногах.
    m.drape((0, 0.508, 0.3), (W - 0.1, 1.42), "fabric_blue", drop=(0.24, 0.24, 0.0, 0.04), thick=0.025,
            wrinkle=0.012, fold=0.02, seed=4, round_r=0.06)
    m.drape((0.02, 0.56, -0.38), (W - 0.12, 0.26), "fabric_blue", drop=(0.08, 0.08, 0.04, 0.05), thick=0.03,
            wrinkle=0.02, seed=5, round_r=0.04)                                         # отвёрнутый край
    for x in (-0.45, 0.0, 0.45):                                                       # стёжка матраса в ногах
        m.ellipsoid((x, 0.48, L / 2 - 0.06), (0.012, 0.012, 0.006), "linen", seg=8)
    m.box((-0.45, 0.55, 0.55), (0.16, 0.03, 0.23), "fabric_red", bevel=0.006, rot=(0, 18, 4))   # книга на одеяле
    m.box((-0.45, 0.549, 0.55), (0.15, 0.026, 0.22), "paper", bevel=0.002, rot=(0, 18, 4))
    for x in (-W / 2 + 0.04, W / 2 - 0.04):                                            # резные навершия
        m.torus((x, 1.0, -L / 2 + 0.04), 0.04, 0.008, "wood_dark", seg=14)


@model
def nightstand(m: Model):
    """Тумбочка 0.5 x 0.56 x 0.4, фасад на +Z: цоколь на точёных ножках, корпус с филёнками по бокам,
    столешница с профилем, два ящика с рамочными фасадами, латунные ручки и замочная скважина."""
    W, H, D = 0.5, 0.56, 0.4
    m.tapered_legs([-W / 2 + 0.05, W / 2 - 0.05], [-D / 2 + 0.05, D / 2 - 0.05], 0.1, "wood_dark")
    m.box((0, 0.11, 0), (W - 0.01, 0.03, D - 0.01), "wood_dark", bevel=0.008)          # цоколь
    m.box((0, 0.1 + (H - 0.1 - 0.03) / 2, -0.01), (W - 0.02, H - 0.13, D - 0.02), "wood_dark", bevel=0.006)
    for x in (-W / 2 + 0.008, W / 2 - 0.008):                                          # боковые филёнки
        m.box((x, 0.33, -0.01), (0.006, 0.3, D - 0.1), "wood_dark", bevel=0.004)
    m.box((0, H - 0.018, 0), (W + 0.02, 0.025, D + 0.02), "wood_dark", bevel=0.008)   # столешница
    m.box((0, H - 0.036, 0), (W, 0.012, D), "wood_dark", bevel=0.004)                  # профиль
    for y, h in ((0.43, 0.13), (0.24, 0.22)):
        m.box((0, y, D / 2 - 0.01), (W - 0.06, h, 0.02), "wood_dark", bevel=0.006, seg=3)
        m.box((0, y, D / 2 + 0.001), (W - 0.12, h - 0.05, 0.004), "wood_dark", bevel=0.004)   # рамка
        m.bar_handle((0, y + 0.01, D / 2 + 0.012), 0.08, "brass", axis="x", facing="+z")
        m.cyl((0, y - h / 2 + 0.03, D / 2 + 0.004), 0.007, 0.004, "brass", seg=10, rot=(90, 0, 0))
        m.box((0, y - h / 2 + 0.022, D / 2 + 0.006), (0.003, 0.008, 0.002), "black", bevel=0.0)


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
    for x, y, r, mat in ((-0.12, 0.42, 0.025, "toy_yellow"), (0.13, 0.33, 0.02, "fabric_red"), (-0.1, 0.22, 0.022, "book_green")):
        m.cyl((x, y, D / 2 + 0.0058), r, 0.001, mat, seg=5 if mat == "toy_yellow" else 12, rot=(90, 0, 0))   # наклейки
    m.box((0, 0.305, D / 2 + 0.001), (W - 0.06, 0.006, 0.004), "black", bevel=0.0)        # щель между ящиками
    for x in (-W / 2 + 0.04, W / 2 - 0.04):                                                # ножки-колёсики
        for z in (-D / 2 + 0.04, D / 2 - 0.04):
            m.ellipsoid((x, 0.012, z), (0.018, 0.012, 0.018), "rubber", seg=8)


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
        for y in (0.35, H - 0.4):                                              # петли
            m.cyl(P(side * (W / 2 - 0.02), y, D / 2 + 0.002), 0.008, 0.06, "brass", seg=8)
        m.cyl(P(side * 0.05, 0.86, D / 2 + 0.003), 0.006, 0.004, "brass", seg=10,
              rot=(90, 0, 0) if facing == "z" else (0, 0, 90))                 # скважина
    m.box(P(0, 0.08 + (H - 0.2) / 2, D / 2 - 0.004), S(0.006, H - 0.24, 0.004), "black", bevel=0.0)   # щель дверей
    for k in range(3):                                                         # профиль карниза
        m.box(P(0, H - 0.1 - k * 0.012, D / 2 + 0.006 + k * 0.004), S(W - 0.02 + k * 0.01, 0.006, 0.008), mat, bevel=0.002)


@model
def wardrobe_tall(m: Model):
    """Шкаф спальни: 0.8 (X) x 2.0 x 1.4 (Z), фасад на -X."""
    _wardrobe(m, 1.4, 2.0, 0.8, "wood_dark", facing="-x")
    m.box((0.05, 2.09, 0.1), (0.5, 0.18, 0.75), "fabric_red", bevel=0.02)         # чемодан на шкафу
    for z in (-0.15, 0.35):
        m.box((0.05, 2.09, z), (0.52, 0.19, 0.03), "black", bevel=0.005)
    m.box((-0.215, 2.09, 0.1), (0.03, 0.03, 0.18), "black", bevel=0.008)             # ручка чемодана
    m.box((0.0, 2.035, -0.45), (0.35, 0.07, 0.3), "book_beige", bevel=0.008)     # коробка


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
    m.pillow((0, 0.47, 0.01), (S - 0.04, 0.045, S - 0.05), "upholstery", puff=0.6, seed=20)
    m.box((0, 0.84, -S / 2 + 0.035), (S - 0.04, 0.12, 0.025), "wood_light", bevel=0.008, rot=(-4, 0, 0))
    for x in (-0.09, 0, 0.09):
        m.box((x, 0.64, -S / 2 + 0.04), (0.03, 0.28, 0.018), "wood_light", bevel=0.005, rot=(-4, 0, 0))
    for x in (-S / 2 + 0.03, S / 2 - 0.03):                                   # подпятники
        for z in (-S / 2 + 0.03, S / 2 - 0.03):
            m.cyl((x, 0.004, z), 0.014, 0.008, "rubber", seg=8)
    for x in (-S / 2 + 0.05, S / 2 - 0.05):                                   # уголки-косынки под сиденьем
        for z in (-S / 2 + 0.05, S / 2 - 0.05):
            m.box((x, 0.405, z), (0.05, 0.025, 0.05), "wood_light", bevel=0.004, rot=(0, 45, 0))
    m.box((0.12, 0.91, -S / 2 + 0.046), (0.05, 0.003, 0.004), "wood_dark", bevel=0.0, rot=(-4, 0, 20))   # царапина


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
    """Вешалка-стойка с пальто (пальто на +Z): точёная стойка с кольцами, крючки с шариками,
    пальто с лацканами, пуговицами и карманами, шарф и шляпа."""
    for a in (0, 120, 240):
        m.box((0.13 * math.sin(math.radians(a)), 0.03, 0.13 * math.cos(math.radians(a))), (0.045, 0.035, 0.3),
              "wood_dark", bevel=0.012, rot=(0, a, 0))
        m.ellipsoid((0.27 * math.sin(math.radians(a)), 0.02, 0.27 * math.cos(math.radians(a))),
                    (0.025, 0.02, 0.025), "wood_dark", seg=10)
    m.cyl((0, 0.06, 0), 0.045, 0.07, "wood_dark", seg=14, bevel=0.01)
    m.cyl((0, 0.92, 0), 0.022, 1.7, "wood_dark", seg=12, radius_top=0.018)
    for y in (0.12, 0.5, 1.4):                                                          # точёные кольца
        m.cyl((0, y, 0), 0.03, 0.025, "wood_dark", seg=14, bevel=0.008)
    m.ellipsoid((0, 1.8, 0), (0.04, 0.045, 0.04), "wood_dark", seg=12)
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        m.box((0.07 * math.sin(r), 1.68, 0.07 * math.cos(r)), (0.016, 0.016, 0.13), "wood_dark", bevel=0.006,
              rot=(-35, a, 0))
        m.ellipsoid((0.125 * math.sin(r), 1.72, 0.125 * math.cos(r)), (0.014, 0.014, 0.014), "brass", seg=8)
    # Пальто: плечи, тело с подолом, рукава, лацканы, пуговицы, карманы.
    m.cushion((0, 1.55, 0.08), (0.42, 0.14, 0.14), "fabric_blue", soft=0.45)
    m.box((0, 1.15, 0.1), (0.44, 0.75, 0.1), "fabric_blue", bevel=0.04, seg=3, rot=(-6, 0, 0))
    m.box((0, 0.8, 0.12), (0.47, 0.1, 0.1), "fabric_blue", bevel=0.04, seg=3, rot=(-6, 0, 0))     # подол
    for x, rz in ((0.2, 6), (-0.2, -6)):
        m.box((x, 1.2, 0.12), (0.09, 0.6, 0.09), "fabric_blue", bevel=0.035, seg=3, rot=(-4, 0, rz))
        m.cyl((x * 1.05, 0.9, 0.125), 0.045, 0.04, "fabric_blue", seg=10, rot=(-4, 0, rz))       # манжета
    m.box((0, 1.6, 0.06), (0.16, 0.07, 0.08), "fabric_blue", bevel=0.025, seg=3)        # воротник
    for x, rz in ((-0.06, 18), (0.06, -18)):                                            # лацканы
        m.box((x, 1.42, 0.155), (0.07, 0.22, 0.012), "fabric_blue", bevel=0.006, rot=(-6, 0, rz))
    for y in (1.3, 1.15, 1.0):
        m.cyl((0.03, y, 0.15 + (1.3 - y) * 0.1), 0.012, 0.008, "black", seg=10, rot=(84, 0, 0))
    for x in (-0.13, 0.13):                                                             # карманы
        m.box((x, 0.98, 0.165), (0.12, 0.012, 0.02), "fabric_blue", bevel=0.004, rot=(-6, 0, 0))
    # Шарф на крючке и шляпа на верхушке.
    m.box((-0.1, 1.45, -0.07), (0.08, 0.5, 0.02), "fabric_red", bevel=0.01, rot=(8, -40, 4))
    m.cyl((0, 1.846, 0), 0.13, 0.012, "coat_dark", seg=20, bevel=0.004)
    m.cyl((0, 1.896, 0), 0.08, 0.1, "coat_dark", seg=20, radius_top=0.075, bevel=0.01)
    m.cyl((0, 1.861, 0), 0.082, 0.02, "black", seg=20)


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
        m.box((x, y + 0.004, 0.0), (0.095, 0.012, 0.225), "rubber" if mat != "teddy" else "white", bevel=0.004)   # подошва
        for k in range(3):                                                   # шнурки
            m.box((x, y + 0.063, 0.02 + k * 0.03), (0.06, 0.004, 0.006), "white" if mat == "black" else "black",
                  bevel=0.0)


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
    for i, x in enumerate((-0.45, 0.45)):                                                   # сиденья
        m.pillow((x, 0.39, -0.06), (0.88, 0.16, 0.68), "fabric_red", puff=0.35, seed=10 + i)
        m.pillow((x, 0.62, D / 2 - 0.24), (0.86, 0.44, 0.18), "fabric_red", puff=0.45, rot=(-12, 0, 0), seed=12 + i)
        for bx in (-0.22, 0.22):                                                            # утяжка: пуговицы
            for by in (0.52, 0.7):
                m.ellipsoid((x + bx, by, D / 2 - 0.15 - (by - 0.52) * 0.2), (0.012, 0.012, 0.008), "fabric_red",
                            seg=8, rot=(-12, 0, 0))
    m.pillow((-0.78, 0.58, -0.02), (0.36, 0.34, 0.13), "fabric_blue", puff=0.8, rot=(-22, 15, 8), seed=14)
    m.pillow((0.82, 0.56, 0.0), (0.32, 0.3, 0.12), "upholstery", puff=0.8, rot=(-18, -20, -6), seed=15)
    for x in (-W / 2 + 0.1, W / 2 - 0.1):                                                   # кант подлокотников
        m.cyl((x, 0.63, 0), 0.008, D - 0.02, "fabric_red", seg=8, rot=(90, 0, 0))
    m.box((0, 0.09, -D / 2 + 0.03), (W - 0.06, 0.02, 0.02), "fabric_red", bevel=0.008)   # юбка-кант снизу
    m.drape((W / 2 - 0.1, 0.635, 0.05), (0.2, 0.5), "upholstery", drop=(0.25, 0.3, 0.05, 0.05), thick=0.012,
            wrinkle=0.015, seed=21, round_r=0.05)                                       # плед на подлокотнике
    for x in (-0.45, 0.45):                                                             # шов на подушках сидений
        m.box((x, 0.47, -0.4), (0.84, 0.008, 0.008), "fabric_red", bevel=0.003)


@model
def coffee_table(m: Model):
    """Журнальный стол: столешница 1.2 x 0.7 на высоте 0.42-0.445, царга с профилем, нижняя полка
    с журналами, следы от кружек и потёртости на кромке."""
    m.box((0, 0.4225, 0), (1.2, 0.045, 0.7), "wood_light", bevel=0.014, seg=3)
    m.box((0, 0.397, 0), (1.16, 0.01, 0.66), "wood_light", bevel=0.003)                 # профиль кромки
    m.box((0, 0.37, 0), (1.08, 0.05, 0.58), "wood_dark", bevel=0.004)
    for z in (-0.29, 0.29):                                                             # филёнка царги
        m.box((0, 0.37, z), (0.9, 0.026, 0.004), "wood_light", bevel=0.002)
    m.tapered_legs([-0.52, 0.52], [-0.28, 0.28], 0.35, "wood_dark", r_top=0.024, r_bottom=0.016)
    for x in (-0.52, 0.52):
        for z in (-0.28, 0.28):
            m.cyl((x, 0.005, z), 0.02, 0.01, "brass", seg=12)                           # наконечники
    m.box((0, 0.1, 0), (1.04, 0.02, 0.52), "wood_dark", bevel=0.005)
    m.box((-0.25, 0.135, 0.05), (0.3, 0.05, 0.22), "book_green", bevel=0.004, rot=(0, 8, 0))   # журналы
    m.box((-0.22, 0.17, 0.04), (0.28, 0.02, 0.2), "paper", bevel=0.003, rot=(0, -5, 0))
    m.box((0.28, 0.118, -0.05), (0.24, 0.016, 0.3), "fabric_red", bevel=0.003, rot=(0, -12, 0))   # книга
    for x, z in ((0.32, 0.12), (-0.4, -0.2)):                                           # следы от кружек
        m.cyl((x, 0.4456, z), 0.042, 0.0006, "wood_dark", seg=20)
        m.cyl((x, 0.4458, z), 0.036, 0.0006, "wood_light", seg=20)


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
    m.box((0.037, 0.705, 0), (0.004, 0.025, 0.3), "rack_black", bevel=0.0)          # нижняя рамка с логотипом
    m.box((0.039, 0.705, 0), (0.002, 0.008, 0.05), "chrome", bevel=0.0)
    m.cyl((0.038, 0.705, 0.42), 0.005, 0.003, "led_red", seg=8, rot=(0, 0, 90))      # индикатор
    for k in range(12):                                                             # вентиляция сзади
        m.box((-0.036, 1.1, -0.3 + k * 0.055), (0.002, 0.2, 0.012), "rack_black", bevel=0.0)
    _tube(m, (-0.03, 0.75, 0.3), (-0.2, 0.52, 0.5), 0.005, "black", seg=5)         # кабель
    _tube(m, (-0.2, 0.52, 0.5), (-0.24, 0.0, 0.62), 0.005, "black", seg=5)
    m.box((0.18, 0.52, 0.55), (0.05, 0.02, 0.16), "black", bevel=0.006, rot=(0, 20, 0))   # пульт
    for k in range(4):
        m.cyl((0.18, 0.531, 0.5 + k * 0.03), 0.006, 0.004, "rack_black" if k else "led_red", seg=8)
    for k in range(3):                                                              # стопка кассет
        m.box((0.0, 0.52 + k * 0.025, -0.6), (0.11, 0.022, 0.19), "black" if k % 2 else "book_beige", bevel=0.003)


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
                zc = -0.03 + rnd.uniform(-0.01, 0.01)
                m.box((x + t / 2, y + 0.011 + h / 2, zc), (t, h, d), rnd.choice(mats), bevel=0.003)
                zf = zc - d / 2 - 0.0008
                if rnd.random() < 0.6:                                           # полосы на корешке
                    for yy in (y + 0.011 + h * 0.15, y + 0.011 + h * 0.85):
                        m.box((x + t / 2, yy, zf), (t * 0.9, 0.006, 0.001), "brass", bevel=0.0)
                m.box((x + t / 2, y + 0.011 + h * 0.55, zf), (t * 0.5, h * 0.35, 0.001), "paper", bevel=0.0)
                x += t + 0.002
    # Рамка с фотографией и ваза на третьей полке.
    m.box((W / 2 - 0.13, 0.92 + 0.011 + 0.1, 0.0), (0.15, 0.2, 0.02), "wood_light", bevel=0.004, rot=(8, 0, 0))
    m.box((W / 2 - 0.13, 0.92 + 0.011 + 0.1, -0.012), (0.11, 0.15, 0.004), "paper", bevel=0.0, rot=(8, 0, 0))
    m.box((W / 2 - 0.13, 0.92 + 0.011 + 0.08, 0.02), (0.02, 0.16, 0.04), "wood_light", bevel=0.003, rot=(-20, 0, 0))   # подпорка рамки
    m.box((0, H + 0.001, 0), (W - 0.1, 0.001, D - 0.08), "book_beige", bevel=0.0)         # пыль сверху
    m.box((0.2, H + 0.06, 0.0), (0.3, 0.12, 0.25), "book_beige", bevel=0.01)             # коробка на шкафу
    m.box((0.2, H + 0.121, 0.0), (0.31, 0.004, 0.26), "book_beige", bevel=0.002)
    for x in (-W / 2 + 0.015, W / 2 - 0.015):                                             # полкодержатели
        for y in shelves[1:]:
            for z in (-0.12, 0.12):
                m.cyl((x - 0.016 * (1 if x > 0 else -1), y - 0.014, z), 0.004, 0.01, "brass", seg=6, rot=(0, 0, 90))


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
        m.cyl((-0.293, 0.42, z - 0.17 * (1 if z > 0 else -1)), 0.006, 0.004, "brass", seg=10, rot=(0, 0, 90))   # скважина
    m.box((-0.283, 0.12 + 0.005, 0), (0.02, 0.03, 0.96), "wood_dark", bevel=0.004)   # цокольная планка
    m.box((-0.2999, 0.37, 0.0), (0.002, 0.44, 0.03), "black", bevel=0.0)            # щель между дверцами
    for x, z, a in ((-0.2, 0.3, 15), (0.1, -0.25, -30)):                              # потёртости на столешнице
        m.box((x, 0.8003, z), (0.12, 0.0006, 0.004), "wood_light", bevel=0.0, rot=(0, a, 0))


@model
def radio(m: Model):
    """Старое ламповое радио 0.3 (X) x 0.24 x 0.5 (Z), динамик на -X: корпус со скруглением,
    тканевая решётка с деревянными планками, стеклянная шкала с частотами и стрелкой, ручки с насечкой,
    кнопки-клавиши, задняя стенка с отверстиями, провод."""
    m.floor_shadow = True
    m.box((0, 0.125, 0), (0.3, 0.23, 0.5), "wood_light", bevel=0.035, seg=4)
    m.box((-0.001, 0.125, 0), (0.29, 0.2, 0.5), "wood_dark", bevel=0.01)              # тёмный кант
    m.box((-0.148, 0.14, -0.09), (0.008, 0.15, 0.26), "linen", bevel=0.004)           # ткань динамика
    for i in range(7):
        m.box((-0.155, 0.072 + i * 0.023, -0.09), (0.008, 0.008, 0.26), "wood_light", bevel=0.002)
    m.box((-0.151, 0.175, 0.14), (0.006, 0.07, 0.16), "paper", bevel=0.002)          # шкала
    for k in range(9):
        m.box((-0.1545, 0.18 + (k % 2) * 0.008, 0.075 + k * 0.016), (0.001, 0.012, 0.002), "black", bevel=0.0)
    m.box((-0.155, 0.175, 0.12), (0.002, 0.06, 0.003), "fabric_red", bevel=0.0)      # стрелка
    m.box((-0.156, 0.175, 0.14), (0.002, 0.076, 0.168), "glass", bevel=0.002)
    for z in (0.09, 0.19):                                                            # ручки
        m.cyl((-0.16, 0.085, z), 0.022, 0.03, "black", seg=16, rot=(0, 0, 90), bevel=0.005)
        m.cyl((-0.177, 0.085, z), 0.012, 0.006, "brass", seg=12, rot=(0, 0, 90))
    for k in range(4):                                                                # клавиши
        m.box((0.0, 0.245, 0.05 + k * 0.035), (0.05, 0.016, 0.028), "ceramic", bevel=0.004)
    for y in (0.08, 0.13, 0.18):                                                      # задняя стенка
        for z in (-0.15, -0.05, 0.05, 0.15):
            m.cyl((0.151, y, z), 0.008, 0.004, "black", seg=8, rot=(0, 0, 90))
    m.cyl((0.08, 0.26, 0.18), 0.004, 0.3, "metal", seg=6, rot=(0, 0, -30))           # антенна
    m.cyl((0.155, 0.04, -0.2), 0.004, 0.2, "black", seg=6, rot=(90, 0, 60))          # провод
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
    m.box((-0.06, 1.388, 0.85), (0.08, 0.004, 0.3), "screen_glow", bevel=0.0)          # лампа вытяжки
    for k in range(6):                                                                # швы плитки фартука
        m.box((0.279, 0.98 + k * 0.09, 0), (0.002, 0.004, L - 0.02), "white", bevel=0.0)
    for k in range(int(L / 0.15)):
        m.box((0.279, 1.21, -L / 2 + 0.15 * (k + 0.5)), (0.002, 0.54, 0.004), "white", bevel=0.0)
    for dz in (-0.05, 0.05):                                                          # ручки смесителя
        m.cyl((0.2, 1.03, -0.75 + dz * 2), 0.018, 0.04, "chrome", seg=10)
        m.box((0.2, 1.06, -0.75 + dz * 2), (0.05, 0.01, 0.01), "chrome", bevel=0.003)
    m.cyl((-0.02, 0.812, -0.75), 0.025, 0.004, "metal", seg=12)                       # слив мойки
    for k in range(4):                                                                # метки на ручках плиты
        m.box((-0.297, 0.835, 0.68 + k * 0.11), (0.002, 0.012, 0.003), "white", bevel=0.0)
    m.drape((-0.31, 0.676, 0.72), (0.03, 0.2), "fabric_blue", drop=(0.2, 0.03, 0.0, 0.0), thick=0.008, seed=4)   # полотенце на ручке духовки
    for k in range(int(L / 0.2)):                                                     # вентиляция цоколя
        m.box((-0.251, 0.05, -L / 2 + 0.2 * (k + 0.5)), (0.002, 0.03, 0.12), "rack_black", bevel=0.0)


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
    for y0, y1 in ((1.07, 1.77), (0.06, 1.14)):                              # уплотнители дверей
        m.box((-0.297, (y0 + y1) / 2, 0.31), (0.006, y1 - y0 - 0.02, 0.012), "rubber", bevel=0.0)
        m.box((-0.297, (y0 + y1) / 2, -0.31), (0.006, y1 - y0 - 0.02, 0.012), "rubber", bevel=0.0)
    m.box((-0.328, 1.08, 0), (0.006, 0.012, 0.62), "rubber", bevel=0.0)        # щель между дверями
    m.box((-0.328, 0.75, 0.0), (0.003, 0.2, 0.16), "paper", bevel=0.0, rot=(3, 0, 0))   # детский рисунок
    m.box((-0.33, 0.75, 0.0), (0.004, 0.18, 0.02), "toy_yellow", bevel=0.0, rot=(3, 0, 0))
    m.box((-0.33, 0.78, 0.04), (0.004, 0.02, 0.05), "toy_blue", bevel=0.0)
    for y, z, mat in ((0.86, 0.0, "toy_blue"), (1.45, 0.15, "toy_yellow"), (1.5, -0.18, "book_green")):   # магниты
        m.cyl((-0.335, y, z), 0.016, 0.01, mat, seg=12, rot=(0, 0, 90))
    m.box((0.02, 1.79, 0), (0.55, 0.01, 0.5), "black", bevel=0.0)              # решётка сверху
    for x in (-0.2, 0.2):                                                    # ножки
        for z in (-0.25, 0.25):
            m.cyl((x, 0.01, z), 0.02, 0.02, "black", seg=8)


@model
def kitchen_table(m: Model):
    """Кухонный стол: столешница 1.2 x 0.9 на 0.72-0.76."""
    m.box((0, 0.74, 0), (1.2, 0.04, 0.9), "wood_light", bevel=0.012)
    m.box((0, 0.67, -0.4), (1.04, 0.09, 0.025), "wood_dark", bevel=0.004)
    m.box((0, 0.67, 0.4), (1.04, 0.09, 0.025), "wood_dark", bevel=0.004)
    m.box((-0.535, 0.67, 0), (0.025, 0.09, 0.76), "wood_dark", bevel=0.004)
    m.box((0.535, 0.67, 0), (0.025, 0.09, 0.76), "wood_dark", bevel=0.004)
    m.tapered_legs([-0.53, 0.53], [-0.39, 0.39], 0.72, "wood_dark", r_top=0.028, r_bottom=0.018)
    for x in (-0.5, 0.5):                                                    # уголки-стяжки
        for z in (-0.37, 0.37):
            m.box((x, 0.67, z), (0.08, 0.06, 0.02), "wood_dark", bevel=0.004, rot=(0, 45 if x * z > 0 else -45, 0))
    for x in (-0.53, 0.53):
        for z in (-0.39, 0.39):
            m.cyl((x, 0.004, z), 0.02, 0.008, "rubber", seg=8)
    m.box((0.0, 0.625, 0.4), (0.3, 0.02, 0.012), "wood_light", bevel=0.003)    # ящик для приборов
    m.box((0.0, 0.625, 0.408), (0.08, 0.012, 0.01), "chrome", bevel=0.003)
    for x, z, a, L in ((-0.3, 0.2, 20, 0.15), (0.35, -0.2, -10, 0.1), (0.1, 0.05, 70, 0.08)):   # потёртости
        m.box((x, 0.7603, z), (L, 0.0006, 0.004), "wood_dark", bevel=0.0, rot=(0, a, 0))


@model
def wall_shelf(m: Model):
    """Полка 0.8 x 0.04 x 0.3 на кованых кронштейнах (центр полки — в начале координат), на ней книги,
    баночка и фото в рамке."""
    m.floor_shadow = False
    m.box((0, 0, 0), (0.8, 0.035, 0.3), "wood_dark", bevel=0.008, seg=3)
    m.box((0, 0.0, 0.145), (0.8, 0.02, 0.012), "wood_dark", bevel=0.004)             # кромка
    for x in (-0.28, 0.28):
        m.box((x, -0.08, 0.135), (0.018, 0.14, 0.012), "metal", bevel=0.003)
        m.box((x, -0.024, 0.03), (0.018, 0.012, 0.21), "metal", bevel=0.003)
        m.box((x, -0.06, 0.07), (0.014, 0.012, 0.15), "metal", bevel=0.003, rot=(-45, 0, 0))
        for y in (-0.03, -0.12):
            m.cyl((x, y, 0.142), 0.006, 0.004, "brass", seg=8, rot=(90, 0, 0))    # шурупы
    books = (("fabric_red", 0.2, 0.025), ("fabric_blue", 0.23, 0.03), ("leather", 0.19, 0.028),
             ("linen", 0.21, 0.022), ("fabric_blue", 0.18, 0.035))
    x = -0.36
    for k, (mat, h, t) in enumerate(books):
        m.box((x + t / 2, 0.018 + h / 2, -0.02), (t, h, 0.15), mat, bevel=0.003, rot=(0, 0, 0 if k < 4 else -14))
        x += t + 0.003
    m.cyl((0.19, 0.068, -0.03), 0.035, 0.1, "glass", seg=14)                          # банка
    m.cyl((0.19, 0.122, -0.03), 0.037, 0.012, "metal", seg=14)
    m.box((0.32, 0.1, -0.06), (0.13, 0.17, 0.014), "wood_light", bevel=0.004, rot=(-10, 0, 0))  # рамка
    m.box((0.32, 0.1, -0.069), (0.1, 0.13, 0.002), "photo", bevel=0.0, rot=(-10, 0, 0))


@model
def piggy_bank(m: Model):
    """Копилка-свинка: тело 0.2 x 0.15 x 0.12, пятачок на +X. Керамика с нарисованными щёчками и
    цветочком на боку, пробка снизу, хвостик-завиток, сколы глазури."""
    m.floor_shadow = True
    m.ellipsoid((0, 0.08, 0), (0.1, 0.07, 0.065), "piggy", seg=24)
    m.ellipsoid((0.07, 0.092, 0), (0.045, 0.045, 0.045), "piggy", seg=16)              # голова
    m.cyl((0.108, 0.088, 0), 0.026, 0.026, "piggy", seg=16, rot=(0, 0, 90), bevel=0.007)
    for z in (-0.008, 0.008):
        m.cyl((0.122, 0.088, z), 0.0055, 0.004, "black", seg=10, rot=(0, 0, 90))
    for z in (-0.03, 0.03):
        m.box((0.06, 0.142, z), (0.03, 0.036, 0.007), "piggy", bevel=0.003, rot=(z * 300, 0, -25))   # уши
        m.ellipsoid((0.096, 0.108, z * 0.85), (0.0065, 0.0065, 0.004), "black", seg=10)            # глаза
        m.ellipsoid((0.099, 0.11, z * 0.85), (0.002, 0.002, 0.002), "ceramic", seg=6)             # блик
        m.ellipsoid((0.096, 0.082, z * 1.35), (0.012, 0.008, 0.002), "fabric_pink", seg=10)      # щёчки
    for x in (-0.05, 0.05):
        for z in (-0.035, 0.035):
            m.cyl((x, 0.018, z), 0.016, 0.036, "piggy", seg=12, bevel=0.004)
            m.cyl((x, 0.002, z), 0.0165, 0.004, "wood_dark", seg=12)                     # копытца
    for k in range(5):                                                                # цветок на боку
        a = k / 5 * math.tau
        m.ellipsoid((-0.02 + math.cos(a) * 0.012, 0.09 + math.sin(a) * 0.012, 0.064), (0.008, 0.008, 0.002),
                    "toy_yellow", seg=8)
    m.ellipsoid((-0.02, 0.09, 0.0655), (0.005, 0.005, 0.002), "fabric_red", seg=8)
    m.box((-0.01, 0.151, 0), (0.05, 0.004, 0.007), "black", bevel=0.0)                 # щель
    m.cyl((0, 0.012, 0), 0.018, 0.006, "black", seg=12)                                # пробка
    pts = [(-0.1 - 0.012 * math.sin(t), 0.1 + 0.012 * math.cos(t), 0.004 * t) for t in [k * 0.9 for k in range(8)]]
    for a, b in zip(pts, pts[1:]):                                                    # хвостик-завиток
        m.cyl(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), 0.004, 0.012, "piggy", seg=6,
              rot=(0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90))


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
    m.cyl((-0.82, 0.145, 0), 0.03, 0.004, "chrome", seg=14)                    # слив
    m.cyl((-0.82, 0.148, 0), 0.02, 0.002, "black", seg=10)
    m.cyl((-0.915, 0.46, 0), 0.035, 0.008, "chrome", seg=14, rot=(0, 0, 90))   # перелив
    _tube(m, (-0.82, 0.145, 0), (-0.82, 0.02, 0.05), 0.02, "chrome", seg=8)     # сифон
    m.box((0.4, 0.57, 0.36), (0.16, 0.02, 0.09), "ceramic", bevel=0.01)        # мыльница на бортике
    m.ellipsoid((0.4, 0.595, 0.36), (0.045, 0.018, 0.03), "fabric_pink", seg=10)   # мыло
    m.cyl((0.75, 0.6, 0.35), 0.03, 0.1, "toy_blue", seg=12)                    # флакон шампуня
    m.cyl((0.75, 0.66, 0.35), 0.012, 0.02, "toy_yellow", seg=8)



@model
def sink_pedestal(m: Model):
    """Раковина на тумбе-ножке: 0.45 (X) x 0.55 (Z), чаша на высоте ~0.8, стена на +X.
    Чаша со сливом и переливом, смеситель с двумя вентилями-«крестиками», сифон за ножкой, подводка."""
    m.basin((0, 0.8, 0), (0.45, 0.15, 0.55), "ceramic", wall=0.04, depth=0.11, bevel=0.03)
    m.box((0.02, 0.88, 0), (0.44, 0.012, 0.56), "ceramic", bevel=0.006)              # закруглённый борт
    m.cyl((0.0, 0.742, 0), 0.02, 0.006, "chrome", seg=14)                            # слив
    m.cyl((0.0, 0.744, 0), 0.012, 0.004, "black", seg=10)
    m.box((0.15, 0.83, 0), (0.004, 0.01, 0.04), "black", bevel=0.0)                  # перелив
    m.cyl((0.1, 0.38, 0), 0.075, 0.74, "ceramic", seg=20, radius_top=0.055, bevel=0.01)
    m.cyl((0.1, 0.02, 0), 0.1, 0.04, "ceramic", seg=20, radius_top=0.08, bevel=0.01)  # основание
    m.cyl((0.2, 0.925, 0), 0.018, 0.09, "chrome", seg=14)                            # смеситель
    m.cyl((0.13, 0.965, 0), 0.011, 0.15, "chrome", seg=12, rot=(0, 0, 90))           # излив
    m.cyl((0.065, 0.955, 0), 0.013, 0.02, "chrome", seg=12)
    for z in (-0.09, 0.09):                                                           # вентили
        m.cyl((0.2, 0.9, z), 0.016, 0.045, "chrome", seg=12)
        for a in (0, 90):
            m.box((0.2, 0.93, z), (0.05, 0.012, 0.012), "chrome", bevel=0.005, rot=(0, a, 0))
        m.cyl((0.2, 0.937, z), 0.007, 0.004, "fabric_red" if z < 0 else "fabric_blue", seg=10)
    m.cyl((0.19, 0.58, 0), 0.02, 0.2, "chrome", seg=12)                              # сифон
    m.cyl((0.2, 0.47, 0), 0.03, 0.06, "chrome", seg=14)
    m.cyl((0.215, 0.47, 0), 0.016, 0.03, "chrome", seg=10, rot=(0, 0, 90))
    for z in (-0.1, 0.1):                                                             # подводка
        m.cyl((0.205, 0.62, z), 0.006, 0.38, "chrome", seg=8)
        m.cyl((0.218, 0.44, z), 0.018, 0.02, "chrome", seg=10, rot=(0, 0, 90))


@model
def toilet(m: Model):
    """Унитаз: бачок у стены (-X), чаша на +X, след 0.4 x 0.6 по старой коллизии.
    Ножка с «талией», овальная чаша, сиденье и откинутая к бачку крышка на петлях, кнопка слива, подводка."""
    m.cyl((0.05, 0.2, 0), 0.12, 0.38, "ceramic", seg=22, radius_top=0.165, bevel=0.01)
    m.cyl((0.05, 0.02, 0), 0.15, 0.04, "ceramic", seg=22, radius_top=0.13, bevel=0.01)
    m.basin((0.07, 0.37, 0), (0.42, 0.07, 0.36), "ceramic", wall=0.03, depth=0.06, bevel=0.025)
    m.box((0.08, 0.412, 0), (0.42, 0.022, 0.36), "white", bevel=0.01)                 # сиденье
    m.box((0.1, 0.413, 0), (0.28, 0.024, 0.2), "ceramic", bevel=0.02)                 # отверстие сиденья
    for z in (-0.13, 0.13):                                                           # петли
        m.cyl((-0.11, 0.43, z), 0.012, 0.03, "chrome", seg=10, rot=(90, 0, 0))
    m.box((-0.1, 0.6, 0), (0.025, 0.36, 0.36), "white", bevel=0.012, rot=(0, 0, -8))  # поднятая крышка
    m.box((-0.15, 0.62, 0), (0.15, 0.34, 0.46), "ceramic", bevel=0.035, seg=4)        # бачок
    m.box((-0.15, 0.8, 0), (0.17, 0.028, 0.48), "ceramic", bevel=0.012)
    m.cyl((-0.15, 0.818, 0), 0.028, 0.008, "chrome", seg=16)                          # кнопка
    m.cyl((-0.15, 0.823, 0), 0.018, 0.004, "white", seg=12)
    m.cyl((-0.2, 0.42, 0.18), 0.007, 0.32, "chrome", seg=8)                           # подводка воды
    m.cyl((-0.215, 0.27, 0.18), 0.02, 0.025, "chrome", seg=10, rot=(0, 0, 90))


@model
def mirror(m: Model):
    """Зеркало 0.03 (X) x 0.6 x 0.5 на стене, лицом на -X, с полочкой: профильная рама со скосом,
    потемневшая амальгама по краям, стеклянная полочка на хромированных держателях, стакан и щётка."""
    m.floor_shadow = False
    m.box((0.008, 0, 0), (0.02, 0.64, 0.54), "wood_light", bevel=0.006)              # основание рамы
    for y in (-0.3, 0.3):                                                             # профиль рамы
        m.box((-0.004, y, 0), (0.014, 0.04, 0.54), "wood_light", bevel=0.006, seg=3)
    for z in (-0.25, 0.25):
        m.box((-0.004, 0, z), (0.014, 0.6, 0.04), "wood_light", bevel=0.006, seg=3)
    m.box((-0.002, 0, 0), (0.004, 0.56, 0.46), "mirror", bevel=0.0)
    for y in (-0.275, 0.275):                                                         # потемнение по краям
        m.box((-0.0045, y, 0), (0.001, 0.012, 0.44), "black", bevel=0.0)
    for z, sz in ((-0.225, 0.08), (0.2, 0.05), (0.226, 0.12)):
        m.box((-0.0045, -0.24 + sz / 2, z), (0.001, sz, 0.01), "black", bevel=0.0)
    m.box((-0.045, -0.34, 0), (0.09, 0.008, 0.46), "glass", bevel=0.003)             # стеклянная полочка
    for z in (-0.21, 0.21):
        m.box((-0.004, -0.34, z), (0.012, 0.03, 0.02), "chrome", bevel=0.004)
        m.cyl((-0.045, -0.34, z), 0.007, 0.024, "chrome", seg=10, rot=(90, 0, 0))
    m.cyl((-0.05, -0.29, 0.1), 0.03, 0.09, "glass", seg=16, radius_top=0.034)        # стакан
    m.cyl((-0.055, -0.24, 0.11), 0.005, 0.16, "fabric_blue", seg=8, rot=(12, 0, 8))  # щётка
    m.box((-0.045, -0.329, -0.12), (0.05, 0.014, 0.08), "ceramic", bevel=0.005)      # мыльница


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
    m.cushion((0, 0.33, 0.02), (W - 0.1, 0.14, L - 0.14), "linen", soft=0.25)
    m.pillow((0, 0.44, -0.7), (0.62, 0.13, 0.36), "linen", rot=(-6, 3, 0), seed=7)
    m.drape((0, 0.428, 0.18), (W - 0.1, 1.4), "fabric_pink", drop=(0.2, 0.2, 0.0, 0.04), thick=0.022,
            wrinkle=0.01, seed=8, round_r=0.05)
    # Плюшевый заяц на подушке.
    m.ellipsoid((0.25, 0.56, -0.68), (0.07, 0.09, 0.06), "linen", seg=16)
    m.ellipsoid((0.25, 0.68, -0.68), (0.055, 0.055, 0.05), "linen", seg=16)
    for dx in (-0.022, 0.022):
        m.ellipsoid((0.25 + dx, 0.77, -0.69), (0.016, 0.055, 0.011), "linen", seg=10, rot=(0, 0, dx * 300))
        m.ellipsoid((0.25 + dx, 0.77, -0.682), (0.009, 0.04, 0.005), "fabric_pink", seg=10, rot=(0, 0, dx * 300))
        m.ellipsoid((0.25 + dx, 0.69, -0.635), (0.007, 0.007, 0.005), "black", seg=8)
        m.ellipsoid((0.25 + dx * 2.6, 0.56, -0.66), (0.022, 0.05, 0.022), "linen", seg=10, rot=(0, 0, dx * 600))
    m.ellipsoid((0.25, 0.675, -0.632), (0.008, 0.006, 0.005), "fabric_pink", seg=8)
    for x, y in ((-0.35, 0.72), (-0.28, 0.55), (0.32, 0.7), (0.4, 0.5)):               # звёзды-наклейки на изголовье
        m.cyl((x, y, -L / 2 + 0.062), 0.025, 0.001, "toy_yellow", seg=5, rot=(90, 0, 0))
    for k in range(9):                                                                  # гирлянда над изголовьем
        t = k / 8
        x = -W / 2 + 0.04 + t * (W - 0.08)
        y = 0.86 - 0.08 * math.sin(t * math.pi)
        m.ellipsoid((x, y, -L / 2 + 0.03), (0.012, 0.018, 0.012), ("toy_yellow", "fabric_pink", "toy_blue")[k % 3], seg=8)
        if k:
            _tube(m, (x - (W - 0.08) / 8, 0.86 - 0.08 * math.sin((k - 1) / 8 * math.pi) + 0.015, -L / 2 + 0.03),
                  (x, y + 0.015, -L / 2 + 0.03), 0.002, "black", seg=4)
    m.box((-0.2, 0.445, 0.5), (0.2, 0.02, 0.25), "toy_blue", bevel=0.006, rot=(0, -12, 3))   # книжка со сказками
    m.box((-0.2, 0.443, 0.5), (0.19, 0.016, 0.24), "paper", bevel=0.002, rot=(0, -12, 3))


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
    for k, mat in enumerate(("fabric_red", "toy_blue", "book_green", "toy_yellow")):       # восковые мелки
        m.cyl((0.1 + k * 0.025, 0.628, -0.47), 0.007, 0.07, mat, seg=6, rot=(90, 10 * k, 0))
    m.box((0.305, 0.3, 0.55), (0.004, 0.06, 0.06), "toy_yellow", bevel=0.0, rot=(0, 0, 10))  # наклейка на ножке


@model
def toys(m: Model):
    """Игрушки на полу: кубики, мяч, плюшевый медведь (координаты как в старой сцене)."""
    for i, (x, y, z, a, mat) in enumerate([(0.0, 0.07, 0.0, 10, "toy_blue"), (0.05, 0.21, 0.02, 35, "toy_yellow"),
                                           (0.13, 0.07, -0.08, -15, "fabric_red"), (-0.08, 0.07, 0.12, 50, "toy_yellow")]):
        m.box((x, y, z), (0.14, 0.14, 0.14), mat, bevel=0.015, rot=(0, a, 0))
    m.ellipsoid((0.35, 0.1, 0.05), (0.1, 0.1, 0.1), "toy_blue", seg=20)
    m.torus((0.35, 0.1, 0.05), 0.1, 0.012, "toy_yellow", seg=24)                       # полоса на мяче
    m.torus((0.35, 0.1, 0.05), 0.1, 0.012, "fabric_red", seg=24, rot=(90, 0, 0))
    # Буквы на гранях кубиков (выпуклые полоски).
    for x, y, z, a in ((0.0, 0.07, 0.0, 10), (0.13, 0.07, -0.08, -15), (-0.08, 0.07, 0.12, 50)):
        r = math.radians(a)
        m.box((x + math.sin(r) * 0.071, y, z + math.cos(r) * 0.071), (0.06, 0.08, 0.004), "ceramic", bevel=0.002,
              rot=(0, a, 0))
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
        m.ellipsoid((T[0] + dx, 0.04, 0.06), (0.035, 0.035, 0.06), "teddy", seg=12)
        m.ellipsoid((T[0] + dx, 0.04, 0.118), (0.025, 0.027, 0.004), "book_beige", seg=10)        # подушечки лап
        m.ellipsoid((T[0] + dx, 0.33, 0.012), (0.017, 0.017, 0.006), "book_beige", seg=8)         # внутри ушей
    m.ellipsoid((T[0], 0.12, 0.072), (0.055, 0.06, 0.012), "book_beige", seg=12)             # животик
    m.box((T[0], 0.205, 0.07), (0.02, 0.04, 0.004), "fabric_red", bevel=0.002, rot=(0, 0, 45))   # бант
    m.box((T[0], 0.205, 0.07), (0.02, 0.04, 0.004), "fabric_red", bevel=0.002, rot=(0, 0, -45))
    m.ellipsoid((T[0], 0.205, 0.073), (0.008, 0.008, 0.005), "fabric_red", seg=8)
    m.box((T[0] + 0.03, 0.08, 0.075), (0.002, 0.03, 0.002), "black", bevel=0.0, rot=(0, 0, 20))  # шов


# ================================================================================================
# Интерактивные сцены (door.tscn, wardrobe.tscn)
# ================================================================================================
@model
def door_panel(m: Model):
    """Полотно двери: 0.06 (X) x 2.1 x 0.96 (Z), петли в z = 0, ручки с обеих сторон у z = 0.85."""
    m.floor_shadow = False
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
        m.cyl((0, y, 0.0), 0.012, 0.1, "brass", seg=12)
        m.ellipsoid((0, y + 0.055, 0.0), (0.012, 0.01, 0.012), "brass", seg=10)
        for side in (-1, 1):
            m.box((side * 0.021, y, 0.03), (0.003, 0.09, 0.04), "brass", bevel=0.001)
            for dy in (-0.03, 0.03):
                m.screw((side * 0.023, y + dy, 0.035), axis="x", mat="brass", r=0.004)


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
        for y in (0.35, 1.7):
            m.cyl((side * (W / 2 - 0.02), y, D / 2 + 0.002), 0.008, 0.06, "metal", seg=8)
    m.box((-0.25, 1.05, D / 2 + 0.002), (0.2, 0.26, 0.002), "paper", bevel=0.0, rot=(0, 0, 4))   # рисунок на дверце
    m.box((-0.25, 1.1, D / 2 + 0.0035), (0.1, 0.1, 0.001), "toy_yellow", bevel=0.0, rot=(0, 0, 4))
    m.box((-0.25, 0.97, D / 2 + 0.0035), (0.16, 0.025, 0.001), "book_green", bevel=0.0, rot=(0, 0, 4))
    for dx in (-0.08, 0.08):                                                   # скотч
        m.box((-0.25 + dx, 1.18, D / 2 + 0.004), (0.04, 0.012, 0.001), "book_beige", bevel=0.0, rot=(0, 0, 20 * dx / 0.08))
    for x, y, mat2 in ((0.18, 0.55, "fabric_red"), (0.3, 0.7, "toy_blue"), (0.12, 0.8, "toy_yellow")):   # наклейки
        m.cyl((x, y, D / 2 + 0.003), 0.022, 0.001, mat2, seg=5 if mat2 == "toy_yellow" else 12, rot=(90, 0, 0))
    for k in range(5):                                                         # отметки роста на боковине
        m.box((W / 2 + 0.001, 0.9 + k * 0.08, D / 2 - 0.1), (0.002, 0.004, 0.06), "black", bevel=0.0)


# ================================================================================================
# Текстиль и отопление (обе локации)
# ================================================================================================
def _curtains(m: Model, W, mat):
    """Пара штор на карнизе: начало координат — центр окна на уровне пола у стены, шторы на +Z."""
    m.floor_shadow = False
    rod_w = W + 0.7
    m.cyl((0, 2.32, 0.11), 0.013, rod_w, "brass", seg=12, rot=(0, 0, 90))
    for sx in (-1, 1):
        m.ellipsoid((sx * rod_w / 2, 2.32, 0.11), (0.024, 0.024, 0.024), "brass", seg=12)
        m.box((sx * (rod_w / 2 - 0.08), 2.32, 0.055), (0.012, 0.012, 0.11), "brass", bevel=0.003)
        m.cyl((sx * (rod_w / 2 - 0.08), 2.32, 0.004), 0.02, 0.008, "brass", seg=12, rot=(90, 0, 0))
        cx = sx * (W / 2 + 0.05)
        for k in range(7):                                                     # кольца
            m.torus((cx - 0.17 + k * 0.057, 2.32, 0.11), 0.02, 0.003, mat="brass", seg=12, seg_minor=5,
                    rot=(90, 0, 0))
        m.curtain((cx, 0.06, 0.11), 0.42, 2.24, mat, folds=6, depth=0.04, gather=0.75, seed=30 + sx)


@model
def curtains_120(m: Model):
    """Шторы для окна шириной 1.2 м."""
    _curtains(m, 1.2, "fabric_blue")


@model
def curtains_140(m: Model):
    """Шторы для окна шириной 1.4 м."""
    _curtains(m, 1.4, "fabric_blue")


@model
def curtains_kid(m: Model):
    """Шторы в комнате Лины (окно 1.2 м)."""
    _curtains(m, 1.2, "fabric_pink")


@model
def radiator(m: Model):
    """Чугунный радиатор 0.9 x 0.6 x 0.1 у стены (стена на -Z), секции и подводка."""
    n = 11
    W = 0.9
    for i in range(n):
        x = -W / 2 + W * (i + 0.5) / n
        m.box((x, 0.42, 0.05), (W / n - 0.012, 0.54, 0.085), "radiator", bevel=0.02, seg=3)
        m.box((x, 0.42, 0.05), (W / n - 0.03, 0.44, 0.1), "radiator", bevel=0.012, seg=2)
    for y in (0.17, 0.67):                                                        # коллекторы
        m.cyl((0, y, 0.05), 0.022, W, "radiator", seg=12, rot=(0, 0, 90))
    for x in (-W / 2 - 0.03, W / 2 + 0.03):                                       # пробки и трубы
        m.cyl((x, 0.17, 0.05), 0.026, 0.03, "radiator", seg=12, rot=(0, 0, 90), bevel=0.006)
    m.cyl((-W / 2 - 0.07, 0.08, 0.05), 0.012, 0.16, "radiator", seg=10)
    m.cyl((-W / 2 - 0.05, 0.17, 0.05), 0.012, 0.05, "radiator", seg=10, rot=(0, 0, 90))
    m.cyl((-W / 2 - 0.08, 0.25, 0.05), 0.02, 0.05, "brass", seg=12, rot=(90, 0, 0))   # вентиль
    for x in (-0.3, 0.3):                                                         # кронштейны
        m.box((x, 0.6, 0.01), (0.03, 0.04, 0.03), "radiator", bevel=0.004)
    m.cyl((W / 2 + 0.05, 0.67, 0.05), 0.008, 0.03, "brass", seg=8, rot=(0, 0, 90))  # кран Маевского
    m.cyl((W / 2 + 0.065, 0.67, 0.05), 0.004, 0.02, "brass", seg=6)
    m.cyl((-W / 2 - 0.07, 0.0, 0.05), 0.02, 0.01, "radiator", seg=10)                # розетка трубы у пола
    rnd = random.Random(8)
    for k in range(6):                                                           # сколы краски
        x = rnd.uniform(-W / 2 + 0.05, W / 2 - 0.05)
        m.ellipsoid((x, rnd.uniform(0.25, 0.6), 0.094), (0.008, 0.012, 0.002), "metal", seg=6)


# ================================================================================================
# Школа
# ================================================================================================
def _tube(m, a, b, r, mat, seg=12):
    """Труба между точками a и b (Godot)."""
    va, vb = Vector(a), Vector(b)
    d = vb - va
    length = d.length
    mid = (va + vb) / 2
    # Направление -> углы: сначала вокруг Z (наклон от Y), потом вокруг Y.
    yaw = math.degrees(math.atan2(d.x, d.z)) if (abs(d.x) + abs(d.z)) > 1e-6 else 0.0
    pitch = math.degrees(math.atan2(math.hypot(d.x, d.z), d.y))
    m.cyl(tuple(mid), r, length, mat, seg=seg, rot=(pitch, yaw, 0))


@model
def school_desk(m: Model):
    """Парта на двоих: столешница 1.2 x 0.5 на 0.72, полка для портфелей, трубчатая рама (передняя панель на -Z)."""
    m.box((0, 0.72, 0), (1.2, 0.03, 0.5), "wood_light", bevel=0.004)
    m.box((0, 0.7, 0), (1.2, 0.012, 0.5), "black", bevel=0.002)                      # кромка ДСП
    m.box((0, 0.6, -0.2), (1.1, 0.2, 0.018), "wood_light", bevel=0.003)               # передняя панель
    m.box((0, 0.58, -0.02), (1.06, 0.015, 0.34), "wood_light", bevel=0.002)           # полка
    m.box((0, 0.66, 0.155), (1.06, 0.012, 0.012), "metal_green", bevel=0.003)
    for x in (-0.55, 0.55):
        for z in (-0.19, 0.19):
            _tube(m, (x, 0.02, z), (x, 0.705, z * 0.85), 0.015, "metal_green")
        _tube(m, (x, 0.025, -0.23), (x, 0.025, 0.23), 0.014, "metal_green")
        _tube(m, (x, 0.68, -0.2), (x, 0.68, 0.2), 0.012, "metal_green")
        for z in (-0.23, 0.23):
            m.cyl((x, 0.01, z), 0.017, 0.02, "black", seg=10)
        m.box((x * 0.97, 0.55, 0.12), (0.008, 0.05, 0.012), "chrome", bevel=0.002)    # крючок для портфеля
    _tube(m, (-0.55, 0.3, -0.19), (0.55, 0.3, -0.19), 0.012, "metal_green")
    # Царапины-надписи и карандаш на столешнице.
    m.cyl((0.25, 0.742, 0.08), 0.004, 0.17, "toy_yellow", seg=6, rot=(90, 70, 0))
    m.cyl((0.25, 0.742, 0.165), 0.0045, 0.012, "black", seg=6, rot=(90, 70, 0))         # грифель
    m.cyl((-0.42, 0.7355, -0.17), 0.018, 0.002, "black", seg=14)                       # старая чернильница
    m.torus((-0.42, 0.736, -0.17), 0.02, 0.003, "metal", seg=14)
    m.box((0.0, 0.7352, -0.19), (1.0, 0.0008, 0.01), "wood_dark", bevel=0.0)           # желобок для ручек
    for x, z, a, L in ((-0.2, 0.05, 20, 0.12), (-0.16, 0.08, -35, 0.07), (0.45, -0.1, 5, 0.1)):   # царапины
        m.box((x, 0.7352, z), (L, 0.0008, 0.002), "wood_dark", bevel=0.0, rot=(0, a, 0))
    m.box((-0.3, 0.6, 0.0), (0.22, 0.03, 0.3), "book_green", bevel=0.004, rot=(0, 6, 0))   # учебник на полке
    m.box((-0.28, 0.62, 0.0), (0.2, 0.008, 0.28), "paper", bevel=0.002, rot=(0, -4, 0))   # тетрадь
    m.ellipsoid((0.3, 0.578, -0.06), (0.012, 0.005, 0.012), "fabric_pink", seg=8)         # жвачка под полкой


def _school_chair(m: Model):
    """Ученический стул: сиденье на 0.42, спинка на -Z."""
    S = 0.38
    m.box((0, 0.43, 0.01), (S, 0.014, S), "wood_light", bevel=0.006, seg=3)
    m.box((0, 0.423, 0.01), (S - 0.004, 0.002, S - 0.004), "wood_dark", bevel=0.0)          # торец фанеры
    m.box((0, 0.72, -S / 2 + 0.01), (S - 0.02, 0.17, 0.012), "wood_light", bevel=0.006, seg=3, rot=(-6, 0, 0))
    m.box((0, 0.66, -S / 2 + 0.005), (0.08, 0.02, 0.003), "black", bevel=0.0, rot=(-6, 0, 0))   # прорезь
    for x in (-S / 2 + 0.02, S / 2 - 0.02):                                            # заклёпки
        for y in (0.68, 0.76):
            m.cyl((x, y, -S / 2 + 0.018), 0.006, 0.004, "metal", seg=8, rot=(90, 0, 0))
        for z in (S / 2 - 0.02, -S / 2 + 0.02):
            m.cyl((x, 0.01, z), 0.016, 0.02, "rubber", seg=10)                            # заглушки
    for x in (-S / 2 + 0.02, S / 2 - 0.02):
        _tube(m, (x, 0.0, S / 2 - 0.02), (x, 0.42, S / 2 - 0.04), 0.012, "metal_green")
        _tube(m, (x, 0.0, -S / 2 + 0.02), (x, 0.82, -S / 2 - 0.01), 0.012, "metal_green")
        _tube(m, (x, 0.42, -S / 2 + 0.02), (x, 0.42, S / 2 - 0.04), 0.01, "metal_green")
    _tube(m, (-S / 2 + 0.02, 0.18, S / 2 - 0.025), (S / 2 - 0.02, 0.18, S / 2 - 0.025), 0.009, "metal_green")


def _merge_transformed(dst: Model, builder, rot_deg_x=0.0, rot_deg_y=0.0, offset=(0, 0, 0)):
    tmp = Model("_tmp")
    builder(tmp)
    mat = (Matrix.Rotation(math.radians(rot_deg_y), 4, "Z") @ Matrix.Rotation(math.radians(rot_deg_x), 4, "X"))
    bmesh.ops.transform(tmp.bm, matrix=mat, verts=tmp.bm.verts)
    bmesh.ops.translate(tmp.bm, vec=g2b(offset), verts=tmp.bm.verts)
    remap = [dst._mat_index(n) for n in tmp.mats]
    for fc in tmp.bm.faces:
        fc.material_index = remap[fc.material_index]
    tmp.bm.to_mesh(tmp._tmp)
    dst.bm.from_mesh(tmp._tmp)
    tmp.bm.free()


@model
def school_chair(m: Model):
    """Ученический стул (спинка на -Z)."""
    _school_chair(m)


@model
def school_chairs_stacked(m: Model):
    """Два стула, перевёрнутые на парту на ночь (начало координат — как у парты, на полу)."""
    m.floor_shadow = False
    for x in (-0.3, 0.3):
        # Переворот вокруг X на 180°: сиденье ложится на столешницу (0.735), спинка свисает за край на +Z.
        _merge_transformed(m, _school_chair, rot_deg_x=180, offset=(x, 0.735 + 0.437, 0.08))


@model
def teacher_desk(m: Model):
    """Учительский стол 1.4 x 0.7 (верх на 0.75), тумба с ящиками справа, панель на +Z (к классу)."""
    m.box((0, 0.755, 0), (1.4, 0.035, 0.7), "wood_dark", bevel=0.008)
    m.box((0, 0.73, 0), (1.36, 0.02, 0.66), "wood_dark", bevel=0.002)
    m.box((0, 0.42, 0.3), (1.3, 0.6, 0.025), "wood_dark", bevel=0.004)                # панель
    m.box((0.48, 0.37, -0.01), (0.4, 0.72, 0.62), "wood_dark", bevel=0.005)           # тумба
    for k, (y, h) in enumerate(((0.62, 0.16), (0.43, 0.2), (0.17, 0.3))):
        m.box((0.48, y, -0.325), (0.36, h - 0.012, 0.02), "wood_dark", bevel=0.004)
        m.bar_handle((0.48, y + h / 2 - 0.05, -0.34), 0.1, "brass", axis="x", facing="-z")
        m.box((0.48, y + h / 2 - 0.035, -0.336), (0.06, 0.02, 0.004), "paper", bevel=0.0)   # бирка
    m.box((-0.66, 0.37, -0.01), (0.04, 0.72, 0.62), "wood_dark", bevel=0.005)         # левая стойка
    # На столе: стопка тетрадей, стакан с ручками, настольная лампа.
    rnd = random.Random(41)
    for k in range(6):
        m.box((-0.35 + rnd.uniform(-0.01, 0.01), 0.778 + k * 0.009, 0.05), (0.2, 0.008, 0.28),
              ["toy_blue", "fabric_red", "book_green", "paper"][k % 4], bevel=0.002, rot=(0, rnd.uniform(-6, 6), 0))
    m.cyl((0.1, 0.82, -0.2), 0.035, 0.1, "metal", seg=16)
    for i, c in enumerate(("toy_blue", "fabric_red", "black")):
        m.cyl((0.1 + (i - 1) * 0.012, 0.9, -0.2), 0.004, 0.14, c, seg=6, rot=(6 * (i - 1), 0, 5))
    m.cyl((0.5, 0.78, -0.15), 0.07, 0.02, "black", seg=20)
    _tube(m, (0.5, 0.78, -0.15), (0.45, 1.05, -0.1), 0.008, "black")
    _tube(m, (0.45, 1.05, -0.1), (0.35, 1.08, 0.02), 0.008, "black")
    m.cyl((0.33, 1.05, 0.03), 0.07, 0.1, "metal_green", seg=20, radius_top=0.03, rot=(30, 0, 0))
    for k, (y, h) in enumerate(((0.62, 0.16), (0.43, 0.2), (0.17, 0.3))):     # скважины ящиков
        m.cyl((0.48, y - h / 2 + 0.03, -0.337), 0.006, 0.004, "brass", seg=10, rot=(90, 0, 0))
    m.box((0, 0.2, 0.314), (1.2, 0.02, 0.004), "wood_light", bevel=0.0)           # филёнка панели
    m.box((0, 0.64, 0.314), (1.2, 0.02, 0.004), "wood_light", bevel=0.0)
    m.box((0, 0.03, 0.3), (1.32, 0.06, 0.03), "black", bevel=0.004)               # плинтус панели
    for x in (-0.66, 0.68):                                                      # подпятники
        for z in (-0.3, 0.28):
            m.cyl((x, 0.004, z), 0.018, 0.008, "rubber", seg=8)
    m.box((-0.2, 0.7372, 0.0), (0.5, 0.0006, 0.004), "wood_light", bevel=0.0, rot=(0, 15, 0))   # царапина


@model
def chalkboard(m: Model):
    """Доска 3.0 x 1.1 (начало координат — центр доски), рама, полочка с мелом и губкой, лицом на +Z."""
    m.floor_shadow = False
    m.box((0, 0, 0), (3.0, 1.1, 0.025), "chalkboard", bevel=0.002)
    for y in (-0.57, 0.57):
        m.box((0, y, 0.012), (3.08, 0.05, 0.04), "wood_light", bevel=0.006)
    for x in (-1.52, 1.52):
        m.box((x, 0, 0.012), (0.05, 1.18, 0.04), "wood_light", bevel=0.006)
    m.box((0, -0.6, 0.06), (2.9, 0.02, 0.1), "wood_light", bevel=0.004)              # полочка
    m.box((0, -0.585, 0.105), (2.9, 0.03, 0.012), "wood_light", bevel=0.003)
    for i, x in enumerate((-0.9, -0.84, 0.3, 1.1)):
        m.cyl((x, -0.582, 0.05), 0.006, 0.07, "paper", seg=8, rot=(0, 20 * i, 90))
    m.box((0.7, -0.565, 0.05), (0.14, 0.05, 0.06), "fabric_blue", bevel=0.01, rot=(0, 8, 0))   # губка
    m.box((0.7, -0.535, 0.05), (0.14, 0.012, 0.06), "black", bevel=0.004, rot=(0, 8, 0))
    m.box((-1.45, 0.65, 0.01), (0.02, 0.1, 0.02), "metal", bevel=0.003)                # крепления
    m.box((1.45, 0.65, 0.01), (0.02, 0.1, 0.02), "metal", bevel=0.003)
    # Пара коротких штрихов мела (сама надпись — в диалоге).
    for x, y, a in ((-1.2, 0.35, 0), (-1.08, 0.35, 0), (1.15, -0.35, 30)):
        m.box((x, y, 0.0129), (0.08, 0.004, 0.0006), "white", bevel=0.0, rot=(0, 0, a))
    for x in (-1.3, 1.25):                                                             # магниты
        m.cyl((x, 0.45, 0.018), 0.018, 0.012, "fabric_red" if x < 0 else "toy_blue", seg=12, rot=(90, 0, 0))
    m.box((-0.3, -0.575, 0.08), (0.9, 0.01, 0.04), "wood_light", bevel=0.003, rot=(0, 0, 2))   # линейка
    for k in range(9):
        m.box((-0.7 + k * 0.1, -0.563, 0.1), (0.003, 0.002, 0.01), "black", bevel=0.0)


@model
def locker(m: Model):
    """Шкафчик 0.6 x 1.8 x 0.4 (дверца на +Z): прорези вентиляции, ручка, номерок, ножки."""
    m.box((0, 0.95, -0.01), (0.6, 1.7, 0.38), "metal_green", bevel=0.006)
    m.box((0, 0.05, -0.01), (0.56, 0.1, 0.36), "black", bevel=0.003)
    m.box((0, 1.81, -0.005), (0.62, 0.02, 0.4), "metal_green", bevel=0.004)
    for x in (-0.15, 0.15):
        m.box((x, 0.95, 0.185), (0.27, 1.62, 0.015), "metal_green", bevel=0.005)
        for k in range(6):                                                             # вентиляция
            m.box((x, 1.6 + k * 0.03, 0.19), (0.16, 0.009, 0.012), "black", bevel=0.002)
            m.box((x, 0.2 + k * 0.03, 0.19), (0.16, 0.009, 0.012), "black", bevel=0.002)
        m.box((x + 0.09, 1.0, 0.2), (0.025, 0.12, 0.02), "chrome", bevel=0.006)        # ручка
        m.cyl((x + 0.09, 1.1, 0.195), 0.008, 0.01, "black", seg=10, rot=(90, 0, 0))   # замок
        m.box((x, 1.48, 0.194), (0.07, 0.035, 0.004), "paper", bevel=0.0)             # номерок
        m.box((x - 0.12, 0.95, 0.19), (0.012, 1.5, 0.008), "metal", bevel=0.002)      # петля
    m.box((0, 0.95, 0.19), (0.012, 1.62, 0.01), "black", bevel=0.0)
    for x in (-0.15, 0.15):                                                           # петли-накладки
        for y in (0.4, 1.5):
            m.cyl((x - 0.125, y, 0.19), 0.01, 0.06, "metal", seg=8)
    m.box((0.15 + 0.09, 1.1, 0.215), (0.03, 0.04, 0.012), "brass", bevel=0.004)     # навесной замок
    m.torus((0.15 + 0.09, 1.135, 0.215), 0.012, 0.003, "chrome", seg=10, rot=(90, 0, 0))
    m.box((-0.15, 1.3, 0.1935), (0.08, 0.08, 0.001), "toy_yellow", bevel=0.0, rot=(0, 0, 12))   # наклейка
    m.box((-0.15, 1.3, 0.194), (0.03, 0.03, 0.001), "fabric_red", bevel=0.0, rot=(0, 0, 12))
    for x in (-0.25, 0.25):                                                           # регулируемые ножки
        for z in (-0.16, 0.14):
            m.cyl((x, 0.01, z), 0.015, 0.02, "rubber", seg=10)
    for k in range(4):                                                                # прорези на крыше
        m.box((-0.15 + k * 0.1, 1.821, 0.0), (0.06, 0.002, 0.2), "black", bevel=0.0)


@model
def school_bench(m: Model):
    """Скамья 0.35 x 4.0 (сиденье на 0.42): три бруска на металлических опорах."""
    for z in (-0.11, 0, 0.11):
        m.box((z, 0.43, 0), (0.1, 0.035, 4.0), "wood_light", bevel=0.008)
    for zc in (-1.8, 0, 1.8):
        for x in (-0.13, 0.13):
            _tube(m, (x, 0.0, zc), (x, 0.41, zc), 0.018, "metal_green")
        _tube(m, (-0.15, 0.41, zc), (0.15, 0.41, zc), 0.016, "metal_green")
        _tube(m, (-0.15, 0.03, zc), (0.15, 0.03, zc), 0.016, "metal_green")
        for x in (-0.13, 0.13):
            m.cyl((x, 0.008, zc), 0.024, 0.016, "rubber", seg=10)                      # подпятники
        for z in (-0.11, 0.0, 0.11):                                                   # болты в брусках
            m.cyl((z, 0.449, zc), 0.008, 0.003, "metal", seg=8)
    for z in (-0.11, 0.11):                                                            # потёртости на краях
        m.box((z, 0.4485, 0.6), (0.06, 0.0008, 0.5), "wood_dark", bevel=0.0)


@model
def reception_desk(m: Model):
    """Стойка вахты 2.4 x 1.1 x 0.6, столешница 2.5 x 0.75 на 1.12, филёнки с двух сторон."""
    m.box((0, 0.05, 0), (2.34, 0.1, 0.54), "black", bevel=0.003)
    m.box((0, 0.6, 0), (2.4, 1.0, 0.6), "wood_dark", bevel=0.006)
    m.box((0, 1.12, 0.05), (2.5, 0.04, 0.75), "wood_light", bevel=0.01)
    m.box((0, 1.095, 0.05), (2.52, 0.015, 0.77), "wood_dark", bevel=0.004)
    for x in (-0.8, 0, 0.8):
        for side in ("z", "-z"):
            zz = 0.3 if side == "z" else -0.3
            m.panel_front((x, 0.6, zz), (0.72, 0.8), "wood_dark", facing=side, frame=0.05)
    # Телефон с диском, настольная лампа, стопка бумаг.
    m.box((0.6, 1.17, 0.1), (0.22, 0.06, 0.18), "black", bevel=0.015)
    m.cyl((0.6, 1.205, 0.14), 0.05, 0.01, "metal", seg=20)
    m.box((0.6, 1.225, 0.06), (0.24, 0.035, 0.05), "black", bevel=0.015)
    m.box((-0.5, 1.15, 0.15), (0.3, 0.03, 0.22), "paper", bevel=0.002, rot=(0, 8, 0))
    m.cyl((-0.95, 1.15, 0.2), 0.07, 0.02, "brass", seg=20)
    _tube(m, (-0.95, 1.15, 0.2), (-0.95, 1.5, 0.2), 0.008, "brass")
    m.cyl((-0.95, 1.5, 0.2), 0.1, 0.12, "fabric_red", seg=20, radius_top=0.06)
    _tube(m, (0.6, 1.15, 0.0), (0.7, 1.1, -0.2), 0.004, "black", seg=4)             # шнур телефона
    _tube(m, (0.7, 1.1, -0.2), (0.75, 0.9, -0.3), 0.004, "black", seg=4)
    m.box((0, 0.98, 0.303), (0.5, 0.1, 0.006), "brass", bevel=0.002)               # табличка «Вахта»
    m.box((0, 0.98, 0.3065), (0.44, 0.06, 0.001), "black", bevel=0.0)
    m.box((0, 0.11, 0.3), (2.34, 0.02, 0.01), "metal", bevel=0.002)                # металлическая полоса у пола
    for x in (-1.15, 1.15):                                                      # угловые накладки
        m.box((x, 0.6, 0.3), (0.04, 1.0, 0.01), "metal", bevel=0.003)
    m.box((0.2, 1.05, -0.3), (0.5, 0.35, 0.02), "wood_light", bevel=0.004)         # ключница со стороны вахтёра
    for k in range(5):
        kx = 0.02 + k * 0.09
        m.cyl((kx, 1.15, -0.32), 0.004, 0.03, "brass", seg=6, rot=(90, 0, 0))
        m.box((kx, 1.1, -0.33), (0.015, 0.04, 0.003), "brass" if k % 2 else "metal", bevel=0.001)


@model
def archive_shelf(m: Model):
    """Металлический стеллаж архива 0.6 (X) x 2.0 x 1.4 (Z), открыт на +X, папки и коробки."""
    for x in (-0.28, 0.28):
        for z in (-0.68, 0.68):
            m.box((x, 1.0, z), (0.035, 2.0, 0.035), "metal", bevel=0.004)
            for k in range(14):                                                          # перфорация
                m.box((x + (0.018 if x > 0 else -0.018), 0.2 + k * 0.12, z), (0.002, 0.03, 0.012), "black",
                      bevel=0.0)
    shelves = [0.06, 0.5, 0.95, 1.4, 1.95]
    for y in shelves:
        m.box((0, y, 0), (0.6, 0.02, 1.4), "metal", bevel=0.004)
        m.box((0.29, y - 0.025, 0), (0.02, 0.05, 1.4), "metal", bevel=0.003)
    rnd = random.Random(55)
    for y in shelves[:-1]:
        z = -0.64
        while z < 0.6:
            kind = rnd.random()
            if kind < 0.6:                                                               # папка-регистратор
                t = rnd.uniform(0.05, 0.08)
                h = rnd.uniform(0.3, 0.33)
                m.box((0.02, y + 0.01 + h / 2, z + t / 2), (0.32, h, t),
                      rnd.choice(["book_beige", "fabric_blue", "book_green", "book_beige"]), bevel=0.004)
                m.box((0.185, y + 0.01 + h * 0.65, z + t / 2), (0.004, 0.06, t * 0.6), "paper", bevel=0.0)
                z += t + 0.004
            elif kind < 0.85:                                                            # коробка
                w = 0.28
                m.box((0.02, y + 0.13, z + w / 2), (0.36, 0.24, w), "book_beige", bevel=0.01)
                m.box((0.2, y + 0.16, z + w / 2), (0.004, 0.08, 0.12), "paper", bevel=0.0)
                z += w + 0.01
            else:                                                                        # стопка бумаг
                for k in range(rnd.randint(3, 7)):
                    m.box((0.0, y + 0.015 + k * 0.012, z + 0.12), (0.3, 0.01, 0.22), "paper", bevel=0.001,
                          rot=(0, rnd.uniform(-5, 5), 0))
                z += 0.26
    for i, y in enumerate(shelves[:-1]):                                            # номера полок
        m.box((0.301, y - 0.025, 0.55), (0.003, 0.03, 0.08), "paper", bevel=0.0)
        m.box((0.303, y - 0.025, 0.55), (0.001, 0.012, 0.03), "black", bevel=0.0)
    for x in (-0.28, 0.28):                                                         # опоры-подпятники
        for z in (-0.68, 0.68):
            m.box((x, 0.005, z), (0.06, 0.01, 0.06), "metal", bevel=0.002)
    # крестовые связи сзади
    _tube(m, (-0.29, 0.1, -0.68), (-0.29, 1.9, 0.68), 0.006, "metal", seg=6)
    _tube(m, (-0.29, 0.1, 0.68), (-0.29, 1.9, -0.68), 0.006, "metal", seg=6)


@model
def school_cupboard(m: Model):
    """Шкаф для поделок 0.6 (X) x 2.0 x 1.2 (Z), фасад на -X (в сцене поворачивается)."""
    _wardrobe(m, 1.2, 2.0, 0.6, "wood_dark", facing="-x")


@model
def hook_board(m: Model):
    """Вешалка холла: доска 5.6 м вдоль Z у стены (стена на -X), двойные крючки, полка для шапок."""
    m.box((-0.18, 1.45, 0), (0.025, 0.55, 5.6), "wood_light", bevel=0.006)
    m.box((-0.17, 1.72, 0), (0.04, 0.04, 5.62), "wood_dark", bevel=0.008)
    m.box((-0.17, 1.18, 0), (0.04, 0.04, 5.62), "wood_dark", bevel=0.008)
    m.box((-0.03, 1.62, 0), (0.3, 0.02, 5.6), "wood_dark", bevel=0.006)                # полка
    for z in (-2.7, -0.9, 0.9, 2.7):
        m.box((-0.05, 1.56, z), (0.26, 0.1, 0.02), "wood_dark", bevel=0.006, rot=(0, 0, 25))
    for i in range(12):
        z = -2.4 + i * 0.44
        m.box((-0.155, 1.5, z), (0.012, 0.05, 0.025), "brass", bevel=0.003)
        _tube(m, (-0.155, 1.5, z), (-0.07, 1.49, z), 0.005, "brass", seg=8)
        _tube(m, (-0.07, 1.49, z), (-0.06, 1.53, z), 0.005, "brass", seg=8)
        _tube(m, (-0.155, 1.53, z), (-0.1, 1.58, z), 0.004, "brass", seg=8)
        m.box((-0.164, 1.7, z), (0.004, 0.035, 0.12), "paper", bevel=0.0)               # табличка
        m.box((-0.1615, 1.7, z), (0.001, 0.006, 0.08), "black", bevel=0.0)              # фамилия
        for dz in (-0.012, 0.012):                                                   # шурупы крючка
            m.cyl((-0.149, 1.5 + dz * 1.5, z), 0.003, 0.004, "brass", seg=6, rot=(0, 0, 90))
    for z in (-2.6, -1.0, 1.0, 2.6):                                                  # шурупы доски
        for y in (1.25, 1.65):
            m.cyl((-0.166, y, z), 0.005, 0.004, "metal", seg=8, rot=(0, 0, 90))
    m.box((-0.03, 1.66, 0.02), (0.18, 0.06, 0.16), "fabric_blue", bevel=0.02)        # забытая шапка на полке
    m.ellipsoid((-0.03, 1.71, 0.02), (0.03, 0.025, 0.03), "white", seg=10)


def _coat(m: Model, mat, hood=False):
    """Пальто/куртка на крючке: толщина по X, ширина по Z, начало координат — у пола под крючком.
    Подушки строятся «лёжа» (толщина по Y) и поворачиваются на 90° вокруг Z, чтобы встать вертикально."""
    up = (0, 0, 90)
    m.pillow((0.0, 1.42, 0), (0.14, 0.12, 0.38), mat, puff=0.5, rot=up, seed=60)                 # плечи
    m.pillow((0.015, 1.08, 0), (0.64, 0.11, 0.36), mat, puff=0.55, rot=(0, 0, 88), seed=61)       # полы
    for sz in (-1, 1):
        m.pillow((0.03, 1.12, sz * 0.165), (0.56, 0.08, 0.09), mat, puff=0.6, rot=(sz * 4, 0, 87), seed=62 + sz)
        m.box((0.05, 0.86, sz * 0.17), (0.04, 0.05, 0.07), mat, bevel=0.015)                     # манжеты
    m.box((0.068, 1.1, 0), (0.004, 0.58, 0.01), "black", bevel=0.0)                            # молния / борт
    for k in range(4):
        m.ellipsoid((0.07, 0.9 + k * 0.13, 0.025), (0.006, 0.011, 0.011), "black", seg=10)
    for sz in (-1, 1):                                                                           # карманы
        m.box((0.066, 0.98, sz * 0.1), (0.006, 0.012, 0.11), "black", bevel=0.0)
    if hood:
        m.pillow((-0.02, 1.5, 0), (0.22, 0.1, 0.26), mat, puff=0.7, rot=(0, 0, 70), seed=65)
    else:
        m.pillow((0.03, 1.51, 0), (0.08, 0.05, 0.22), mat, puff=0.6, rot=up, seed=66)            # воротник
    m.box((0.068, 1.36, 0.0), (0.006, 0.01, 0.34), mat, bevel=0.002)                   # шов кокетки
    for sz in (-1, 1):
        m.box((0.03, 1.38, sz * 0.19), (0.05, 0.01, 0.01), mat, bevel=0.003)            # швы плеч
    _tube(m, (-0.02, 1.53, 0), (-0.05, 1.5, 0), 0.004, "black", seg=4)               # петелька-вешалка
    m.box((0.072, 1.05, 0.0), (0.006, 0.06, 0.32), mat, bevel=0.004)                   # пояс
    m.box((0.076, 1.05, 0.0), (0.006, 0.04, 0.04), "metal", bevel=0.003)               # пряжка


@model
def coat_blue(m: Model):
    m.floor_shadow = False
    _coat(m, "fabric_blue")


@model
def coat_red(m: Model):
    m.floor_shadow = False
    _coat(m, "fabric_red")


@model
def coat_brown(m: Model):
    m.floor_shadow = False
    _coat(m, "teddy")


@model
def raincoat(m: Model):
    """Жёлтый детский дождевик Лины (с капюшоном)."""
    m.floor_shadow = False
    _coat(m, "raincoat_yellow", hood=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    only = set(sys.argv[1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_bake()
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
