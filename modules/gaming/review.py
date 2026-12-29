"""
Review aids, all free and local:

  variety()        how many visuals are genuinely new vs repeated or reframed, per chapter, and which
                   pictures are leaned on too often (part of the storyboard)
  mix_check()      how far the (ducked) music sits below the narration, so music never competes
  caption_check()  caption size and contrast at phone playback sizes
  contact_sheet()  frames from a render, for a quick look without playing it
  watch_words()    names and numerals the voice could mispronounce, with timestamps to listen for
"""
import json
import os
import re
import subprocess
import tempfile

from PIL import Image, ImageDraw

from ..render import measure_loudness, run_ffmpeg
from .script_engine import GENERATED_KINDS

GENERIC_HINTS = ("no people", "silhouette", "empty", "abandoned", "lone ", "single ")
MAX_SHOWINGS = 4          # a picture shown more often than this is flagged
MIN_MUSIC_GAP_LU = 18     # music must sit at least this far below the narration


# ------------------------------------------------------------------------------------------- variety
def variety(script):
    by_id = {v["id"]: v for sc in script["scenes"] for v in sc.get("visuals", [])}

    def root(vid):
        seen = set()
        v = by_id.get(vid)
        while v and v["kind"] == "reuse" and vid not in seen:
            seen.add(vid)
            vid, v = v["of"], by_id.get(v["of"])
        return vid

    chapters, shown, prev_root, warnings, run = {}, {}, None, [], 0
    for sc in script["scenes"]:
        c = chapters.setdefault(sc.get("chapter"), {"new_pictures": 0, "repeats": 0, "reframes": 0,
                                                     "graphics": 0, "cards": 0, "footage": 0, "footage_slots": 0,
                                                     "generic_pictures": 0})
        for v in sc.get("visuals", []):
            if v.get("show") is False:
                continue
            k = v["kind"]
            if k in GENERATED_KINDS:
                c["new_pictures"] += 1
                if any(h in (v.get("prompt") or "").lower() for h in GENERIC_HINTS):
                    c["generic_pictures"] += 1
            elif k == "reuse":
                # a second camera move on the picture just shown is a reframe; showing an earlier picture
                # again is a repeat
                c["reframes" if root(v["id"]) == prev_root else "repeats"] += 1
            elif k == "text_card":
                from .graphics import STYLES
                c["graphics" if v.get("style") in STYLES else "cards"] += 1
            elif k == "user_asset":
                c["footage"] += 1
            elif k == "slot":
                c["footage_slots"] += 1          # used only once the owner registers a clip
            if k in GENERATED_KINDS or k == "reuse":
                r = root(v["id"])
                if r != prev_root:
                    shown[r] = shown.get(r, 0) + 1          # count showings, not camera moves within one
                    run = 1
                else:
                    run += 1
                    if run == 3:
                        warnings.append(f"scene {sc['scene_number']}: {r} held for three shots in a row")
                prev_root = r
    over = {k: n for k, n in shown.items() if n > MAX_SHOWINGS}
    for k, n in sorted(over.items(), key=lambda x: -x[1]):
        warnings.append(f"{k} is shown {n} times (limit {MAX_SHOWINGS}); vary it")
    tot = {k: sum(c[k] for c in chapters.values()) for k in next(iter(chapters.values()), {})}
    return {"chapters": chapters, "totals": tot, "most_shown": dict(sorted(shown.items(), key=lambda x: -x[1])[:8]),
            "warnings": warnings}


# ----------------------------------------------------------------------------------------------- mix
def mix_check(narration_path, ambient):
    """Renders the music bed exactly as the mixer does (gain + ducking under the narration) and
    compares its loudness with the narration's."""
    if not ambient:
        return None
    from ..render import ambient_filter
    tmp = tempfile.mkdtemp()
    bed = os.path.join(tmp, "bed.wav")
    run_ffmpeg(["-i", narration_path, "-stream_loop", "-1", "-i", ambient["path"], "-filter_complex",
                ambient_filter(ambient.get("gain_db", -26), nar="0:a", bed="1:a", out="duck", mix=False),
                "-map", "[duck]", "-t", str(_duration(narration_path)), bed], description="mix check: ducked bed")
    m_bed, m_nar = measure_loudness(bed), measure_loudness(narration_path)
    if not m_nar["integrated_lufs"] > -70:
        return {"note": "silent narration (dry run): nothing to compare", "passed": None}
    gap = m_nar["integrated_lufs"] - m_bed["integrated_lufs"]
    return {"narration_lufs": round(m_nar["integrated_lufs"], 1), "music_lufs": round(m_bed["integrated_lufs"], 1),
            "music_below_narration_lu": round(gap, 1), "passed": gap >= MIN_MUSIC_GAP_LU,
            "rule": f"music at least {MIN_MUSIC_GAP_LU} LU below the narration"}


