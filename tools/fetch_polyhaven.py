#!/usr/bin/env python3
"""Скачивает модели Poly Haven (лицензия CC0) в assets/models/polyhaven/<id>/ (glTF, текстуры 1k)
и дописывает авторов в assets/models/polyhaven/CREDITS.md. Использование: fetch_polyhaven.py id [id ...]"""
import hashlib
import json
import os
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets", "models", "polyhaven")
API = "https://api.polyhaven.com"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "godot-asset-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def fetch(asset_id):
    info = json.loads(get(f"{API}/info/{asset_id}"))
    files = json.loads(get(f"{API}/files/{asset_id}"))
    if "gltf" not in files:
        print("skip (no glTF):", asset_id)
        return None
    g = files["gltf"]["1k"]["gltf"]
    out = os.path.join(ROOT, asset_id)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, os.path.basename(g["url"])), "wb") as fh:
        fh.write(get(g["url"]))
    for rel, meta in g.get("include", {}).items():
        path = os.path.join(out, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = get(meta["url"])
        if hashlib.md5(data).hexdigest() != meta["md5"]:
            raise SystemExit(f"md5 mismatch: {asset_id}/{rel}")
        with open(path, "wb") as fh:
            fh.write(data)
    authors = ", ".join(f"{k} ({v})" for k, v in info.get("authors", {}).items())
    return f"| {asset_id} | {info.get('name', asset_id)} | {authors} | https://polyhaven.com/a/{asset_id} |"


def main():
    credits = os.path.join(ROOT, "CREDITS.md")
    os.makedirs(ROOT, exist_ok=True)
    have = open(credits, encoding="utf-8").read() if os.path.exists(credits) else (
        "# Модели Poly Haven\n\nЛицензия всех моделей — CC0 (public domain), https://polyhaven.com/license.\n"
        "Скачаны скриптом `tools/fetch_polyhaven.py` (glTF, текстуры 1k).\n\n"
        "| id | Название | Авторы | Страница |\n|---|---|---|---|\n")
    for asset_id in sys.argv[1:]:
        row = fetch(asset_id)
        if row is None:
            continue
        if f"| {asset_id} |" not in have:
            have += row + "\n"
        print("ok", asset_id)
    open(credits, "w", encoding="utf-8").write(have)


if __name__ == "__main__":
    main()
