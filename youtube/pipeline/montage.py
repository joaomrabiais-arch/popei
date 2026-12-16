"""Media-driven documentary montage (news-channel style), bilingual.

Each narrated block gets a list of shots (video clips, photos, text cards) that are cut
to the block's narration length; SOT inserts play original sound with burned subtitles.
Narration: <ep>/audio/<block>.mp3 (EN) or <ep>/audio/pt-<block>.mp3 (PT) if present
(ElevenLabs), else a Piper neural draft.
Hook captions ("keys") are placed on the exact word the narrator says, using Whisper word timestamps.
Sound design: whoosh+hit on cards, hit on chapters, tick on hook captions, riser into SOTs,
music dips under SOTs and is ducked under the voice.

usage: python montage.py <ep_dir> [--lang en|pt] [--only 01,02] [--no-render]
"""
import concurrent.futures as cf
import difflib, glob, hashlib, json, math, os, random, re, subprocess, sys, unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FONT_X = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
AMBER = (242, 169, 59); RED = (226, 61, 52); WHITE = (245, 247, 250); MUTED = (170, 180, 195)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
STYLE_V = 5  # bump to re-render after a style change
GRADE = "eq=contrast=1.07:saturation=0.9:gamma=0.97,vignette=PI/5"
HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = {
    "en": {"script": "ROTEIRO-ELEVENLABS.md", "audio": "{}.mp3", "piper": "en_US-ryan-high.onnx", "kokoro": ("am_michael", "en-us"), "whisper": "small.en",
           "chapter": "CHAPTER", "intro": "Intro"},
    "pt": {"script": "ROTEIRO-PT.md", "audio": "pt-{}.mp3", "piper": "pt_BR-faber-medium.onnx", "kokoro": ("pm_alex", "pt-br"), "whisper": "small",
           "chapter": "CAPÍTULO", "intro": "Introdução"},
}
LANG = "en"
KEY_SECS = 2.8
SFX_GAIN = {"whoosh": 0.30, "hit": 0.42, "tick": 0.28, "riser": 0.34}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd)[:400] + "\n" + r.stderr[-1500:])
    return r.stdout


_dur = {}


def dur(p):
    if p not in _dur:
        _dur[p] = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
    return _dur[p]


_h = {}


