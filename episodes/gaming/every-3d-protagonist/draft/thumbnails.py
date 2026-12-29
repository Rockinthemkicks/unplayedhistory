"""Three thumbnail concepts built around the six protagonists (free, local).

Recognisable characters need official artwork. Nothing is downloaded and no AI likeness of a Rockstar character is
generated: each concept has six art slots that take PNG cut-outs from assets/thumb_art/<slot>.png, registered in
assets/provenance.json with their source and rights (kind user_screenshot). An empty slot renders as a labelled
placeholder, so the layouts can be judged now.
Usage: python3 episodes/gaming/every-3d-protagonist/draft/thumbnails.py [out_dir]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.getcwd())
from modules.gaming.brand import load_brand

EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1280, 720
SLOTS = ["vic", "tommy", "cj", "toni", "mike", "claude"]
LABEL = {"vic": "VIC", "tommy": "TOMMY", "cj": "CJ", "toni": "TONI", "mike": "MIKE", "claude": "CLAUDE"}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default()


def art(slot):
    """The registered cut-out for a slot, or None."""
    prov = os.path.join(EP, "assets", "provenance.json")
    if os.path.exists(prov):
        for a in json.load(open(prov)).get("assets", []):
            if a.get("id") == f"thumb_{slot}" and a.get("kind") == "user_screenshot":
                path = os.path.join(EP, a["path"])
                if os.path.exists(path):
                    return Image.open(path).convert("RGBA")
    return None


def background(top, bottom):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    return img


def place(img, slot, box, outline):
    x0, y0, x1, y1 = box
    a = art(slot)
    d = ImageDraw.Draw(img)
    if a:
        a.thumbnail((x1 - x0, y1 - y0))
        img.paste(a, (x0 + (x1 - x0 - a.width) // 2, y1 - a.height), a)
    else:
        d.rounded_rectangle(box, radius=18, outline=outline, width=4)
        d.text(((x0 + x1) // 2, (y0 + y1) // 2 - 14), LABEL[slot], font=font(30), fill=outline, anchor="mm")
        d.text(((x0 + x1) // 2, (y0 + y1) // 2 + 22), "official art", font=font(18), fill=outline, anchor="mm")


def headline(img, lines, xy, size, fill, stroke=(0, 0, 0), anchor="la"):
    d = ImageDraw.Draw(img)
    x, y = xy
    for line in lines:
        d.text((x, y), line, font=font(size), fill=fill, stroke_width=max(3, size // 14), stroke_fill=stroke, anchor=anchor)
        y += int(size * 1.08)


def tag(img, text, brand):
    d = ImageDraw.Draw(img)
    f = font(26)
    tw = d.textlength(text, font=f)
    d.rectangle([40, H - 70, 40 + tw + 30, H - 30], fill=brand["colors"]["accent"])
    d.text((55, H - 50), text, font=f, fill=(15, 15, 20), anchor="lm")


def concept_what_happened(brand):
    """Six faces in a row, a question mark over each: curiosity."""
    img = background((20, 18, 40), (90, 20, 70))
    w = (W - 80) // 6
    for i, s in enumerate(SLOTS):
        place(img, s, (40 + i * w + 8, 250, 40 + (i + 1) * w - 8, 620), (230, 230, 240))
    headline(img, ["WHAT HAPPENED", "TO THEM?"], (W // 2, 40), 92, (255, 255, 255), anchor="ma")
    tag(img, "UNPLAYED HISTORY · GTA 3D ERA", brand)
    return img


def concept_every(brand):
    """Big text left, the six as a tight group right: the promise of the whole set."""
    img = background((10, 30, 45), (0, 90, 110))
    for i, s in enumerate(SLOTS):
        col, row = i % 3, i // 3
        place(img, s, (690 + col * 190, 70 + row * 300, 870 + col * 190, 350 + row * 300), (240, 240, 240))
    headline(img, ["EVERY", "GTA", "PROTAGONIST"], (44, 160), 74, brand["colors"]["accent"])
    tag(img, "3D ERA · 1984-2001", brand)
    return img


def concept_six_lives(brand):
    """Six vertical strips, one per protagonist, text across the middle: a single shared world."""
    img = background((25, 15, 30), (40, 15, 35))
    w = W // 6
    for i, s in enumerate(SLOTS):
        place(img, s, (i * w + 6, 30, (i + 1) * w - 6, H - 30), (200, 200, 210))
    band = Image.new("RGBA", (W, 190), (0, 0, 0, 170))
    img.paste(band, (0, H // 2 - 95), band)
    headline(img, ["SIX LIVES. ONE WORLD."], (W // 2, H // 2 - 50), 88, (255, 255, 255), anchor="ma")
    tag(img, "UNPLAYED HISTORY", brand)
    return img


def main(out_dir=None):
    out_dir = out_dir or os.path.join(EP, "out", "thumbnails")
    os.makedirs(out_dir, exist_ok=True)
    brand = load_brand()
    made = []
    for name, fn in [("thumb_1_what_happened_to_them.png", concept_what_happened),
                     ("thumb_2_every_gta_protagonist.png", concept_every),
                     ("thumb_3_six_lives_one_world.png", concept_six_lives)]:
        path = os.path.join(out_dir, name)
        fn(brand).save(path)
        made.append(path)
    print("\n".join(made))
    missing = [s for s in SLOTS if art(s) is None]
    if missing:
        print("art slots still empty (placeholders shown):", ", ".join(missing))
    return made


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
