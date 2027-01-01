#!/usr/bin/env python3
"""Бесшовная текстура износа металла (шероховатость и карта нормалей OpenGL) для металлических материалов:
мелкие пятна, потёртости и тонкие царапины. Своя, без сторонних ассетов.
Пишет assets/textures/metal_wear/metal_wear_rough_1k.png и metal_wear_nor_gl_1k.png."""
import os
import numpy as np
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "metal_wear")
rng = np.random.default_rng(1317)


def noise(scale):
    """Бесшовный шум: белый шум, отфильтрованный в частотной области (FFT сам по себе периодичен)."""
    f = np.fft.fftfreq(N)
    r = np.sqrt(f[:, None] ** 2 + f[None, :] ** 2)
    spec = np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-(r * scale) ** 2)
    n = np.real(np.fft.ifft2(spec))
    return (n - n.mean()) / (n.std() + 1e-9)


def scratches(count, length, width):
    img = np.zeros((N, N), np.float32)
    for _ in range(count):
        x, y = rng.uniform(0, N, 2)
        a = rng.normal(0.35, 0.5)                       # в основном одно направление, как от протирки
        steps = int(rng.uniform(0.3, 1.0) * length)
        for t in range(steps):
            xi, yi = int(x + np.cos(a) * t) % N, int(y + np.sin(a) * t) % N
            for w in range(width):
                img[(yi + w) % N, xi] = max(img[(yi + w) % N, xi], rng.uniform(0.5, 1.0))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    smudge = noise(40.0) * 0.6 + noise(140.0) * 0.4      # крупные пятна и мелкая зернистость
    fine = noise(400.0)
    sc = scratches(350, 80, 1)
    rough = 0.42 + 0.14 * smudge + 0.05 * fine - 0.12 * sc
    rough = np.clip(rough, 0.08, 0.95)
    Image.fromarray((rough * 255).astype(np.uint8)).save(os.path.join(OUT, "metal_wear_rough_1k.png"))
    height = 0.6 * fine * 0.2 + 0.4 * smudge * 0.15 - sc * 0.5
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.5
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.5
    strength = 2.0
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(gx)   # OpenGL: зелёный вверх
    ln = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    nrm = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5
    Image.fromarray((nrm * 255).astype(np.uint8)).save(os.path.join(OUT, "metal_wear_nor_gl_1k.png"))
    print("ok", OUT)


if __name__ == "__main__":
    main()
