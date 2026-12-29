"""One-time helper to get refresh tokens. Run on your computer:

    python -m social.get_tokens youtube
    python -m social.get_tokens tiktok

Then paste the printed values into GitHub Actions secrets.
"""
import http.server
import secrets
import sys
import urllib.parse
import webbrowser

import requests


def youtube():
    cid = input("Google OAuth client ID: ").strip()
    csec = input("Google OAuth client secret: ").strip()
    redirect = "http://localhost:8765"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": redirect, "response_type": "code",
        "access_type": "offline", "prompt": "consent",
        "scope": "https://www.googleapis.com/auth/youtube.upload "
                 "https://www.googleapis.com/auth/youtube.readonly"})
    code = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            code.update(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Done - you can close this tab.")

        def log_message(self, *a):
            pass

    print("Opening browser… sign in with the account that owns this channel.")
    webbrowser.open(url)
    print(url)
    http.server.HTTPServer(("localhost", 8765), H).handle_request()
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "code": code["code"][0], "client_id": cid, "client_secret": csec,
        "redirect_uri": redirect, "grant_type": "authorization_code"}).json()
    print("\nYT_CLIENT_ID =", cid)
    print("YT_CLIENT_SECRET =", csec)
    print("YT_REFRESH_TOKEN =", r["refresh_token"])


def tiktok():
    key = input("TikTok client key: ").strip()
    sec = input("TikTok client secret: ").strip()
    redirect = input("Redirect URI registered in your TikTok app (https://…): ").strip()
    url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": key, "response_type": "code", "redirect_uri": redirect,
        "scope": "user.info.basic,video.upload", "state": secrets.token_hex(8)})
    print("Open this, approve, then copy the 'code=' value from the address bar you land on:\n", url)
    webbrowser.open(url)
    code = urllib.parse.unquote(input("code: ").strip())
    r = requests.post("https://open.tiktokapis.com/v2/oauth/token/", data={
        "client_key": key, "client_secret": sec, "code": code,
        "grant_type": "authorization_code", "redirect_uri": redirect}).json()
    print("\nTIKTOK_CLIENT_KEY =", key)
    print("TIKTOK_CLIENT_SECRET =", sec)
    print("TIKTOK_REFRESH_TOKEN =", r.get("refresh_token", r))


if __name__ == "__main__":
    {"youtube": youtube, "tiktok": tiktok}[sys.argv[1]]()
