"""Posts an approved vertical video to YouTube Shorts, Facebook Reels, Instagram Reels and TikTok.

Shared with the reels agent (Rockinthemkicks/reels-agent, reels/publish.py). Secrets come from environment
variables (GitHub Actions secrets); settings from config/social.json. A post item is a dict with
"youtube_title", "caption" and "hashtags".
"""
import json
import os
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {"youtube": False, "facebook": True, "instagram": True, "tiktok": True,
            "youtube_privacy": "private", "youtube_category": "27", "label_ai_content": True,
            "tiktok_mode": "inbox", "graph_api_version": "v21.0"}


def load_config(path=None) -> dict:
    """{"publish": {...}} from config/social.json, falling back to safe defaults."""
    p = Path(path) if path else ROOT / "config" / "social.json"
    cfg = dict(DEFAULTS)
    if p.exists():
        cfg.update(json.loads(p.read_text()))
    return {"publish": cfg}


def secret(name: str, required: bool = False) -> str:
    val = os.environ.get(name, "").strip()
    if required and not val:
        raise RuntimeError(f"Missing secret {name}. Add it in GitHub → Settings → Secrets → Actions.")
    return val


def configured(name: str) -> bool:
    """True if the secrets a platform needs are present."""
    need = {"youtube": ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"],
            "facebook": ["FB_PAGE_ID", "FB_PAGE_TOKEN"],
            "instagram": ["IG_USER_ID", "FB_PAGE_TOKEN"],
            "tiktok": ["TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REFRESH_TOKEN"]}[name]
    return all(secret(n) for n in need)


def caption_text(d: dict, limit: int = 2200) -> str:
    tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in d["hashtags"])
    return f"{d['caption']}\n\n{tags}"[:limit]


# ── YouTube Shorts ───────────────────────────────────────────────────

def _google_token() -> str:
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": secret("YT_CLIENT_ID", True), "client_secret": secret("YT_CLIENT_SECRET", True),
        "refresh_token": secret("YT_REFRESH_TOKEN", True), "grant_type": "refresh_token"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def youtube(video: Path, d: dict, cfg: dict) -> str:
    tok = _google_token()
    size = video.stat().st_size
    meta = {
        "snippet": {"title": (d["youtube_title"][:90] + " #Shorts")[:100],
                    "description": caption_text(d, 4500), "tags": d["hashtags"][:15],
                    "categoryId": str(cfg["publish"].get("youtube_category", "27"))},
        "status": {"privacyStatus": cfg["publish"]["youtube_privacy"],
                   "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": bool(cfg["publish"]["label_ai_content"])},
    }
    init = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
        data=json.dumps(meta), timeout=60)
    init.raise_for_status()
    up = requests.put(init.headers["Location"], data=video.read_bytes(),
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}, timeout=600)
    up.raise_for_status()
    return f"https://youtube.com/shorts/{up.json()['id']}"


# ── Facebook Reels (Page) ─────────────────────────────────────────────

