"""
Documentary motion graphics drawn locally (no paid calls), reusable by any episode:

  frame     a full-bleed picture with a location/year tag (montage shots)
  tiles     character tiles: name, game, year, over that world's picture (or official art from a slot)
  web       character relationship web: people as nodes, connections drawn in one at a time
  map       a stylised map with markers (and an optional route) appearing in order
  timeline  an animated timeline that draws itself from event to event
  worlds    side-by-side panels (e.g. the 2D / 3D / HD continuities), revealed in order
  compare   before-and-after: two pictures, split, with labels

Each style is a text_card visual ({"kind": "text_card", "style": ...}). Steps (for reveals timed to
the narration) come from steps(); every picture is referenced by visual id ("image") and resolved by
the pipeline to a look-graded file ("_image_path"). Official art only ever comes from a slot the owner
registered with its rights ("art" -> "_art_path"); nothing here draws a protected character.

Layout keeps the bottom ~22% of the frame clear for captions.
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from ..utils import find_font
from . import looks as looks_mod

STYLES = ("frame", "tiles", "web", "map", "timeline", "worlds", "compare", "atlas")
SAFE_BOTTOM = 0.76          # nothing important below this fraction of the height (captions live there)
REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(px, bold=True):
    path = find_font() if bold else (REGULAR if os.path.exists(REGULAR) else find_font())
    try:
        return ImageFont.truetype(path, max(int(px), 6))
    except Exception:
        return ImageFont.load_default()


def _accent(name):
    return looks_mod.hex_rgb(looks_mod.get(name or "neutral").get("accent"))


def _cover(path, size, blur=0.0, dim=1.0):
    w, h = size
    im = Image.open(path).convert("RGB")
    sc = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    left, top = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((left, top, left + w, top + h))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if dim != 1.0:
        im = ImageEnhance.Brightness(im).enhance(dim)
    return im


def _backdrop(spec, size):
    """Dark backdrop tinted by the card's look, or its blurred background picture."""
    w, h = size
    tint = tuple(looks_mod.get(spec.get("_look") or "neutral").get("card_tint", [14, 14, 18]))
    if spec.get("_bg_path") and os.path.exists(spec["_bg_path"]):
        base = _cover(spec["_bg_path"], size, blur=w * 0.008, dim=0.5)
        glow = Image.new("RGB", size, tint)
        mask = Image.radial_gradient("L").resize(size).point(lambda v: int(255 - v * 0.9))
        return Image.composite(glow, base, mask.point(lambda v: int(v * 0.55)))
    # no picture: a lit backdrop in the look's colours instead of flat black
    acc = _accent(spec.get("_look"))
    base = Image.new("RGB", size, tuple(int(c * 0.6) for c in tint))
    top = Image.new("RGB", size, tuple(min(255, int(c * 1.9) + 10) for c in tint))
    base = Image.composite(top, base, Image.linear_gradient("L").rotate(180).resize(size).point(lambda v: int(v * 0.8)))
    glow = Image.new("RGB", size, acc)
    mask = Image.radial_gradient("L").resize((w, h)).point(lambda v: int(max(0, 255 - v * 1.4) * 0.16))
    return Image.composite(glow, base, mask)


def _shadow_text(draw, xy, text, fnt, fill, anchor="la", stroke=3):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def _heading(draw, spec, size, gold):
    w, h = size
    if spec.get("heading"):
        _shadow_text(draw, (w * 0.06, h * 0.07), spec["heading"], font(h * 0.045), gold)


def steps(spec):
    """Reveal steps for a graphics card: one picture per step, in order."""
    st = spec.get("style")
    n = {"tiles": len(spec.get("tiles", [])), "web": len(spec.get("edges", [])),
         "map": len(spec.get("markers", [])), "timeline": len(spec.get("events", [])),
         "atlas": len(spec.get("events", [])),
         "worlds": len(spec.get("panels", [])), "compare": 2}.get(st, 0)
    first = 0 if spec.get("reveal_from_empty", st in ("map", "timeline", "atlas")) else 1
    if st == "web":
        first = 0
    first = spec.get("reveal_start", first)
    return [{**spec, "_step": k} for k in range(first, n + 1)] or [{**spec, "_step": n}]


