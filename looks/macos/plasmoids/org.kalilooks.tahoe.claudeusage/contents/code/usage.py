#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# kali-looks: Claude's usage for the menu bar. Asks Anthropic for the same numbers Claude
# Code's /usage shows (the 5-hour session and the week), signed in with Claude Code's own
# login (~/.claude/.credentials.json, read only: never changed here).
#
# That login lasts about 8 hours and only Claude Code renews it, which it does whenever it
# runs. If nothing has run it since (the desktop app has a login of its own), this asks
# Claude Code to renew it: one tiny "ok" message on Haiku with every customization off, at
# most once every 30 minutes.
#
# That endpoint allows only a few calls before it answers 429, and Claude Code shares the
# same allowance, so this asks at most every 5 minutes (--now: every minute) and waits
# longer after a 429. In between it answers from its cache. The menu bar counts the time
# down itself, so only the percentage can be a few minutes behind.
#
# Prints one line of JSON: {"signedIn", "session": {"percent", "resetsAt"}, "week": {...},
# "fetchedAt", "stale", "error"}. When Claude Code isn't signed in: {"signedIn": false,
# "ended"}; "ended" means it was before (a login runs out for good after a while, and only
# the person can sign in again), so the menu bar offers to sign in instead of hiding.
import fcntl
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HOME = Path.home()
CREDS = HOME / ".claude/.credentials.json"
CACHE = HOME / ".cache/kali-looks/claude-usage.json"
URL = "https://api.anthropic.com/api/oauth/usage"
EVERY = 300          # seconds between calls
EVERY_CLICKED = 60   # a click asks again if the last call is older than this
BACKOFF_MAX = 1800   # after 429s, wait up to 30 minutes
STALE_AFTER = 900    # numbers older than this show dimmed
RENEW_EVERY = 1800   # ask Claude Code to renew an expired login at most this often


def window(d):
    if not isinstance(d, dict):
        return None
    pct = d.get("utilization_precise", d.get("utilization"))
    return {"percent": pct if pct is not None else 0, "resetsAt": d.get("resets_at")}


def load():
    try:
        return json.loads(CACHE.read_text())
    except (OSError, ValueError):
        return {}


def save(state):
    try:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(state))
        tmp.replace(CACHE)
    except OSError:
        pass


def answer(state):
    out = {k: state[k] for k in ("session", "week", "fetchedAt", "error") if k in state}
    out["signedIn"] = True
    out["stale"] = not state.get("fetchedAt") or time.time() - state["fetchedAt"] / 1000 > STALE_AFTER
    return out


def login():
    """Claude Code's login: (token, has it expired). (None, None) when it isn't signed in."""
    try:
        oauth = json.loads(CREDS.read_text())["claudeAiOauth"]
        token = oauth["accessToken"]
    except (OSError, ValueError, KeyError, TypeError):
        return None, None
    expires = oauth.get("expiresAt") or 0
    return token, bool(expires) and expires / 1000 < time.time() + 60


def was_signed_in():
    """Whether there was a login here before: Claude Code keeps its emptied entry."""
    try:
        return bool(json.loads(CREDS.read_text()).get("claudeAiOauth")) or CACHE.exists()
    except (OSError, ValueError, AttributeError):
        return CACHE.exists()


def renew(state):
    """Has Claude Code renew its own login. True when the login is good afterwards."""
    t = time.time()
    if t - state.get("renewedAt", 0) < RENEW_EVERY:
        return False
    state["renewedAt"] = t
    save(state)
    claude = shutil.which("claude") or str(HOME / ".local/bin/claude")
    try:
        with tempfile.TemporaryDirectory() as empty:
            subprocess.run(
                [claude, "-p", "ok", "--model", "haiku", "--safe-mode", "--strict-mcp-config",
                 "--tools", "", "--system-prompt", "Reply with: ok", "--no-session-persistence"],
                cwd=empty, timeout=60, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return False
    token, expired = login()
    return bool(token) and not expired


def ask(token):
    req = urllib.request.Request(URL, headers={
        "Authorization": "Bearer " + token,
        "anthropic-beta": "oauth-2025-04-20",
        "Content-Type": "application/json",
        "User-Agent": "kali-looks-menubar",
    })
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def main(now_asked):
    token, expired = login()
    if not token:
        return {"signedIn": False, "ended": was_signed_in()}
    state = load()
    t = time.time()
    wait = state.get("backoff", 0) or (EVERY_CLICKED if now_asked else EVERY)
    # a login that ran out is worth another look as soon as a renewal is allowed again
    if state.get("error") == "signed out":
        wait = min(wait, EVERY_CLICKED if now_asked else EVERY)
    if t - state.get("triedAt", 0) < wait:
        return answer(state)
    # one check at a time: the menu bar is on every screen, and each one asks
    try:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        lock = open(CACHE.with_suffix(".lock"), "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return answer(state)

    state["triedAt"] = t
    state.pop("detail", None)
    try:
        if expired:
            if not renew(state):
                raise PermissionError("login expired")
            token = login()[0]
        try:
            data = ask(token)
        except urllib.error.HTTPError as e:
            # 401: the login ran out anyway (or was replaced): renew it and ask once more
            if e.code not in (401, 403) or not renew(state):
                raise
            data = ask(login()[0])
        state.update(session=window(data.get("five_hour")), week=window(data.get("seven_day")),
                     fetchedAt=int(t * 1000), backoff=0)
        state.pop("error", None)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            state["backoff"] = min(BACKOFF_MAX, max(EVERY, state.get("backoff", 0) * 2))
            state["error"] = "rate limited"
        else:
            state["backoff"] = 0
            state["error"] = "signed out" if e.code in (401, 403) else f"HTTP {e.code}"
    except PermissionError:
        state["backoff"] = 0
        state["error"] = "signed out"
    except (OSError, ValueError) as e:
        state["error"] = "offline" if isinstance(e, OSError) else "bad answer"
        state["detail"] = repr(e)[:200]
    save(state)
    return answer(state)


if __name__ == "__main__":
    print(json.dumps(main("--now" in sys.argv[1:])))
    sys.stdout.flush()