def facebook(video: Path, d: dict, cfg: dict) -> str:
    v = cfg["publish"]["graph_api_version"]
    page, tok = secret("FB_PAGE_ID", True), secret("FB_PAGE_TOKEN", True)
    start = requests.post(f"https://graph.facebook.com/{v}/{page}/video_reels",
                          data={"upload_phase": "start", "access_token": tok}, timeout=60)
    start.raise_for_status()
    vid = start.json()["video_id"]
    up = requests.post(f"https://rupload.facebook.com/video-upload/{v}/{vid}",
                       headers={"Authorization": f"OAuth {tok}", "offset": "0",
                                "file_size": str(video.stat().st_size)},
                       data=video.read_bytes(), timeout=600)
    up.raise_for_status()
    fin = requests.post(f"https://graph.facebook.com/{v}/{page}/video_reels", data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": caption_text(d), "access_token": tok}, timeout=60)
    fin.raise_for_status()
    return f"https://facebook.com/reel/{vid}"


# ── Instagram Reels (Business/Creator account linked to the Page) ─────

def instagram(video: Path, d: dict, cfg: dict) -> str:
    v = cfg["publish"]["graph_api_version"]
    ig, tok = secret("IG_USER_ID", True), secret("FB_PAGE_TOKEN", True)
    c = requests.post(f"https://graph.facebook.com/{v}/{ig}/media", data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption_text(d),
        "share_to_feed": "true", "access_token": tok}, timeout=60)
    c.raise_for_status()
    cid = c.json()["id"]
    up = requests.post(f"https://rupload.facebook.com/ig-api-upload/{v}/{cid}",
                       headers={"Authorization": f"OAuth {tok}", "offset": "0",
                                "file_size": str(video.stat().st_size)},
                       data=video.read_bytes(), timeout=600)
    up.raise_for_status()
    for _ in range(40):  # Instagram processes the video before it can be published
        s = requests.get(f"https://graph.facebook.com/{v}/{cid}",
                         params={"fields": "status_code,status", "access_token": tok}, timeout=30).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram processing error: {s}")
        time.sleep(10)
    p = requests.post(f"https://graph.facebook.com/{v}/{ig}/media_publish",
                      data={"creation_id": cid, "access_token": tok}, timeout=60)
    p.raise_for_status()
    return f"instagram media {p.json()['id']}"


# ── TikTok ─────────────────────────────────────────────────────────────

def _tiktok_token() -> str:
    r = requests.post("https://open.tiktokapis.com/v2/oauth/token/", data={
        "client_key": secret("TIKTOK_CLIENT_KEY", True), "client_secret": secret("TIKTOK_CLIENT_SECRET", True),
        "grant_type": "refresh_token", "refresh_token": secret("TIKTOK_REFRESH_TOKEN", True)}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def tiktok(video: Path, d: dict, cfg: dict) -> str:
    tok = _tiktok_token()
    size = video.stat().st_size
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}
    if cfg["publish"]["tiktok_mode"] == "direct":
        url = "https://open.tiktokapis.com/v2/post/publish/video/init/"
        body = {"post_info": {"title": caption_text(d, 2000), "privacy_level": "SELF_ONLY",
                              "disable_comment": False, "disable_duet": False, "disable_stitch": False,
                              "is_aigc": bool(cfg["publish"]["label_ai_content"])},
                "source_info": source}
    else:  # inbox → lands in your TikTok drafts/notifications to finish posting
        url = "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/"
        body = {"source_info": source}
    init = requests.post(url, headers={"Authorization": f"Bearer {tok}",
                                       "Content-Type": "application/json; charset=UTF-8"},
                         json=body, timeout=60)
    init.raise_for_status()
    data = init.json()["data"]
    up = requests.put(data["upload_url"], data=video.read_bytes(), headers={
        "Content-Type": "video/mp4", "Content-Range": f"bytes 0-{size - 1}/{size}"}, timeout=600)
    up.raise_for_status()
    return f"tiktok {cfg['publish']['tiktok_mode']} upload {data['publish_id']}"


PLATFORMS = {"youtube": youtube, "facebook": facebook, "instagram": instagram, "tiktok": tiktok}


def publish_all(video: Path, draft: dict, cfg: dict, only=None) -> dict:
    """Post to every enabled platform (or just `only`). Platforms without secrets are reported, not tried."""
    results = {}
    for name, fn in PLATFORMS.items():
        if (only is not None and name not in only) or (only is None and not cfg["publish"].get(name)):
            continue
        if not configured(name):
            results[name] = {"ok": False, "error": "not connected yet (secrets missing)"}
            continue
        try:
            results[name] = {"ok": True, "result": fn(video, draft, cfg)}
        except Exception as e:
            detail = getattr(getattr(e, "response", None), "text", "")[:300]
            results[name] = {"ok": False, "error": f"{e} {detail}".strip()}
    return results