# ------------------------------------------------------------------------------------------------ styles
def _frame(spec, size, gold, white):
    w, h = size
    img = _cover(spec["_bg_path"], size) if spec.get("_bg_path") else Image.new("RGB", size, (10, 10, 12))
    d = ImageDraw.Draw(img, "RGBA")
    acc = _accent(spec.get("_look"))
    tag, sub = spec.get("heading", ""), (spec.get("lines") or [""])[0]
    if tag:
        f1, f2 = font(h * 0.034), font(h * 0.06)
        x, y = w * 0.05, h * 0.07
        tw = max(d.textlength(tag, font=f1), d.textlength(sub, font=f2) if sub else 0)
        d.rectangle([x - w * 0.012, y - h * 0.02, x + tw + w * 0.02, y + h * (0.13 if sub else 0.06)],
                    fill=(0, 0, 0, 150))
        d.rectangle([x - w * 0.012, y - h * 0.02, x - w * 0.007, y + h * (0.13 if sub else 0.06)], fill=acc)
        d.text((x, y), tag, font=f1, fill=acc)
        if sub:
            d.text((x, y + h * 0.045), sub, font=f2, fill=white)
    return img


def _tile_img(item, tw, th):
    if item.get("_art_path"):
        return _cover(item["_art_path"], (tw, th))
    if item.get("_image_path"):
        return _cover(item["_image_path"], (tw, th), dim=0.78)
    return Image.new("RGB", (tw, th), tuple(looks_mod.get(item.get("look") or "neutral").get("card_tint")))


def _tiles(spec, size, gold, white):
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    tiles = spec.get("tiles", [])
    shown = spec.get("_step", len(tiles))
    cols = spec.get("columns", 3)
    rows = math.ceil(len(tiles) / cols)
    top, bottom = h * (0.15 if spec.get("heading") else 0.07), h * SAFE_BOTTOM
    gap = w * 0.014
    tw = int((w * 0.88 - gap * (cols - 1)) / cols)
    th = int((bottom - top - gap * (rows - 1)) / rows)
    for i, it in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = int(w * 0.06 + c * (tw + gap)), int(top + r * (th + gap))
        if i >= shown:
            d.rectangle([x, y, x + tw, y + th], outline=(255, 255, 255, 40), width=2)
            continue
        img.paste(_tile_img(it, tw, th), (x, y))
        d = ImageDraw.Draw(img, "RGBA")
        acc = _accent(it.get("look"))
        grad = Image.linear_gradient("L").resize((tw, th)).point(lambda v: int(max(0, v - 90) * 1.5))
        img.paste(Image.new("RGB", (tw, th), (0, 0, 0)), (x, y), grad)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([x, y, x + tw, y + int(h * 0.008)], fill=acc)
        d.rectangle([x, y, x + tw, y + th], outline=acc + (200,), width=3)
        fs = min(h * 0.05, tw * 0.11)
        name_f = font(fs)
        while d.textlength(it.get("name", ""), font=name_f) > tw * 0.88 and fs > h * 0.02:
            fs *= 0.93
            name_f = font(fs)
        _shadow_text(d, (x + tw * 0.06, y + th - h * 0.115), it.get("name", ""), name_f, white)
        _shadow_text(d, (x + tw * 0.06, y + th - h * 0.05), it.get("sub", ""), font(h * 0.036, bold=False), acc,
                     stroke=2)
        if it.get("tag"):
            tf = font(h * 0.024)
            tx = x + tw - d.textlength(it["tag"], font=tf) - tw * 0.06
            d.rectangle([tx - 10, y + h * 0.03, x + tw - tw * 0.06 + 10, y + h * 0.07], fill=(0, 0, 0, 170))
            d.text((tx, y + h * 0.034), it["tag"], font=tf, fill=gold)
    _heading(d, spec, size, gold)
    return img


