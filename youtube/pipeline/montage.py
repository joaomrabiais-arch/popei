"""Media-driven documentary montage (news-channel style).

Each narrated block gets a list of shots (video clips, photos, text cards) that are cut
to the block's narration length; SOT inserts play original sound with burned subtitles.
Narration: <ep>/audio/<block>.mp3 if present (ElevenLabs), else a Piper neural draft.

usage: python montage.py <ep_dir> [--only 01,02] [--draft-voice] [--no-render]
"""
import concurrent.futures as cf
import glob, hashlib, json, math, os, random, re, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FONT_X = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
AMBER = (242, 169, 59); RED = (226, 61, 52); WHITE = (245, 247, 250); MUTED = (170, 180, 195)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
STYLE_V = 2  # bump to re-render cards after a style change
GRADE = "eq=contrast=1.07:saturation=0.9:gamma=0.97,vignette=PI/5"
PIPER = os.path.join(os.path.dirname(__file__), "..", "g20", "assets", "piper", "en_US-ryan-high.onnx")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd)[:400] + "\n" + r.stderr[-1500:])
    return r.stdout


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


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
def ov_lower(name, sub, path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    fn, fs = font(FONT_X, 46), font(FONT_M, 30)
    w = max(d.textlength(name.upper(), font=fn), d.textlength(sub, font=fs)) + 70
    x, y = 90, H - 230
    d.rectangle([x, y, x + w, y + 118], fill=(8, 12, 20, 215))
    d.rectangle([x, y, x + 10, y + 118], fill=AMBER + (255,))
    d.text((x + 36, y + 14), name.upper(), font=fn, fill=WHITE)
    d.text((x + 36, y + 70), sub, font=fs, fill=AMBER)
    im.save(path)


def ov_caption(text, path, size=58, color=WHITE, y_frac=0.80):
    """Big burned caption (subtitle/quote style) at the bottom."""
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    f = font(FONT_X, size)
    lines = wrap(d, text, f, W - 300)
    lh = int(size * 1.22); total = lh * len(lines)
    y0 = int(H * y_frac - total / 2)
    grad = Image.new("L", (1, 256), 0)
    for i in range(256):
        grad.putpixel((0, i), int(200 * (i / 255) ** 1.6))
    im.paste(Image.new("RGBA", (W, 520), (0, 0, 0, 255)), (0, H - 520), grad.resize((W, 520)))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y0 + i * lh), ln, font=f, fill=color, stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(path)