def vheight(p):
    if p not in _h:
        _h[p] = int(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height", "-of", "csv=p=0", p]).split()[0])
    return _h[p]


def loc(o):
    """Resolve bilingual {'en':..,'pt':..} values for the current language, recursively."""
    if isinstance(o, dict):
        if set(o) == {"en", "pt"}:
            return loc(o[LANG])
        return {k: loc(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return type(o)(loc(v) for v in o)
    return o


def font(p, s):
    return ImageFont.truetype(p, s)


def wrap(d, text, f, maxw):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            line = t
        else:
            out.append(line); line = w
    out.append(line)
    return out


# ---------------------------------------------------------------- overlays (transparent PNGs)
DARK = (10, 14, 24)


def shadowed(im, box, radius=10, alpha=120, off=6):
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).rounded_rectangle(
        [box[0] + off, box[1] + off, box[2] + off, box[3] + off], radius, fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))


def ov_lower(name, sub, path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    fn, fs = font(FONT_X, 46), font(FONT_B, 28)
    w = max(d.textlength(name.upper(), font=fn), d.textlength(sub.upper(), font=fs)) + 80
    x, y = 90, H - 250
    shadowed(im, [x, y, x + w, y + 124]); d = ImageDraw.Draw(im)
    d.rounded_rectangle([x, y, x + w, y + 124], 6, fill=DARK + (232,))
    d.rectangle([x, y, x + 10, y + 124], fill=AMBER + (255,))
    d.text((x + 38, y + 14), name.upper(), font=fn, fill=WHITE)
    d.text((x + 38, y + 76), sub.upper(), font=fs, fill=AMBER)
    im.save(path)


def ov_caption(text, path, size=58, color=WHITE, y_frac=0.80):
    """Bottom caption: text on a dark rounded plate; quotes get an amber bar."""
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    size = min(size, 56)
    f = font(FONT_X, size)
    lines = wrap(d, text, f, W - 420)
    lh = int(size * 1.25); total = lh * len(lines)
    grad = Image.new("L", (1, 256), 0)
    for i in range(256):
        grad.putpixel((0, i), int(150 * (i / 255) ** 1.8))
    im.paste(Image.new("RGBA", (W, 420), (0, 0, 0, 255)), (0, H - 420), grad.resize((W, 420)))
    tw = max(d.textlength(ln, font=f) for ln in lines)
    y0 = int(H * y_frac - total / 2)
    box = [(W - tw) / 2 - 44, y0 - 22, (W + tw) / 2 + 44, y0 + total + 14]
    shadowed(im, box); d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 10, fill=DARK + (215,))
    if text.lstrip().startswith(("\"", "“")) or color != WHITE:
        d.rectangle([box[0], box[1], box[0] + 9, box[3]], fill=AMBER + (255,))
    for i, ln in enumerate(lines):
        w_ = d.textlength(ln, font=f)
        d.text(((W - w_) / 2, y0 + i * lh), ln, font=f, fill=color)
    im.save(path)


def ov_credit(text, path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    f = font(FONT_M, 20)
    tw = d.textlength(text, font=f)
    d.text((W - tw - 36, H - 46), text, font=f, fill=(235, 235, 235, 170), stroke_width=2, stroke_fill=(0, 0, 0, 140))
    im.save(path)


def ov_chapter(num, title, path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    fa, fb = font(FONT_B, 32), font(FONT_X, 88)
    w = max(d.textlength(title.upper(), font=fb), 300) + 150
    shadowed(im, [0, 110, w, 300], radius=0); d = ImageDraw.Draw(im)
    d.rectangle([0, 110, w, 300], fill=DARK + (225,))
    d.rectangle([0, 110, 14, 300], fill=AMBER + (255,))
    d.text((70, 128), f"{LANGS[LANG]['chapter']} {num}", font=fa, fill=AMBER)
    d.text((70, 170), title.upper(), font=fb, fill=WHITE)
    im.save(path)


def ov_tag(text, path):
    """Small context label (who/where/when), top-left, news-ticker style."""
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    f = font(FONT_B, 24)
    tw = d.textlength(text, font=f)
    x, y = 40, 36
    d.rounded_rectangle([x, y, x + tw + 74, y + 44], 6, fill=DARK + (215,))
    d.ellipse([x + 18, y + 14, x + 34, y + 30], fill=RED + (255,))
    d.text((x + 48, y + 8), text, font=f, fill=WHITE)
    im.save(path)


def ov_ribbon(title, path):
    """Persistent top-right ribbon: where we are in the story."""
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    fa, fb = font(FONT_X, 22), font(FONT_B, 22)
    a, b = "G20 MIAMI", title.upper()
    wa, wb = d.textlength(a, font=fa), d.textlength(b, font=fb)
    x1 = W - 40; x0 = x1 - (wa + wb + 64); y = 36
    d.rounded_rectangle([x0, y, x1, y + 44], 6, fill=DARK + (200,))
    d.rounded_rectangle([x0, y, x0 + wa + 28, y + 44], 6, fill=AMBER + (255,))
    d.text((x0 + 14, y + 10), a, font=fa, fill=DARK)
    d.text((x0 + wa + 44, y + 10), b, font=fb, fill=WHITE)
    im.save(path)


def ov_key(text, path, low=False):
    """Hook caption: short punchy line, dark plate with amber accent, upper third (lower if a title is on screen)."""
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    f = font(FONT_X, 52)
    tw = d.textlength(text, font=f)
    y = 330 if low else 120
    x0 = (W - tw) / 2 - 46; box = [x0, y, x0 + tw + 92, y + 86]
    shadowed(im, box); d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 8, fill=DARK + (238,))
    d.rectangle([box[0], box[3] - 8, box[2], box[3]], fill=AMBER + (255,))
    d.text((x0 + 46, y + 12), text, font=f, fill=WHITE)
    im.save(path)


# ---------------------------------------------------------------- full-frame cards (RGB PNG)
def card_base():
    im = Image.new("RGB", (W, H), (9, 13, 22))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):  # subtle scanlines
        d.line([(0, y), (W, y)], fill=(12, 17, 28))
    return im, d


def card(spec, path):
    kind = spec["card"]
    im, d = card_base()
    if kind == "big":  # big statement, optional kicker
        if spec.get("kicker"):
            f = font(FONT_B, 40); t = spec["kicker"].upper()
            d.text(((W - d.textlength(t, font=f)) / 2, 300), t, font=f, fill=AMBER)
        f = font(FONT_X, spec.get("size", 120))
        lines = wrap(d, spec["text"], f, W - 260)
        lh = int(f.size * 1.12); y = (H - lh * len(lines)) / 2 + 30
        for ln in lines:
            d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=spec.get("color", WHITE)); y += lh
        if spec.get("sub"):
            f2 = font(FONT_M, 40)
            for i, ln in enumerate(wrap(d, spec["sub"], f2, W - 400)):
                d.text(((W - d.textlength(ln, font=f2)) / 2, y + 30 + i * 52), ln, font=f2, fill=MUTED)
    elif kind == "tweet":
        x0, y0, x1, y1 = 360, 250, 1560, 830
        d.rounded_rectangle([x0, y0, x1, y1], 28, fill=(20, 26, 38), outline=(48, 58, 78), width=3)
        d.ellipse([x0 + 50, y0 + 50, x0 + 150, y0 + 150], fill=(200, 40, 40))
        d.text((x0 + 180, y0 + 58), spec["who"], font=font(FONT_X, 44), fill=WHITE)
        d.text((x0 + 180, y0 + 112), spec["handle"], font=font(FONT_M, 32), fill=MUTED)
        f = font(FONT_X, 84)
        for i, ln in enumerate(wrap(d, spec["text"], f, x1 - x0 - 120)):
            d.text((x0 + 60, y0 + 220 + i * 100), ln, font=f, fill=WHITE)
        d.text((x0 + 60, y1 - 70), spec.get("foot", ""), font=font(FONT_M, 28), fill=MUTED)
    elif kind == "list":  # rows of (mark, text, color)
        d.text((150, 120), spec["title"].upper(), font=font(FONT_X, 70), fill=AMBER)
        f = font(FONT_B, 62); y = 290
        for mark, txt, col in spec["rows"]:
            cx, cy = 185, y + 38
            if mark == "✕":
                d.line([(cx - 26, cy - 26), (cx + 26, cy + 26)], fill=col, width=12)
                d.line([(cx - 26, cy + 26), (cx + 26, cy - 26)], fill=col, width=12)
            elif mark == "✓":
                d.line([(cx - 28, cy), (cx - 8, cy + 24), (cx + 30, cy - 28)], fill=col, width=12, joint="curve")
            else:
                d.text((150, y), mark, font=font(FONT_X, 66), fill=col)
            d.text((260, y), txt, font=f, fill=WHITE); y += 118
    elif kind == "bill":
        x0 = 620; d.rectangle([x0, 140, W - x0, 940], fill=(240, 238, 230))
        dd = ImageDraw.Draw(im)
        dd.text((x0 + 60, 180), spec.get("head", "G20 PRESS CENTER"), font=font(FONT_X, 44), fill=(20, 20, 20))
        dd.text((x0 + 60, 240), "Trump National Doral", font=font(FONT_M, 32), fill=(90, 90, 90))
        y = 340
        for a, b in spec["rows"]:
            dd.text((x0 + 60, y), a, font=font(FONT_B, 42), fill=(20, 20, 20))
            dd.text((W - x0 - 60 - dd.textlength(b, font=font(FONT_B, 42)), y), b, font=font(FONT_B, 42), fill=(20, 20, 20))
            y += 70
        dd.line([(x0 + 60, y + 10), (W - x0 - 60, y + 10)], fill=(20, 20, 20), width=3)
        dd.text((x0 + 60, y + 40), spec.get("tip", "ADD A TIP?"), font=font(FONT_X, 46), fill=(180, 30, 30))
        for i, p in enumerate(["18%", "20%", "22%"]):
            bx = x0 + 60 + i * 195
            dd.rounded_rectangle([bx, y + 120, bx + 175, y + 210], 14, outline=(20, 20, 20), width=4)
            dd.text((bx + 87 - dd.textlength(p, font=font(FONT_X, 46)) / 2, y + 138), p, font=font(FONT_X, 46), fill=(20, 20, 20))
    elif kind == "vote":
        d.text((150, 150), spec["title"].upper(), font=font(FONT_X, 66), fill=AMBER)
        for i, (name, pct, col) in enumerate(spec["rows"]):
            y = 380 + i * 220
            d.text((150, y), name, font=font(FONT_X, 58), fill=WHITE)
            bw = int((W - 600) * pct / 100)
            d.rectangle([150, y + 80, 150 + bw, y + 150], fill=col)
            pct_s = f"{pct:.1f}%" if LANG == "en" else f"{pct:.1f}%".replace(".", ",")
            d.text((170 + bw, y + 78), pct_s, font=font(FONT_X, 60), fill=WHITE)
    im.save(path)


