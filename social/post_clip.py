"""Make a vertical clip from a produced episode and (only when told to) post it.

    python -m social.post_clip <episode_dir> --files <dir with documentary.mp4, captions.srt, publish/> \
        --start 0:00 --seconds 60 [--title "..."] [--platforms instagram,facebook,tiktok] --action preview|post

preview: makes the clip and writes social_preview/ (the workflow attaches it so the owner can watch it).
post:    makes the clip and posts it to the chosen platforms, then records the links in
         <episode_dir>/publish/social.json. Only the owner runs it with "post".
"""
import argparse
import json
import sys
from pathlib import Path

from . import clip, publish


def _find(base: Path, name: str):
    hits = sorted(base.rglob(name))
    return hits[0] if hits else None


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("episode_dir")
    p.add_argument("--files", required=True, help="folder holding the produced files (the run's artifact)")
    p.add_argument("--start", default="0:00")
    p.add_argument("--seconds", type=float, default=60)
    p.add_argument("--title", default="")
    p.add_argument("--caption", default="")
    p.add_argument("--platforms", default="")
    p.add_argument("--action", choices=["preview", "post"], default="preview")
    p.add_argument("--out", default="social_preview")
    a = p.parse_args(argv)

    ep, files, out = Path(a.episode_dir), Path(a.files), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    video, srt = _find(files, "documentary.mp4"), _find(files, "captions.srt")
    if not video:
        print("[report] blocked: no documentary.mp4 found; was the episode produced in the last 30 days?")
        return 1
    prod = json.loads((ep / "production.json").read_text()) if (ep / "production.json").exists() else {}
    cfg = publish.load_config()
    title = a.title or prod.get("title", ep.name.replace("-", " ").title())
    seconds = max(5.0, min(a.seconds, 90.0))
    start = clip.parse_time(a.start)

    clip_path = clip.make_clip(video, out / "clip.mp4", start, seconds, str(srt) if srt else None, title)
    chapters = _find(files, "chapters.txt")
    if chapters:
        (out / "chapters.txt").write_text(chapters.read_text())
    tags = cfg["publish"].get("hashtags", [])
    item = {"youtube_title": title,
            "caption": a.caption or f"{title}\n\nFull episode on YouTube.",
            "hashtags": tags}
    (out / "post.json").write_text(json.dumps(item, indent=2, ensure_ascii=False))
    print(f"[report] did: made a {seconds:.0f}s vertical clip of {ep.name} from {a.start}")

    if a.action != "post":
        print("[report] next: owner watches the preview (run artifact), then runs again with action=post")
        return 0

    only = [x.strip() for x in a.platforms.split(",") if x.strip()] or None
    results = publish.publish_all(clip_path, item, cfg, only=only)
    for name, r in results.items():
        if r["ok"]:
            print(f"[report] did: posted to {name}: {r['result']}")
        else:
            print(f"[report] blocked: {name}: {r['error'][:200]}")
    rec_path = ep / "publish" / "social.json"
    rec_path.parent.mkdir(parents=True, exist_ok=True)
    rec = json.loads(rec_path.read_text()) if rec_path.exists() else {"posts": []}
    rec["posts"].append({"start": a.start, "seconds": seconds, "title": title, "results": results})
    rec_path.write_text(json.dumps(rec, indent=2, ensure_ascii=False))
    return 0 if results and all(r["ok"] for r in results.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
