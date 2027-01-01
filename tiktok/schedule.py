"""Decides which videos are due, so late or skipped GitHub runs are caught up and nothing is posted twice.

python -m tiktok.schedule --kind auto --state DIR    # writes finance=N / stories=N / grusel=N to $GITHUB_OUTPUT

State (branch video-state, schedule.json), per kind: the day, the times already used today,
the time of the last video, and `next`, the running number of the next topic.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
TIMES = {
    "finance": ("09:15", "13:15", "17:15"),
    "stories": ("09:00", "12:00", "15:00", "18:00", "20:30"),
    "grusel": ("18:00", "20:30"),  # part 1 and part 2 of one story
}
# creanex1 is "geschichten" (haunted house); the fox has its own account.
ACCOUNT = {"finance": "finanzen", "stories": "fuchs", "grusel": "geschichten"}
GAP = timedelta(minutes=90)  # between two videos of one account when catching up
LAST = "22:30"  # nothing is posted later than this
# First topics: the facts added on 2027-01-01, and the finance topic the old daily formula had reached.
FIRST = {"finance": date(2027, 1, 1).toordinal() * 3, "stories": 59, "grusel": 0}
KINDS = {"grusel": ("grusel",), "finanzen": ("finance",), "fuchs": ("stories",), "beide": ("finance", "stories")}


def plan(state: dict, now: datetime, kind: str = "auto") -> dict[str, int]:
    """Returns {kind: topic number} for the videos to make now and updates `state`."""
    now = now.astimezone(BERLIN)
    today, clock = now.date().isoformat(), now.strftime("%H:%M")
    out = {}
    for k, times in TIMES.items():
        passed = [t for t in times if t <= clock]
        # Without a saved state the times that are already over today are not caught up.
        s = state.setdefault(k, {"day": today, "done": passed, "last": None, "next": FIRST[k]})
        if s["day"] != today:
            s["day"], s["done"] = today, []
        if kind == "auto":
            due = [t for t in passed if t not in s["done"]]
            lasts = [state[o]["last"] for o in state if ACCOUNT[o] == ACCOUNT[k] and state[o]["last"]]
            waited = all(now - datetime.fromisoformat(x) >= GAP for x in lasts)
            if not due or not waited or clock > LAST:
                continue
            s["done"].append(due[0])
        elif k not in KINDS[kind]:
            continue
        out[k] = s["next"]
        s["next"] += 1
        s["last"] = now.isoformat(timespec="seconds")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tiktok.schedule")
    ap.add_argument("--kind", choices=["auto", *KINDS], default="auto")
    ap.add_argument("--state", required=True)
    a = ap.parse_args(argv)
    path = os.path.join(a.state, "schedule.json")
    state = {}
    if os.path.exists(path):
        with open(path) as f:
            state = json.load(f)
    due = plan(state, datetime.now(BERLIN), a.kind)
    with open(path, "w") as f:
        json.dump(state, f, indent=1)
    lines = "".join(f"{k}={due.get(k, '')}\n" for k in TIMES)
    print(lines, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