def _ring_positions(n, size):
    """Nodes on a flattened ring, rotated so none sits at bottom centre (where captions are)."""
    w, h = size
    cx, cy, rx, ry = w * 0.5, h * 0.46, w * 0.33, h * 0.17
    a0 = -math.pi / 2 + math.pi / n
    return [(cx + rx * math.cos(a0 + 2 * math.pi * i / n), cy + ry * math.sin(a0 + 2 * math.pi * i / n))
            for i in range(n)]


def _web(spec, size, gold, white):
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    nodes = spec.get("nodes", [])
    pos = {nd["id"]: p for nd, p in zip(nodes, spec.get("_positions") or _ring_positions(len(nodes), size))}
    edges = spec.get("edges", [])
    shown = spec.get("_step", len(edges))
    active, labels = set(), []
    for k, e in enumerate(edges[:shown]):
        (x1, y1), (x2, y2) = pos[e["from"]], pos[e["to"]]
        a_ = math.atan2(y2 - y1, x2 - x1)               # start the line at the circle's edge
        x1, y1 = x1 + math.cos(a_) * w * 0.05, y1 + math.sin(a_) * w * 0.05
        last = k == shown - 1
        col = gold if last else (150, 140, 110)
        d.line([x1, y1, x2, y2], fill=col + ((255,) if last else (150,)), width=6 if last else 3)
        ang = math.atan2(y2 - y1, x2 - x1)          # arrowhead just short of the target node
        ax, ay = x2 - math.cos(ang) * w * 0.058, y2 - math.sin(ang) * w * 0.058
        hs = w * 0.012
        d.polygon([(ax, ay), (ax - hs * math.cos(ang - 0.45), ay - hs * math.sin(ang - 0.45)),
                   (ax - hs * math.cos(ang + 0.45), ay - hs * math.sin(ang + 0.45))], fill=col)
        if e.get("label") and last and spec.get("banner", True):
            names = {nd["id"]: nd["label"] for nd in nodes}
            labels.append((f"{names[e['from']]} \u2192 {names[e['to']]}", e["label"]))
        if last:
            active |= {e["from"], e["to"]}
    r = w * 0.05
    for nd in nodes:
        x, y = pos[nd["id"]]
        acc = _accent(nd.get("look"))
        on = not active or nd["id"] in active
        fill = acc + ((255,) if on else (90,))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(10, 10, 14, 235), outline=fill, width=6 if on else 3)
        pic = nd.get("_art_path") or nd.get("_image_path")
        if pic:
            art = _cover(pic, (int(r * 1.8), int(r * 1.8)), dim=1.0 if on else 0.45)
            m = Image.new("L", art.size, 0)
            ImageDraw.Draw(m).ellipse([0, 0, art.size[0], art.size[1]], fill=255 if on else 110)
            img.paste(art, (int(x - r * 0.9), int(y - r * 0.9)), m)
            d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([x - r, y - r, x + r, y + r], outline=fill, width=6 if on else 3)
        else:
            d.text((x, y), nd.get("initials", nd["label"][:2]), font=font(r * 0.8), anchor="mm",
                   fill=(white if on else (120, 120, 120)))
        _shadow_text(d, (x, y + r + h * 0.012), nd["label"], font(h * 0.046), white if on else (130, 130, 130),
                     anchor="ma")
        if nd.get("sub"):
            d.text((x, y + r + h * 0.065), nd["sub"], font=font(h * 0.034, bold=False), anchor="ma",
                   fill=acc if on else (110, 110, 110))
    for who, text in labels:                           # the newest connection, as a banner under the heading
        f1, f2 = font(h * 0.04), font(h * 0.05)
        w1 = d.textlength(who + "   ", font=f1)
        tw = w1 + d.textlength(text, font=f2)
        x0 = (w - tw) / 2
        d.rectangle([x0 - 24, h * 0.135, x0 + tw + 24, h * 0.205], fill=(0, 0, 0, 200))
        d.rectangle([x0 - 24, h * 0.135, x0 - 16, h * 0.205], fill=gold)
        d.text((x0, h * 0.17), who, font=f1, fill=gold, anchor="lm")
        d.text((x0 + w1, h * 0.17), text, font=f2, fill=white, anchor="lm")
    _heading(d, spec, size, gold)
    return img


