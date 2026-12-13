#!/usr/bin/env python3
"""Генерирует assets/ui/menu_button_brush.png — белый «мазок кисти» для подсветки кнопок меню.
Процедурный, без внешних ассетов. Запуск: python3 tools/generate_ui_brush.py"""
import os
import numpy as np
from PIL import Image, ImageFilter

W, H = 640, 96
rng = np.random.default_rng(317)
x = np.linspace(0.0, 1.0, W)

def noise1d(n, octaves=5):
    out = np.zeros(n)
    for o in range(octaves):
        k = 4 * 2 ** o
        pts = rng.normal(0, 1, k + 1)
        out += np.interp(np.linspace(0, k, n), np.arange(k + 1), pts) / (1.6 ** o)
    return out / 2.0

# Верхний и нижний край мазка: рваные, к правому концу сужаются.
taper = np.clip((1.0 - x) / 0.35, 0.0, 1.0) ** 0.6
half = 0.44 * H * (0.55 + 0.45 * taper)
center = H * 0.5 + noise1d(W, 3) * 2.0
top = center - half + noise1d(W) * 3.5
bottom = center + half + noise1d(W) * 3.5

yy = np.arange(H)[:, None]
alpha = ((yy >= top[None, :]) & (yy <= bottom[None, :])).astype(np.float32)

# Продольные «волокна» кисти: полосы разной плотности, сильнее к правому концу.
fibers = rng.uniform(0.0, 1.0, (H, 1))
fiber_len = 0.74 + 0.24 * rng.uniform(0, 1, (H, 1))
dry = np.clip((x[None, :] - fiber_len) / 0.08, 0.0, 1.0)
alpha *= 1.0 - dry * (fibers > 0.25)
# Мелкая зернистость.
alpha *= 0.93 + 0.07 * rng.uniform(0, 1, (H, W))
# Левый край чуть мягче.
alpha *= np.clip(x / 0.015, 0.0, 1.0)[None, :]

img = np.zeros((H, W, 4), np.uint8)
img[..., :3] = 236
img[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
im = Image.fromarray(img, "RGBA")
a = im.getchannel("A").filter(ImageFilter.GaussianBlur(0.8))
im.putalpha(a)
out = os.path.join(os.path.dirname(__file__), "..", "assets", "ui", "menu_button_brush.png")
im.save(os.path.normpath(out))
print("saved", os.path.normpath(out))
