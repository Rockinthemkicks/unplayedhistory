"""Registers a gameplay clip for one of the episode's footage slots, with its source and rights (free, local).

The pipeline never downloads footage. A clip comes from a source whose use is permitted (the owner's own capture, a
licensed clip, or official material used under Rockstar's policy) and its rights are recorded here, in the same
assets/provenance.json the pipeline already checks before rendering and before publishing.

    python3 episodes/gaming/every-3d-protagonist/draft/register_footage.py SLOT FILE \\
        --start 00:01:12 --end 00:01:17 --source "Rockstar Games, official GTA III trailer (2001)" \\
        --permission publisher_policy --license-ref https://support.rockstargames.com/articles/... \\
        --attribution "Footage: Rockstar Games"

The clip is cut to the given window (at most MAX_CLIP_SECONDS, so no cutscene runs long), saved as
assets/footage/SLOT.mp4, and recorded with its timestamps and attribution. Then re-run draft/build.py: the slot is
used instead of being dropped. List the slots with --list.
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modules.gaming import provenance

EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def seconds(ts):
    parts = [float(p) for p in ts.split(":")]
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))


def main(argv=None):
    import build  # the episode builder: FOOTAGE slots and MAX_CLIP_SECONDS
    ap = argparse.ArgumentParser()
    ap.add_argument("slot", nargs="?")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--start"), ap.add_argument("--end")
    ap.add_argument("--source"), ap.add_argument("--permission", choices=provenance.PERMISSIONS)
    ap.add_argument("--license-ref", default=""), ap.add_argument("--attribution", default="")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.list or not a.slot:
        m = provenance.load(EP)
        have = {x["id"] for x in m["assets"]}
        for slot, info in build.FOOTAGE.items():
            print(f"{'[x]' if slot in have else '[ ]'} {slot:22} {info['chapter']}  {info['want']}")
        return 0
    if a.slot not in build.FOOTAGE:
        sys.exit(f"unknown slot {a.slot!r}; see --list")
    if not (a.file and a.start and a.end and a.source and a.permission):
        sys.exit("needs FILE, --start, --end, --source and --permission")
    if a.permission in ("unverified", "generated"):
        sys.exit("footage needs a real permission status: owned, licensed, publisher_policy or fair_use_claim")
    dur = seconds(a.end) - seconds(a.start)
    if not 0 < dur <= build.MAX_CLIP_SECONDS:
        sys.exit(f"clip window must be 0-{build.MAX_CLIP_SECONDS} seconds (got {dur:.1f})")
    out = os.path.join(EP, "assets", "footage", f"{a.slot}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", a.start, "-i", a.file, "-t", f"{dur:.3f}", "-an",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)
    m = provenance.load(EP)
    notes = json.dumps({"timestamps": [a.start, a.end], "attribution": a.attribution,
                        "original_file": os.path.basename(a.file)})
    provenance.register(EP, m, a.slot, out, "user_gameplay_video", a.source, a.permission,
                        f"{build.FOOTAGE[a.slot]['chapter']}: {build.FOOTAGE[a.slot]['want']}", a.license_ref, notes)
    provenance.save(EP, m)
    print(f"registered {a.slot}: {dur:.1f}s from {a.source} ({a.permission}). Re-run draft/build.py to use it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