# A simplified outline of the contiguous United States (lon, lat), drawn as a stylised silhouette.
USA = [(-124.7, 48.4), (-123.0, 46.2), (-124.1, 43.0), (-124.2, 40.4), (-122.4, 37.5), (-120.6, 34.6), (-117.1, 32.6),
       (-114.7, 32.7), (-111.1, 31.3), (-108.2, 31.3), (-106.5, 31.8), (-104.5, 29.6), (-103.1, 29.0), (-101.4, 29.8),
       (-99.5, 27.5), (-97.4, 25.9), (-97.4, 27.8), (-94.7, 29.4), (-93.3, 29.8), (-90.1, 29.1), (-89.3, 30.3),
       (-86.5, 30.4), (-84.3, 30.0), (-82.8, 27.9), (-81.7, 25.9), (-80.4, 25.2), (-80.1, 26.7), (-80.6, 28.4),
       (-81.4, 30.7), (-80.8, 32.1), (-78.5, 33.8), (-76.3, 34.9), (-75.5, 35.6), (-76.0, 37.0), (-75.9, 38.3),
       (-75.0, 38.8), (-74.0, 40.5), (-72.0, 41.0), (-70.0, 41.7), (-70.7, 42.6), (-70.2, 43.7), (-67.0, 44.8),
       (-67.8, 47.1), (-69.2, 47.4), (-71.5, 45.0), (-74.9, 45.0), (-76.8, 43.6), (-79.1, 43.3), (-79.0, 42.8),
       (-82.4, 41.7), (-83.5, 42.0), (-82.5, 43.0), (-82.1, 45.6), (-84.6, 46.5), (-88.4, 48.3), (-89.6, 48.0),
       (-95.2, 49.0), (-123.3, 49.0)]


def _project(lon, lat, size, bounds=(-125.5, 24.0, -66.5, 49.8)):
    w, h = size
    x0, y0, x1, y1 = bounds
    k = math.cos(math.radians(37))
    area_w, area_h = w * 0.80, h * (SAFE_BOTTOM - 0.16)
    sc = min(area_w / ((x1 - x0) * k), area_h / (y1 - y0))
    ox = w * 0.5 - (x1 - x0) * k * sc / 2
    oy = h * 0.15 + (area_h - (y1 - y0) * sc) / 2
    return ox + (lon - x0) * k * sc, oy + (y1 - lat) * sc


