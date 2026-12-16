"""Cut babble/repetitions out of Chatterbox narration, using Whisper word timings.

    python pipeline/repair_cbx.py g20 en [--dry]

For each build*/cbx_<id>.mp3, aligns the transcript with the script text. Words the voice
added (not in the script at that point) are cut when they repeat what was just said or are
not script words at all. A natural pause replaces the cut. Keeps cbx_<id>.orig.mp3.
"""
import difflib, json, os, re, shutil, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montage  # noqa: E402

ep, lang = sys.argv[1], sys.argv[2]
dry = "--dry" in sys.argv
root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ep)
build = os.path.join(root, "build" if lang == "en" else "build_pt")
script = os.path.join(root, montage.LANGS[lang]["script"])
montage.LANG = lang
SR = 48000


def words_for(mp3, bid):
    cache = os.path.join(build, f"words_{bid}.json")
    return montage.words_of(mp3, cache)


def load(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


for b in montage.parse_script(script):
    bid = b["id"]
    mp3 = os.path.join(build, f"cbx_{bid}.mp3")
    if not os.path.exists(mp3):
        continue
    ws = words_for(mp3, bid)  # [(word, start, end), ...]
    want = montage.norm(re.sub(r"<break[^>]*>", " ", b["text"]))
    vocab = set(want)
    toks, owner = [], []  # normalized heard tokens -> index of heard word
    for i, (w, a, e) in enumerate(ws):
        for t in montage.norm(w):
            toks.append(t); owner.append(i)
    sm = difflib.SequenceMatcher(None, want, toks, autojunk=False)
    cuts = []
    for op, a1, a2, c1, c2 in sm.get_opcodes():
        if op != "insert":
            continue
        extra = toks[c1:c2]
        if len(extra) == 1 and len(extra[0]) <= 2 and extra[0] in vocab:
            continue  # a stray article ("o", "a", "e"): alignment noise, not babble
        if any(any(ch.isdigit() for ch in t) for t in extra):
            continue  # whisper digits for spoken numbers
        recent = set(toks[max(0, c1 - 10):c1] + toks[c2:c2 + 10])
        repeat = all(t in recent for t in extra)
        junk = sum(t not in vocab for t in extra) * 2 >= len(extra)
        if not (repeat or junk):
            continue
        i0, i1 = owner[c1], owner[c2 - 1]
        prev_end = ws[i0 - 1][2] if i0 > 0 else 0.0
        next_start = ws[i1 + 1][1] if i1 + 1 < len(ws) else None
        a = max(prev_end + 0.06, ws[i0][1] - 0.04)
        e = min(ws[i1][2] + 0.06, next_start - 0.03) if next_start is not None else ws[i1][2] + 0.25
        if e > a:
            cuts.append((a, e, " ".join(w for w, _, _ in ws[i0:i1 + 1])))
    if not cuts:
        continue
    print(bid, "; ".join(f"{a:.2f}-{e:.2f} '{t}'" for a, e, t in cuts))
    if dry:
        continue
    x = load(mp3)
    out, pos = [], 0
    for a, e, _ in cuts:
        ia, ie = int(a * SR), int(e * SR)
        seg = x[pos:ia].copy()
        f = min(len(seg), int(0.02 * SR))
        if f:
            seg[-f:] *= np.linspace(1, 0, f)
        out += [seg, np.zeros(int(0.12 * SR), np.float32)]
        pos = ie
    tail = x[pos:].copy()
    f = min(len(tail), int(0.02 * SR))
    if f:
        tail[:f] *= np.linspace(0, 1, f)
    out.append(tail)
    y = np.concatenate(out)
    orig = os.path.join(build, f"cbx_{bid}.orig.mp3")
    if not os.path.exists(orig):
        shutil.copy2(mp3, orig)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          "-c:a", "libmp3lame", "-q:a", "2", mp3], stdin=subprocess.PIPE)
    p.communicate(y.tobytes())
