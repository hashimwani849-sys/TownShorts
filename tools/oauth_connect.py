#!/usr/bin/env python3
"""Tiny one-shot local OAuth callback server for connecting a YouTube channel to TownShorts.
Auto-exits immediately after saving TOWN_YT_ACCOUNTS_JSON to GitHub Secrets (0% idle RAM).
"""
import html
import http.server
import json
import os
import secrets
import subprocess
import sys
import urllib.parse
import urllib.request

CLIENT_ID = sys.argv[1]
CLIENT_SECRET = sys.argv[2]
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 8765
REPO = "hashimwani849-sys/TownShorts"
REDIRECT_URI = f"http://127.0.0.1:{PORT}/oauth/youtube/callback"
SCOPES = " ".join([
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube.force-ssl",
])
STATE = secrets.token_urlsafe(16)

auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "response_type": "code",
    "scope": SCOPES,
    "access_type": "offline",
    "prompt": "consent",
    "state": STATE,
})


class Handler(http.server.BaseHTTPRequestHandler):
    done = False

    def log_message(self, fmt, *args):
        pass

    def _html(self, status, title, body):
        payload = f"<!doctype html><html><body style='font-family:sans-serif;max-width:520px;margin:40px auto;padding:20px'><h2>{html.escape(title)}</h2><p>{body}</p></body></html>".encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/", "/start"):
            self.send_response(302)
            self.send_header("Location", auth_url)
            self.end_headers()
            return
        if parsed.path != "/oauth/youtube/callback":
            self._html(200, "TownShorts YouTube Connect", f'<a href="{html.escape(auth_url)}">Click here to sign in with Google</a>')
            return
        qs = urllib.parse.parse_qs(parsed.query)
        if "error" in qs:
            self._html(400, "Sign-in cancelled", html.escape(qs["error"][0]))
            return
        code = (qs.get("code") or [""])[0]
        state = (qs.get("state") or [""])[0]
        if not code or state != STATE:
            self._html(400, "Invalid or expired state", "Please ask the assistant for a fresh OAuth link.")
            return
        try:
            tok_req = urllib.request.Request(
                "https://oauth2.googleapis.com/token",
                data=urllib.parse.urlencode({
                    "code": code,
                    "client_id": CLIENT_ID,
                    "client_secret": CLIENT_SECRET,
                    "redirect_uri": REDIRECT_URI,
                    "grant_type": "authorization_code",
                }).encode(),
                method="POST",
            )
            tok = json.loads(urllib.request.urlopen(tok_req, timeout=30).read().decode())
            access_token = tok["access_token"]
            refresh_token = tok.get("refresh_token", "")
            if not refresh_token:
                raise RuntimeError("No refresh_token returned — remove app access in myaccount.google.com/permissions and retry.")
            ch_req = urllib.request.Request(
                "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            ch_data = json.loads(urllib.request.urlopen(ch_req, timeout=30).read().decode())
            items = ch_data.get("items") or []
            if not items:
                raise RuntimeError("No YouTube channel found on that Google account. Create a YouTube channel first at youtube.com/create_channel.")
            ch = items[0]
            cid = ch["id"]
            cname = ch["snippet"]["title"]
            if cid == "UCPaNhoJRDry35NzkPjbPw-g":
                raise RuntimeError("That is NoMercyClips! Please pick your NEW Roblox Town YouTube account instead.")
            payload = {f"yt_{cid}": {"channel_id": cid, "title": cname, "refresh_token": refresh_token}}
            subprocess.run(
                ["gh", "secret", "set", "TOWN_YT_ACCOUNTS_JSON", "-R", REPO, "--body", json.dumps(payload)],
                check=True,
            )
            print(f"CONNECTED_CHANNEL|{cid}|{cname}", flush=True)
            self._html(200, f"Connected: {html.escape(cname)}", f"Channel ID: <code>{html.escape(cid)}</code><br>Saved securely to GitHub Actions! You can close this tab.")
            Handler.done = True
        except Exception as e:
            print(f"CONNECT_ERROR|{e}", flush=True)
            self._html(500, "Connection failed", html.escape(str(e)))


if __name__ == "__main__":
    http.server.HTTPServer.allow_reuse_address = True
    srv = http.server.HTTPServer(("127.0.0.1", PORT), Handler)
    print(f"AUTH_URL|{auth_url}", flush=True)
    while not Handler.done:
        srv.handle_request()
    srv.server_close()
