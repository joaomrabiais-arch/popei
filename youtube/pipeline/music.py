"""Generate an original, royalty-free ambient documentary bed (no samples).

python3 music.py <out.wav> [seconds]
Slow minor-key pads with a soft low pulse. Placeholder quality: swap for a track
from the YouTube Audio Library for a more polished sound.
"""
import sys, wave
import numpy as np

SR = 44100


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def pad(freqs, secs, rng):
    t = np.arange(int(secs * SR)) / SR
    out = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ph = rng.uniform(0, 2 * np.pi)
            ff = f * 2 ** (det / 12)
            # soft saw approximation: few harmonics, falling amplitude
            for h in range(1, 6):
                out += np.sin(2 * np.pi * ff * h * t + ph * h) / (h ** 1.6)
    env = np.minimum(1, t / 2.5) * np.minimum(1, (secs - t) / 2.5)
    return out * env / (len(freqs) * 3)


def main():
    path = sys.argv[1]; total = float(sys.argv[2]) if len(sys.argv) > 2 else 180
    rng = np.random.default_rng(7)
    # A minor: Am - F - C - G (voicings around A3)
    prog = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]]
    bar = 8.0
    n = int(np.ceil(total / bar)) + 1
    buf = np.zeros(int((n + 1) * bar * SR))
    for i in range(n):
        chord = [note(m) for m in prog[i % 4]]
        seg = pad(chord, bar + 3, rng)
        s = int(i * bar * SR); buf[s:s + len(seg)] += seg
        # low pulse: soft kick-like thump every half bar
        for k in range(4):
            t = np.arange(int(1.2 * SR)) / SR
            thump = np.sin(2 * np.pi * (55 * np.exp(-t * 6) + 38) * t) * np.exp(-t * 5) * 0.5
            p = s + int(k * bar / 4 * SR); buf[p:p + len(thump)] += thump[: len(buf) - p]
    # gentle low-pass via moving average and a simple feedback echo for space
    k = 9; buf = np.convolve(buf, np.ones(k) / k, mode="same")
    d = int(0.37 * SR)
    for _ in range(3):
        buf[d:] += 0.35 * buf[:-d]
    buf = buf[: int(total * SR)]
    buf /= np.max(np.abs(buf)) + 1e-9
    stereo = np.stack([buf, np.roll(buf, int(0.012 * SR))], axis=1) * 0.8
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    print("wrote", path)


if __name__ == "__main__":
    main()
