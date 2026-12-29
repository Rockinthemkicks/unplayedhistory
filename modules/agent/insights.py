"""
The learning loop: what is working on the channel and what isn't.

  collect()   pulls each upload's analytics (views, watch time, average % viewed, likes, subscribers,
              thumbnail impressions and click-through when available, traffic sources, retention curve)
  learn()     joins them with what each production did (topic, length, pace, opening length, graphics,
              pictures, looks) and finds where viewers leave, line by line
  playbook()  writes channel/playbook.md: a scorecard, drop-off moments with the narration at that
              moment, lessons (only stated as patterns once there's enough data) and the next experiment

The agent reads the playbook before planning each episode. Revenue is never fetched.
"""
import difflib
import glob
import json
import os
import statistics
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHANNEL_DIR = os.path.join(ROOT, "channel")
MIN_VIDEOS_FOR_PATTERNS = 5      # below this, differences between videos are reported, not called lessons

# One deliberate change per new video, so results can be attributed. The agent works down this list,
# skipping experiments whose result is already in.
EXPERIMENTS = [
    ("opening_seconds", "Opening length: try a 20-25 s cold open (straight into the first story) vs the 35-40 s hook"),
    ("title_pattern", "Title: a question ('What happened to...?') vs a statement ('The dark history of...')"),
    ("length_minutes", "Length: 8-10 min vs 12-13 min for the same kind of topic"),
    ("graphics_share", "Graphics: fewer information graphics (under 10% of shots) vs the current ~20%"),
    ("topic_kind", "Topic: one character's full story vs a roundup of several"),
    ("thumbnail_style", "Thumbnail: one big face/figure + 3 words vs a collage"),
]


# ---------------------------------------------------------------------------------------- productions
def productions():
    """What each finished production did, from the repo (no paid calls)."""
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "episodes", "gaming", "*", "production.json"))):
        d = os.path.dirname(p)
        try:
            prod = json.load(open(p))
            script = json.load(open(os.path.join(d, "script.json")))
        except (OSError, ValueError):
            continue
        if "test" in os.path.basename(d):
            continue
        scenes = script.get("scenes", [])
        words = [len(s["narration"].split()) for s in scenes]
        vis = [v for s in scenes for v in s.get("visuals", []) if v.get("show") is not False]
        chapters = []
        for s in scenes:
            if not chapters or chapters[-1] != s.get("chapter"):
                chapters.append(s.get("chapter"))
        first_ch = chapters[0] if chapters else None
        opening_words = sum(w for s, w in zip(scenes, words) if s.get("chapter") == first_ch)
        out.append({
            "slug": os.path.basename(d), "title": prod.get("title", ""), "youtube_id": prod.get("youtube_id"),
            "scenes": [{"n": s["scene_number"], "chapter": s.get("chapter"), "text": s["narration"]} for s in scenes],
            "words": sum(words), "opening_words": opening_words, "chapters": len(chapters),
            "graphics_share": round(sum(1 for v in vis if v.get("kind") == "text_card") / max(len(vis), 1), 2),
            "new_pictures": sum(1 for v in vis if v.get("kind") in ("illustration", "map", "timeline", "evidence_board")),
            "looks": sorted(set((prod.get("chapter_looks") or {}).values())) or ["neutral"],
            "kind": "roundup" if len(chapters) > 5 else "single story",
        })
    return out


def match(videos, prods):
    """Links uploads to productions: the production's youtube_id, else the closest title (>= 0.6 similar)."""
    links = {}
    for pr in prods:
        if pr["youtube_id"]:
            links[pr["youtube_id"]] = pr
            continue
        best, score = None, 0.0
        for v in videos:
            r = difflib.SequenceMatcher(None, pr["title"].lower(), v["snippet"]["title"].lower()).ratio()
            if r > score:
                best, score = v, r
        if best and score >= 0.6 and best["id"] not in links:
            links[best["id"]] = pr
    return links


# ------------------------------------------------------------------------------------------- collect
def _iso_minutes(d):
    """ISO 8601 duration (PT12M11S) -> minutes."""
    import re
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0.0
    dd, h, mm, ss = (int(x or 0) for x in m.groups())
    return dd * 1440 + h * 60 + mm + ss / 60


