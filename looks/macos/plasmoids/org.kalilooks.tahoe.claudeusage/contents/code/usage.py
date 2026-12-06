#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# kali-looks: Claude's usage for the menu bar. Asks Anthropic for the same numbers Claude
# Code's /usage shows (the 5-hour session and the week), signed in with Claude Code's own
# login (~/.claude/.credentials.json, read only: never changed or refreshed here).
#
# That endpoint allows only a few calls before it answers 429, and Claude Code shares the
# same allowance, so this asks at most every 5 minutes (--now: every minute) and waits
# longer after a 429. In between it answers from its cache. The menu bar counts the time
# down itself, so only the percentage can be a few minutes behind.
#
# Prints one line of JSON: {"signedIn", "session": {"percent", "resetsAt"}, "week": {...},
# "fetchedAt", "stale", "error"}. {"signedIn": false} when Claude Code isn't signed in.
import json
import sys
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


def main(now_asked):
    try:
        token = json.loads(CREDS.read_text())["claudeAiOauth"]["accessToken"]
    except (OSError, ValueError, KeyError, TypeError):
        return {"signedIn": False}
    state = load()
    t = time.time()
    wait = state.get("backoff", 0) or (EVERY_CLICKED if now_asked else EVERY)
    if t - state.get("triedAt", 0) < wait:
        return answer(state)

    state["triedAt"] = t
    req = urllib.request.Request(URL, headers={
        "Authorization": "Bearer " + token,
        "anthropic-beta": "oauth-2025-04-20",
        "Content-Type": "application/json",
        "User-Agent": "kali-looks-menubar",
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.load(r)
        state.update(session=window(data.get("five_hour")), week=window(data.get("seven_day")),
                     fetchedAt=int(t * 1000), backoff=0)
        state.pop("error", None)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            state["backoff"] = min(BACKOFF_MAX, max(EVERY, state.get("backoff", 0) * 2))
            state["error"] = "rate limited"
        else:
            # 401: Claude Code's login expired; it renews it the next time Claude Code runs
            state["error"] = "signed out" if e.code in (401, 403) else f"HTTP {e.code}"
    except (OSError, ValueError) as e:
        state["error"] = "offline" if isinstance(e, OSError) else "bad answer"
    save(state)
    return answer(state)


if __name__ == "__main__":
    print(json.dumps(main("--now" in sys.argv[1:])))
    sys.stdout.flush()
