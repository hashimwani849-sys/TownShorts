#!/usr/bin/env python3
"""Daily Cloud 3D Promo Ad Generator for ClipForge Studio Instagram Reels.

Runs cleanly inside TownShorts GitHub Actions (0% phone RAM) using the Three.js +
Kokoro TTS engine, completely isolated from RobloxTown's YouTube queue/state.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.story.schema import unknown_keys, validate  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
STATE_FILE = ROOT / "ig_promo_data" / "ig_promo_state.json"
DRAFTS_DIR = ROOT / "stories" / "_drafts"
IG_OUT_DIR = ROOT / "ig_publish"
CLIPFORGE_RELEASES_API = "https://api.github.com/repos/hashimwani849-sys/ClipForgeStudio/releases/latest"
CLIPFORGE_DL_URL = "https://github.com/hashimwani849-sys/ClipForgeStudio/releases/latest"

BASE_CAST = {
    "milo": {
        "hair": "rbx:376548738",
        "shirt": "rbx:robloxjacket",
        "pants": "rbx:blackjeanswhiteshoes",
        "skin": "#eab892",
        "wear": ["adventure_pack"],
        "voice": "boy",
    },
    "zoe": {
        "hair": "rbx:6501746646",
        "shirt": "rbx:pastelstarburst",
        "pants": "rbx:beautifuljeans",
        "skin": "#ffd6b4",
        "lashes": True,
        "voice": "narrator",
    },
    "jay": {
        "hair": "rbx:1103003368",
        "shirt": "rbx:motorcycle",
        "pants": "rbx:rippedskater",
        "skin": "#a06e50",
        "voice": "boy2",
    },
}


def fetch_latest_clipforge_release() -> dict:
    fallback = {"tag": "v2.1.17", "ver_spoken": "two point one", "notes": "Instant themes, Quick Google Sign-In, 17 AI providers & AES-256 vault."}
    try:
        req = urllib.request.Request(
            CLIPFORGE_RELEASES_API,
            headers={"Accept": "application/vnd.github+json", "User-Agent": "TownShorts-IG-Promo"},
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        tag = str(data.get("tag_name") or "v2.1.17").strip()
        nums = re.findall(r"\d+", tag)
        ver_spoken = " ".join(nums[:2]) if len(nums) >= 2 else "two point one"
        body = str(data.get("body") or "").strip()
        return {"tag": tag, "ver_spoken": ver_spoken, "notes": body[:300] or fallback["notes"]}
    except Exception:
        return fallback


def build_pillars(rel: dict) -> list[dict]:
    tag = rel["tag"]
    ver_spoken = rel["ver_spoken"]
    return [
        {
            "slug": "ig-ad-peakcut-clipper",
            "title": "Paste Any Stream Link -> Instant Viral Clips (0% RAM)",
            "caption": (
                f"Stop scrubbing 4-hour VODs manually! ✂️🔥\n\n"
                f"Inside ClipForge Studio {tag}, paste ANY YouTube, Twitch, or Kick link, pick a PeakCut caption preset, "
                f"and let cloud servers cut & upload vertical Shorts at 0% phone RAM.\n\n"
                f"👇 100% FREE APK in bio ({CLIPFORGE_DL_URL})\n"
                f"📩 DM \"SETUP\" if you want your automated Shorts workflow wired up for you!\n\n"
                f"#ClipForgeStudio #PeakCut #YouTubeShorts #TwitchClips #AIAutomation #Reels #ContentCreator"
            ),
            "scenes": [
                {"loc": "city", "sky": "day_puffy", "line": "I spent four *hours* scrubbing a gaming stream and got ZERO views!", "title": "CLIP FASTER", "cam": "wide group push",
                 "actors": ["milo -1.5,0 f20 tired/dead_inside hold:phone", "zoe 1.5,0 f-20 talk/smug hold:phone", "jay 3.3,0 f-30 /curious"],
                 "fx": [{"type": "label", "on": "milo", "text": "4 HOURS WASTED", "color": "#ff3b5c"}], "sfx": "vineboom@hours"},
                {"speaker": "zoe", "line": "Why cut clips by hand when *PeakCut* mode inside ClipForge does it for free?!", "cam": "medium zoe punch",
                 "actors": ["zoe 0,0 f0 point/confident hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "PEAKCUT MODE", "color": "#FF8B33"}, "magic_aura:zoe"], "sfx": "ding@PeakCut", "overlay": "flash"},
                {"line": "Paste any YouTube, Twitch, or Kick *stream* link straight from your phone!", "cam": "wide group orbit",
                 "actors": ["zoe -1.2,0 f15 cheer/proud hold:phone", "milo 1.6,0 f-20 shocked/starstruck"],
                 "fx": ["glow_orb:zoe", "sparkles:zoe"], "sfx": "whoosh@stream"},
                {"speaker": "jay", "line": "Does it add those *bouncing* big-word gaming captions too?!", "cam": "close jay",
                 "actors": ["jay 0,0 f0 talk/curious"], "sfx": "click@bouncing"},
                {"speaker": "zoe", "line": "Classic Pop, Big Word, *Gaming* Hype, previewed live right inside the app!", "cam": "medium zoe push",
                 "actors": ["zoe 0,0 f0 dance/happy hold:phone", "jay -2.3,0 f25 /awe"],
                 "fx": [{"type": "label", "on": "zoe", "text": "LIVE CAPTIONS", "color": "#06b6d4"}, "stars:zoe"], "sfx": "sparkle@Gaming", "overlay": "speedlines"},
                {"speaker": "milo", "line": "And my phone doesn't *lag* or overheat at all?!", "cam": "close milo",
                 "actors": ["milo 0,0 f0 shocked/grin"], "sfx": "gasp@lag"},
                {"speaker": "zoe", "line": "Zero phone *RAM*! Cloud runners render while you sleep!", "cam": "extreme zoe punch",
                 "actors": ["zoe 0,0 f0 jump/laugh"],
                 "fx": [{"type": "label", "on": "zoe", "text": "0% PHONE RAM", "color": "#10b981", "glitch": True}, "magic_burst:zoe confetti:zoe"], "sfx": "tada@RAM", "overlay": "flash"},
                {"line": "Download ClipForge Studio FREE from bio, or DM *SETUP* to launch today!", "cam": "wide group pull",
                 "actors": ["milo -1.8,0 f15 cheer/grin", "zoe 0.2,0 f0 jump/whee hold:trophy", "jay 2.3,0 f-20 cheer/happy"],
                 "fx": ["confetti:milo", "sparkles:zoe"], "sfx": "coin@SETUP"},
            ],
        },
        {
            "slug": "ig-ad-17-ai-brains",
            "title": "17 AI Models + Live Key Tester Inside One Free Android App",
            "caption": (
                f"Gemini, Groq, OpenRouter, Claude, DeepSeek, or local Ollama — pick your own AI brain! 🧠⚡\n\n"
                f"ClipForge Studio {tag} includes a 17-provider AI tester + AI Hook & 3D Story Script Writer built straight into Android.\n\n"
                f"👇 Grab the free APK from bio ({CLIPFORGE_DL_URL})\n"
                f"📩 Want full 24/7 automation setup? DM \"SETUP\"!\n\n"
                f"#AIContentCreator #ClipForgeStudio #GeminiAI #Groq #YouTubeAutomation #AndroidApp"
            ),
            "scenes": [
                {"loc": "school", "sky": "day_puffy", "line": "Paying thirty *dollars* a month just for one locked A-I tool?!", "title": "17 AI PROVIDERS", "cam": "wide group push",
                 "actors": ["jay -1.5,0 f20 facepalm/tired", "zoe 1.5,0 f-20 talk/smug hold:phone", "milo 3.3,0 f-35 /curious"],
                 "fx": [{"type": "label", "on": "jay", "text": "$30/MO LOCKED", "color": "#ff3b5c"}], "sfx": "vineboom@dollars"},
                {"speaker": "zoe", "line": "ClipForge Studio gives you *seventeen* A-I providers in one clean app!", "cam": "medium zoe punch",
                 "actors": ["zoe 0,0 f0 point/confident hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "17 AI BRAINS", "color": "#FF8B33"}, "magic_aura:zoe"], "sfx": "ding@seventeen", "overlay": "flash"},
                {"line": "Bring your free *Gemini*, Groq, OpenRouter, Claude, or DeepSeek key!", "cam": "wide group orbit",
                 "actors": ["zoe -1.2,0 f15 talk/proud", "milo 1.6,0 f-20 shocked/starstruck"],
                 "fx": ["portal_swirl:zoe", "stars:zoe"], "sfx": "whoosh@Gemini"},
                {"speaker": "milo", "line": "Does it actually *test* my key and find working models?!", "cam": "close milo",
                 "actors": ["milo 0,0 f0 think/curious"], "sfx": "click@test"},
                {"speaker": "zoe", "line": "One tap verifies live models AND *writes* viral hooks and three-D story scripts!", "cam": "medium zoe push",
                 "actors": ["zoe 0,0 f0 cheer/happy hold:phone", "jay -2.2,0 f25 /awe"],
                 "fx": [{"type": "label", "on": "zoe", "text": "AI HOOK WRITER", "color": "#06b6d4"}, "sparkles:zoe"], "sfx": "sparkle@writes", "overlay": "speedlines"},
                {"speaker": "jay", "line": "Wait... no paywall or *credits* system at all?!", "cam": "close jay",
                 "actors": ["jay 0,0 f0 shocked/grin"], "sfx": "gasp@credits"},
                {"speaker": "zoe", "line": "Zero credits! Bring your own free key, stay *unlocked* forever!", "cam": "extreme zoe punch",
                 "actors": ["zoe 0,0 f0 jump/laugh"],
                 "fx": [{"type": "label", "on": "zoe", "text": "$0 UNLOCKED", "color": "#10b981", "glitch": True}, "magic_burst:zoe confetti:zoe"], "sfx": "tada@unlocked", "overlay": "flash"},
                {"line": "Link in bio for ClipForge Studio FREE — or DM *SETUP* for custom automation!", "cam": "wide group pull",
                 "actors": ["milo -1.8,0 f15 cheer/grin", "zoe 0.2,0 f0 jump/whee hold:trophy", "jay 2.3,0 f-20 cheer/happy"],
                 "fx": ["confetti:milo", "sparkles:zoe"], "sfx": "coin@SETUP"},
            ],
        },
        {
            "slug": "ig-ad-security-vault",
            "title": "AES-256 Hardware Vault + PIN Lock + Libsodium Sync",
            "caption": (
                f"Never hand your API keys to sketchy third-party websites! 🔐🛡\n\n"
                f"ClipForge Studio {tag} encrypts every user's account separately inside Android KeyStore AES-256-GCM + PBKDF2 PIN lock + Screen Shield, "
                f"and seals secrets directly to GitHub via Libsodium.\n\n"
                f"👇 Free APK link in bio ({CLIPFORGE_DL_URL})\n\n"
                f"#CyberSecurity #ClipForgeStudio #AES256 #AndroidDev #CreatorTools #PrivacyFirst"
            ),
            "scenes": [
                {"loc": "alley", "sky": "night", "line": "Stop pasting your *private* YouTube keys into random shady websites!", "title": "PROTECT YOUR KEYS", "cam": "wide group push",
                 "actors": ["milo -1.5,0 f20 worried/worried hold:phone", "zoe 1.5,0 f-20 talk/confident hold:phone"],
                 "fx": [{"type": "label", "on": "milo", "text": "RISKY SITES", "color": "#ff3b5c"}], "sfx": "vineboom@private"},
                {"speaker": "zoe", "line": "ClipForge Studio locks everything strictly on YOUR *phone* with hardware encryption!", "cam": "medium zoe punch",
                 "actors": ["zoe 0,0 f0 point/confident hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "AES-256-GCM", "color": "#10b981"}, "magic_aura:zoe"], "sfx": "ding@phone", "overlay": "flash"},
                {"line": "Zero developer servers, *zero* tracking, and separate vaults for every Google account!", "cam": "wide group orbit",
                 "actors": ["zoe -1.2,0 f15 talk/proud", "jay 1.6,0 f-20 shocked/awe"],
                 "fx": ["glow_orb:zoe", "sparkles:zoe"], "sfx": "whoosh@zero"},
                {"speaker": "jay", "line": "What if someone grabs my phone or tries to *screenshot* my keys?!", "cam": "close jay",
                 "actors": ["jay 0,0 f0 shocked/worried"], "sfx": "gasp@screenshot"},
                {"speaker": "zoe", "line": "Built-in P-B-K-D-F-two passcode auto-lock AND *Screen Shield* blacks out captures!", "cam": "medium zoe push",
                 "actors": ["zoe 0,0 f0 cheer/smug hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "SCREEN SHIELD", "color": "#06b6d4"}, "stars:zoe"], "sfx": "sparkle@Screen", "overlay": "speedlines"},
                {"line": "Plus one-tap *Libsodium* sealing pushes encrypted secrets straight to your GitHub!", "cam": "close zoe",
                 "actors": ["zoe 0,0 f0 dance/happy"],
                 "fx": [{"type": "label", "on": "zoe", "text": "LIBSODIUM SYNC", "color": "#FF8B33"}], "sfx": "tada@Libsodium"},
                {"line": "100% Free, private, and ready now — download ClipForge Studio from link in bio!", "cam": "wide group pull",
                 "actors": ["milo -1.8,0 f15 cheer/grin", "zoe 0.2,0 f0 jump/whee hold:trophy", "jay 2.3,0 f-20 cheer/happy"],
                 "fx": ["confetti:zoe", "sparkles:milo"], "sfx": "coin@bio"},
            ],
        },
        {
            "slug": "ig-ad-latest-update",
            "title": f"ClipForge Studio {tag} Update: Instant Themes + Minimal UI",
            "caption": (
                f"NEW UPDATE {tag} JUST DROPPED! 🚀✨\n\n"
                f"What's new in ClipForge Studio {tag}:\n"
                f"• PeakCut Minimal UI (Warm White + Espresso Dark)\n"
                f"• Instant 0ms Surface Theme, Accent & Workspace Layout switching\n"
                f"• Fixed Quick Google Sign-In + Stale Cache Prevention\n"
                f"• Full 3D Story Engine + Live Streamer Tracker\n\n"
                f"👇 Update free via link in bio ({CLIPFORGE_DL_URL})\n"
                f"📩 DM \"SETUP\" for Done-For-You Channel Automation!\n\n"
                f"#ClipForgeStudio #AppUpdate #PeakCut #AndroidApp #Reels #Automation"
            ),
            "scenes": [
                {"loc": "plaza", "sky": "sunset", "line": f"ClipForge Studio version *{ver_spoken}* just dropped and it's cleaner than ever!", "title": f"UPDATE {tag.upper()}", "cam": "wide group push",
                 "actors": ["zoe 0,0 f0 wave/happy hold:phone", "milo -1.8,0 f20 cheer/grin", "jay 1.9,0 f-20 cheer/awe"],
                 "fx": [{"type": "label", "on": "zoe", "text": f"NEW {tag}", "color": "#FF8B33"}, "sparkles:zoe"], "sfx": "ding@dropped", "overlay": "flash"},
                {"speaker": "milo", "line": "Whoa, it has *PeakCut* minimal light mode AND espresso dark themes now?!", "cam": "close milo",
                 "actors": ["milo 0,0 f0 shocked/starstruck hold:phone"], "sfx": "whoosh@PeakCut"},
                {"speaker": "zoe", "line": "Switch accents, dark mode, or studio layout in *zero* milliseconds!", "cam": "medium zoe punch",
                 "actors": ["zoe 0,0 f0 dance/confident hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "INSTANT THEMES", "color": "#06b6d4"}, "magic_aura:zoe"], "sfx": "sparkle@zero", "overlay": "speedlines"},
                {"line": "Track live Twitch and Kick *streamers* straight inside the Clips tab!", "cam": "wide group orbit",
                 "actors": ["zoe -1.2,0 f15 point/happy", "jay 1.5,0 f-20 cheer/grin"],
                 "fx": ["glow_orb:zoe", "stars:zoe"], "sfx": "click@streamers"},
                {"speaker": "jay", "line": "And Google sign-in works right away without complex *developer* hurdles?!", "cam": "close jay",
                 "actors": ["jay 0,0 f0 talk/happy"], "sfx": "ding@developer"},
                {"speaker": "zoe", "line": "Faster, cleaner, AES-256 locked, and still one hundred percent *FREE*!", "cam": "extreme zoe punch",
                 "actors": ["zoe 0,0 f0 jump/laugh"],
                 "fx": [{"type": "label", "on": "zoe", "text": "100% FREE", "color": "#10b981", "glitch": True}, "magic_burst:zoe confetti:zoe"], "sfx": "tada@FREE", "overlay": "flash"},
                {"line": "Tap link in bio to grab the latest APK — or DM *SETUP* to automate your channel!", "cam": "wide group pull",
                 "actors": ["milo -1.8,0 f15 cheer/grin", "zoe 0.2,0 f0 jump/whee hold:trophy", "jay 2.3,0 f-20 cheer/happy"],
                 "fx": ["confetti:milo", "sparkles:zoe"], "sfx": "coin@SETUP"},
            ],
        },
        {
            "slug": "ig-ad-streamer-radar",
            "title": "Live Streamer Tracker + 1-Tap Hero Clip Workflow",
            "caption": (
                f"Never miss a viral Twitch or Kick stream moment again! 📡🎯\n\n"
                f"ClipForge Studio {tag} tracks VTubers, IRL & FPS creators, checks who's LIVE right now, "
                f"and sends streams straight to your PeakCut cloud clipper.\n\n"
                f"👇 Download FREE APK in bio ({CLIPFORGE_DL_URL})\n\n"
                f"#TwitchStreamer #KickStreaming #ClipForgeStudio #PeakCut #GamingClips #Shorts"
            ),
            "scenes": [
                {"loc": "cafe", "sky": "day_puffy", "line": "Everyone posts top *streamer* clips while you're still sleeping?!", "title": "LIVE STREAM RADAR", "cam": "wide group push",
                 "actors": ["milo -1.5,0 f20 tired/dead_inside hold:phone", "zoe 1.5,0 f-20 talk/smug hold:phone"],
                 "fx": [{"type": "label", "on": "milo", "text": "TOO LATE", "color": "#ff3b5c"}], "sfx": "vineboom@streamer"},
                {"speaker": "zoe", "line": "Open *Streamers* radar inside ClipForge Studio and tap Check Live!", "cam": "medium zoe punch",
                 "actors": ["zoe 0,0 f0 point/confident hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "LIVE RADAR", "color": "#FF8B33"}, "magic_aura:zoe"], "sfx": "ding@Streamers", "overlay": "flash"},
                {"line": "Track V-Tubers, F-P-S pros, or add ANY *custom* Twitch and Kick creator!", "cam": "wide group orbit",
                 "actors": ["zoe -1.2,0 f15 cheer/proud", "jay 1.6,0 f-20 shocked/starstruck"],
                 "fx": ["portal_swirl:zoe", "stars:zoe"], "sfx": "whoosh@custom"},
                {"speaker": "jay", "line": "And one tap sends their stream straight to *PeakCut* cloud auto-clipper?!", "cam": "close jay",
                 "actors": ["jay 0,0 f0 shocked/grin"], "sfx": "click@PeakCut"},
                {"speaker": "zoe", "line": "Even pre-stage million-view *hero* clips ahead of golden hour!", "cam": "medium zoe push",
                 "actors": ["zoe 0,0 f0 dance/happy hold:phone", "milo -2.3,0 f25 /awe"],
                 "fx": [{"type": "label", "on": "zoe", "text": "HERO QUEUE", "color": "#06b6d4"}, "sparkles:zoe"], "sfx": "sparkle@hero", "overlay": "speedlines"},
                {"line": "Grab ClipForge Studio free in bio — zero ads, zero paywalls!", "cam": "wide group pull",
                 "actors": ["milo -1.8,0 f15 cheer/grin", "zoe 0.2,0 f0 jump/whee hold:trophy", "jay 2.3,0 f-20 cheer/happy"],
                 "fx": ["confetti:zoe", "sparkles:milo"], "sfx": "coin@bio"},
            ],
        },
        {
            "slug": "ig-ad-feedback-support",
            "title": "Faced an Issue, Got a Doubt, or Want a New Update? Tell Us!",
            "caption": (
                f"Found a bug, confused about setup, or want a new feature in ClipForge Studio {tag}? 🛠️💬\n\n"
                f"You don't have to figure it out alone:\n"
                f"• Tap the 💬 Feedback button right inside the app\n"
                f"• Tap Check Updates ↗ for the newest APK release\n"
                f"• Or drop a comment / DM here on Instagram — we fix bugs & ship updates fast!\n\n"
                f"👇 Free APK link in bio ({CLIPFORGE_DL_URL})\n"
                f"📩 Comment your issue or DM \"HELP\" / \"SETUP\"!\n\n"
                f"#ClipForgeStudio #CreatorSupport #AppUpdate #PeakCut #AndroidApp #Community"
            ),
            "scenes": [
                {"loc": "city", "sky": "day_puffy", "line": "Faced a weird *bug*, confused by a step, or wishing the app had ONE more feature?!", "title": "NEED HELP OR UPDATE?", "cam": "wide group push",
                 "actors": ["milo -1.5,0 f20 facepalm/worried hold:phone", "zoe 1.5,0 f-20 talk/confident hold:phone", "jay 3.3,0 f-30 /curious"],
                 "fx": [{"type": "label", "on": "milo", "text": "STUCK OR BUG?", "color": "#ff3b5c"}], "sfx": "vineboom@bug"},
                {"speaker": "milo", "line": "Where do I even ask for help or request a *new* update?!", "cam": "close milo",
                 "actors": ["milo 0,0 f0 think/worried"], "sfx": "gasp@update"},
                {"speaker": "zoe", "line": "Just tap the *feedback* icon right inside ClipForge Studio!", "cam": "medium zoe punch",
                 "actors": ["zoe 0,0 f0 point/confident hold:phone"],
                 "fx": [{"type": "label", "on": "zoe", "text": "TAP FEEDBACK 💬", "color": "#FF8B33"}, "magic_aura:zoe"], "sfx": "ding@feedback", "overlay": "flash"},
                {"line": "Send bugs, setup *doubts*, or feature ideas straight to the developer in one click!", "cam": "wide group orbit",
                 "actors": ["zoe -1.2,0 f15 cheer/proud hold:phone", "jay 1.6,0 f-20 shocked/awe"],
                 "fx": ["glow_orb:zoe", "sparkles:zoe"], "sfx": "whoosh@doubts"},
                {"speaker": "jay", "line": "What about new app *updates* when features drop?!", "cam": "close jay",
                 "actors": ["jay 0,0 f0 talk/curious"], "sfx": "click@updates"},
                {"speaker": "zoe", "line": "Tap Check *Updates* inside the app OR grab every new build right from our bio!", "cam": "medium zoe push",
                 "actors": ["zoe 0,0 f0 dance/happy hold:phone", "milo -2.3,0 f25 /happy"],
                 "fx": [{"type": "label", "on": "zoe", "text": "FAST UPDATES ⚡", "color": "#06b6d4"}, "stars:zoe"], "sfx": "sparkle@Updates", "overlay": "speedlines"},
                {"line": "Drop your *issue*, doubt, or next update request in the comments or DM *HELP* right now!", "cam": "wide group pull",
                 "actors": ["milo -1.8,0 f15 cheer/grin", "zoe 0.2,0 f0 jump/whee hold:trophy", "jay 2.3,0 f-20 cheer/happy"],
                 "fx": ["confetti:zoe", "sparkles:milo"], "sfx": "tada@HELP"},
            ],
        },
    ]


def load_ig_state() -> dict:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if STATE_FILE.is_file():
        try:
            d = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                d.setdefault("history", [])
                return d
        except Exception:
            pass
    return {"history": []}


def save_ig_state(st: dict) -> None:
    st["history"] = st.get("history", [])[-30:]
    STATE_FILE.write_text(json.dumps(st, indent=2), encoding="utf-8")


def send_telegram(mp4: Path, caption: str) -> bool:
    bot = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not (bot and chat):
        return False
    print("[TELEGRAM] Uploading daily promo reel to Telegram chat...", flush=True)
    cmd = [
        "curl", "-sS", "-f", "-X", "POST",
        f"https://api.telegram.org/bot{bot}/sendVideo",
        "-F", f"chat_id={chat}",
        "-F", f"video=@{mp4}",
        "-F", f"caption={caption[:1000]}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print("[TELEGRAM] Sent cleanly!", flush=True)
        return True
    print(f"[TELEGRAM] Failed: {res.stderr[:200]}", flush=True)
    return False


def main() -> None:
    rel = fetch_latest_clipforge_release()
    print(f"[CLIPFORGE] Latest release: {rel['tag']}", flush=True)
    pillars = build_pillars(rel)

    explicit = os.environ.get("IG_PILLAR", "").strip()
    scale = float(os.environ.get("TOWN_SCALE", "0.67"))
    st = load_ig_state()

    if explicit and explicit != "auto":
        chosen = next((p for p in pillars if p["slug"] == explicit), None)
        if not chosen:
            raise RuntimeError(f"Unknown IG_PILLAR '{explicit}'. Choices: {[p['slug'] for p in pillars]}")
    else:
        recent = set(st.get("history", [])[-(len(pillars) - 1):])
        chosen = next((p for p in pillars if p["slug"] not in recent), pillars[0])

    slug = chosen["slug"]
    story_obj = {
        "title": chosen["title"],
        "genre": "in_this_town",
        "narrator": "narrator",
        "dialogue": True,
        "music": "upbeat",
        "musicVol": 0.14,
        "style": {"captionWords": 1, "uppercase": True, "emphColor": "#FF8B33"},
        "cast": BASE_CAST,
        "scenes": chosen["scenes"],
    }

    unk = unknown_keys(story_obj)
    errs = validate(story_obj)
    if unk or errs:
        raise RuntimeError(f"Promo story schema failed for {slug}: unknown={unk} errors={errs}")

    draft_dir = DRAFTS_DIR / slug
    draft_dir.mkdir(parents=True, exist_ok=True)
    draft_path = draft_dir / "story.json"
    draft_path.write_text(json.dumps(story_obj, indent=2), encoding="utf-8")
    print(f"[STORY] Validated & wrote {draft_path}", flush=True)

    env = os.environ.copy()
    env["RS_CPU"] = "1"
    env["TTS_PROVIDER"] = "kokoro"
    cmd = [
        sys.executable,
        str(ROOT / "pipeline" / "produce.py"),
        str(draft_path),
        "--workers", "4",
        "--blur", "1",
        "--scale", str(scale),
        "--force",
    ]
    print(f"[RENDER] Running: {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, env=env, cwd=str(ROOT), check=True)

    pub_dir = ROOT / "publish" / slug
    mp4 = pub_dir / f"{slug}.mp4"
    if not mp4.is_file():
        cands = sorted(pub_dir.glob("*.mp4")) if pub_dir.is_dir() else []
        if not cands:
            raise RuntimeError(f"No rendered MP4 found in {pub_dir}")
        mp4 = cands[0]

    today_ist = datetime.now(IST).strftime("%Y-%m-%d")
    out_dir = IG_OUT_DIR / f"{today_ist}_{slug}"
    out_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = out_dir / f"{today_ist}_{slug}.mp4"
    shutil.copy2(mp4, final_mp4)
    (out_dir / "caption.txt").write_text(chosen["caption"], encoding="utf-8")

    st.setdefault("history", []).append(slug)
    save_ig_state(st)

    send_telegram(final_mp4, chosen["caption"])
    print(f"[DONE] IG Promo Reel ready: {final_mp4} ({final_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
