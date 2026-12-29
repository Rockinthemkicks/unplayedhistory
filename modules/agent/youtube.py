"""
YouTube access for the channel agent: the owner's OAuth refresh token (repository secrets
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN) is exchanged for a short-lived access token.
Read-only calls only here: channel uploads, video details, analytics, search. Nothing is printed
that could reveal a token.
"""
import os
import time

import requests

TOKEN_URL = "https://oauth2.googleapis.com/token"
DATA = "https://www.googleapis.com/youtube/v3"
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"


class NotConnected(RuntimeError):
    pass


class YouTube:
    def __init__(self, client_id=None, client_secret=None, refresh_token=None, session=None):
        self.client_id = client_id or os.environ.get("YT_CLIENT_ID")
        self.client_secret = client_secret or os.environ.get("YT_CLIENT_SECRET")
        self.refresh_token = refresh_token or os.environ.get("YT_REFRESH_TOKEN")
        if not (self.client_id and self.client_secret and self.refresh_token):
            raise NotConnected("YouTube isn't connected yet: add YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN "
                               "as repository secrets (docs/AGENT.md).")
        self.http = session or requests.Session()
        self._token, self._expires = None, 0

    def _auth(self):
        if not self._token or time.time() > self._expires - 60:
            r = self.http.post(TOKEN_URL, data={"client_id": self.client_id, "client_secret": self.client_secret,
                                                "refresh_token": self.refresh_token, "grant_type": "refresh_token"},
                               timeout=30)
            if r.status_code != 200:
                raise NotConnected(f"Google refused the refresh token ({r.status_code}). If the consent screen is in "
                                   f"'Testing', tokens expire after 7 days: publish it, then make a new token.")
            j = r.json()
            self._token, self._expires = j["access_token"], time.time() + j.get("expires_in", 3600)
        return {"Authorization": f"Bearer {self._token}"}

    def get(self, url, **params):
        for attempt in range(3):
            r = self.http.get(url, params=params, headers=self._auth(), timeout=60)
            if r.status_code in (429, 500, 503) and attempt < 2:
                time.sleep(2 ** attempt * 3)
                continue
            if r.status_code != 200:
                raise RuntimeError(f"YouTube API {r.status_code}: {r.text[:300]}")
            return r.json()

    # ------------------------------------------------------------------ channel and videos
    def my_channel(self):
        items = self.get(f"{DATA}/channels", part="snippet,contentDetails,statistics", mine="true").get("items", [])
        if not items:
            raise NotConnected("The token isn't for a channel (sign in with the Google account that owns the channel).")
        return items[0]

    def uploads(self, limit=200):
        ch = self.my_channel()
        pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, token = [], None
        while len(ids) < limit:
            j = self.get(f"{DATA}/playlistItems", part="contentDetails", playlistId=pl, maxResults=50,
                         **({"pageToken": token} if token else {}))
            ids += [i["contentDetails"]["videoId"] for i in j.get("items", [])]
            token = j.get("nextPageToken")
            if not token:
                break
        return self.videos(ids[:limit])

    def videos(self, ids):
        out = []
        for k in range(0, len(ids), 50):
            j = self.get(f"{DATA}/videos", part="snippet,contentDetails,statistics,status", id=",".join(ids[k:k + 50]))
            out += j.get("items", [])
        return out

    def channels(self, ids):
        out = []
        for k in range(0, len(ids), 50):
            out += self.get(f"{DATA}/channels", part="snippet,statistics", id=",".join(ids[k:k + 50])).get("items", [])
        return out

    def search(self, q, published_after, max_results=25, order="viewCount"):
        """100 quota units per call (default daily quota: 10,000)."""
        return self.get(f"{DATA}/search", part="snippet", q=q, type="video", order=order, maxResults=max_results,
                        publishedAfter=published_after, relevanceLanguage="en").get("items", [])

    # ------------------------------------------------------------------ analytics
    def report(self, start, end, metrics, dimensions=None, filters=None, sort=None, max_results=None):
        params = {"ids": "channel==MINE", "startDate": start, "endDate": end, "metrics": metrics}
        for k, v in (("dimensions", dimensions), ("filters", filters), ("sort", sort), ("maxResults", max_results)):
            if v:
                params[k] = v
        j = self.get(ANALYTICS, **params)
        cols = [c["name"] for c in j.get("columnHeaders", [])]
        return [dict(zip(cols, row)) for row in j.get("rows", [])]
