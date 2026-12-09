#!/usr/bin/env python3
"""Headless cloud runner for TownShorts ("In This Town..." 3D Shorts).

Modes (CLOUD_MODE env or --mode):
  test_render  Render one story MP4 (default: bored-emergency) to publish/<slug>/<slug>.mp4 (no YouTube upload)
  auto         Daily golden-hour publish: enforce 1/day IST quota, render next unseen story, upload to YouTube
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE_DIR = ROOT / "runner_data"
STATE_FILE = STATE_DIR / "town_state.json"
PUBLISH_DIR = ROOT / "publish"
IST = timezone(timedelta(hours=5, minutes=30))

MAX_DAILY_UPLOADS = int(os.environ.get("CLOUD_MAX_DAILY_UPLOADS", "1"))
MIN_UPLOAD_GAP_SEC = int(os.environ.get("CLOUD_MIN_UPLOAD_GAP_SEC", "28800"))


def ist_today() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d")


def load_state() -> dict:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    if STATE_FILE.exists():
        try:
            d = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                d.setdefault("seen", [])
                d.setdefault("uploaded", [])
                d.setdefault("daily_counts", {})
                d.setdefault("last_upload_ts", 0)
                return d
        except Exception as e:
            print(f"[STATE] Failed to read {STATE_FILE}: {e}", flush=True)
    return {"seen": [], "uploaded": [], "daily_counts": {}, "last_upload_ts": 0}


def save_state(state: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def list_eligible_stories() -> list[tuple[str, dict]]:
    """Return sorted (slug, data) pairs for Three.js-compatible stories."""
    items = []
    for p in sorted(glob.glob(str(ROOT / "stories" / "*" / "story.json"))):
        path = Path(p)
        slug = path.parent.name
        if slug.startswith("_"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if data.get("engine") == "studio":
            continue
        items.append((slug, data))

    # Prioritize approved cosmic/superpower + viral comedy "In This Town" hits
    priority = {
        "cosmic-eyes-world": 0,
        "laugh-costs-cash": 1,
        "gravity-upside-down": 2,
        "secrets-above-head": 3,
        "time-thief-stars": 4,
        "snow-lies": 5,
        "cloud-walkers": 6,
        "power-swap-town": 90,
        "bored-emergency": 91,
        "loudest-mayor": 92,
        "paid-compliments": 93,
    }

    def sort_key(item: tuple[str, dict]):
        slug, data = item
        is_whatif = slug.startswith("whatif-") or data.get("genre") == "what_if"
        has_creature = "kraken" in json.dumps(data.get("cast", "")).lower() or "dragon" in json.dumps(data.get("cast", "")).lower()
        prio = priority.get(slug, 50)
        return (1 if has_creature else 0, 0 if slug in priority else 1, prio, 1 if is_whatif else 0, slug)

    items.sort(key=sort_key)
    return items


def pick_story(state: dict, explicit_slug: str = "", live_titles: set[str] | None = None) -> tuple[str, dict, str]:
    if explicit_slug:
        for cand in (ROOT / explicit_slug, ROOT / "stories" / "_drafts" / explicit_slug / "story.json", ROOT / "stories" / explicit_slug / "story.json"):
            if cand.is_file():
                data = json.loads(cand.read_text(encoding="utf-8"))
                return cand.parent.name, data, str(cand)
        raise RuntimeError(f"Requested story '{explicit_slug}' not found")

    stories = list_eligible_stories()
    if not stories:
        raise RuntimeError("No eligible Three.js stories found in stories/")

    seen = set(state.get("seen", []))
    live = live_titles or set()
    for slug, data in stories:
        if slug in seen:
            continue
        meta_title = re.sub(r"[^a-z0-9]+", " ", format_youtube_meta(slug, data)["title"].lower().replace("#shorts", "")).strip()
        raw_title = re.sub(r"[^a-z0-9]+", " ", (data.get("title") or "").lower()).strip()
        if meta_title in live or raw_title in live:
            state.setdefault("seen", []).append(slug)
            continue
        return slug, data, slug

    # All seen -> recycle oldest from beginning
    state["seen"] = []
    save_state(state)
    return stories[0][0], stories[0][1], stories[0][0]


def render_story(story_arg: str, slug: str, workers: int = 4, blur: int = 1, scale: float = 0.67, preview: bool = False) -> Path:
    env = os.environ.copy()
    env["RS_CPU"] = "1"
    env["TTS_PROVIDER"] = "kokoro"
    cmd = [
        sys.executable,
        str(ROOT / "pipeline" / "produce.py"),
        story_arg,
        "--workers",
        str(workers),
        "--blur",
        str(blur),
        "--scale",
        str(scale),
        "--force",
    ]
    if preview:
        cmd.append("--preview")
    print(f"[RENDER] Running: {' '.join(cmd)}", flush=True)
    t0 = time.time()
    subprocess.run(cmd, env=env, cwd=str(ROOT), check=True)
    if preview:
        prev = ROOT / "cache" / "out" / slug / "preview.jpg"
        if not prev.is_file():
            raise RuntimeError(f"Preview image missing: {prev}")
        dst_dir = PUBLISH_DIR / "_previews"
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / f"{slug}.jpg"
        shutil.copy2(prev, dst)
        return dst
    mp4 = PUBLISH_DIR / slug / f"{slug}.mp4"
    if not mp4.exists() or mp4.stat().st_size < 10_000:
        raise RuntimeError(f"Rendered MP4 missing or too small: {mp4}")

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=width,height,codec_type",
            "-of",
            "json",
            str(mp4),
        ],
        capture_output=True,
        text=True,
    )
    print(f"[RENDER] Finished {mp4.name} in {time.time() - t0:.1f}s ({mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
    if probe.returncode == 0:
        print(f"[PROBE] {probe.stdout.strip()}", flush=True)
    return mp4


def format_youtube_meta(slug: str, story: dict) -> dict:
    pub = story.get("publish") or {}
    raw_title = (pub.get("title") or story.get("title") or slug.replace("-", " ").title()).strip()
    if "#shorts" not in raw_title.lower():
        if len(raw_title) + 8 <= 100:
            raw_title = f"{raw_title} #shorts"
    title = raw_title[:100].strip()

    hook = (pub.get("description") or story.get("title") or "").strip()
    tags = [t.lstrip("#").strip() for t in (pub.get("tags") or []) if isinstance(t, str) and t.strip()]
    for base_tag in ["in this town", "roblox story", "roblox animation", "roblox shorts", "storytime", "shorts"]:
        if base_tag.lower() not in {t.lower() for t in tags}:
            tags.append(base_tag)

    hashtags = " ".join("#" + re.sub(r"[^a-zA-Z0-9]", "", t) for t in tags[:6] if re.sub(r"[^a-zA-Z0-9]", "", t))
    if "#shorts" not in hashtags.lower():
        hashtags = f"#shorts {hashtags}".strip()

    description = (
        f"{hook}\n\n"
        "What would you do if you lived in this town? Comment below! 👇\n"
        "Subscribe for daily crazy 'In This Town' stories & Part 2s! 🔔\n\n"
        f"{hashtags}"
    ).strip()

    return {
        "title": title,
        "description": description[:4900],
        "tags": tags[:15],
        "category_id": os.environ.get("YT_CATEGORY_ID", "24"),
    }


def refresh_google_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    body = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
    ).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=body, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    return data["access_token"]


def get_yt_access_token() -> str:
    raw_accounts = os.environ.get("TOWN_YT_ACCOUNTS_JSON", "").strip()
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    if not (raw_accounts and client_id and client_secret):
        raise RuntimeError("Missing TOWN_YT_ACCOUNTS_JSON / GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET")

    accounts = json.loads(raw_accounts)
    if isinstance(accounts, list):
        acct = accounts[0]
    elif isinstance(accounts, dict):
        if "refresh_token" in accounts:
            acct = accounts
        else:
            acct = next(iter(accounts.values()))
    else:
        raise RuntimeError("Invalid TOWN_YT_ACCOUNTS_JSON format")
    return refresh_google_token(client_id, client_secret, acct["refresh_token"])


def fetch_recent_yt_titles(max_results: int = 50) -> set[str]:
    """Fetch normalized titles already uploaded on RobloxTown to prevent cache-miss duplicates."""
    try:
        token = get_yt_access_token()
        req = urllib.request.Request(
            "https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true",
            headers={"Authorization": f"Bearer {token}"},
        )
        ch = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
        up_id = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        req2 = urllib.request.Request(
            f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={up_id}&maxResults={max_results}",
            headers={"Authorization": f"Bearer {token}"},
        )
        pl = json.loads(urllib.request.urlopen(req2, timeout=20).read().decode())
        titles = set()
        for it in pl.get("items", []):
            t = (it.get("snippet") or {}).get("title") or ""
            norm = re.sub(r"[^a-z0-9]+", " ", t.lower().replace("#shorts", "")).strip()
            if norm:
                titles.add(norm)
        print(f"[DEDUP] Loaded {len(titles)} existing YouTube titles", flush=True)
        return titles
    except Exception as e:
        print(f"[DEDUP] Could not fetch live titles: {e}", flush=True)
        return set()


def upload_to_youtube(mp4: Path, meta: dict) -> str:
    token = get_yt_access_token()

    snippet_body = {
        "snippet": {
            "title": meta["title"],
            "description": meta["description"],
            "tags": meta["tags"],
            "categoryId": meta["category_id"],
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": os.environ.get("YT_PRIVACY_STATUS", "public"),
            "selfDeclaredMadeForKids": False,
        },
    }

    init_req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(snippet_body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(mp4.stat().st_size),
            "X-Upload-Content-Type": "video/mp4",
        },
    )
    with urllib.request.urlopen(init_req, timeout=60) as resp:
        upload_url = resp.headers["Location"]

    video_bytes = mp4.read_bytes()
    put_req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        method="PUT",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "video/mp4",
            "Content-Length": str(len(video_bytes)),
        },
    )
    with urllib.request.urlopen(put_req, timeout=300) as resp:
        res = json.loads(resp.read().decode())
    vid = res.get("id", "")
    print(f"[LIVE] Uploaded https://youtube.com/shorts/{vid} (id={vid})", flush=True)
    return vid


def cleanup_render_cache() -> None:
    """Keep cache/tts + runner_data/ small, drop heavy video/segment intermediates."""
    for sub in ("out", "segments"):
        d = ROOT / "cache" / sub
        if d.exists():
            shutil.rmtree(d, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default=os.environ.get("CLOUD_MODE", "test_render"))
    ap.add_argument("--story", default=os.environ.get("TOWN_STORY", "").strip())
    ap.add_argument("--workers", type=int, default=int(os.environ.get("TOWN_WORKERS", "4")))
    ap.add_argument("--blur", type=int, default=int(os.environ.get("TOWN_BLUR", "1")))
    ap.add_argument("--scale", type=float, default=float(os.environ.get("TOWN_SCALE", "0.67")))
    args = ap.parse_args()

    state = load_state()
    today = ist_today()
    today_count = int(state.get("daily_counts", {}).get(today, 0))
    now = time.time()

    if args.mode == "auto":
        if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and datetime.now(IST).hour < 19:
            print(f"[SKIP] Scheduled run outside golden evening window ({datetime.now(IST).strftime('%H:%M IST')}). Waiting for 8:15 PM IST window.", flush=True)
            return
        if today_count >= MAX_DAILY_UPLOADS:
            print(f"[SKIP] Daily IST quota already reached ({today}: {today_count}/{MAX_DAILY_UPLOADS})", flush=True)
            return
        since = now - float(state.get("last_upload_ts", 0) or 0)
        if since < MIN_UPLOAD_GAP_SEC:
            print(f"[SKIP] Upload cooldown active ({since:.0f}s < {MIN_UPLOAD_GAP_SEC}s)", flush=True)
            return
        if not os.environ.get("TOWN_YT_ACCOUNTS_JSON", "").strip():
            print("[SKIP] TOWN_YT_ACCOUNTS_JSON secret not configured yet. Connect 2nd YouTube account first.", flush=True)
            return

    if args.mode == "preview_drafts":
        drafts = sorted(glob.glob(str(ROOT / "stories" / "_drafts" / "*" / "story.json")))
        for p in drafts:
            dpath = Path(p)
            dslug = dpath.parent.name
            print(f"[PREVIEW] Rendering storyboard for {dslug}...", flush=True)
            render_story(str(dpath), dslug, workers=args.workers, blur=args.blur, scale=args.scale, preview=True)
        hero = args.story or "power-swap-town"
        hslug, _, harg = pick_story(state, hero)
        mp4 = render_story(harg, hslug, workers=args.workers, blur=args.blur, scale=args.scale, preview=False)
        print(f"[PREVIEW-DONE] Draft previews ready + full sample video: {mp4} (NO YouTube upload)", flush=True)
        cleanup_render_cache()
        return

    live_titles = fetch_recent_yt_titles() if args.mode == "auto" else set()
    target_slug = args.story or ("bored-emergency" if args.mode == "test_render" and not args.story else "")
    slug, story, story_arg = pick_story(state, target_slug, live_titles=live_titles)
    print(f"[PICK] mode={args.mode} slug={slug} title={story.get('title', '')!r}", flush=True)

    mp4 = render_story(story_arg, slug, workers=args.workers, blur=args.blur, scale=args.scale)
    meta = format_youtube_meta(slug, story)
    print(f"[META] title={meta['title']!r}", flush=True)

    if args.mode == "auto":
        vid = upload_to_youtube(mp4, meta)
        state.setdefault("seen", []).append(slug)
        state.setdefault("uploaded", []).append({"slug": slug, "video_id": vid, "date": today, "ts": now})
        state.setdefault("daily_counts", {})[today] = today_count + 1
        state["last_upload_ts"] = now
        save_state(state)
    else:
        print(f"[TEST] Rendered only (no YouTube upload): {mp4}", flush=True)

    cleanup_render_cache()


if __name__ == "__main__":
    main()
