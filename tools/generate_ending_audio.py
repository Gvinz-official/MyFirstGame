#!/usr/bin/env python3
"""Звуки финала и доводка шагов (синтез numpy, без внешних ассетов; принадлежат проекту).

  assets/audio/ambience/ambience_ending_reality.ogg — пустота внутри THE RECALL: низкий гул, ветер,
                                                      редкие стеклянные отзвуки воспоминаний (петля 48 с)
  assets/audio/ambience/ambience_ending_memory.ogg  — тёплый медленный аккорд, редкие ноты музыкальной
                                                      шкатулки (петля 48 с)
  assets/audio/sfx/core_hum_loop.ogg                — гул ядра с пульсацией (петля 8 с, для 3D-источника)
  assets/audio/sfx/steps/metal_0N.wav               — шаг по металлическому полу (6 вариантов)
  assets/audio/sfx/steps/bridge_0N.wav              — шаг по деревянному мосту с поскрипыванием (6 вариантов)

Запуск: python3 tools/generate_ending_audio.py (ogg кодирует ffmpeg).
"""
import os
import subprocess
import wave

import numpy as np

SR = 44100
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SFX = os.path.join(ROOT, "assets", "audio", "sfx")
AMB = os.path.join(ROOT, "assets", "audio", "ambience")
rng = np.random.default_rng(2027)


def bandpass(sig, lo, hi):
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


def loop_sine(n, freq):
    """Синус с целым числом периодов на длину петли (шов не слышен)."""
    cycles = max(1, round(freq * n / SR))
    return np.sin(2 * np.pi * cycles * np.arange(n) / n)


def add_wrapped(buf, sig, start):
    """Добавить звук в петлю: хвост, вышедший за конец, переносится в начало."""
    idx = (start + np.arange(len(sig))) % len(buf)
    np.add.at(buf, idx, sig)


def chime(freq, length=4.0, seed=0):
    """Стеклянный отзвук: несколько негармоничных обертонов с долгим затуханием."""
    n = int(SR * length)
    x = np.arange(n) / SR
    r = np.random.default_rng(seed)
    out = np.zeros(n)
    for k, ratio in enumerate((1.0, 2.76, 5.4, 8.93)):
        out += np.sin(2 * np.pi * freq * ratio * x + r.uniform(0, 6)) * np.exp(-x / (1.6 / (k + 1))) / (k + 1)
    return out * np.minimum(x / 0.004, 1)


def ambience_reality():
    n = SR * 48
    drone = 0.5 * loop_sine(n, 41.0) + 0.3 * loop_sine(n, 61.5) + 0.12 * loop_sine(n, 82.3)
    drone *= 0.75 + 0.25 * loop_sine(n, 1 / 12)                                      # медленное дыхание
    wind = bandpass(rng.standard_normal(n), 120, 900) * (0.5 + 0.5 * loop_sine(n, 1 / 16) ** 2)
    whistle = bandpass(rng.standard_normal(n), 1500, 1900) * (0.3 + 0.7 * np.maximum(loop_sine(n, 1 / 24), 0)) * 0.2
    sig = drone * 0.6 + wind * 0.08 + whistle * 0.05
    for k in range(9):                                                              # редкие отзвуки
        add_wrapped(sig, chime(rng.choice([660, 784, 880, 990, 1175]), seed=k) * 0.05, int(rng.uniform(0, n)))
    return sig


