"""Measure how far the (ducked) music sits under the narration.

    python pipeline/mixcheck.py g20 en

Re-creates the ducking of montage.py on the build's voice and music stems and reports,
for every 0.5 s window where the narrator speaks, voice level minus music level (dB).
"""
import os, subprocess, sys
import numpy as np

ep, tag = sys.argv[1], sys.argv[2]
root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ep)
build = os.path.join(root, "build" if tag == "en" else "build_pt")
voice = os.path.join(build, f"voice_{tag}.wav")
music = os.path.join(build, f"music_ducked_{tag}.wav")
for f in (voice, music):
    if not os.path.exists(f):
        sys.exit(f"missing {f}")
SR = 16000


def pcm(args):
    raw = subprocess.run(["ffmpeg", "-v", "error", *args, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


v = pcm(["-i", voice])
m = pcm(["-i", music])
n = min(len(v), len(m)) // (SR // 2) * (SR // 2)
rv = np.sqrt((v[:n].reshape(-1, SR // 2) ** 2).mean(1)) + 1e-9
rm = np.sqrt((m[:n].reshape(-1, SR // 2) ** 2).mean(1)) + 1e-9
speak = 20 * np.log10(rv) > 20 * np.log10(rv.max()) - 25
d = 20 * np.log10(rv[speak] / rm[speak])
print(f"{tag}: voice over music while speaking: median {np.median(d):.1f} dB, "
      f"worst 5% {np.percentile(d, 5):.1f} dB, min {d.min():.1f} dB ({speak.sum()} windows)")
bad = np.nonzero(speak)[0][d < 12]
if len(bad):
    print("  under 12 dB at:", ", ".join(f"{int(i/2//60)}:{int(i/2%60):02d}" for i in bad[:20]))
