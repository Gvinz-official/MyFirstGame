#!/usr/bin/env python3
"""Вырезает из набора Poly Haven (несколько предметов в одном glTF) отдельные предметы.

Использование: split_polyhaven.py asset_id variant=node_name[,node_name...] [...]
Пишет assets/models/polyhaven/<asset_id>/<asset_id>_<variant>.gltf: в сцене остаются только
указанные корневые узлы, сдвинутые так, что первый стоит в начале координат по X и Z.
Буферы и текстуры общие с исходным файлом, лишние меши из нового файла убираются."""
import copy
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets", "models", "polyhaven")


def split(asset_id, variant, node_names):
    src = os.path.join(ROOT, asset_id, f"{asset_id}_1k.gltf")
    g = json.load(open(src, encoding="utf-8"))
    by_name = {g["nodes"][i].get("name"): i for i in g["scenes"][0]["nodes"]}
    roots = [by_name[n] for n in node_names]
    ox, _, oz = g["nodes"][roots[0]].get("translation", [0, 0, 0])

    # Узлы поддерева в новом порядке.
    order = []

    def walk(i):
        order.append(i)
        for c in g["nodes"][i].get("children", []):
            walk(c)
    for r in roots:
        walk(r)
    remap = {old: new for new, old in enumerate(order)}
    used_meshes = sorted({g["nodes"][i]["mesh"] for i in order if "mesh" in g["nodes"][i]})
    mesh_map = {old: new for new, old in enumerate(used_meshes)}

    out = copy.deepcopy(g)
    out["nodes"] = []
    for i in order:
        n = copy.deepcopy(g["nodes"][i])
        if "children" in n:
            n["children"] = [remap[c] for c in n["children"]]
        if "mesh" in n:
            n["mesh"] = mesh_map[n["mesh"]]
        if i in roots:
            t = n.get("translation", [0, 0, 0])
            n["translation"] = [t[0] - ox, t[1], t[2] - oz]
        out["nodes"].append(n)
    out["meshes"] = [g["meshes"][m] for m in used_meshes]
    out["scenes"] = [{"name": variant, "nodes": [remap[r] for r in roots]}]
    out["scene"] = 0
    dst = os.path.join(ROOT, asset_id, f"{asset_id}_{variant}.gltf")
    json.dump(out, open(dst, "w", encoding="utf-8"))
    print("ok", os.path.relpath(dst))


def main():
    asset_id = sys.argv[1]
    for arg in sys.argv[2:]:
        variant, names = arg.split("=")
        split(asset_id, variant, names.split(","))


if __name__ == "__main__":
    main()