def _duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


# ------------------------------------------------------------------------------------------ captions
PHONES = {"phone_portrait_hold": 390, "phone_landscape_full": 844}   # CSS-pixel widths of a 16:9 video


def _rel_lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def caption_check(font_size, video_width=1920, bg_alpha=145):
    """Caption letter size at phone playback widths, and text contrast against the caption pill
    over the worst (white) background."""
    from ..caption_images import TEXT_COLOR
    a = bg_alpha / 255
    pill = tuple(int(255 * (1 - a)) for _ in range(3))            # black pill over a white frame
    l1, l2 = _rel_lum(TEXT_COLOR[:3]), _rel_lum(pill)
    contrast = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)
    cap_height = font_size * 0.73                                  # DejaVu Sans Bold cap height
    sizes = {k: round(cap_height * w / video_width, 1) for k, w in PHONES.items()}
    return {"font_px_at_1080p": font_size, "cap_height_css_px": sizes,
            "contrast_worst_case": round(contrast, 1),
            "passed": min(sizes.values()) >= 8.5 and contrast >= 4.5,
            "rule": "cap height at least 8.5 CSS px when a phone shows the video in portrait (390 px wide); "
                    "contrast at least 4.5:1 (WCAG AA) on a white frame"}


# -------------------------------------------------------------------------------------- frame sheets
def frames(video, times, out_dir, width=None):
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i, t in enumerate(times):
        p = os.path.join(out_dir, f"frame_{i:02d}.png")
        vf = ["-vf", f"scale={width}:-2:flags=area"] if width else []
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1"] + vf
                       + [p], check=True)
        paths.append(p)
    return paths


def contact_sheet(paths, out_path, cols=4, labels=None):
    ims = [Image.open(p).convert("RGB") for p in paths]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + 26)), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * (h + 26)
        sheet.paste(im, (x, y + 26))
        if labels:
            d.text((x + 6, y + 6), labels[i], fill=(220, 200, 140))
    sheet.save(out_path)
    return out_path


# ------------------------------------------------------------------------------------- pronunciation
NUMERAL = re.compile(r"\b(GTA|Grand Theft Auto) (III|IV|V|VI)\b")


def watch_words(script, nar, starts, names=()):
    """Words to listen to: Roman numerals after a title (may be read as letters), initialisms, and
    the names given. Times come from the narration's word timings."""
    out = []
    for sc, t0 in zip(script["scenes"], starts):
        text = sc["narration"]
        hits = [m.group(0) for m in NUMERAL.finditer(text)]
        hits += re.findall(r"\b(?:[A-Z]\.){2,}[A-Z]?\.?", text)
        hits += [n for n in names if n.lower() in text.lower()]
        for hword in dict.fromkeys(hits):
            first = hword.split()[-1].strip(".").lower()
            t = next((w["start"] for w in nar[sc["scene_number"]].get("words", [])
                      if first.replace(".", "") in w["word"].lower().replace(".", "")), 0.0)
            out.append({"time": round(t0 + t, 1), "scene": sc["scene_number"], "word": hword})
    return out


def log_images(paths):
    """Prints small JPEG copies of review images as base64 lines (for checking a CI render from its log)."""
    import base64
    import io
    for p in paths:
        if not os.path.exists(p):
            continue
        buf = io.BytesIO()
        Image.open(p).convert("RGB").save(buf, "JPEG", quality=82)
        b = base64.b64encode(buf.getvalue()).decode()
        print(f"BEGIN_B64 {os.path.basename(p)}")
        for i in range(0, len(b), 4000):
            print("B64:" + b[i:i + 4000])
        print(f"END_B64 {os.path.basename(p)}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "log-images":
        log_images(sys.argv[2:])