def _map(spec, size, gold, white):
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    if spec.get("outline", "usa") == "usa":
        pts = [_project(lon, lat, size) for lon, lat in USA]
        d.polygon(pts, fill=(255, 255, 255, 18), outline=(255, 255, 255, 90))
        for gx in range(int(w * 0.1), int(w * 0.9), int(w * 0.04)):        # dotted survey grid
            for gy in range(int(h * 0.16), int(h * SAFE_BOTTOM), int(w * 0.04)):
                d.point((gx, gy), fill=(255, 255, 255, 40))
    markers = spec.get("markers", [])
    shown = spec.get("_step", len(markers))
    route = [(m.get("x"), m.get("y")) if "x" in m else _project(*m["lonlat"], size) for m in markers]
    route = [(x * w, y * h) if x is not None and x <= 1 else (x, y) for x, y in route]
    if spec.get("route") and shown > 1:
        pts = route[:shown] + ([route[0]] if spec.get("loop") and shown == len(markers) else [])
        d.line(pts, fill=gold + (200,), width=5, joint="curve")
    for k, m in enumerate(markers[:shown]):
        x, y = route[k]
        acc = _accent(m.get("look"))
        last = k == shown - 1
        for rr, a in ((w * 0.03, 50), (w * 0.018, 110)):
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=acc + (a if last else a // 2,))
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=acc, outline=white, width=3)
        side = m.get("side", "right")
        tx = x + w * 0.025 if side == "right" else x - w * 0.025
        anchor = "ls" if side == "right" else "rs"
        lf = font(h * (0.048 if last else 0.04))
        sf = font(h * 0.036, bold=False)
        bw = max(d.textlength(m["label"], font=lf), d.textlength(m.get("sub", ""), font=sf)) + 24
        bx = tx - 12 if side == "right" else tx - bw + 12
        d.rectangle([bx, y - h * 0.06, bx + bw, y + h * (0.06 if m.get("sub") else 0.01)], fill=(0, 0, 0, 150))
        _shadow_text(d, (tx, y - h * 0.004), m["label"], lf, white, anchor=anchor)
        if m.get("sub"):
            _shadow_text(d, (tx, y + h * 0.045), m["sub"], font(h * 0.036, bold=False), acc, anchor=anchor, stroke=2)
    _heading(d, spec, size, gold)
    return img


def _timeline(spec, size, gold, white):
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    ev = spec.get("events", [])
    shown = spec.get("_step", len(ev))
    x0, x1, y = w * 0.08, w * 0.92, h * 0.44
    xs = [x0 + (x1 - x0) * (i + 0.5) / max(len(ev), 1) for i in range(len(ev))]
    d.line([x0, y, x1, y], fill=(255, 255, 255, 60), width=4)
    if shown:
        d.line([x0, y, xs[shown - 1], y], fill=gold, width=8)
    for i, e in enumerate(ev):
        x, acc = xs[i], _accent(e.get("look"))
        if i >= shown:
            d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(255, 255, 255, 80), width=2)
            continue
        last = i == shown - 1
        rr = 20 if last else 14
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=acc, outline=white, width=4 if last else 2)
        up = i % 2 == 0
        ys = [y - h * 0.20, y - h * 0.115, y - h * 0.075] if up else [y + h * 0.045, y + h * 0.125, y + h * 0.165]
        _shadow_text(d, (x, ys[0]), str(e.get("year", "")), font(h * (0.06 if last else 0.046)),
                     gold if last else white, anchor="ma")
        _shadow_text(d, (x, ys[1]), e.get("label", ""), font(h * 0.038), acc, anchor="ma", stroke=2)
        if e.get("sub"):
            _shadow_text(d, (x, ys[2]), e["sub"], font(h * 0.032, bold=False), (215, 215, 215), anchor="ma", stroke=2)
    _heading(d, spec, size, gold)
    return img


