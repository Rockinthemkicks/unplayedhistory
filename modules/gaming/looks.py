"""
Per-game visual looks (config/looks.json): a colour grade applied locally to images that already
exist, plus the accent colour for drawn graphics, the chapter-card tint and the music bed.

Grading is free and cached by (image bytes, look settings), so paid images are never regenerated
to change a look. Which look a picture gets: the visual's own 'look', else the production's
'chapter_looks' entry for its chapter, else 'neutral' (no grade: the original behavior).
"""
import hashlib
import json
import os

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOOKS_PATH = os.path.join(ROOT, "config", "looks.json")
GRADE_VERSION = "2"  # bump when grade() changes, to invalidate graded copies
_cache = {}


def load_looks(path=LOOKS_PATH):
    if path not in _cache:
        with open(path) as f:
            _cache[path] = json.load(f)["looks"]
    return _cache[path]


def get(name):
    looks = load_looks()
    if name not in looks:
        raise ValueError(f"unknown look {name!r}; looks: {', '.join(sorted(looks))}")
    return looks[name]


def hex_rgb(value, default=(217, 180, 90)):
    if isinstance(value, (list, tuple)):
        return tuple(int(x) for x in value[:3])
    if isinstance(value, str) and value.startswith("#") and len(value) == 7:
        return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(default)


def look_for(prod, chapter_id, visual=None):
    """The look name for a visual in a chapter (visual 'look' > production chapter_looks > neutral)."""
    if visual and visual.get("look"):
        return visual["look"]
    return (prod.get("chapter_looks") or {}).get(chapter_id or "", "neutral")


def prompt_suffix(prod, chapter_id, visual=None):
    """Text added to a NEW image prompt for its look; only when the production opts in with
    "look_prompts": true, because a changed prompt means a new paid image."""
    if not prod.get("look_prompts"):
        return ""
    return get(look_for(prod, chapter_id, visual)).get("prompt", "")


def grade(img, g):
    """Applies a grade dict (see config/looks.json) to a PIL RGB image."""
    if not g:
        return img
    img = img.convert("RGB")
    if g.get("pixel_width"):
        pw = int(g["pixel_width"])
        ph = max(1, round(img.height * pw / img.width))
        small = img.resize((pw, ph), Image.BILINEAR)
        if g.get("colors"):
            small = small.quantize(colors=int(g["colors"]), method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
        img = small.resize(img.size, Image.NEAREST)
    if g.get("saturation", 1) != 1:
        img = ImageEnhance.Color(img).enhance(g["saturation"])
    if g.get("contrast", 1) != 1:
        img = ImageEnhance.Contrast(img).enhance(g["contrast"])
    if g.get("brightness", 1) != 1:
        img = ImageEnhance.Brightness(img).enhance(g["brightness"])
    a = np.asarray(img).astype(np.float32) / 255.0
    if g.get("gamma"):
        a = a ** g["gamma"]          # < 1 lifts the midtones: night scenes get brighter without clipping
    t = g.get("temperature", 0)
    if t:
        a[..., 0] *= 1 + t
        a[..., 2] *= 1 - t
    if g.get("lift"):
        a = a * (1 - g["lift"]) + g["lift"]
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    for key, weight in (("shadows", 1 - lum), ("highlights", lum)):
        amt = g.get(f"{key}_amount", 0)
        if g.get(key) and amt:
            col = np.array(g[key], dtype=np.float32) / 255.0
            a = a * (1 - amt * weight) + col * (amt * weight)
    if g.get("wash") and g.get("wash_amount"):
        top, bot = (np.array(c, dtype=np.float32) / 255.0 for c in g["wash"])
        ramp = np.linspace(0, 1, a.shape[0], dtype=np.float32)[:, None, None]
        col = top * (1 - ramp) + bot * ramp
        a = a * (1 - g["wash_amount"]) + np.clip(a * col * 1.6, 0, 1) * g["wash_amount"] * 0.5 + \
            col * g["wash_amount"] * 0.5
    a = np.clip(a, 0, 1)
    out = Image.fromarray((a * 255).astype(np.uint8))
    if g.get("bloom"):
        bright = out.point(lambda v: max(0, v - 150) * 2.4).filter(ImageFilter.GaussianBlur(out.width * 0.012))
        b = np.asarray(bright).astype(np.float32) / 255.0 * g["bloom"]
        o = np.asarray(out).astype(np.float32) / 255.0
        out = Image.fromarray((np.clip(1 - (1 - o) * (1 - b), 0, 1) * 255).astype(np.uint8))   # screen blend
    o = np.asarray(out).astype(np.float32)
    h, w = o.shape[:2]
    if g.get("vignette"):
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
        o *= (1 - g["vignette"] * np.clip(r, 0, 1) ** 2)[..., None]
    if g.get("scanlines"):
        step = max(2, h // 240)
        mask = np.ones(h, dtype=np.float32)
        mask[(np.arange(h) // max(1, step // 2)) % 2 == 1] = 1 - g["scanlines"]
        o *= mask[:, None, None]
    if g.get("grain"):
        rng = np.random.default_rng(7)        # fixed seed: same input, same output (cache-safe)
        o += rng.normal(0, 255 * g["grain"], (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def graded_path(src, look_name, out_dir):
    """A graded copy of `src` for a look (cached by content + settings). Neutral returns src."""
    g = get(look_name).get("grade") or {}
    if not g or not src or src.lower().endswith((".mp4", ".mov", ".m4v", ".mkv", ".webm")):
        return src
    h = hashlib.sha256()
    with open(src, "rb") as f:
        h.update(f.read())
    h.update(json.dumps(g, sort_keys=True).encode())
    h.update(GRADE_VERSION.encode())
    dst = os.path.join(out_dir, f"{os.path.splitext(os.path.basename(src))[0]}_{look_name}_{h.hexdigest()[:12]}.png")
    if not os.path.exists(dst):
        os.makedirs(out_dir, exist_ok=True)
        grade(Image.open(src), g).save(dst + ".part.png")
        os.replace(dst + ".part.png", dst)
    return dst