# ---------------------------------------------------------------- shot renderers
def motion_expr(seed, secs):
    """Slow drift: zoom 1.04<->1.13 with a gentle pan (per-frame scale, then fixed-size crop)."""
    r = random.Random(seed)
    z0, z1 = (1.04, 1.13) if r.random() < 0.6 else (1.13, 1.04)
    dx, dy = r.choice([-1, 1]) * r.uniform(0.3, 0.9), r.uniform(-0.5, 0.5)
    e = f"min(t/{secs:.3f},1)"
    z = f"({z0}+({z1-z0:.4f})*{e})"
    x = f"(iw-{W})*(0.5+{dx/2:.3f}*({e}-0.5))"
    y = f"(ih-{H})*(0.5+{dy/2:.3f}*({e}-0.5))"
    return f"scale=w='2*trunc({W}*{z}/2)':h='2*trunc({H}*{z}/2)':eval=frame,crop={W}:{H}:x='{x}':y='{y}',setsar=1"


def ease(x):
    return x * x * (3 - 2 * x)


def still_frames(im, secs, seed):
    """Yield RGB frames of a slow, sub-pixel-smooth zoom/pan over `im` (PIL, any size)."""
    r = random.Random(seed)
    zmax = 1.07
    base = im.resize((int(W * zmax), int(H * zmax)), Image.LANCZOS)
    z0, z1 = (1.0, zmax) if r.random() < 0.6 else (zmax, 1.0)
    px, py = r.choice([-1, 1]) * r.uniform(0.3, 1.0), r.uniform(-0.6, 0.6)
    n = max(1, round(secs * FPS))
    for i in range(n):
        e = ease(i / max(1, n - 1))
        z = z0 + (z1 - z0) * e
        k = zmax / z                      # source pixels per output pixel (>= 1, close to 1: no aliasing)
        vw, vh = W * k, H * k
        mx, my = (base.width - vw) / 2, (base.height - vh) / 2
        x0 = mx + mx * px * (e - 0.5); y0 = my + my * py * (e - 0.5)
        yield base.transform((W, H), Image.AFFINE, (k, 0, x0, 0, k, y0), resample=Image.BICUBIC)


