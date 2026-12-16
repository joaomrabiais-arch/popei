"""Assemble the documentary: visuals + narration + music + subtitles.

python3 render.py <episode_dir> [--preview N]   (--preview renders only the first N segments)
Needs: assets/audio/<id>.mp3 (tts.py), assets/images/<key>.jpg (commons.py),
assets/maps/* (maps.py), assets/music.wav (music.py).
Writes out/video.mp4, out/subtitles.srt, out/chapters.txt.
"""
import importlib.util, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H, FPS = 1920, 1080, 30
GAP = 0.45            # silence after each segment (s)
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FONT_X = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
FONT_I = "/usr/share/fonts/opentype/inter/InterDisplay-MediumItalic.otf"
AMBER = (242, 169, 59); TEXT = (233, 238, 246); MUTED = (150, 163, 184); BG = (7, 13, 23)
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def font(path, size):
    if not os.path.exists(path):
        path = FONT_B
    return ImageFont.truetype(path, size)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd[:8]) + "\n" + r.stderr[-1500:])


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).strip())


def load_script(ep):
    spec = importlib.util.spec_from_file_location("script", os.path.join(ep, "script.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ cards (PIL)

def cover(im, w=W, h=H):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def bg_from(ep, key, darken=0.35, blur=6):
    p = os.path.join(ep, "assets", "images", f"{key}.jpg")
    if key and os.path.exists(p):
        im = cover(Image.open(p).convert("RGB"), W * 2, H * 2).filter(ImageFilter.GaussianBlur(blur * 2))
        im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.5)).enhance(darken)
        return im
    return Image.new("RGB", (W * 2, H * 2), BG)


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return lines


def card_title(part, heading):
    im = Image.new("RGB", (W * 2, H * 2), BG); d = ImageDraw.Draw(im)
    for y in range(H * 2):  # subtle vertical gradient
        c = int(7 + 10 * (1 - abs(y - H) / H))
        d.line([(0, y), (W * 2, y)], fill=(c, c + 6, c + 16))
    f1, f2 = font(FONT_B, 64), font(FONT_X, 190)
    d.text((W, H - 170), part, font=f1, fill=AMBER, anchor="mm")
    lines = wrap(d, heading, f2, W * 2 - 400)
    y0 = H + 40 - (len(lines) - 1) * 110
    for i, l in enumerate(lines):
        d.text((W, y0 + i * 220), l, font=f2, fill=TEXT, anchor="mm")
    d.rectangle([W - 90, H - 110, W + 90, H - 102], fill=AMBER)
    return im


def card_quote(ep, text, who, bgkey):
    im = bg_from(ep, bgkey, 0.28); d = ImageDraw.Draw(im)
    f = font(FONT_X, 190 if len(text) < 50 else 150)
    lines = wrap(d, "“" + text + "”", f, W * 2 - 520)
    lh = f.size * 1.18
    y0 = H - (len(lines) * lh) / 2 - 60
    d.rectangle([220, y0, 236, y0 + len(lines) * lh - 30], fill=AMBER)
    for i, l in enumerate(lines):
        d.text((300, y0 + i * lh), l, font=f, fill=TEXT)
    d.text((300, y0 + len(lines) * lh + 50), "— " + who, font=font(FONT_M, 64), fill=AMBER)
    return im


def card_stat(ep, big, small, bgkey=None):
    im = bg_from(ep, bgkey, 0.22) if bgkey else card_title("", "")
    if not bgkey:
        im = Image.new("RGB", (W * 2, H * 2), BG)
    d = ImageDraw.Draw(im)
    f = font(FONT_X, 330)
    while d.textlength(big, font=f) > W * 2 - 300:
        f = font(FONT_X, f.size - 20)
    d.text((W, H - 60), big, font=f, fill=AMBER, anchor="mm")
    d.text((W, H + 200), small.upper(), font=font(FONT_B, 72), fill=TEXT, anchor="mm")
    return im


def card_list(n, heading, line):
    im = Image.new("RGB", (W * 2, H * 2), BG); d = ImageDraw.Draw(im)
    d.text((300, H), n, font=font(FONT_X, 520), fill=AMBER, anchor="lm")
    d.text((780, H - 90), heading, font=font(FONT_X, 170), fill=TEXT, anchor="lm")
    d.text((790, H + 110), line, font=font(FONT_M, 76), fill=MUTED, anchor="lm")
    d.text((300, 220), "THE DEAL", font=font(FONT_B, 60), fill=MUTED)
    return im


def placeholder(ep, key):
    """Stand-in for a photo not downloaded yet: dimmed Arctic map + label of the intended photo."""
    im = Image.open(os.path.join(ep, "assets", "maps", "arctic.png")).convert("RGB").resize((W * 2, H * 2))
    im = ImageEnhance.Brightness(im).enhance(0.45); d = ImageDraw.Draw(im)
    d.rectangle([W * 2 - 900, H * 2 - 200, W * 2 - 80, H * 2 - 80], fill=(7, 13, 23))
    d.text((W * 2 - 860, H * 2 - 140), f"PHOTO: {key}", font=font(FONT_B, 56), fill=AMBER, anchor="lm")
    return im