def _worlds(spec, size, gold, white):
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    panels = spec.get("panels", [])
    shown = spec.get("_step", len(panels))
    n = max(len(panels), 1)
    gap, top, bottom = w * 0.02, h * 0.15, h * SAFE_BOTTOM
    pw = int((w * 0.88 - gap * (n - 1)) / n)
    ph = int(bottom - top)
    for i, p in enumerate(panels):
        x, y = int(w * 0.06 + i * (pw + gap)), int(top)
        acc = _accent(p.get("look"))
        if p.get("at", i + 1) > shown:      # 'at': the step a panel appears on (default: left to right)
            d.rectangle([x, y, x + pw, y + ph], outline=(255, 255, 255, 40), width=2)
            continue
        focus = p.get("focus")
        pic = _tile_img(p, pw, ph)
        if not focus:
            pic = ImageEnhance.Brightness(ImageEnhance.Color(pic).enhance(0.5)).enhance(0.55)
        img.paste(pic, (x, y))
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([x, y + ph - h * 0.2, x + pw, y + ph], fill=(0, 0, 0, 170))
        d.rectangle([x, y, x + pw, y + ph], outline=acc + (255 if focus else 140,), width=6 if focus else 2)
        _shadow_text(d, (x + pw / 2, y + ph - h * 0.175), p.get("title", ""), font(h * 0.05), white if focus else
                     (200, 200, 200), anchor="ma")
        _shadow_text(d, (x + pw / 2, y + ph - h * 0.1), p.get("sub", ""), font(h * 0.036, bold=False), acc,
                     anchor="ma", stroke=2)
        if p.get("badge"):
            bf = font(h * 0.026)
            bw = d.textlength(p["badge"], font=bf)
            d.rectangle([x + pw / 2 - bw / 2 - 14, y + h * 0.03, x + pw / 2 + bw / 2 + 14, y + h * 0.075], fill=gold)
            d.text((x + pw / 2, y + h * 0.052), p["badge"], font=bf, fill=(15, 15, 15), anchor="mm")
    _heading(d, spec, size, gold)
    return img


def _compare(spec, size, gold, white):
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    sides = [spec.get("left", {}), spec.get("right", {})]
    shown = spec.get("_step", 2)
    top, bottom = h * 0.15, h * SAFE_BOTTOM
    if shown <= 1:
        boxes = [(int(w * 0.06), int(top), int(w * 0.94), int(bottom))]
    else:
        mid = w * 0.5
        boxes = [(int(w * 0.06), int(top), int(mid - w * 0.006), int(bottom)),
                 (int(mid + w * 0.006), int(top), int(w * 0.94), int(bottom))]
    for side, (x0, y0, x1, y1) in zip(sides[:max(shown, 1)], boxes):
        img.paste(_tile_img(side, x1 - x0, y1 - y0), (x0, y0))
        d = ImageDraw.Draw(img, "RGBA")
        acc = _accent(side.get("look"))
        lbl = side.get("label", "")
        lf = font(h * 0.04)
        lw = d.textlength(lbl, font=lf)
        d.rectangle([x0 + 18, y0 + 18, x0 + 46 + lw, y0 + 18 + h * 0.065], fill=(0, 0, 0, 185))
        d.rectangle([x0 + 18, y0 + 18, x0 + 26, y0 + 18 + h * 0.065], fill=acc)
        d.text((x0 + 36, y0 + 18 + h * 0.0325), lbl, font=lf, fill=white, anchor="lm")
        if side.get("sub"):
            d.text((x0 + 36, y0 + 30 + h * 0.07), side["sub"], font=font(h * 0.036, bold=False), fill=(220, 220, 220),
                   stroke_width=2, stroke_fill=(0, 0, 0))
    if shown > 1:
        d.rectangle([w * 0.5 - 5, top, w * 0.5 + 5, bottom], fill=gold)
    _heading(d, spec, size, gold)
    return img


