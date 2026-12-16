"""Narration with Chatterbox Multilingual (Resemble AI, MIT licence), run in its own venv.

    /home/user/cbx/bin/python pipeline/voice_cbx.py g20 --lang en [--only 01,02]

Writes <episode>/build[_pt]/cbx_<id>.mp3 plus a .md5 of the block text; montage.py uses
these when they match the current script and no ElevenLabs MP3 is present.
The timbre comes from a short reference clip (assets/voice_ref_<lang>.wav), which is a
synthetic Kokoro voice, not a real person.
"""
import argparse, difflib, hashlib, os, re, subprocess, sys, time, unicodedata
import numpy as np

VOICE = {"en": "ref", "pt": "default"}  # chosen by the user from the samples
LANGS = {"en": ("ROTEIRO-ELEVENLABS.md", "build"), "pt": ("ROTEIRO-PT.md", "build_pt")}
SAY = {
    "en": [(r"\bG20\b", "G twenty"), (r"\bG7\b", "G seven"), (r"\b2019\b", "twenty nineteen"),
           (r"\b2025\b", "twenty twenty-five"), (r"\b2026\b", "twenty twenty-six")],
    "pt": [(r"\bG20\b", "Gê vinte"), (r"\bG7\b", "Gê sete"), (r"\b2019\b", "dois mil e dezenove"),
           (r"\b2025\b", "dois mil e vinte e cinco"), (r"\b2026\b", "dois mil e vinte e seis"),
           (r"\bJD\b", "Djêi Di"), (r"\bMar-a-Lago\b", "Már a Lágo")],
}


_asr = None


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", t).split()


def check(w, sr, text, lang):
    """Whisper the take and score it against the text: penalises missing words AND extra babble."""
    global _asr
    from faster_whisper import WhisperModel
    import librosa
    if _asr is None:
        _asr = WhisperModel("small", device="cpu", compute_type="int8")
    a16 = librosa.resample(w, orig_sr=sr, target_sr=16000)
    segs, _ = _asr.transcribe(a16, language=lang, beam_size=1, condition_on_previous_text=False)
    heard = norm(" ".join(x.text for x in segs))
    want = norm(text)
    NUMW = {"one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "twenty", "thirty",
            "hundred", "thousand", "million", "billion", "nineteen", "seventeen", "eighteen", "dollar", "dollars",
            "um", "uma", "dois", "duas", "tres", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "vinte",
            "trinta", "cem", "mil", "milhoes", "bilhoes", "dezenove", "dezessete", "dezoito", "dolar", "dolares",
            "percent", "por", "cento", "ge", "e", "and"}
    # whisper writes numbers as digits ("$3", "G20"): ignore numbers on both sides
    num = lambda ws: [x for x in ws if not any(c.isdigit() for c in x) and x not in NUMW]
    return difflib.SequenceMatcher(None, num(want), num(heard)).ratio()


def parse_script(path):
    t = open(path).read()
    return [(m.group(1), m.group(3).strip())
            for m in re.finditer(r"## BLOCO (\w+) — ([^\n]*)\n---\n(.*?)\n---", t, re.S)]


def sentences(chunk):
    # keep quotes with their sentence; split after . ! ? followed by space + capital/quote
    parts = re.split(r'(?:(?<=[.!?])|(?<=[.!?]["”]))\s+(?=["“A-ZÁÉÍÓÚÂÊÔÃÕÇ])', chunk)
    out = []
    for p in parts:  # merge tiny fragments so the model keeps a natural flow
        if out and len(out[-1]) < 25:
            out[-1] += " " + p
        else:
            out.append(p)
    return [p for p in out if p.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode"); ap.add_argument("--lang", default="en"); ap.add_argument("--only", default="")
    a = ap.parse_args()
    ep = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), a.episode)
    script, bdir = LANGS[a.lang]
    build = os.path.join(ep, bdir); os.makedirs(build, exist_ok=True)
    ref = os.path.join(ep, "assets", f"voice_ref_{a.lang}.wav")
    only = set(filter(None, a.only.split(",")))
    todo = []
    for bid, text in parse_script(os.path.join(ep, script)):
        if only and bid not in only:
            continue
        out = os.path.join(build, f"cbx_{bid}.mp3")
        h = hashlib.md5(text.encode()).hexdigest()
        if os.path.exists(out) and os.path.exists(out + ".md5") and open(out + ".md5").read() == h:
            continue
        todo.append((bid, text, out, h))
    if not todo:
        print("nothing to do"); return
    import torch
    torch.set_num_threads(int(os.environ.get("CBX_THREADS", "2")))
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    if VOICE[a.lang] == "ref":  # EN: timbre from the synthetic reference clip; PT: Chatterbox's built-in voice
        model.prepare_conditionals(ref, exaggeration=0.55)
    sr = model.sr
    for bid, text, out, h in todo:
        t0 = time.time()
        # short pauses (<= 0.4 s) are left to punctuation: tiny fragments make the model babble
        text = re.sub(r'\s*<break time="0\.[1-4]s" />\s*', " ", text)
        parts = re.split(r'<break time="([\d.]+)s" />', text)
        chunks = []
        for i in range(0, len(parts), 2):
            chunk = " ".join(parts[i].split())
            for pat, rep in SAY[a.lang]:
                chunk = re.sub(pat, rep, chunk)
            for s in sentences(chunk):
                best = None
                for seed in (1234, 7, 99, 2024, 31337):
                    torch.manual_seed(seed)
                    w = model.generate(s, language_id=a.lang, exaggeration=0.55, cfg_weight=0.45, temperature=0.7)
                    w = w.squeeze().cpu().numpy().astype(np.float32)
                    sc = check(w, sr, s, a.lang)
                    if best is None or sc > best[0]:
                        best = (sc, w)
                    if sc >= 0.8:
                        break
                sc, w = best
                if sc < 0.8:
                    print(f"  ! {bid} best {sc:.2f}: {s}", flush=True)
                # trim the model's leading/trailing near-silence, then a short natural gap
                nz = np.nonzero(np.abs(w) > 0.01)[0]
                if len(nz):
                    w = w[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
                chunks += [w, np.zeros(int(0.18 * sr), np.float32)]
            if i + 1 < len(parts):
                chunks.append(np.zeros(int(float(parts[i + 1]) * sr), np.float32))
        audio = np.concatenate(chunks)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                              "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,aresample=48000",
                              "-c:a", "libmp3lame", "-q:a", "2", out], stdin=subprocess.PIPE)
        p.communicate(audio.tobytes())
        open(out + ".md5", "w").write(h)
        print(f"{a.lang} {bid}: {len(audio)/sr:.1f}s audio in {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
