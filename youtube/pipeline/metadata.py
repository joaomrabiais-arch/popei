"""YouTube upload package: out/youtube.md (titles, description, tags) and out/thumbnail.jpg.

python3 metadata.py <episode_dir>
"""
import importlib.util, json, os, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

FONT_X = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
AMBER = (242, 169, 59)


def load(ep):
    spec = importlib.util.spec_from_file_location("script", os.path.join(ep, "script.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def thumbnail(ep, out, lines=("DID TRUMP", "GET GREENLAND?")):
    im = Image.open(os.path.join(ep, "assets", "maps", "arctic.png")).convert("RGB")
    im = im.crop((700, 120, 700 + 3200, 120 + 1800)).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.25)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, 760, 720], fill=(7, 13, 23, 215))
    f = ImageFont.truetype(FONT_X, 112)
    y = 190
    for i, l in enumerate(lines):
        d.text((54, y), l, font=f, fill=AMBER if i == 1 else (255, 255, 255),
               stroke_width=4, stroke_fill=(0, 0, 0))
        y += 130
    d.rectangle([54, 150, 220, 162], fill=AMBER)
    im.save(out, quality=92)


def main():
    ep = sys.argv[1]; m = load(ep); o = os.path.join(ep, "out")
    chapters = open(os.path.join(o, "chapters.txt")).read().strip()
    credits = json.load(open(os.path.join(ep, "credits.json"))) if os.path.exists(os.path.join(ep, "credits.json")) else {}
    seen, cred_lines = set(), []
    for k, c in credits.items():
        if c["title"] in seen: continue
        seen.add(c["title"])
        cred_lines.append(f"- {c['title'][5:]}: {c['author'] or 'unknown'} ({c['license']}), {c['page']}")
    desc = f"""In December 2026, Donald Trump declared that America has Greenland "forever". But Greenland's flag still flies over Nuuk and Denmark still holds sovereignty. So what did the United States actually get?

This documentary follows America's 150-year pursuit of Greenland, from Seward and Truman's secret $100 million offer to the 2026 crisis, when European troops landed on the island, and the new US–Denmark–Greenland defense agreement. We explain what the deal actually says, and what it doesn't.

CHAPTERS
{chapters}

SOURCES
""" + "\n".join("- " + s for s in m.SOURCES) + """

MAPS: Natural Earth (public domain). MUSIC: original composition.
NARRATION: AI voice (ElevenLabs).
IMAGES (Wikimedia Commons):
""" + ("\n".join(cred_lines) or "- (to be filled in when the photos are downloaded)") + "\n"
    tags = ["Greenland", "Trump Greenland", "Greenland deal", "Denmark", "Arctic", "geopolitics", "Pituffik",
            "Golden Dome", "NATO", "GIUK gap", "rare earths", "documentary", "US foreign policy", "Greenland 2026"]
    titles = [m.TITLE, "Trump Says America Owns Greenland. Here's What the Deal Actually Says",
              "Why America Has Wanted Greenland for 150 Years"]
    md = "# YouTube upload package\n\n## Title options\n" + "\n".join(f"{i+1}. {t}" for i, t in enumerate(titles))
    md += "\n\n## Description\n\n```\n" + desc + "```\n\n## Tags\n\n```\n" + ", ".join(tags) + "\n```\n"
    open(os.path.join(o, "youtube.md"), "w").write(md)
    thumbnail(ep, os.path.join(o, "thumbnail.jpg"))
    print("wrote youtube.md and thumbnail.jpg")


if __name__ == "__main__":
    main()
