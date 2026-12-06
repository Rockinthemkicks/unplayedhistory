"""Thumbnail for any episode (free): production.json "thumbnail": {"bg": "<visual id>", "lines": [..2 lines..],
"tag": "..."}; the background is a picture the episode already paid for. Prints the path, or nothing."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "episodes", "gaming", "vice-city-dark-history", "draft"))


def build(ep_dir):
    from make_thumbnail import make
    from modules.gaming import provenance
    prod = json.load(open(os.path.join(ep_dir, "production.json")))
    t = prod.get("thumbnail") or {}
    assets = {a["id"]: a for a in provenance.load(ep_dir).get("assets", [])}
    bg = assets.get(t.get("bg", "thumbnail_bg"))
    if not bg:
        return None
    out = os.path.join(ep_dir, "out", "thumbnails", "thumbnail.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    lines = tuple(t.get("lines") or prod["title"].upper().split(":")[0].split()[:2])
    return make(os.path.join(ep_dir, bg["path"]), out, lines, "left", tag=t.get("tag"))


if __name__ == "__main__":
    p = build(sys.argv[1])
    if p:
        print(p)
