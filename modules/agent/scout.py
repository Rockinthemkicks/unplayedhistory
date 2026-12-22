"""
Trend scout: recent videos in the niche that are beating their own channel's usual numbers ("outliers").
An outlier on a small or mid-size channel is the clearest early sign of a topic viewers want right now.

outlier score = video views / the channel's average views per video. Also reported: views per day.
Uses the YouTube Data API search (100 quota units a call; the default daily quota is 10,000).
The weekly agent adds what the API can't see (news, X, TikTok, Reddit, release calendars) by web research.
"""
import json
import os
import re
from collections import Counter
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STOP = set("the a an of and to in on for is are was what how why who every all your you this that with from gta "
           "grand theft auto story explained lore video game games".split())


def _seconds(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def load_config():
    return json.load(open(os.path.join(ROOT, "config", "agent.json")))


def outliers(yt, cfg=None, now=None):
    cfg = (cfg or load_config())["scout"]
    now = now or datetime.now(timezone.utc)
    after = (now - timedelta(days=cfg["lookback_days"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    seen, ids = set(), []
    for q in cfg["queries"]:
        for it in yt.search(q, after):
            vid = it["id"]["videoId"]
            if vid not in seen:
                seen.add(vid)
                ids.append((vid, q))
    vids = {v["id"]: v for v in yt.videos([i for i, _ in ids])}
    chans = {c["id"]: c for c in yt.channels(sorted({v["snippet"]["channelId"] for v in vids.values()}))}
    rows = []
    for vid, q in ids:
        v = vids.get(vid)
        if not v:
            continue
        c = chans.get(v["snippet"]["channelId"], {})
        st = c.get("statistics", {})
        views = int(v["statistics"].get("viewCount", 0))
        n_vids = max(int(st.get("videoCount", 0) or 0), 1)
        avg = max(int(st.get("viewCount", 0) or 0) / n_vids, 1)
        pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        days = max((now - pub).total_seconds() / 86400, 0.5)
        if views < cfg["min_views"]:
            continue
        secs = _seconds(v.get("contentDetails", {}).get("duration"))
        if secs and secs < cfg.get("min_seconds", 240) or "#short" in v["snippet"]["title"].lower():
            continue                      # the channel makes long-form: Shorts are a different market
        rows.append({"title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                     "subs": int(st.get("subscriberCount", 0) or 0), "views": views,
                     "outlier": round(views / avg, 1), "views_per_day": int(views / days),
                     "age_days": round(days, 1), "query": q, "url": f"https://youtu.be/{vid}"})
    rows.sort(key=lambda r: (r["outlier"], r["views_per_day"]), reverse=True)
    return rows[:cfg["top"]]


def themes(rows, top=8):
    words = Counter()
    for r in rows:
        for w in set(re.findall(r"[a-z0-9']{3,}", r["title"].lower())) - STOP:
            words[w] += 1
    return [w for w, n in words.most_common(top) if n > 1]


def scout_md(rows):
    if not rows:
        return "No outliers found this week (or the scout couldn't run)."
    L = ["Recent niche videos beating their channel's usual views (outlier = views ÷ the channel's average).", "",
         "| Outlier | Views/day | Title | Channel (subs) |", "|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['outlier']}× | {r['views_per_day']:,} | [{r['title'][:70]}]({r['url']}) | "
                 f"{r['channel']} ({r['subs']:,}) |")
    t = themes(rows)
    if t:
        L += ["", f"Recurring words in the outliers: {', '.join(t)}."]
    return "\n".join(L)
