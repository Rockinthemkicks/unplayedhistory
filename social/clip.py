"""Cut a vertical (1080x1920) clip from a 16:9 episode for Reels, TikTok and Shorts.

    python -m social.clip documentary.mp4 --srt captions.srt --start 0:00 --seconds 60 \
        --title "Who was the White Witch?" --out clip.mp4

Layout: blurred, darkened copy of the frame fills the background; the full 16:9 frame sits in the middle;
the title goes above it and big captions (from the episode's SRT) below it. Free: ffmpeg only.
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FONT_CANDIDATES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]


def parse_time(t: str) -> float:
    """'75', '1:15', '0:01:15' or SRT '00:01:15,500' -> seconds."""
    t = str(t).strip().replace(",", ".")
    parts = [float(p) for p in t.split(":")]
    sec = 0.0
    for p in parts:
        sec = sec * 60 + p
    return sec


def _srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def shift_srt(text: str, start: float, length: float) -> str:
    """Keep the cues inside [start, start+length], moved so the clip starts at 0."""
    out, n = [], 0
    for block in re.split(r"\n\s*\n", text.replace("\r", "").strip()):
        m = re.search(r"([\d:,\.]+)\s*-->\s*([\d:,\.]+)", block)
        if not m:
            continue
        a, b = parse_time(m.group(1)) - start, parse_time(m.group(2)) - start
        if b <= 0 or a >= length:
            continue
        lines = block.split("\n")
        idx = next(i for i, l in enumerate(lines) if "-->" in l)
        body = "\n".join(lines[idx + 1:]).strip()
        if not body:
            continue
        n += 1
        out.append(f"{n}\n{_srt_time(max(a, 0))} --> {_srt_time(min(b, length))}\n{body}")
    return "\n\n".join(out) + "\n"


def _wrap(title: str, width: int = 22) -> str:
    words, lines, cur = title.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return "\n".join(lines[:3])


def make_clip(video, out, start=0.0, seconds=60.0, srt=None, title="", font=None):
    font = font or next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
    tmp = Path(tempfile.mkdtemp())
    try:
        vf = ("[0:v]split[a][b];"
              "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,"
              "eq=brightness=-0.22[bg];"
              "[b]scale=1080:-2[fg];"
              "[bg][fg]overlay=(W-w)/2:(H-h)/2-60")
        if title and font:
            (tmp / "title.txt").write_text(_wrap(title))
            vf += (f",drawtext=fontfile={font}:textfile={tmp / 'title.txt'}:fontsize=64:fontcolor=white:"
                   "line_spacing=12:borderw=4:bordercolor=black@0.8:x=(w-text_w)/2:y=230")
        if srt and os.path.exists(srt):
            (tmp / "clip.srt").write_text(shift_srt(Path(srt).read_text(errors="replace"), start, seconds))
            style = ("FontName=DejaVu Sans,FontSize=9,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
                     "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=60,MarginL=30,MarginR=30")
            vf += f",subtitles={tmp / 'clip.srt'}:force_style='{style}'"
        vf += "[v]"
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", "-i", str(video),
               "-filter_complex", vf, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k",
               "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
        return Path(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--srt")
    p.add_argument("--start", default="0")
    p.add_argument("--seconds", type=float, default=60)
    p.add_argument("--title", default="")
    p.add_argument("--out", default="clip.mp4")
    a = p.parse_args(argv)
    make_clip(a.video, a.out, parse_time(a.start), a.seconds, a.srt, a.title)
    print(a.out)


if __name__ == "__main__":
    main()
