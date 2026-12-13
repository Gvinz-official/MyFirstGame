#!/usr/bin/env python3
"""ВНИМАНИЕ: сейчас в assets/audio/sfx/ лежат звуки ElevenLabs (см. assets/audio/CREDITS.md);
этот скрипт их перезапишет синтетическими.

Генерирует временные (placeholder) звуки для прототипа: синтез numpy, без внешних ассетов.

Запуск из корня проекта:  python3 tools/generate_audio.py
Результат: assets/audio/sfx/*.wav (22050 Гц, 16 бит, моно). Звуки созданы этим скриптом,
поэтому их можно свободно использовать; позже их стоит заменить настоящими записями.
"""
import os
import wave

import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio", "sfx")
rng = np.random.default_rng(317)  # 03:17


def t(seconds):
    return np.arange(int(SR * seconds)) / SR


def lowpass_periodic(signal, cutoff_hz):
    """Фильтр через FFT: результат остаётся периодичным (нужно для бесшовных петель)."""
    spectrum = np.fft.rfft(signal)
    freqs = np.fft.rfftfreq(len(signal), 1 / SR)
    spectrum *= 1 / (1 + (freqs / cutoff_hz) ** 4)
    return np.fft.irfft(spectrum, len(signal))


def envelope(n, attack, decay):
    x = np.arange(n) / SR
    return np.minimum(x / max(attack, 1e-4), 1.0) * np.exp(-x / decay)


def save(name, signal, peak=0.9):
    signal = np.asarray(signal, dtype=np.float64)
    signal = signal / (np.max(np.abs(signal)) + 1e-9) * peak
    data = (signal * 32767).astype("<i2")
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print(f"{path}: {len(signal) / SR:.2f}s")


def footstep():
    n = int(SR * 0.22)
    thump = np.sin(2 * np.pi * 85 * t(0.22)) * envelope(n, 0.003, 0.05)
    scuff = lowpass_periodic(rng.normal(size=n), 1400) * envelope(n, 0.002, 0.035)
    return thump * 0.9 + scuff * 0.6


def door_creak():
    d = 1.1
    x = t(d)
    freq = 190 + 60 * np.sin(2 * np.pi * 1.3 * x) + 25 * np.sin(2 * np.pi * 7.0 * x)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    saw = 2 * ((phase / (2 * np.pi)) % 1.0) - 1
    grain = (rng.random(len(x)) < 0.02) * 1.0
    grain = np.convolve(grain, np.hanning(60), "same")
    body = saw * (0.4 + 0.6 * np.clip(grain, 0, 1)) * np.sin(np.pi * x / d) ** 0.6
    return lowpass_periodic(body, 2200)


def heartbeat_loop():
    d = 1.0  # цикл; HorrorDirector ускоряет его через pitch_scale
    sig = np.zeros(int(SR * d))
    for start, amp in ((0.0, 1.0), (0.24, 0.7)):
        n = int(SR * 0.16)
        beat = np.sin(2 * np.pi * 48 * t(0.16)) * envelope(n, 0.004, 0.045) * amp
        i = int(start * SR)
        sig[i:i + n] += beat
    return sig


def drone_loop():
    d = 8.0
    x = t(d)
    tones = sum(a * np.sin(2 * np.pi * f * x) for f, a in ((41.0, 1.0), (55.25, 0.7), (82.125, 0.35), (110.5, 0.15)))
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * x)
    air = lowpass_periodic(rng.normal(size=len(x)), 350) * 0.6
    return tones * lfo + air


def music_box():
    # Своя короткая мелодия (пентатоника), без заимствований.
    notes = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 74]
    step = 0.32
    d = step * len(notes) + 1.0
    sig = np.zeros(int(SR * d))
    for i, midi in enumerate(notes):
        f = 440 * 2 ** ((midi - 69) / 12)
        n = int(SR * 1.2)
        x = t(1.2)
        tone = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x / 0.15)
        tone *= envelope(n, 0.002, 0.45)
        start = int(i * step * SR * (1 + 0.04 * (i % 3)))  # чуть «плывущий» механизм
        end = min(start + n, len(sig))
        sig[start:end] += tone[: end - start]
    return sig


def sting():
    d = 1.4
    x = t(d)
    swell = (x / d) ** 3
    noise = lowpass_periodic(rng.normal(size=len(x)), 3000) * swell
    cluster = sum(np.sin(2 * np.pi * f * x) for f in (233.0, 247.0, 311.0, 330.0)) * swell * 0.5
    sig = noise + cluster
    sig[-int(SR * 0.01):] *= np.linspace(1, 0, int(SR * 0.01))  # резкий обрыв
    return sig


def flicker_buzz():
    d = 0.5
    x = t(d)
    buzz = np.sign(np.sin(2 * np.pi * 100 * x)) * 0.3
    gate = (np.sin(2 * np.pi * 9 * x) > 0.2).astype(float)
    clicks = np.zeros(len(x))
    clicks[rng.integers(0, len(x), 10)] = 1.0
    return lowpass_periodic(buzz * gate, 1800) + clicks * 0.8


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    save("footstep.wav", footstep(), 0.7)
    save("door_creak.wav", door_creak(), 0.6)
    save("heartbeat_loop.wav", heartbeat_loop(), 0.9)
    save("drone_loop.wav", drone_loop(), 0.6)
    save("music_box.wav", music_box(), 0.6)
    save("sting.wav", sting(), 0.8)
    save("flicker_buzz.wav", flicker_buzz(), 0.5)
