#!/usr/bin/env python3
"""Звуки Архива памяти (синтез numpy, без внешних ассетов; принадлежат проекту).

  assets/audio/sfx/glass_crunch_0N.wav    — шаг по битому стеклу (4 варианта)
  assets/audio/sfx/tray_crash.wav         — упавший металлический поднос с инструментами
  assets/audio/sfx/capsule_hum.wav        — гудение капсулы памяти (петля)
  assets/audio/ambience/ambience_archive_reality.ogg — гул вентиляции, капли, далёкий металл (петля 40 с)
  assets/audio/ambience/ambience_archive_memory.ogg  — чистая лаборатория: ровный гул, тихие приборы (петля 40 с)

Запуск: python3 tools/generate_archive_audio.py (ogg кодирует ffmpeg).
"""
import os
import subprocess
import wave

import numpy as np

SR = 44100
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SFX = os.path.join(ROOT, "assets", "audio", "sfx")
AMB = os.path.join(ROOT, "assets", "audio", "ambience")
rng = np.random.default_rng(1403)


def bandpass(sig, lo, hi):
    """Полосовой фильтр через FFT (периодичный: годится для петель)."""
    spec = np.fft.rfft(sig)
    fr = np.fft.rfftfreq(len(sig), 1 / SR)
    gain = 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(spec * gain, len(sig))


def env(n, attack, decay):
    x = np.arange(n) / SR
    return np.minimum(x / max(attack, 1e-4), 1.0) * np.exp(-x / decay)


def write_wav(path, sig, peak=0.9):
    sig = np.asarray(sig, dtype=np.float64)
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((sig * 32767).astype("<i2").tobytes())
    print(f"{path}: {len(sig) / SR:.2f}s")


def write_ogg(path, sig, peak=0.7):
    tmp = path + ".tmp.wav"
    write_wav(tmp, sig, peak)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "5", path],
                   check=True)
    os.remove(tmp)
    print(f"{path}: ogg")


def glass_crunch(seed):
    r = np.random.default_rng(seed)
    n = int(SR * 0.45)
    out = np.zeros(n)
    # Удар подошвы: глухой низ.
    out += np.sin(2 * np.pi * 70 * np.arange(n) / SR) * env(n, 0.002, 0.04) * 0.6
    # Десятки трескучих осколков: короткие щелчки с высоким звоном.
    for _ in range(r.integers(28, 44)):
        start = int(r.uniform(0.0, 0.22) ** 1.6 * SR)
        length = int(r.uniform(0.004, 0.03) * SR)
        if start + length >= n:
            continue
        click = r.normal(size=length) * env(length, 0.0003, r.uniform(0.002, 0.008))
        f = r.uniform(3000, 9000)
        ring = np.sin(2 * np.pi * f * np.arange(length) / SR) * env(length, 0.0002, 0.006) * 0.5
        out[start:start + length] += (click + ring) * r.uniform(0.3, 1.0)
    out = bandpass(out, 300, 14000)
    # Хвост: мелкое крошево.
    tail = r.normal(size=n) * env(n, 0.05, 0.08) * 0.08
    return out + bandpass(tail, 2500, 10000)


def tray_crash():
    n = int(SR * 2.6)
    x = np.arange(n) / SR
    out = np.zeros(n)
    # Металлический поднос: негармонические моды, несколько отскоков.
    for k, (t0, amp) in enumerate([(0.0, 1.0), (0.21, 0.55), (0.36, 0.3), (0.47, 0.18)]):
        i0 = int(t0 * SR)
        m = n - i0
        xx = np.arange(m) / SR
        ring = np.zeros(m)
        for f, d in ((412, 0.9), (987, 0.6), (1533, 0.45), (2291, 0.3), (3170, 0.2), (4402, 0.12)):
            ring += np.sin(2 * np.pi * f * (1 + 0.003 * k) * xx + rng.uniform(0, 6)) * np.exp(-xx / d)
        hit = rng.normal(size=m) * env(m, 0.0005, 0.015)
        out[i0:] += (ring * 0.35 + hit) * amp
    # Рассыпавшиеся инструменты: звяканье.
    for _ in range(18):
        i0 = int(rng.uniform(0.15, 1.2) * SR)
        m = int(0.12 * SR)
        xx = np.arange(m) / SR
        f = rng.uniform(2500, 6500)
        out[i0:i0 + m] += np.sin(2 * np.pi * f * xx) * np.exp(-xx / 0.03) * rng.uniform(0.05, 0.2)
    return bandpass(out, 120, 12000) * np.minimum(1, (2.6 - x) * 3)


def ambience(memory):
    n = int(SR * 40.0)
    x = np.arange(n) / SR
    # Вентиляция и сеть 50 Гц.
    hum = sum(np.sin(2 * np.pi * f * x + p) * a for f, p, a in ((50, 0, 0.5), (100, 1, 0.3), (150, 2, 0.12)))
    air = bandpass(rng.normal(size=n), 60, 900 if memory else 600) * (0.5 if memory else 0.9)
    wobble = 0.8 + 0.2 * np.sin(2 * np.pi * x / 20.0)          # 2 цикла за петлю
    out = (hum * (0.25 if memory else 0.4) + air) * wobble
    if memory:
        # Тихие приборы: ровный сигнал раз в 4 с и мягкий аккорд.
        for t0 in np.arange(1.0, 40.0, 4.0):
            i0, m = int(t0 * SR), int(0.18 * SR)
            xx = np.arange(m) / SR
            out[i0:i0 + m] += np.sin(2 * np.pi * 1320 * xx) * np.exp(-xx / 0.05) * 0.12
        out += sum(np.sin(2 * np.pi * f * x) for f in (220, 277.2, 329.6)) * 0.03 * (0.6 + 0.4 * np.sin(2 * np.pi * x / 40.0))
    else:
        # Капли воды и далёкий металл.
        for _ in range(26):
            i0, m = int(rng.uniform(0, 39.5) * SR), int(0.25 * SR)
            xx = np.arange(m) / SR
            f = rng.uniform(900, 1700)
            out[i0:i0 + m] += np.sin(2 * np.pi * f * (1 + 0.6 * np.exp(-xx / 0.02)) * xx) * np.exp(-xx / 0.04) * 0.25
        for _ in range(4):
            i0, m = int(rng.uniform(2, 36) * SR), int(3.0 * SR)
            xx = np.arange(m) / SR
            groan = np.sin(2 * np.pi * (rng.uniform(70, 110) + 8 * np.sin(2 * np.pi * 0.7 * xx)) * xx)
            out[i0:i0 + m] += bandpass(groan, 50, 400) * np.sin(np.pi * xx / 3.0) ** 2 * 0.35
    return out


if __name__ == "__main__":
    for k in range(4):
        write_wav(os.path.join(SFX, f"glass_crunch_0{k + 1}.wav"), glass_crunch(100 + k))
    write_wav(os.path.join(SFX, "tray_crash.wav"), tray_crash())
    write_ogg(os.path.join(AMB, "ambience_archive_reality.ogg"), ambience(False))
    write_ogg(os.path.join(AMB, "ambience_archive_memory.ogg"), ambience(True))