def collect(yt, today=None):
    today = today or date.today()
    vids = [v for v in yt.uploads() if v.get("status", {}).get("privacyStatus") == "public"]
    data = []
    for v in vids:
        pub = v["snippet"]["publishedAt"][:10]
        rec = {"id": v["id"], "title": v["snippet"]["title"], "published": pub,
               "minutes": round(_iso_minutes(v["contentDetails"]["duration"]), 2),
               "views_public": int(v["statistics"].get("viewCount", 0)),
               "age_days": (today - date.fromisoformat(pub)).days}
        start, end = pub, today.isoformat()
        f = f"video=={v['id']}"
        try:
            row = yt.report(start, end, "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                                        "likes,comments,shares,subscribersGained", filters=f)
            rec.update(row[0] if row else {})
        except RuntimeError as e:
            rec["error"] = str(e)[:200]
        try:
            row = yt.report(start, end, "videoThumbnailImpressions,videoThumbnailImpressionsClickRate", filters=f)
            rec.update(row[0] if row else {})
        except RuntimeError:
            rec["ctr_note"] = "impressions/CTR not available from the API for this video"
        try:
            rec["traffic"] = {r["insightTrafficSourceType"]: r["views"] for r in
                              yt.report(start, end, "views", dimensions="insightTrafficSourceType", filters=f)}
        except RuntimeError:
            pass
        try:
            rec["retention"] = [[r["elapsedVideoTimeRatio"], r["audienceWatchRatio"]] for r in
                                yt.report(start, end, "audienceWatchRatio", dimensions="elapsedVideoTimeRatio",
                                          filters=f)]
        except RuntimeError:
            rec["retention"] = []
        data.append(rec)
    return {"collected": datetime.now(timezone.utc).isoformat(timespec="seconds"), "videos": data}


# --------------------------------------------------------------------------------------------- learn
def _retention_at(curve, ratio):
    pts = sorted(curve)
    if not pts:
        return None
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / ((x1 - x0) or 1)
    return pts[-1][1] if ratio > pts[-1][0] else pts[0][1]


def drop_offs(curve, prod, minutes, top=3):
    """The steepest falls in the retention curve (after the first 5%), with the narration at that moment.
    Scene timing is estimated from word counts (narration pace is steady), so times are approximate."""
    pts = sorted(curve)
    if len(pts) < 10 or not prod:
        return []
    falls = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 < 0.05 or x1 > 0.97:
            continue
        falls.append((y0 - y1, x0))
    words = [len(s["text"].split()) for s in prod["scenes"]]
    total = sum(words) or 1
    out = []
    for fall, x in sorted(falls, reverse=True)[:top]:
        if fall <= 0:
            continue
        acc, scene = 0, prod["scenes"][-1]
        for s, w in zip(prod["scenes"], words):
            if (acc + w) / total >= x:
                scene = s
                break
            acc += w
        sec = x * minutes * 60
        out.append({"at": f"{int(sec // 60)}:{int(sec % 60):02d}", "fall_pct": round(fall * 100, 1),
                    "chapter": scene["chapter"], "line": scene["text"]})
    return out


def learn(data, prods):
    links = match([{"id": v["id"], "snippet": {"title": v["title"]}} for v in data["videos"]], prods)
    rows = []
    for v in data["videos"]:
        pr = links.get(v["id"])
        curve = v.get("retention") or []
        rows.append({
            "id": v["id"], "title": v["title"], "published": v["published"], "age_days": v["age_days"],
            "minutes": v["minutes"], "production": pr["slug"] if pr else None,
            "views": v.get("views", v.get("views_public")), "avg_view_pct": v.get("averageViewPercentage"),
            "avg_view_min": round((v.get("averageViewDuration") or 0) / 60, 2),
            "retention_30s": round(_retention_at(curve, 30 / max(v["minutes"] * 60, 1)) * 100, 1) if curve else None,
            "ctr_pct": v.get("videoThumbnailImpressionsClickRate"), "impressions": v.get("videoThumbnailImpressions"),
            "subs": v.get("subscribersGained"), "likes": v.get("likes"),
            "top_traffic": max((v.get("traffic") or {"-": 0}).items(), key=lambda kv: kv[1])[0],
            "features": {k: pr[k] for k in ("words", "opening_words", "chapters", "graphics_share", "new_pictures",
                                            "looks", "kind")} if pr else None,
            "drop_offs": drop_offs(curve, pr, v["minutes"]),
        })
    lessons = []
    n = len([r for r in rows if r["avg_view_pct"] is not None])
    if n >= MIN_VIDEOS_FOR_PATTERNS:
        for feat, label in (("graphics_share", "share of information graphics"), ("opening_words", "opening length"),
                            ("words", "script length")):
            pts = [(r["features"][feat], r["avg_view_pct"]) for r in rows if r["features"] and r["avg_view_pct"]]
            if len(pts) >= MIN_VIDEOS_FOR_PATTERNS:
                xs, ys = zip(*pts)
                try:
                    c = statistics.correlation(xs, ys)
                except statistics.StatisticsError:
                    continue
                if abs(c) >= 0.5:
                    lessons.append(f"{'More' if c > 0 else 'Less'} {label} has gone with higher average % viewed "
                                   f"(correlation {c:+.2f} over {len(pts)} videos). Treat as a lead, not proof.")
    done = {e for e in load_state().get("experiments_done", [])}
    nxt = next((e for e in EXPERIMENTS if e[0] not in done), None)
    return {"videos": rows, "lessons": lessons, "enough_data": n >= MIN_VIDEOS_FOR_PATTERNS,
            "next_experiment": {"key": nxt[0], "description": nxt[1]} if nxt else None}


# ------------------------------------------------------------------------------------------- outputs
def load_state():
    p = os.path.join(CHANNEL_DIR, "agent_state.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def playbook_md(result, scout=None):
    L = ["# Channel playbook (written by the agent)", "",
         f"Updated {datetime.now(timezone.utc):%Y-%m-%d}. The agent reads this before planning each episode.", ""]
    L += ["## Scorecard", "", "| Video | Age (days) | Views | Avg % viewed | Still watching at 0:30 | CTR | Subs | Top traffic |",
          "|---|---|---|---|---|---|---|---|"]
    for r in result["videos"]:
        f = lambda x, suf="": "–" if x is None else f"{x}{suf}"
        L.append(f"| {r['title'][:60]} | {r['age_days']} | {f(r['views'])} | {f(r['avg_view_pct'], '%')} | "
                 f"{f(r['retention_30s'], '%')} | {f(r['ctr_pct'], '%')} | {f(r['subs'])} | {r['top_traffic']} |")
    L += ["", "## Where viewers leave", "",
          "The steepest drops in each retention curve, with the line being narrated (times approximate).", ""]
    for r in result["videos"]:
        if r["drop_offs"]:
            L.append(f"**{r['title'][:70]}**")
            for d in r["drop_offs"]:
                L.append(f"- {d['at']} (−{d['fall_pct']} pts, {d['chapter']}): “{d['line'][:140]}”")
            L.append("")
    L += ["## Lessons", ""]
    if result["enough_data"] and result["lessons"]:
        L += [f"- {x}" for x in result["lessons"]]
    elif result["enough_data"]:
        L.append("- No strong pattern yet across the videos.")
    else:
        L.append(f"- Fewer than {MIN_VIDEOS_FOR_PATTERNS} videos with analytics: differences are noted above but not "
                 f"treated as lessons yet. Until then, lean on outside benchmarks (the scout's outliers).")
    if result["next_experiment"]:
        L += ["", "## Next experiment (change one thing per video)", "", f"- {result['next_experiment']['description']}"]
    if scout:
        L += ["", "## Trend scout", "", scout]
    return "\n".join(L) + "\n"


def write(result, scout_md=None):
    os.makedirs(CHANNEL_DIR, exist_ok=True)
    with open(os.path.join(CHANNEL_DIR, "insights.json"), "w") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(CHANNEL_DIR, "playbook.md"), "w") as f:
        f.write(playbook_md(result, scout_md))