def compose_photo(src, out):
    """Whole photo on a blurred copy of itself (keeps ND photos uncropped), at 2x."""
    im = Image.open(src).convert("RGB")
    W2, H2 = W * 2, H * 2
    s = max(W2 / im.width, H2 / im.height)
    bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)).crop((0, 0, W2, H2))
    bg = bg.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.45))
    s2 = min(W2 * 0.92 / im.width, H2 * 0.92 / im.height)
    fg = im.resize((int(im.width * s2), int(im.height * s2)), Image.LANCZOS)
    bg.paste(fg, ((W2 - fg.width) // 2, (H2 - fg.height) // 2))
    return bg


def render_shot(job):
    out, secs = job["out"], job["secs"]
    if os.path.exists(out):
        return out
    fade = ",fade=t=in:st=0:d=0.25" if job.get("fade") else ""
    feed = None
    if job["type"] in ("photo", "card"):
        im = compose_photo(job["src"], None) if job["type"] == "photo" else Image.open(job["src"]).convert("RGB")
        feed = still_frames(im, secs, job["seed"])
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        g = f"[0:v]setsar=1,{GRADE}{fade}[v0]"
    else:  # clip / sot
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{job.get('start', 0):.3f}", "-t", f"{secs:.3f}", "-i", job["src"]]
        # low-res sources: denoise lightly, lanczos upscale, then sharpen (cheap "enhance")
        lowres = vheight(job["src"]) < 1000 or bool(job.get("crop"))
        pre = (f"crop={job['crop']}," if job.get("crop") else "") + ("hqdn3d=1.5:1.5:4:4," if lowres else "")
        post = ",unsharp=5:5:0.7:5:5:0.0" if lowres else ""
        g = (f"[0:v]{pre}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.25[bg];"
             f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos{post}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
        g += f",{GRADE}{fade}[v0]"
    for i, ov in enumerate(job.get("ovs", [])):
        png, a, b = ov[:3]; anim = ov[3] if len(ov) > 3 else None
        if not anim:
            cmd += ["-i", png]
            g += f";[v{i}][{i+1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i+1}]"
            continue
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{secs:.3f}", "-i", png]
        fo = max(a, b - 0.2)
        g += (f";[{i+1}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.2:alpha=1,fade=t=out:st={fo:.2f}:d=0.2:alpha=1[o{i}]")
        if anim == "pop":      # slide up
            xy = f"x=0:y='26*max(0,1-(t-{a:.2f})/0.22)'"
        elif anim == "left":   # slide in from the left
            xy = f"x='-60*max(0,1-(t-{a:.2f})/0.25)':y=0"
        else:
            xy = "x=0:y=0"
        g += f";[v{i}][o{i}]overlay={xy}:enable='between(t,{a:.2f},{b:.2f})'[v{i+1}]"
    cmd += ["-filter_complex", g, "-map", f"[v{len(job.get('ovs', []))}]"]
    if job["type"] == "sot":
        cmd += ["-map", "0:a:0", "-af", "loudnorm=I=-17:TP=-2,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-ac", "2"]
    else:
        cmd += ["-an"]
    cmd += ["-t", f"{secs:.3f}"] + ENC + [out]
    if feed is None:
        run(cmd)
        return out
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for fr in feed:
        p.stdin.write(fr.tobytes())
    p.stdin.close(); err = p.stderr.read(); p.wait()
    if p.returncode:
        raise RuntimeError(out + "\n" + err.decode()[-1500:])
    return out


MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.16"))  # bed level before ducking

UNDER_SPEECH_DB = 20.0  # music this far below the narrator while he speaks
UNDER_PAUSE_DB = 12.0   # and this far below his level in the gaps between phrases


def duck_music(voice, music, out):
    """Gain-ride the music bed against the narration so the voice always sits clearly on top."""
    sr, hop = 48000, 2400  # 50 ms frames
    v = pcm(voice, sr)
    m = pcm(music, sr, 2)
    n = min(len(v), len(m)) // hop
    vr = np.sqrt((v[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9
    mr = np.sqrt((m[: n * hop].mean(1).reshape(n, hop) ** 2).mean(1)) + 1e-9
    mr = np.convolve(mr, np.ones(8) / 8, mode="same")  # music loudness over ~0.4 s, not transients
    vdb = 20 * np.log10(vr)
    speech = vdb > vdb.max() - 32
    ref = np.median(vr[speech])  # the narrator's typical level
    # speech region, opened 0.2 s before a phrase and held 0.5 s after it
    sp = speech.copy()
    for k in range(1, 11):
        sp[:-k] |= speech[k:]
    for k in range(1, 4):
        sp[k:] |= speech[:-k]
    # follow the narrator's momentary level too, so softly spoken words are not covered (floor: 12 dB under ref)
    vs = np.convolve(vr, np.ones(6) / 6, mode="same")
    lvl = np.clip(vs, ref * 10 ** (-12 / 20), ref)
    target = np.where(sp, lvl * 10 ** (-UNDER_SPEECH_DB / 20), ref * 10 ** (-UNDER_PAUSE_DB / 20))
    g = np.minimum(1.0, target / mr)
    sm = np.empty_like(g); cur = g[0]
    for i, x in enumerate(g):  # fast down (100 ms), slow up (700 ms)
        cur += (x - cur) * (0.4 if x < cur else 0.07)
        sm[i] = cur
    gs = np.interp(np.arange(n * hop), np.arange(n) * hop + hop / 2, sm).astype(np.float32)
    y = m[: n * hop] * gs[:, None]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", out],
                   input=y.tobytes(), check=True)
    return out


# ---------------------------------------------------------------- narration
def parse_script(path):
    t = open(path).read()
    blocks = []
    for m in re.finditer(r"## BLOCO (\w+) — ([^\n]*)\n---\n(.*?)\n---", t, re.S):
        blocks.append({"id": m.group(1), "title": m.group(2).strip().strip('"'), "text": m.group(3).strip()})
    return blocks


def piper_block(text, out, tmp, model):
    """Draft narration with real pauses from <break time="Xs" />."""
    parts = re.split(r'<break time="([\d.]+)s" />', text)
    wavs = []
    for i in range(0, len(parts), 2):
        chunk = " ".join(parts[i].split())
        if chunk:
            w = f"{tmp}_{i}.wav"
            subprocess.run([sys.executable, "-m", "piper", "-m", model, "--length_scale", "1.04", "-f", w],
                           input=chunk, text=True, capture_output=True, check=True)
            wavs.append(w)
        if i + 1 < len(parts):
            s = f"{tmp}_{i}_s.wav"
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono",
                 "-t", parts[i + 1], s]); wavs.append(s)
    lst = tmp + ".txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(w)}'\n" for w in wavs))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-af", "aresample=48000", "-c:a", "libmp3lame", "-q:a", "2", out])
    for w in wavs + [lst]:
        os.remove(w)


_kokoro = None
SAY = {"pt": [(r"\bTrump\b", "Trâmp"), (r"\bJD\b", "Djêi Di"), (r"\bMar-a-Lago\b", "Már a Lágo")]}


def kokoro_block(text, out, ep):
    """Draft narration with a neural voice (Kokoro, local), honouring <break time="Xs" /> pauses."""
    global _kokoro
    from kokoro_onnx import Kokoro
    if _kokoro is None:
        d = os.path.join(ep, "assets", "kokoro")
        _kokoro = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    voice, lang = LANGS[LANG]["kokoro"]
    parts = re.split(r'<break time="([\d.]+)s" />', text)
    chunks, sr = [], 24000
    for i in range(0, len(parts), 2):
        chunk = " ".join(parts[i].split())
        for pat, rep in SAY.get(LANG, []):
            chunk = re.sub(pat, rep, chunk)
        if chunk:
            a, sr = _kokoro.create(chunk, voice=voice, speed=0.96, lang=lang)
            chunks.append(a.astype(np.float32))
        if i + 1 < len(parts):
            chunks.append(np.zeros(int(float(parts[i + 1]) * sr), np.float32))
    a = np.concatenate(chunks)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                          "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,aresample=48000",
                          "-c:a", "libmp3lame", "-q:a", "2", out], stdin=subprocess.PIPE)
    p.communicate(a.tobytes())


