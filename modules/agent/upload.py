"""
Uploads a finished episode to the channel as PRIVATE (YouTube Data API, resumable upload).

YouTube locks uploads from an API project that hasn't passed its compliance audit to private anyway;
the owner makes the video public in YouTube Studio. The upload:
  - refuses if the episode already has a youtube_id (no duplicates) or the package/rights checks failed;
  - sets 'altered or synthetic content' honestly (AI narration voice and AI illustrations);
  - sets the thumbnail if the channel is allowed custom thumbnails (skipped quietly if not);
  - records the video id in production.json and publish/upload.json.

  python3 -m modules.agent.upload episodes/gaming/<slug> [--thumbnail path]
"""
import argparse
import json
import os
import sys

from .youtube import YouTube

UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos"
THUMBS = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"


def metadata(prod, description, tags=None):
    title = (prod.get("youtube_title") or prod["title"]).strip()
    if len(title) > 100:
        title = title[:97].rstrip() + "..."
    return {"snippet": {"title": title, "description": description[:5000], "tags": (tags or prod.get("tags") or [])[:30],
                        "categoryId": str(prod.get("youtube_category", "20")),       # 20 = Gaming
                        "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True, "embeddable": True}}


def check_channel(yt):
    """Refuse to upload if the signed-in channel isn't the one in config/social.json "expect" (approved 2026-12-09)."""
    cfg_path = os.path.join(os.path.dirname(__file__), "..", "..", "config", "social.json")
    try:
        want = [w.strip().lstrip("@").lower() for w in json.load(open(cfg_path)).get("expect", {}).get("youtube", [])]
    except (OSError, ValueError):
        want = []
    if not want:
        return
    r = yt.http.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                    headers=yt._auth(), timeout=30)
    items = r.json().get("items", []) if r.status_code == 200 else []
    sn = items[0]["snippet"] if items else {}
    have = [str(sn.get(k, "")).strip().lstrip("@").lower() for k in ("customUrl", "title")]
    if not any(h and h in want for h in have):
        raise SystemExit(f"The YouTube key reaches \"{sn.get('title', 'no channel')}\" ({sn.get('customUrl', '?')}), "
                         f"not @{want[0]}. Not uploading. Re-create YT_REFRESH_TOKEN for the right channel.")


def upload(yt, ep_dir, video_path, thumbnail=None):
    prod_path = os.path.join(ep_dir, "production.json")
    prod = json.load(open(prod_path))
    if prod.get("youtube_id"):
        raise SystemExit(f"Already uploaded as {prod['youtube_id']}; not uploading twice.")
    desc_path = os.path.join(ep_dir, "publish", "description.txt")
    if not os.path.exists(desc_path):
        raise SystemExit("No publishing package (publish/description.txt): run 'package' first.")
    body = metadata(prod, open(desc_path).read())
    check_channel(yt)
    import difflib
    for v in yt.uploads() if hasattr(yt, "uploads") else []:       # also catches videos uploaded by hand
        if difflib.SequenceMatcher(None, v["snippet"]["title"].lower(), body["snippet"]["title"].lower()).ratio() >= 0.9:
            raise SystemExit(f"The channel already has \"{v['snippet']['title']}\" ({v['id']}); not uploading twice. "
                             f"Record it as youtube_id in production.json if it's this episode.")
    size = os.path.getsize(video_path)
    h = yt._auth()
    r = yt.http.post(UPLOAD, params={"uploadType": "resumable", "part": "snippet,status"},
                     headers={**h, "Content-Type": "application/json; charset=UTF-8",
                              "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                     data=json.dumps(body), timeout=60)
    if r.status_code != 200 or "Location" not in r.headers:
        raise SystemExit(f"YouTube refused the upload ({r.status_code}): {r.text[:300]}")
    location = r.headers["Location"]
    for attempt in range(3):
        with open(video_path, "rb") as f:
            put = yt.http.put(location, headers={**yt._auth(), "Content-Type": "video/mp4"}, data=f, timeout=3600)
        if put.status_code in (200, 201):
            break
        if attempt == 2:
            raise SystemExit(f"Upload failed ({put.status_code}): {put.text[:300]}")
    vid = put.json()["id"]
    result = {"youtube_id": vid, "privacy": "private", "url": f"https://youtu.be/{vid}",
              "studio": f"https://studio.youtube.com/video/{vid}/edit", "title": body["snippet"]["title"],
              "contains_synthetic_media": True, "thumbnail": None}
    prod["youtube_id"] = vid
    with open(prod_path, "w") as f:
        json.dump(prod, f, indent=2, ensure_ascii=False)
    if thumbnail and os.path.exists(thumbnail):
        with open(thumbnail, "rb") as f:
            t = yt.http.post(THUMBS, params={"videoId": vid}, headers={**yt._auth(), "Content-Type": "image/png"},
                             data=f, timeout=120)
        result["thumbnail"] = "set" if t.status_code == 200 else f"not set ({t.status_code}: channel may need " \
                                                                  f"phone verification for custom thumbnails)"
    with open(os.path.join(ep_dir, "publish", "upload.json"), "w") as f:
        json.dump(result, f, indent=2)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--video", default=None)
    ap.add_argument("--thumbnail", default=None)
    a = ap.parse_args()
    res = upload(YouTube(), a.episode, a.video or os.path.join(a.episode, "out", "documentary.mp4"), a.thumbnail)
    print(json.dumps(res, indent=2))