def _atlas(spec, size, gold, white):
    """Map + timeline in one: the timeline draws itself event by event and each city lights up on the
    map when the story reaches it. Optional corner tags (e.g. a spoiler or continuity note)."""
    w, h = size
    img = _backdrop(spec, size)
    d = ImageDraw.Draw(img, "RGBA")
    ev = spec.get("events", [])
    shown = spec.get("_step", len(ev))
    bounds = (-125.5, 24.0, -66.5, 49.8)
    k = math.cos(math.radians(37))
    mx0, my0, mx1, my1 = w * 0.22, h * 0.2, w * 0.78, h * 0.5
    sc = min((mx1 - mx0) / ((bounds[2] - bounds[0]) * k), (my1 - my0) / (bounds[3] - bounds[1]))
    ox = (mx0 + mx1) / 2 - (bounds[2] - bounds[0]) * k * sc / 2

    def proj(lon, lat):
        return ox + (lon - bounds[0]) * k * sc, my0 + (bounds[3] - lat) * sc
    d.polygon([proj(*p) for p in USA], fill=(255, 255, 255, 22), outline=(255, 255, 255, 100))
    for m in spec.get("markers", []):
        x, y = proj(*m["lonlat"])
        acc = _accent(m.get("look"))
        lit = shown >= m.get("at", 1)
        newest = lit and shown < len(ev) + 1 and any(e.get("city") == m["label"] for e in ev[shown - 1:shown])
        if lit:
            for rr, a in ((w * 0.026, 60 if newest else 35), (w * 0.015, 120 if newest else 70)):
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=acc + (a,))
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=acc if lit else (90, 90, 90), outline=white if lit else None, width=2)
        side = m.get("side", "right")
        tx = x + w * 0.02 if side == "right" else x - w * 0.02
        lf = font(h * (0.044 if newest else 0.036))
        _shadow_text(d, (tx, y), m["label"], lf, white if lit else (130, 130, 130), anchor="lm" if side == "right" else "rm")
    y = h * 0.6                                                   # the timeline
    x0, x1 = w * 0.06, w * 0.94
    xs = [x0 + (x1 - x0) * (i + 0.5) / max(len(ev), 1) for i in range(len(ev))]
    d.line([x0, y, x1, y], fill=(255, 255, 255, 70), width=4)
    if shown:
        d.line([x0, y, xs[min(shown, len(ev)) - 1], y], fill=gold, width=8)
    for i, e in enumerate(ev):
        x, acc = xs[i], _accent(e.get("look"))
        if i >= shown:
            d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=(255, 255, 255, 90), width=2)
            _shadow_text(d, (x, y - h * 0.03), str(e.get("year", "")), font(h * 0.04), (120, 120, 120), anchor="md")
            continue
        last = i == shown - 1
        rr = 18 if last else 12
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=acc, outline=white, width=3)
        _shadow_text(d, (x, y - h * 0.03), str(e.get("year", "")), font(h * (0.056 if last else 0.044)),
                     gold if last else white, anchor="md")
        _shadow_text(d, (x, y + h * 0.035), e.get("label", ""), font(h * (0.044 if last else 0.038)), acc, anchor="ma")
        if e.get("sub"):
            _shadow_text(d, (x, y + h * 0.085), e["sub"], font(h * 0.03, bold=False), (225, 225, 225), anchor="ma",
                         stroke=2)
    ty = h * 0.07
    for tag in spec.get("tags", []):                                # corner notes, top right
        tf = font(h * 0.03)
        tw = d.textlength(tag, font=tf)
        d.rectangle([w * 0.95 - tw - 24, ty - 6, w * 0.95, ty + h * 0.045], fill=(0, 0, 0, 170))
        d.text((w * 0.95 - tw - 12, ty + h * 0.019), tag, font=tf, fill=(230, 230, 230), anchor="lm")
        ty += h * 0.06
    _heading(d, spec, size, gold)
    return img


DRAW = {"atlas": _atlas, "frame": _frame, "tiles": _tiles, "web": _web, "map": _map, "timeline": _timeline, "worlds": _worlds,
        "compare": _compare}


def draw(spec, out_path, size=(1920, 1080)):
    from .brand import load_brand
    brand = load_brand()
    img = DRAW[spec["style"]](spec, size, brand["colors"]["accent"], brand["colors"]["text"])
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    img.convert("RGB").save(out_path)
    return out_path


def blend_frames(a_path, b_path, out_dir, n=3):
    """Cross-dissolve frames between two reveal steps (the 'animation' between them)."""
    b = Image.open(b_path).convert("RGB")
    a = _cover(a_path, b.size)
    out = []
    base = os.path.splitext(os.path.basename(b_path))[0]
    for k in range(1, n + 1):
        p = os.path.join(out_dir, f"{base}_blend{k}.png")
        Image.blend(a, b, k / (n + 1)).save(p)
        out.append(p)
    return out