def pcm(path, sr=16000, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    return a.reshape(-1, ch) if ch > 1 else a


_whisper = None


def words_of(mp3, cache):
    """Word timestamps of a narration file (cached next to the build)."""
    sig = f"{os.path.getsize(mp3)}_{int(os.path.getmtime(mp3))}"
    if os.path.exists(cache):
        c = json.load(open(cache))
        if c.get("sig") == sig:
            return c["words"]
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel(LANGS[LANG]["whisper"], device="cpu", compute_type="int8")
    segs, _ = _whisper.transcribe(pcm(mp3), language=LANG, word_timestamps=True, beam_size=1, vad_filter=False)
    words = [(w.word, w.start, w.end) for s in segs for w in s.words]
    json.dump({"sig": sig, "words": words}, open(cache, "w"))
    return words


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", s).split()


def find_anchor(words, anchor):
    """Start time of the best fuzzy match of `anchor` in the word list (None if poor)."""
    toks = [(t, s) for w, s, _ in words for t in norm(w)]  # every token keeps its word's start time
    a = norm(anchor); n = len(a)
    best, bt = 0.0, None
    for i in range(len(toks)):
        cand = [t for t, _ in toks[i:i + n]]
        r = difflib.SequenceMatcher(None, " ".join(a), " ".join(cand)).ratio()
        if r > best:
            best, bt = r, toks[i][1]
    return bt if best >= 0.6 else None


def write_srt(words, path, maxw=8):
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
    cues, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or w[1] - cur[-1][2] > 0.6 or cur[-1][0].strip()[-1:] in ".?!"):
            cues.append(cur); cur = []
        cur.append(w)
    if cur:
        cues.append(cur)
    with open(path, "w") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{ts(c[0][1])} --> {ts(c[-1][2] + 0.25)}\n{''.join(w for w, _, _ in c).strip()}\n\n")


# ---------------------------------------------------------------- sound effects
def build_sfx(events, total, sfx_dir, out):
    sr = 48000
    buf = np.zeros((int(total * sr) + sr, 2), np.float32)
    cache = {}
    for t0, name in events:
        if name not in cache:
            cache[name] = pcm(os.path.join(sfx_dir, name + ".wav"), sr, 2) * SFX_GAIN[name]
        s = cache[name]; i = int(max(0.0, t0) * sr)
        j = min(len(buf), i + len(s))
        buf[i:j] += s[: j - i]
    buf = np.clip(buf[: int(total * sr)], -1, 1)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", out],
                         stdin=subprocess.PIPE)
    p.communicate(buf.tobytes())