def ambience_memory():
    n = SR * 48
    sig = np.zeros(n)
    chords = [(220.0, 261.6, 329.6, 493.9), (174.6, 220.0, 261.6, 392.0), (196.0, 246.9, 293.7, 440.0),
              (164.8, 207.7, 246.9, 392.0)]
    seg = n // len(chords)
    x = np.arange(seg) / SR
    for i, ch in enumerate(chords):                                                 # мягкий пэд с вибрато
        part = np.zeros(seg)
        for f in ch:
            for det in (-0.6, 0.6):
                part += np.sin(2 * np.pi * (f + det) * x + 0.3 * np.sin(2 * np.pi * 0.2 * x))
        fade = np.sin(np.pi * np.arange(seg) / seg) ** 1.5
        add_wrapped(sig, part * fade * 0.05, i * seg - seg // 6)
        add_wrapped(sig, part * fade * 0.05, i * seg + seg // 6)
    sig = bandpass(sig, 80, 2200)
    notes = [880, 987.8, 1046.5, 1318.5, 1174.7, 1046.5, 987.8, 784]                # шкатулка
    for k in range(14):
        add_wrapped(sig, chime(notes[k % len(notes)], 3.0, seed=40 + k) * 0.06, int(k * n / 14 + rng.uniform(0, SR)))
    sig += bandpass(rng.standard_normal(n), 300, 3000) * 0.006                       # воздух
    return sig


def core_hum():
    n = SR * 8
    hum = loop_sine(n, 55) + 0.5 * loop_sine(n, 110) + 0.25 * loop_sine(n, 165) + 0.1 * loop_sine(n, 440)
    pulse = 0.65 + 0.35 * np.maximum(loop_sine(n, 0.5), 0) ** 3                      # удар раз в 2 с
    hiss = bandpass(rng.standard_normal(n), 2000, 6000) * 0.04
    return hum * pulse + hiss


def metal_step(seed):
    r = np.random.default_rng(seed)
    n = int(SR * 0.6)
    x = np.arange(n) / SR
    thud = bandpass(r.standard_normal(n), 60, 400) * env(n, 0.002, 0.03)
    ring = np.zeros(n)
    for f, d in ((r.uniform(330, 420), 0.18), (r.uniform(860, 980), 0.12), (r.uniform(1550, 1750), 0.08),
                 (r.uniform(2600, 2900), 0.05)):
        ring += np.sin(2 * np.pi * f * x + r.uniform(0, 6)) * np.exp(-x / d)
    scrape = bandpass(r.standard_normal(n), 2500, 7000) * env(n, 0.001, 0.02)
    return thud * 1.0 + ring * 0.18 + scrape * 0.25


def bridge_step(seed):
    r = np.random.default_rng(seed)
    n = int(SR * 0.7)
    x = np.arange(n) / SR
    thud = bandpass(r.standard_normal(n), 70, 700) * env(n, 0.003, 0.05)
    body = np.sin(2 * np.pi * r.uniform(110, 140) * x) * np.exp(-x / 0.09) * 0.5     # гулкий настил
    creak = np.zeros(n)
    if r.random() < 0.7:                                                            # скрип доски
        start = int(SR * r.uniform(0.04, 0.12))
        m = int(SR * r.uniform(0.15, 0.3))
        t = np.arange(m) / SR
        f0 = r.uniform(380, 620)
        saw = np.sign(np.sin(2 * np.pi * (f0 + 60 * np.sin(2 * np.pi * 7 * t)) * t))
        creak[start:start + m] = bandpass(saw, 300, 2500) * np.sin(np.pi * t / t[-1]) * 0.12
    return thud + body + creak


def main():
    os.makedirs(os.path.join(SFX, "steps"), exist_ok=True)
    write_ogg(os.path.join(AMB, "ambience_ending_reality.ogg"), ambience_reality())
    write_ogg(os.path.join(AMB, "ambience_ending_memory.ogg"), ambience_memory())
    write_ogg(os.path.join(SFX, "core_hum_loop.ogg"), core_hum(), peak=0.8)
    for k in range(6):
        write_wav(os.path.join(SFX, "steps", f"metal_{k + 1:02d}.wav"), metal_step(100 + k), peak=0.7)
        write_wav(os.path.join(SFX, "steps", f"bridge_{k + 1:02d}.wav"), bridge_step(200 + k), peak=0.75)


if __name__ == "__main__":
    main()