def ov_credit(text, path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    f = font(FONT_M, 22)
    tw = d.textlength(text, font=f)
    d.text((W - tw - 40, 34), text, font=f, fill=(235, 235, 235, 190), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    im.save(path)


def ov_chapter(num, title, path):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    fa, fb = font(FONT_B, 34), font(FONT_X, 92)
    d.rectangle([0, 70, 30 + max(d.textlength(title.upper(), font=fb), 300) + 120, 260], fill=(8, 12, 20, 200))
    d.text((90, 88), f"CHAPTER {num}", font=fa, fill=AMBER)
    d.text((90, 132), title.upper(), font=fb, fill=WHITE)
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
        dd.text((x0 + 60, 180), "G20 PRESS CENTER", font=font(FONT_X, 44), fill=(20, 20, 20))
        dd.text((x0 + 60, 240), "Trump National Doral", font=font(FONT_M, 32), fill=(90, 90, 90))
        y = 340
        for a, b in spec["rows"]:
            dd.text((x0 + 60, y), a, font=font(FONT_B, 42), fill=(20, 20, 20))
            dd.text((W - x0 - 60 - dd.textlength(b, font=font(FONT_B, 42)), y), b, font=font(FONT_B, 42), fill=(20, 20, 20))
            y += 70
        dd.line([(x0 + 60, y + 10), (W - x0 - 60, y + 10)], fill=(20, 20, 20), width=3)
        dd.text((x0 + 60, y + 40), "ADD A TIP?", font=font(FONT_X, 46), fill=(180, 30, 30))
        for i, p in enumerate(["18%", "20%", "22%"]):
            bx = x0 + 60 + i * 230
            dd.rounded_rectangle([bx, y + 120, bx + 200, y + 210], 14, outline=(20, 20, 20), width=4)
            dd.text((bx + 100 - dd.textlength(p, font=font(FONT_X, 46)) / 2, y + 138), p, font=font(FONT_X, 46), fill=(20, 20, 20))
    elif kind == "vote":
        d.text((150, 150), spec["title"].upper(), font=font(FONT_X, 66), fill=AMBER)
        for i, (name, pct, col) in enumerate(spec["rows"]):
            y = 380 + i * 220
            d.text((150, y), name, font=font(FONT_X, 58), fill=WHITE)
            bw = int((W - 600) * pct / 100)
            d.rectangle([150, y + 80, 150 + bw, y + 150], fill=col)
            d.text((170 + bw, y + 78), f"{pct:.1f}%", font=font(FONT_X, 60), fill=WHITE)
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
    bg.save(out, quality=92)


def render_shot(job):
    out, secs = job["out"], job["secs"]
    if os.path.exists(out):
        return out
    fade = ",fade=t=in:st=0:d=0.25" if job.get("fade") else ""
    if job["type"] in ("photo", "card"):
        src = job["src"]
        if job["type"] == "photo":
            src = out + ".jpg"; compose_photo(job["src"], src)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{secs:.3f}", "-i", src]
        g = f"[0:v]scale={W*2}:{H*2},{motion_expr(job['seed'], secs)},{GRADE}{fade}[v0]"
    else:  # clip / sot
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{job.get('start', 0):.3f}", "-t", f"{secs:.3f}", "-i", job["src"]]
        g = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.25[bg];"
             f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
        if job["type"] == "clip":
            g += "," + motion_expr(job["seed"], secs)
        g += f",{GRADE}{fade}[v0]"
    for i, (png, a, b) in enumerate(job.get("ovs", [])):
        cmd += ["-i", png]
        g += f";[v{i}][{i+1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i+1}]"
    cmd += ["-filter_complex", g, "-map", f"[v{len(job.get('ovs', []))}]"]
    if job["type"] == "sot":
        cmd += ["-map", "0:a:0", "-af", "loudnorm=I=-17:TP=-2,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-ac", "2"]
    else:
        cmd += ["-an"]
    cmd += ["-t", f"{secs:.3f}"] + ENC + [out]
    run(cmd)
    if os.path.exists(out + ".jpg"):
        os.remove(out + ".jpg")
    return out


# ---------------------------------------------------------------- narration
def parse_script(path):
    t = open(path).read()
    blocks = []
    for m in re.finditer(r"## BLOCO (\w+) — ([^\n]*)\n---\n(.*?)\n---", t, re.S):
        blocks.append({"id": m.group(1), "title": m.group(2).strip().strip('"'), "text": m.group(3).strip()})
    return blocks


def piper_block(text, out, tmp):
    """Draft narration with real pauses from <break time="Xs" />."""
    parts = re.split(r'<break time="([\d.]+)s" />', text)
    wavs = []
    for i in range(0, len(parts), 2):
        chunk = " ".join(parts[i].split())
        if chunk:
            w = f"{tmp}_{i}.wav"
            subprocess.run([sys.executable, "-m", "piper", "-m", PIPER, "--length_scale", "1.04", "-f", w],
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


# ---------------------------------------------------------------- plan
def expand_shots(ep, shots, used):
    """Resolve 'photo:prefix*' to concrete files, rotating through unused ones."""
    out = []
    for s in shots:
        s = dict(s)
        if s.get("photo"):
            p = s["photo"]
            if "*" in p:
                cands = sorted(glob.glob(os.path.join(ep, "assets", "photos", p + ".jpg")))
                free = [c for c in cands if c not in used] or cands
                s["src"] = free[0]
            else:
                s["src"] = os.path.join(ep, "assets", "photos", p + ".jpg")
            used.add(s["src"]); s["type"] = "photo"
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


def main():
    ep = os.path.abspath(sys.argv[1])
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    sys.path.insert(0, ep)
    import edl  # noqa
    build = os.path.join(ep, "build"); os.makedirs(build, exist_ok=True)
    audio_dir = os.path.join(ep, "audio"); os.makedirs(audio_dir, exist_ok=True)
    blocks = {b["id"]: b for b in parse_script(os.path.join(ep, "ROTEIRO-ELEVENLABS.md"))}
    used = set(); segs = []; jobs = []; t = 0.0; music_marks = []
    chapters = []; chapter_n = 0
    for item in edl.TIMELINE:
        bid = item["id"]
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
                png = os.path.join(build, f"sotl_{bid}.png".replace("/", "_")); ov_lower(*s["lower"], png); ovs.append((png, 0.3, min(secs, 5.5)))
            if s.get("credit"):
                png = os.path.join(build, f"sotc_{bid}.png".replace("/", "_")); ov_credit(s["credit"], png); ovs.append((png, 0, secs))
            h = hashlib.md5(json.dumps(item, sort_keys=True).encode()).hexdigest()[:8]
            out = os.path.join(build, f"sot_{bid.replace('/', '_')}_{h}.mp4")
            jobs.append({"type": "sot", "src": src, "start": s["start"], "secs": secs, "ovs": ovs, "out": out, "seed": h, "fade": True})
            segs.append({"kind": "sot", "video": out, "secs": secs, "t": t, "music": item.get("music")})
            t += secs
            continue
        b = blocks[bid]
        mp3 = os.path.join(audio_dir, f"{bid}.mp3")
        draft = os.path.join(build, f"draft_{bid}.mp3")
        if not os.path.exists(mp3):
            if not os.path.exists(draft) or os.path.getmtime(draft) < os.path.getmtime(os.path.join(ep, "ROTEIRO-ELEVENLABS.md")):
                piper_block(b["text"], draft, os.path.join(build, f"tmp_{bid}"))
            mp3 = draft
        D = dur(mp3) + item.get("tail", 0.5)
        shots = expand_shots(ep, item["shots"], used)
        secs = allocate(shots, D)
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
            chapter_n += 1
            chapters.append((t, item["chapter"]))
        for k, (s, sd) in enumerate(zip(shots, secs)):
            h = hashlib.md5(json.dumps([s, round(sd, 2), STYLE_V if s["type"] == "card" else 0], sort_keys=True).encode()).hexdigest()[:8]
            out = os.path.join(build, f"{bid}_{k:02d}_{h}.mp4")
            ovs = []
            if k == 0 and item.get("chapter"):
                png = os.path.join(build, f"ch_{bid}.png"); ov_chapter(chapter_n, item["chapter"], png); ovs.append((png, 0.2, min(sd, 3.8)))
            if s.get("lower"):
                png = os.path.join(build, f"l_{bid}_{k}.png"); ov_lower(*s["lower"], png); ovs.append((png, 0.3, sd))
            if s.get("cap"):
                png = os.path.join(build, f"c_{bid}_{k}.png"); ov_caption(s["cap"], png, size=s.get("cap_size", 60)); ovs.append((png, 0.15, sd))
            if s.get("credit"):
                png = os.path.join(build, f"cr_{bid}_{k}.png"); ov_credit(s["credit"], png); ovs.append((png, 0, sd))
            job = {"type": s["type"], "secs": sd, "out": out, "seed": h, "ovs": ovs, "fade": k == 0}
            if s["type"] == "card":
                png = os.path.join(build, f"card_{bid}_{k}_{h}.png"); card(s, png); job["src"] = png
            else:
                job["src"] = s["src"]; job["start"] = s.get("start", 0)
            jobs.append(job)
            segs.append({"kind": "shot", "video": out, "secs": sd, "t": t})
            t += sd
        segs.append({"kind": "narr", "audio": mp3, "t": t - D, "music": item.get("music")})
    print(f"timeline {t/60:.2f} min, {len(jobs)} shots")
    if "--no-render" in sys.argv:
        return
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(render_shot, jobs))
    # ---- video track
    vlist = os.path.join(build, "concat.txt")
    open(vlist, "w").write("".join(f"file '{s['video']}'\n" for s in segs if "video" in s))
    tag = "_".join(only) if only else "full"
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
    # ---- music bed: one track per section, crossfaded, ducked under voice
    marks = [(s["t"], s["music"]) for s in segs if s.get("music")]
    if not marks or marks[0][0] > 0:
        marks.insert(0, (0.0, edl.MUSIC_DEFAULT))
    minputs, mfc, labels = [], "", []
    for i, (st, track) in enumerate(marks):
        en = marks[i + 1][0] if i + 1 < len(marks) else t
        ln = en - st + 2.0
        minputs += ["-stream_loop", "-1", "-i", os.path.join(ep, "assets", "music", track)]
        mfc += (f"[{i}:a]atrim=0:{ln:.2f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                f"afade=t=in:d=1.5,afade=t=out:st={ln-2.0:.2f}:d=2.0,adelay={int(st*1000)}|{int(st*1000)}[m{i}];")
        labels.append(f"[m{i}]")
    mfc += "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,volume=0.22[mus]"
    music = os.path.join(build, f"music_{tag}.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", *minputs, "-filter_complex", mfc, "-map", "[mus]", "-t", f"{t:.3f}", music])
    out = os.path.join(ep, "out"); os.makedirs(out, exist_ok=True)
    final = os.path.join(out, f"g20_{tag}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", voice, "-i", music, "-filter_complex",
         "[2:a][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
         "[1:a][duck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final])
    with open(os.path.join(out, "chapters.txt"), "w") as f:
        f.write("0:00 Intro\n")
        for tt, name in chapters:
            if tt > 1:
                f.write(f"{int(tt//60)}:{int(tt%60):02d} {name}\n")
    print("wrote", final, f"{dur(final)/60:.2f} min")


if __name__ == "__main__":
    main()