# ---------------------------------------------------------------- plan
def expand_shots(ep, shots, used):
    """Resolve 'prefix-*' photos to concrete files, rotating through unused ones; prefer upscaled copies."""
    out = []
    for s in shots:
        s = dict(s)
        if s.get("photo"):
            p = s["photo"]
            if "*" in p:
                cands = sorted(glob.glob(os.path.join(ep, "assets", "photos", p + ".jpg")))
                free = [c for c in cands if c not in used] or cands
                src = free[0]
            else:
                src = os.path.join(ep, "assets", "photos", p + ".jpg")
            used.add(src)
            hq = os.path.join(ep, "assets", "photos_hq", os.path.basename(src))
            s["src"] = hq if os.path.exists(hq) else src
            s["type"] = "photo"
        elif s.get("clip"):
            s["src"] = os.path.join(ep, "assets", "clips", s["clip"]); s["type"] = "clip"
        elif s.get("card"):
            s["type"] = "card"
        out.append(s)
    return out


def allocate(shots, total):
    """Split block duration over shots by weight, respecting clip lengths."""
    wts = [s.get("w", 1.0) for s in shots]
    secs = [total * w / sum(wts) for w in wts]
    for _ in range(3):
        extra = 0.0; flex = []
        for i, s in enumerate(shots):
            if s["type"] == "clip":
                avail = (s.get("end") or dur(s["src"])) - s.get("start", 0)
                if secs[i] > avail:
                    extra += secs[i] - avail; secs[i] = avail
                    continue
            flex.append(i)
        if extra < 0.01 or not flex:
            break
        for i in flex:
            secs[i] += extra / len(flex)
    return secs


def allocate_synced(shots, total, anchor_at):
    """Like allocate(), but a shot with sync='<EN anchor>' starts on the word the narrator says."""
    marks = [(0, 0.0)]
    for i, s in enumerate(shots):
        ta = anchor_at.get(s.get("sync"))
        if i and ta is not None and ta - 0.12 > marks[-1][1] + 0.8 and ta < total - 0.8:
            marks.append((i, ta - 0.12))
    marks.append((len(shots), total))
    secs = []
    for (i0, t0), (i1, t1) in zip(marks, marks[1:]):
        seg = allocate(shots[i0:i1], t1 - t0)
        deficit = (t1 - t0) - sum(seg)
        if deficit > 0.01:  # clips too short: give the time to a still, or start a clip earlier
            j = next((k for k in range(len(seg)) if shots[i0 + k]["type"] != "clip"), None)
            if j is None:
                j = max(range(len(seg)), key=lambda k: seg[k])
                shots[i0 + j]["start"] = max(0.0, shots[i0 + j].get("start", 0) - deficit)
            seg[j] += deficit
        secs += seg
    return secs


