#!/usr/bin/env python3
"""Привязывает материалы моделей assets/models/furniture/*.glb к файлам assets/materials/<имя>.tres.

То же самое, что в редакторе Godot: Advanced Import Settings -> материал -> Use External.
Запускать после первого импорта моделей (когда Godot создал файлы .glb.import), затем импортировать ещё раз:
    python3 tools/blender/set_external_materials.py
Скрипт не трогает другие параметры импорта.
"""
import glob
import json
import os
import re
import struct

PARAM = re.compile(r"^(\[|[A-Za-z_][\w/]*=)")
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def glb_material_names(path):
    with open(path, "rb") as fh:
        data = fh.read()
    length, kind = struct.unpack_from("<I4s", data, 12)
    assert kind == b"JSON", path
    doc = json.loads(data[20:20 + length])
    return [m.get("name", "") for m in doc.get("materials", [])]


def main():
    missing = set()
    for glb in sorted(glob.glob(os.path.join(ROOT, "assets", "models", "furniture", "*.glb"))):
        imp = glb + ".import"
        if not os.path.exists(imp):
            print(f"skip {os.path.basename(glb)}: no .import yet (import the project first)")
            continue
        mats = {}
        for name in glb_material_names(glb):
            tres = f"res://assets/materials/{name}.tres"
            if not os.path.exists(os.path.join(ROOT, "assets", "materials", f"{name}.tres")):
                missing.add(name)
                continue
            mats[name] = {"use_external/enabled": True, "use_external/fallback_path": tres,
                          "use_external/path": tres}
        sub = json.dumps({"materials": mats}, indent=0, sort_keys=True)  # формат, в котором Godot сам пишет .import
        with open(imp, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        out, skip = [], False
        for line in lines:
            if skip and not PARAM.match(line):
                continue                     # многострочное значение _subresources, которое заменяем
            skip = False
            if line.startswith("_subresources="):
                out.append("_subresources=" + sub)
                skip = True
                continue
            if line.startswith("animation/import="):
                line = "animation/import=false"
            out.append(line)
        with open(imp, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))
        print(f"{os.path.basename(glb)}: {', '.join(mats)}")
    if missing:
        print("WARNING: no .tres for materials:", ", ".join(sorted(missing)))


if __name__ == "__main__":
    main()
