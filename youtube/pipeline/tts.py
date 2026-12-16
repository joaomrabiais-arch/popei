"""Narration: one audio file per script segment.

python3 tts.py <episode_dir> [--draft] [--voice VOICE_ID] [--only id1,id2]
ElevenLabs (default): writes assets/audio/<id>.mp3 and <id>.json (character timings).
--draft: offline espeak-ng voice, only for checking timing and visuals.
The API key is injected by the network proxy; nothing is read from the environment.
"""
import base64, json, os, subprocess, sys, urllib.request, importlib.util

API = "https://api.elevenlabs.io/v1"
DEFAULT_VOICE = "onwK4e9ZLuTAKqWW03F9"  # "Daniel" premade: deep, documentary-style. Change per channel.
MODEL = "eleven_multilingual_v2"


def load_script(ep):
    spec = importlib.util.spec_from_file_location("script", os.path.join(ep, "script.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def eleven(text, voice, prev=None, nxt=None):
    body = {"text": text, "model_id": MODEL,
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True}}
    if prev: body["previous_text"] = prev
    if nxt: body["next_text"] = nxt
    req = urllib.request.Request(f"{API}/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_192",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    return base64.b64decode(d["audio_base64"]), d.get("alignment")


def espeak(text, path):
    wav = path.replace(".mp3", ".wav")
    subprocess.run(["espeak-ng", "-v", "en-us+m3", "-s", "158", "-w", wav, text], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "44100", "-b:a", "192k", path], check=True)
    os.remove(wav)


def main():
    ep = sys.argv[1]
    draft = "--draft" in sys.argv
    voice = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else DEFAULT_VOICE
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    segs = load_script(ep).SEGMENTS
    out = os.path.join(ep, "assets", "audio"); os.makedirs(out, exist_ok=True)
    tag = os.path.join(out, "PROVIDER")
    prev_provider = open(tag).read().strip() if os.path.exists(tag) else None
    provider = "espeak" if draft else "elevenlabs:" + voice
    for i, s in enumerate(segs):
        if only and s["id"] not in only:
            continue
        mp3 = os.path.join(out, s["id"] + ".mp3")
        if os.path.exists(mp3) and prev_provider == provider and not only:
            continue
        if draft:
            espeak(s["text"], mp3)
            if os.path.exists(mp3.replace(".mp3", ".json")): os.remove(mp3.replace(".mp3", ".json"))
        else:
            audio, align = eleven(s["text"], voice,
                                  segs[i - 1]["text"] if i else None,
                                  segs[i + 1]["text"] if i + 1 < len(segs) else None)
            open(mp3, "wb").write(audio)
            json.dump(align, open(mp3.replace(".mp3", ".json"), "w"))
        print("tts", s["id"], flush=True)
    open(tag, "w").write(provider)


if __name__ == "__main__":
    main()