def main():
    global LANG
    ep = os.path.abspath(sys.argv[1])
    if "--lang" in sys.argv:
        LANG = sys.argv[sys.argv.index("--lang") + 1]
    cfg = LANGS[LANG]
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    sys.path.insert(0, ep)
    import edl  # noqa
    build = os.path.join(ep, "build" if LANG == "en" else f"build_{LANG}"); os.makedirs(build, exist_ok=True)
    audio_dir = os.path.join(ep, "audio"); os.makedirs(audio_dir, exist_ok=True)
    script = os.path.join(ep, cfg["script"])
    piper = os.path.join(ep, "assets", "piper", cfg["piper"])
    blocks = {b["id"]: b for b in parse_script(script)}
    used = set(); segs = []; jobs = []; t = 0.0; sfx = []
    chapters = []; chapter_n = 0; chapter_now = None; srt_words = []
    for raw in edl.TIMELINE:
        bid = raw["id"]
        keys = [k[LANG] for k in raw.get("keys", [])]
        item = loc({k: v for k, v in raw.items() if k != "keys"})
        if only and bid.split("/")[0] not in only:
            continue
        if item.get("sot"):
            s = item
            src = os.path.join(ep, "assets", "clips", s["sot"])
            secs = s["end"] - s["start"]
            ovs = []
            for i, (a, b, txt) in enumerate(s.get("subs", [])):
                png = os.path.join(build, f"sot_{bid}_{i}.png".replace("/", "_"))
                ov_caption(txt, png, size=52, color=(255, 230, 120)); ovs.append((png, a, b - 0.06))
            if s.get("lower"):
                png = os.path.join(build, f"sotl_{bid}.png".replace("/", "_")); ov_lower(*s["lower"], png); ovs.append((png, 0.3, min(secs, 5.5), "left"))
            if s.get("credit"):
                png = os.path.join(build, f"sotc_{bid}.png".replace("/", "_")); ov_credit(s["credit"], png); ovs.append((png, 0, secs))
            if s.get("tag"):
                png = os.path.join(build, f"sott_{bid}.png".replace("/", "_")); ov_tag(s["tag"], png); ovs.append((png, 0.2, secs, "fade"))
            h = hashlib.md5(json.dumps([item, STYLE_V], sort_keys=True).encode()).hexdigest()[:8]
            out = os.path.join(build, f"sot_{bid.replace('/', '_')}_{h}.mp4")
            jobs.append({"type": "sot", "src": src, "start": s["start"], "secs": secs, "ovs": ovs, "out": out, "seed": h, "fade": True})
            segs.append({"kind": "sot", "video": out, "secs": secs, "t": t, "music": item.get("music")})
            sfx.append((t - 1.6, "riser"))
            t += secs
            continue
        b = blocks[bid]
        mp3 = os.path.join(audio_dir, cfg["audio"].format(bid))
        draft = os.path.join(build, f"draft_{bid}.mp3")
        cbx = os.path.join(build, f"cbx_{bid}.mp3")
        if not os.path.exists(mp3) and os.path.exists(cbx + ".md5") and \
                open(cbx + ".md5").read() == hashlib.md5(b["text"].encode()).hexdigest():
            mp3 = cbx  # Chatterbox narration (pipeline/voice_cbx.py), current with the script
        if not os.path.exists(mp3):
            if not os.path.exists(draft) or os.path.getmtime(draft) < os.path.getmtime(script):
                kokoro_block(b["text"], draft, ep)
            mp3 = draft
        D = dur(mp3) + item.get("tail", 0.5)
        # hook captions: time of each anchor phrase in this block's narration
        key_times = []; anchor_at = {}
        words = words_of(mp3, os.path.join(build, f"words_{bid}.json"))
        srt_words += [(w, t + a, t + b) for w, a, b in words]
        if keys:
            for anchor, text in keys:
                kt = find_anchor(words, anchor)
                if kt is None:
                    print(f"  [warn] {bid}: anchor not found: {anchor!r}")
                    continue
                key_times.append([kt, min(kt + KEY_SECS, D), text])
                anchor_at[raw["keys"][keys.index((anchor, text))]["en"][0]] = kt
            key_times.sort()
            for a_, b_ in zip(key_times, key_times[1:]):  # never two hooks on screen at once
                a_[1] = min(a_[1], b_[0] - 0.08)
        shots = expand_shots(ep, item["shots"], used)
        secs = allocate_synced(shots, D, anchor_at)
        # split long shots into 3-5 s cuts (consecutive footage / punch-ins) so the image never sits still
        sp, ss = [], []
        for s, sd in zip(shots, secs):
            n = max(1, math.ceil(sd / 4.6)) if s["type"] != "card" else max(1, math.ceil(sd / 6.0))
            for j in range(n):
                s2 = dict(s); s2["_part"] = j
                if j and s["type"] == "clip":
                    s2["start"] = s.get("start", 0) + j * sd / n
                if j:
                    s2.pop("lower", None)
                sp.append(s2); ss.append(sd / n)
        shots, secs = sp, ss
        if item.get("chapter"):
            chapter_now = item["chapter"]
            chapter_n += 1
            chapters.append((t, item["chapter"]))
            sfx.append((t, "hit"))
        t_block = t; off = 0.0
        for k, (s, sd) in enumerate(zip(shots, secs)):
            ovs, desc = [], []
            ch_end = min(sd, 3.8) if (k == 0 and item.get("chapter")) else 0.0
            if ch_end:
                png = os.path.join(build, f"ch_{bid}.png"); ov_chapter(chapter_n, item["chapter"], png); ovs.append((png, 0.2, ch_end, "left"))
                desc.append(["ch", item["chapter"], chapter_n])
            if s.get("tag"):
                png = os.path.join(build, f"t_{bid}_{k}.png"); ov_tag(s["tag"], png)
                a = ch_end + 0.2 if ch_end else 0.1
                if a < sd:
                    ovs.append((png, a, sd, "fade" if (k == 0 or ch_end) else None))
            if s.get("lower"):
                png = os.path.join(build, f"l_{bid}_{k}.png"); ov_lower(*s["lower"], png); ovs.append((png, 0.3, sd, "left"))
            if s.get("cap"):
                png = os.path.join(build, f"c_{bid}_{k}.png"); ov_caption(s["cap"], png, size=s.get("cap_size", 60)); ovs.append((png, 0.15, sd, "pop" if s["_part"] == 0 else None))
            if s.get("credit"):
                png = os.path.join(build, f"cr_{bid}_{k}.png"); ov_credit(s["credit"], png); ovs.append((png, 0, sd))
            for qi, (ka, kb, text) in enumerate(key_times):
                a, b2 = ka - off, kb - off
                if b2 <= 0.05 or a >= sd - 0.05:
                    continue
                a, b2 = max(0.0, a), min(sd, b2)
                if s["type"] == "card":
                    continue  # cards already carry their own text
                low = bool(ch_end and a < ch_end)
                png = os.path.join(build, f"k_{bid}_{qi}{'_lo' if low else ''}.png"); ov_key(text, png, low=low)
                ovs.append((png, a, b2, "pop" if a > 0.01 else None)); desc.append(["key", text, round(a, 2), round(b2, 2), low])
            if chapter_now and s["type"] != "card":
                png = os.path.join(build, f"rb_{chapter_n}.png"); ov_ribbon(chapter_now, png)
                ra = ch_end + 0.2 if ch_end else 0.0
                if ra < sd:
                    ovs.append((png, ra, sd)); desc.append(["rb", chapter_now, round(ra, 2)])
            h = hashlib.md5(json.dumps([s, round(sd, 2), STYLE_V, desc], sort_keys=True).encode()).hexdigest()[:8]
            out = os.path.join(build, f"{bid}_{k:02d}_{h}.mp4")
            job = {"type": s["type"], "secs": sd, "out": out, "seed": h, "ovs": ovs, "fade": k == 0}
            if s["type"] == "card":
                png = os.path.join(build, f"card_{bid}_{k}_{h}.png"); card(s, png); job["src"] = png
                if s["_part"] == 0:
                    sfx += [(t - 0.35, "whoosh"), (t, "hit")]
            else:
                job["src"] = s["src"]; job["start"] = s.get("start", 0); job["crop"] = s.get("crop")
            jobs.append(job)
            segs.append({"kind": "shot", "video": out, "secs": sd, "t": t,
                         "music": s.get("music") if s["_part"] == 0 else None})  # mood change inside a chapter
            t += sd; off += sd
        sfx += [(t_block + ka, "tick") for ka, _, _ in key_times]
        segs.append({"kind": "narr", "audio": mp3, "t": t_block, "music": item.get("music")})
    if not only:  # closed captions for YouTube (upload as a subtitle track)
        os.makedirs(os.path.join(ep, "out"), exist_ok=True)
        write_srt(srt_words, os.path.join(ep, "out", f"subtitles_{LANG}.srt"))
    print(f"[{LANG}] timeline {t/60:.2f} min, {len(jobs)} shots, {len(sfx)} sfx")
    if "--no-render" in sys.argv:
        return
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(render_shot, jobs))
    # ---- video track
    vlist = os.path.join(build, "concat.txt")
    open(vlist, "w").write("".join(f"file '{s['video']}'\n" for s in segs if "video" in s))
    tag = LANG + ("_" + "_".join(only) if only else "")
    video = os.path.join(build, f"video_{tag}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", vlist, "-c:v", "copy", "-an", video])
    # ---- narration + SOT audio track
    inputs, parts = [], []
    for s in segs:
        if s["kind"] == "narr":
            inputs += ["-i", s["audio"]]; parts.append(s["t"])
        elif s["kind"] == "sot":
            inputs += ["-i", s["video"]]; parts.append(s["t"])
    fc = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(p*1000)}|{int(p*1000)}[a{i}];" for i, p in enumerate(parts))
    fc += "".join(f"[a{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0:dropout_transition=0[voice]"
    voice = os.path.join(build, f"voice_{tag}.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[voice]", "-t", f"{t:.3f}", voice])
    # ---- music bed: one track per section, crossfaded, dipped under SOTs, later ducked under voice
    marks = sorted(((s["t"], s["music"]) for s in segs if s.get("music")), key=lambda m: m[0])
    if not marks or marks[0][0] > 0:
        marks.insert(0, (0.0, edl.MUSIC_DEFAULT))
    dedup = []
    for st, track in marks:  # consecutive blocks with the same track keep playing instead of restarting
        if not dedup or dedup[-1][1] != track:
            dedup.append((st, track))
    marks = dedup
    minputs, mfc, labels = [], "", []
    for i, (st, track) in enumerate(marks):
        en = marks[i + 1][0] if i + 1 < len(marks) else t
        ln = en - st + 0.4  # old track fades out slowly (radio-style) and is gone as the next mood starts
        mp = os.path.join(ep, "assets", "music", track)
        a_ = pcm(mp, 8000)
        # skip a quiet intro: start where the track first reaches ~-10 dB of its average level
        w_ = a_[: len(a_) // 4000 * 4000].reshape(-1, 4000)
        r_ = np.sqrt((w_ ** 2).mean(1))
        hot = np.nonzero(r_ > 0.3 * np.sqrt(np.mean(a_ ** 2)))[0]
        off = max(0.0, hot[0] * 0.5 - 0.3) if len(hot) else 0.0
        a_ = a_[int(off * 8000):]
        minputs += ["-ss", f"{off:.2f}", "-stream_loop", "-1", "-i", mp]
        gain = -17.0 - 20 * math.log10(float(np.sqrt(np.mean(a_ ** 2))) + 1e-9)  # every track to the same loudness
        mfc += (f"[{i}:a]atrim=0:{ln:.2f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={gain:.1f}dB,"
                f"afade=t=in:d=1.2,afade=t=out:st={max(0.5, ln-4.0):.2f}:d={min(4.0, ln-0.5):.2f},adelay={int(st*1000)}|{int(st*1000)}[m{i}];")
        labels.append(f"[m{i}]")
    dips = "".join(
        f",volume='1-0.75*clip((t-{s['t']-0.6:.2f})/0.6,0,1)*clip(({s['t']+s['secs']+0.6:.2f}-t)/0.6,0,1)':eval=frame"
        for s in segs if s["kind"] == "sot")
    mfc += "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,acompressor=threshold=0.06:ratio=3:attack=80:release=600:makeup=1.6,volume={MUSIC_VOL}{dips}[mus]"
    music = os.path.join(build, f"music_{tag}.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", *minputs, "-filter_complex", mfc, "-map", "[mus]", "-t", f"{t:.3f}", music])
    music = duck_music(voice, music, os.path.join(build, f"music_ducked_{tag}.wav"))
    # ---- sound effects
    fx = os.path.join(build, f"sfx_{tag}.wav")
    build_sfx(sfx, t, os.path.join(ep, "assets", "sfx"), fx)
    out = os.path.join(ep, "out"); os.makedirs(out, exist_ok=True)
    final = os.path.join(out, f"g20_{tag}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", voice, "-i", music, "-i", fx, "-filter_complex",
         "[1:a][2:a][3:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final])
    with open(os.path.join(out, f"chapters_{LANG}.txt"), "w") as f:
        f.write(f"0:00 {cfg['intro']}\n")
        for tt, name in chapters:
            if tt > 1:
                f.write(f"{int(tt//60)}:{int(tt%60):02d} {name}\n")
    print("wrote", final, f"{dur(final)/60:.2f} min")


if __name__ == "__main__":
    main()
