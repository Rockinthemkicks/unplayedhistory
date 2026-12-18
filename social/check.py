"""Check which account each platform's saved keys reach. Read-only: never posts or changes anything.

    python -m social.check            # uses the secrets in the environment and config/social.json "expect"

For each platform: ✅ connected to the expected brand account, ⚠️ connected but to a different account
(or one we can't confirm), ❌ keys missing or rejected. Exit code 0 unless something is connected to the
wrong account or a key was rejected. Needs only the `requests` package.
"""
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "social.json"
GRAPH = "https://graph.facebook.com/{v}"


def _env(name):
    return os.environ.get(name, "").strip()


def _norm(handle):
    return (handle or "").strip().lstrip("@").lower()


def _expect():
    try:
        cfg = json.loads(CONFIG.read_text())
    except Exception:
        cfg = {}
    exp = cfg.get("expect", {})
    return {k: [_norm(x) for x in (v if isinstance(v, list) else [v]) if x] for k, v in exp.items()}, cfg


def check_youtube():
    if not all(_env(n) for n in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        return None, "keys missing"
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": _env("YT_CLIENT_ID"), "client_secret": _env("YT_CLIENT_SECRET"),
        "refresh_token": _env("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}, timeout=30)
    if not r.ok:
        return None, f"Google rejected the keys ({r.json().get('error', r.status_code)}); sign in again"
    tok = r.json()["access_token"]
    r = requests.get("https://www.googleapis.com/youtube/v3/channels",
                     params={"part": "snippet", "mine": "true"},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    if not r.ok:
        return None, f"YouTube refused ({r.status_code}); the sign-in may lack read access"
    items = r.json().get("items", [])
    if not items:
        return None, "signed in, but that Google account has no YouTube channel"
    sn = items[0]["snippet"]
    return [_norm(sn.get("customUrl")), _norm(sn.get("title"))], f"{sn.get('title')} ({sn.get('customUrl', 'no handle')})"


def check_facebook(v):
    pid, tok = _env("FB_PAGE_ID"), _env("FB_PAGE_TOKEN")
    if not (pid and tok):
        return None, "keys missing"
    r = requests.get(f"{GRAPH.format(v=v)}/{pid}", params={"fields": "name,username", "access_token": tok}, timeout=30)
    if not r.ok:
        return None, f"Facebook rejected the keys: {r.json().get('error', {}).get('message', r.status_code)}"
    d = r.json()
    return [_norm(d.get("username")), _norm(d.get("name"))], f"Page \"{d.get('name')}\""


def check_instagram(v):
    uid, tok = _env("IG_USER_ID"), _env("FB_PAGE_TOKEN")
    if not (uid and tok):
        return None, "keys missing"
    r = requests.get(f"{GRAPH.format(v=v)}/{uid}", params={"fields": "username", "access_token": tok},
                     timeout=30)
    if not r.ok:
        return None, f"Instagram rejected the keys: {r.json().get('error', {}).get('message', r.status_code)}"
    d = r.json()
    return [_norm(d.get("username"))], f"@{d.get('username')}"


def check_tiktok():
    if not all(_env(n) for n in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REFRESH_TOKEN")):
        return None, "keys missing"
    r = requests.post("https://open.tiktokapis.com/v2/oauth/token/", data={
        "client_key": _env("TIKTOK_CLIENT_KEY"), "client_secret": _env("TIKTOK_CLIENT_SECRET"),
        "grant_type": "refresh_token", "refresh_token": _env("TIKTOK_REFRESH_TOKEN")}, timeout=30)
    d = r.json() if r.content else {}
    if not r.ok or "access_token" not in d:
        return None, f"TikTok rejected the keys ({d.get('error', r.status_code)}); sign in again"
    r = requests.get("https://open.tiktokapis.com/v2/user/info/",
                     params={"fields": "display_name,username"},
                     headers={"Authorization": f"Bearer {d['access_token']}"}, timeout=30)
    if not r.ok:  # username needs the user.info.profile scope; fall back to the display name
        r = requests.get("https://open.tiktokapis.com/v2/user/info/", params={"fields": "display_name"},
                         headers={"Authorization": f"Bearer {d['access_token']}"}, timeout=30)
    user = (r.json().get("data") or {}).get("user") or {}
    # Compare the handle when TikTok returns it; a display name is only the fallback (owner-approved 2026-12-18),
    # since a personal account can share the brand's display name.
    names = [_norm(user["username"])] if user.get("username") else [_norm(user.get("display_name"))]
    label = f"@{user['username']}" if user.get("username") else f"\"{user.get('display_name', '?')}\" (display name)"
    return names, label


def main():
    expect, cfg = _expect()
    v = cfg.get("graph_api_version", "v21.0")
    checks = {"youtube": check_youtube, "facebook": lambda: check_facebook(v),
              "instagram": lambda: check_instagram(v), "tiktok": check_tiktok}
    lines, bad = [], False
    for name, fn in checks.items():
        try:
            names, info = fn()
        except Exception as e:
            names, info = None, f"check failed ({e.__class__.__name__})"
        want = expect.get(name, [])
        if names is None:
            icon = "➖" if info == "keys missing" else "❌"
            bad |= icon == "❌"
        elif not want:
            icon = "⚠️"
            info += " (no expected account set in config/social.json, so please confirm)"
        elif any(n and n in want for n in names):
            icon = "✅"
        else:
            icon, bad = "❌", True
            info += f" — WRONG ACCOUNT, expected @{want[0]}"
        lines.append(f"{icon} {name}: {info}")
        print(f"[report] {'finding' if icon in '✅➖⚠️' else 'blocked'}: {name}: {icon} {info}")
    summary = "\n".join(lines)
    print("\n" + summary)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write("## Connection check\n\n" + summary.replace("\n", "  \n") + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
