"""Thumbnails (EN/PT): collage of the summit's key moments. Frames come from assets/clips (see build/thumb)."""
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

B = "build/thumb/"
FX = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
W, H = 1280, 720


def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))


def make(lang):
    c = Image.new("RGB", (W, H))
    get = lambda n: Image.open(B + n + ".png").convert("RGB")
    c.paste(cover(get("trump"), 700, 720, 0.55, 0.2), (0, 0))
    c.paste(cover(get("lula"), 580, 360, 0.5, 0.7), (700, 0))
    c.paste(cover(get("merz"), 290, 360, 0.5, 0.3), (700, 360))
    c.paste(cover(get("lavrov"), 290, 360, 0.5, 0.4), (990, 360))
    c = ImageEnhance.Color(ImageEnhance.Contrast(c).enhance(1.15)).enhance(1.1)
    d = ImageDraw.Draw(c)
    for x, y, w, h in [(700, 0, 4, 720), (700, 358, 580, 4), (988, 360, 4, 360)]:
        d.rectangle([x, y, x + w, y + h], fill=(10, 10, 10))
    g = Image.new("L", (1, 300))
    for i in range(300):
        g.putpixel((0, i), int(235 * (i / 299) ** 1.3))
    c.paste(Image.new("RGB", (700, 300), (0, 0, 0)), (0, 420), g.resize((700, 300)))
    d = ImageDraw.Draw(c)
    t1, t2 = ("WHAT REALLY", "HAPPENED") if lang == "en" else ("O QUE ACONTECEU", "DE VERDADE")
    f = ImageFont.truetype(FX, 92 if lang == "en" else 68)
    d.text((34, 500), t1, font=f, fill="white", stroke_width=5, stroke_fill="black")
    d.text((34, 600), t2, font=f, fill=(242, 169, 59), stroke_width=5, stroke_fill="black")
    ft = ImageFont.truetype(FX, 40); tag = "G20 MIAMI"
    tw = d.textlength(tag, font=ft); d.rectangle([30, 30, 30 + tw + 36, 92], fill=(226, 61, 52)); d.text((48, 38), tag, font=ft, fill="white")
    fs = ImageFont.truetype(FX, 54); st = "$3 WATER" if lang == "en" else "ÁGUA US$3"
    sw = d.textlength(st, font=fs); x0 = 1270 - sw - 40
    d.rectangle([x0, 20, 1262, 96], fill=(242, 169, 59)); d.text((x0 + 20, 28), st, font=fs, fill=(10, 12, 18))
    c.save(f"out/thumbnail_{lang}.jpg", quality=92)


if __name__ == "__main__":
    make("en"); make("pt")
