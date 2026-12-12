#!/usr/bin/env python3
"""Настройки импорта текстур assets/textures/**: сжатие VRAM, mip-карты, карты нормалей.

То же, что Godot делает сам, когда текстура впервые попадает в 3D-материал в редакторе; при импорте
без редактора (headless) этого не происходит. Запускать после первого импорта новых текстур,
затем импортировать проект ещё раз.
"""
import glob
import os
import re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main():
    for imp in sorted(glob.glob(os.path.join(ROOT, "assets", "textures", "*", "*.jpg.import"))
                      + glob.glob(os.path.join(ROOT, "assets", "textures", "*", "*.png.import"))):
        text = open(imp, encoding="utf-8").read()
        new = re.sub(r"^compress/mode=\d+", "compress/mode=2", text, flags=re.M)
        new = re.sub(r"^mipmaps/generate=\w+", "mipmaps/generate=true", new, flags=re.M)
        new = re.sub(r"^detect_3d/compress_to=\d+", "detect_3d/compress_to=0", new, flags=re.M)
        normal = "_nor_gl_" in os.path.basename(imp)
        new = re.sub(r"^compress/normal_map=\d+", f"compress/normal_map={1 if normal else 0}", new, flags=re.M)
        if new != text:
            open(imp, "w", encoding="utf-8").write(new)
            print("updated", os.path.relpath(imp, ROOT))


if __name__ == "__main__":
    main()
