"""Synthesized sound effects (no copyright): whoosh, hit (cinematic boom), riser, tick.

usage: python sfx.py <out_dir>
"""
import os, sys, wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def save(path, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = np.stack([x, x], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def lowpass(x, cutoff):
    """One-pole low-pass with time-varying cutoff (Hz array or scalar)."""
    c = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    a = np.exp(-2 * np.pi * c / SR)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y


def whoosh(d=0.75):
    n = int(SR * d); t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t ** 0.7) ** 2
    cut = 300 + 5000 * np.sin(np.pi * t) ** 2
    x = lowpass(rng.standard_normal(n), cut) * env
    return x - lowpass(x, 120)


def hit(d=2.2):
    n = int(SR * d); t = np.arange(n) / SR
    f = 55 * np.exp(-t * 1.6) + 32
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    noise = lowpass(rng.standard_normal(n), 900) * np.exp(-t * 9) * 0.9
    click = rng.standard_normal(n) * np.exp(-t * 80) * 0.3
    tail = lowpass(rng.standard_normal(n), 400) * np.exp(-t * 2.5) * 0.25
    return sub * 1.2 + noise + click + tail


def riser(d=1.6):
    n = int(SR * d); t = np.linspace(0, 1, n)
    env = t ** 2.2
    cut = 200 + 7000 * t ** 2
    x = lowpass(rng.standard_normal(n), cut) * env
    tone = np.sin(2 * np.pi * np.cumsum(220 + 660 * t ** 2) / SR) * env * 0.25
    return x + tone


def tick(d=0.12):
    n = int(SR * d); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 60) + rng.standard_normal(n) * np.exp(-t * 200) * 0.3


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fn in [("whoosh", whoosh), ("hit", hit), ("riser", riser), ("tick", tick)]:
        save(os.path.join(out, name + ".wav"), fn())
        print(name)