def date_overlay(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(FONT_B, 40)
    tw = d.textlength(text, font=f)
    d.rectangle([70, 70, 70 + tw + 56, 140], fill=(7, 13, 23, 200))
    d.rectangle([70, 70, 78, 140], fill=AMBER + (255,))
    d.text((106, 105), text, font=f, fill=TEXT, anchor="lm")
    im.save(path)


# ------------------------------------------------------------------ clips (ffmpeg)

MOTION = {  # (z0, z1, x0, x1, y0, y1) in fractions of the free margin
    "in": (1.0, 1.14, .5, .5, .5, .5), "out": (1.14, 1.0, .5, .5, .5, .5),
    "left": (1.12, 1.12, .9, .1, .5, .5), "right": (1.12, 1.12, .1, .9, .5, .5),
    "up": (1.12, 1.12, .5, .5, .9, .1), "down": (1.12, 1.12, .5, .5, .1, .9),
    "slow": (1.0, 1.05, .5, .5, .5, .5),
}


def kenburns(src_png, out, seconds, motion="in", grade=True, fade_in=False):
    """Smooth pan/zoom: pre-scale to 2x then crop with eased expressions (no zoompan jitter)."""
    z0, z1, x0, x1, y0, y1 = MOTION[motion]
    n = max(1, round(seconds * FPS))
    e = f"(1-cos(PI*min(n/{n},1)))/2"  # ease in-out
    z = f"({z0}+({z1}-{z0})*{e})"
    cw, ch = f"(iw/{z})", f"(ih/{z})"
    x = f"(iw-{cw})*({x0}+({x1}-{x0})*{e})"
    y = f"(ih-{ch})*({y0}+({y1}-{y0})*{e})"
    vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
          f"crop=w='{cw}':h='{ch}':x='{x}':y='{y}',scale={W}:{H}:flags=lanczos,setsar=1")
    if grade:
        vf += ",eq=contrast=1.06:saturation=0.88:gamma=0.97,vignette=PI/5"
    if fade_in:
        vf += ",fade=t=in:st=0:d=0.35"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", src_png,
         "-vf", vf, "-t", f"{seconds:.3f}", *ENC, "-an", out])


def sequence(frames_dir, out, seconds):
    n = len([f for f in os.listdir(frames_dir) if f.endswith(".png")])
    hold = max(0, seconds - n / FPS)
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "%04d.png"),
         "-vf", f"scale={W}:{H},tpad=stop_mode=clone:stop_duration={hold:.3f},setsar=1",
         "-t", f"{seconds:.3f}", *ENC, "-an", out])


def overlay_date(clip, png, out, seconds):
    t = min(3.8, seconds)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-loop", "1", "-i", png, "-filter_complex",
         f"[1:v]format=rgba,fade=t=in:st=0.2:d=0.3:alpha=1,fade=t=out:st={t-0.4:.2f}:d=0.4:alpha=1[o];"
         f"[0:v][o]overlay=0:0:shortest=1", "-t", f"{seconds:.3f}", *ENC, out])


# ------------------------------------------------------------------ build

def plan(ep, segs):
    """Timeline: per segment, list of (visual, seconds)."""
    items = []
    for s in segs:
        a = os.path.join(ep, "assets", "audio", s["id"] + ".mp3")
        total = dur(a) + GAP
        w = s.get("w") or [1] * len(s["v"])
        tot_w = sum(w)
        shots = [(v, total * wi / tot_w) for v, wi in zip(s["v"], w)]
        items.append((s, total, shots))
    return items


def render_shot(ep, b, key, v, secs):
    out = os.path.join(b, f"{key}.mp4")
    if os.path.exists(out):
        return out
    kind = v[0]
    if kind == "img":
        src = os.path.join(ep, "assets", "images", v[1] + ".jpg")
        if not os.path.exists(src):
            src = os.path.join(b, f"{key}_missing.png")
            placeholder(ep, v[1]).save(src)
        kenburns(src, out, secs, v[2])
    elif kind == "map":
        seq = os.path.join(ep, "assets", "maps", v[1])
        if os.path.isdir(seq):
            sequence(seq, out, secs)
        else:
            kenburns(seq + ".png", out, secs, "slow", grade=False, fade_in=True)
    else:
        png = os.path.join(b, f"{key}.png")
        if kind == "title":
            im = card_title(v[1], v[2])
        elif kind == "quote":
            im = card_quote(ep, v[1], v[2], v[3])
        elif kind == "stat":
            im = card_stat(ep, v[1], v[2])
        elif kind == "list":
            im = card_list(v[1], v[2], v[3])
        im.save(png)
        kenburns(png, out, secs, "slow", grade=False, fade_in=True)
    return out


