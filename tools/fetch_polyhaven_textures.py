#!/usr/bin/env python3
"""Скачивает текстуры Poly Haven (лицензия CC0) в assets/textures/<id>/: цвет, нормали (OpenGL), шероховатость.
Использование: fetch_polyhaven_textures.py id[:res] [id[:res] ...]   (res: 1k или 2k, по умолчанию 1k;
шероховатость всегда 1k). Авторов дописывает в assets/textures/CREDITS.md отдельной таблицей."""
import hashlib
import json
import os
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
API = "https://api.polyhaven.com"
MAPS = {"diff": "Diffuse", "nor_gl": "nor_gl", "rough": "Rough"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "godot-asset-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def fetch(asset_id, res):
    info = json.loads(get(f"{API}/info/{asset_id}"))
    files = json.loads(get(f"{API}/files/{asset_id}"))
    out = os.path.join(ROOT, asset_id)
    os.makedirs(out, exist_ok=True)
    for short, key in MAPS.items():
        r = "1k" if short == "rough" else res
        meta = files[key][r]["jpg"]
        data = get(meta["url"])
        if hashlib.md5(data).hexdigest() != meta["md5"]:
            raise SystemExit(f"md5 mismatch: {asset_id} {short}")
        with open(os.path.join(out, f"{asset_id}_{short}_{r}.jpg"), "wb") as fh:
            fh.write(data)
    size = info.get("dimensions", [0])[0] / 1000.0
    authors = ", ".join(info.get("authors", {}).keys())
    return f"| {asset_id} | {info.get('name', asset_id)} | {round(size, 2):g} m | {authors} | https://polyhaven.com/a/{asset_id} |"


def main():
    credits = os.path.join(ROOT, "CREDITS.md")
    text = open(credits, encoding="utf-8").read()
    head = "\n## Added with tools/fetch_polyhaven_textures.py\n\n| Folder | Poly Haven asset | Real size | Authors | Page |\n|---|---|---|---|---|\n"
    if head not in text:
        text = text.rstrip() + "\n" + head
    for arg in sys.argv[1:]:
        asset_id, _, res = arg.partition(":")
        row = fetch(asset_id, res or "1k")
        if f"| {asset_id} |" not in text:
            text = text.rstrip() + "\n" + row + "\n"
        print("ok", asset_id)
    open(credits, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
