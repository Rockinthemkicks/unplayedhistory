"""Weekly social insights from the brand's own Facebook Page and Instagram keys. Read-only.

    python -m social.insights [--days 7]

Uses FB_PAGE_ID + FB_PAGE_TOKEN (Facebook) and IG_USER_ID + FB_PAGE_TOKEN (Instagram): the brand's keys,
never a personal account. Prints an I'm finished report ([report] lines), writes the week's numbers to
handbook/team_log/social_insights.jsonl (so the weekly manager review can learn from them) and a readable
handbook/SOCIAL_INSIGHTS.md. Platforms without keys are skipped. Commenters' names are never stored.
"""
import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "handbook" / "team_log" / "social_insights.jsonl"
PAGE = ROOT / "handbook" / "SOCIAL_INSIGHTS.md"


def _v():
    try:
        return json.loads((ROOT / "config" / "social.json").read_text()).get("graph_api_version", "v21.0")
    except Exception:
        return "v21.0"


def _get(path, **params):
    params.setdefault("access_token", os.environ.get("FB_PAGE_TOKEN", ""))
    r = requests.get(f"https://graph.facebook.com/{_v()}/{path}", params=params, timeout=30)
    data = r.json() if r.content else {}
    if not r.ok:
        raise RuntimeError((data.get("error") or {}).get("message", f"HTTP {r.status_code}"))
    return data


def _metric(obj_id, names):
    """Ask for each metric separately: Meta retires metrics often, and one bad name fails the whole call."""
    out = {}
    for name in names:
        try:
            d = _get(f"{obj_id}/insights", metric=name)
            vals = (d.get("data") or [{}])[0].get("values") or [{}]
            out[name] = vals[-1].get("value")
        except Exception:
            pass
    return out


def _questions(comments):
    qs = []
    for c in comments:
        t = " ".join((c.get("text") or c.get("message") or "").split())
        if "?" in t and len(t) > 8:
            qs.append(t[:140])
    return qs


def instagram(since):
    uid = os.environ.get("IG_USER_ID")
    if not (uid and os.environ.get("FB_PAGE_TOKEN")):
        return None
    acct = _get(uid, fields="username,followers_count,media_count")
    media = _get(f"{uid}/media", fields="id,caption,media_product_type,timestamp,permalink,like_count,comments_count",
                 limit=50).get("data", [])
    posts, questions = [], []
    for m in media:
        if m.get("timestamp", "")[:10] < since:
            continue
        ins = _metric(m["id"], ["reach", "views", "saved", "shares"])
        try:
            questions += _questions(_get(f"{m['id']}/comments", fields="text", limit=50).get("data", []))
        except Exception:
            pass
        posts.append({"title": (m.get("caption") or "").split("\n")[0][:80], "link": m.get("permalink"),
                      "likes": m.get("like_count", 0), "comments": m.get("comments_count", 0),
                      "reach": ins.get("reach"), "views": ins.get("views"), "saves": ins.get("saved"),
                      "shares": ins.get("shares")})
    return {"account": "@" + acct.get("username", "?"), "followers": acct.get("followers_count"),
            "posts": posts, "questions": list(dict.fromkeys(questions))[:8]}


def facebook(since):
    pid = os.environ.get("FB_PAGE_ID")
    if not (pid and os.environ.get("FB_PAGE_TOKEN")):
        return None
    page = _get(pid, fields="name,followers_count,fan_count")
    feed = _get(f"{pid}/posts", fields="id,message,created_time,permalink_url,shares,"
                "reactions.summary(true).limit(0),comments.summary(true).limit(25){message}", limit=50,
                since=since).get("data", [])
    posts, questions = [], []
    for p in feed:
        ins = _metric(p["id"], ["post_impressions_unique", "post_video_views"])
        comments = (p.get("comments") or {}).get("data", [])
        questions += _questions(comments)
        posts.append({"title": (p.get("message") or "").split("\n")[0][:80], "link": p.get("permalink_url"),
                      "likes": ((p.get("reactions") or {}).get("summary") or {}).get("total_count", 0),
                      "comments": ((p.get("comments") or {}).get("summary") or {}).get("total_count", 0),
                      "shares": (p.get("shares") or {}).get("count", 0),
                      "reach": ins.get("post_impressions_unique"), "views": ins.get("post_video_views")})
    return {"account": page.get("name"), "followers": page.get("followers_count") or page.get("fan_count"),
            "posts": posts, "questions": list(dict.fromkeys(questions))[:8]}


def _score(p):
    return p.get("reach") or p.get("views") or (p.get("likes", 0) + 3 * p.get("comments", 0))


def _last_followers(platform):
    if not HISTORY.exists():
        return None
    for line in reversed(HISTORY.read_text().splitlines()):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("platform") == platform:
            return row.get("followers")
    return None


def summarize(platform, data):
    lines = []
    posts = sorted(data["posts"], key=_score, reverse=True)
    prev = _last_followers(platform)
    f = data.get("followers")
    change = f" ({f - prev:+d} vs last week)" if isinstance(f, int) and isinstance(prev, int) else ""
    lines.append(f"{platform} {data['account']}: {len(posts)} posts this week, {f if f is not None else '?'} followers{change}")
    fmt = lambda p: (f"\"{p['title'] or 'untitled'}\" — reach {p.get('reach') or '?'}, views {p.get('views') or '?'}, "
                     f"likes {p.get('likes', 0)}, comments {p.get('comments', 0)} {p.get('link') or ''}").strip()
    if posts:
        lines.append(f"{platform} best: {fmt(posts[0])}")
        if len(posts) > 1:
            lines.append(f"{platform} weakest: {fmt(posts[-1])}")
    for q in data["questions"][:3]:
        lines.append(f"{platform} comment question: \"{q}\"")
    return lines


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--days", type=int, default=7)
    args = a.parse_args(argv)
    since = (dt.date.today() - dt.timedelta(days=args.days)).isoformat()
    findings, any_platform = [], False
    week = {"date": dt.date.today().isoformat(), "since": since}
    for name, fn in (("Instagram", instagram), ("Facebook", facebook)):
        try:
            data = fn(since)
        except Exception as e:
            print(f"[report] blocked: {name} insights failed: {str(e)[:200]}")
            continue
        if data is None:
            print(f"[report] finding: {name}: not connected yet (no keys), skipped")
            continue
        any_platform = True
        lines = summarize(name, data)
        findings += lines
        for l in lines:
            print(f"[report] finding: {l}")
        HISTORY.parent.mkdir(parents=True, exist_ok=True)
        with HISTORY.open("a") as fh:
            fh.write(json.dumps({**week, "platform": name, "account": data["account"],
                                 "followers": data.get("followers"), "posts": data["posts"],
                                 "questions": data["questions"]}, ensure_ascii=False) + "\n")
    if any_platform:
        print(f"[report] did: read this week's Instagram/Facebook numbers (since {since})")
        print("[report] next: the weekly manager review turns these into lessons for the next videos")
        PAGE.write_text(f"# Social insights — week ending {week['date']}\n\nRebuilt weekly by `social/insights.py` "
                        "from the brand's own keys. History: `team_log/social_insights.jsonl`.\n\n"
                        + "\n".join(f"- {l}" for l in findings) + "\n")
    else:
        print("[report] did: nothing to read yet: connect the brand's Facebook/Instagram keys first")
    return 0


if __name__ == "__main__":
    sys.exit(main())