def srt_time(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def subtitles(ep, items, path):
    """Sentence-level cues. Uses ElevenLabs character timings when present, else proportional."""
    cues, t0 = [], 0.0
    for s, total, _ in items:
        text = s["text"]
        aj = os.path.join(ep, "assets", "audio", s["id"] + ".json")
        align = json.load(open(aj)) if os.path.exists(aj) else None
        speech = total - GAP
        parts = [m for m in re.finditer(r"[^.!?]+[.!?]+[\"”]?|[^.!?]+$", text)]
        for m in parts:
            st, en = m.start(), m.end()
            sent = m.group().strip()
            if not sent:
                continue
            if align and len(align.get("characters", [])) >= en:
                a, b = align["character_start_times_seconds"][st], align["character_end_times_seconds"][en - 1]
            else:
                a, b = speech * st / len(text), speech * en / len(text)
            # split long sentences into ~2 lines of 42 chars
            chunks, cur = [], ""
            for w_ in sent.split():
                if len(cur) + len(w_) + 1 > 84 and cur:
                    chunks.append(cur); cur = w_
                else:
                    cur = (cur + " " + w_).strip()
            chunks.append(cur)
            L = sum(len(c) for c in chunks)
            ca = a
            for c in chunks:
                cb = ca + (b - a) * len(c) / L
                cues.append((t0 + ca, t0 + cb, c))
                ca = cb
        t0 += total
    with open(path, "w") as f:
        for i, (a, b, c) in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{c}\n\n")


def main():
    ep = sys.argv[1]
    m = load_script(ep)
    segs = m.SEGMENTS
    if "--preview" in sys.argv:
        segs = segs[: int(sys.argv[sys.argv.index("--preview") + 1])]
    b = os.path.join(ep, "build"); o = os.path.join(ep, "out")
    if "--clean" in sys.argv:
        shutil.rmtree(b, ignore_errors=True)
    os.makedirs(b, exist_ok=True); os.makedirs(o, exist_ok=True)
    items = plan(ep, segs)

    jobs = []
    for s, total, shots in items:
        for j, (v, secs) in enumerate(shots):
            jobs.append((f"{s['id']}_{j}", v, secs, s.get("date") if j == 0 else None))
    print(f"{len(jobs)} shots, {sum(t for _, t, _ in items)/60:.2f} min", flush=True)

    def work(job):
        key, v, secs, date = job
        clip = render_shot(ep, b, key, v, secs)
        if date:
            dated = os.path.join(b, f"{key}_dated.mp4")
            if not os.path.exists(dated):
                png = os.path.join(b, f"{key}_date.png"); date_overlay(date, png)
                overlay_date(clip, png, dated, secs)
            clip = dated
        print("shot", key, flush=True)
        return clip

    with ThreadPoolExecutor(4) as ex:
        clips = list(ex.map(work, jobs))

    lst = os.path.join(b, "concat.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
    video = os.path.join(b, "video_noaudio.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

    # narration track with gaps
    alst = os.path.join(b, "audio.txt"); sil = os.path.join(b, "gap.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(GAP), sil])
    parts = []
    for s, _, _ in items:
        wav = os.path.join(b, f"{s['id']}_n.wav")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(ep, "assets", "audio", s["id"] + ".mp3"),
             "-ar", "44100", "-ac", "1", wav])
        parts += [wav, sil]
    open(alst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    narr = os.path.join(b, "narration.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", alst, narr])

    total = dur(video)
    music = os.path.join(ep, "assets", "music.wav")
    out = os.path.join(o, "preview.mp4" if "--preview" in sys.argv else "video.mp4")
    if os.path.exists(music):
        fc = (f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume=0.16,"
              f"afade=t=in:d=2,afade=t=out:st={total-4:.2f}:d=4[m];"
              f"[2:a]asplit=2[n1][n2];[m][n1]sidechaincompress=threshold=0.03:ratio=6:attack=80:release=600[md];"
              f"[n2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", music, "-i", narr, "-filter_complex", fc,
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", narr, "-map", "0:v", "-map", "1:a",
             "-af", "loudnorm=I=-14:TP=-1.5", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])

    subtitles(ep, items, os.path.join(o, "subtitles.srt"))
    # YouTube chapters from title cards
    t, ch = 0.0, ["00:00 Intro"]
    for s, total, shots in items:
        if shots[0][0][0] == "title":
            mm, ss = divmod(int(t), 60)
            ch.append(f"{mm:02d}:{ss:02d} {shots[0][0][2].strip('“”')}")
        t += total
    open(os.path.join(o, "chapters.txt"), "w").write("\n".join(ch) + "\n")
    print("done", out, f"{dur(out)/60:.2f} min")


if __name__ == "__main__":
    main()
