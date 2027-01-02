"""Plans the videos of the next hours, so that no run has to start at an exact time.

python -m tiktok.schedule --kind auto --state DIR    # writes finance=[..] / stories=[..] / grusel=[..] to $GITHUB_OUTPUT

Every run takes all times of the next AHEAD hours that have no video yet. The videos are made right away and
handed to Buffer and YouTube with their time, which then publish them punctually. One run a day is enough.

State (branch video-state, schedule.json), per kind: `done`, the times that already have a video,
and `next`, the running number of the next topic.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
TIMES = {
    "finance": ("09:15", "13:15", "15:15", "17:15"),  # with the cartoon series 5 a day
    "toon": ("19:15",),  # cartoon series with Ben and Tim, also on the finance account
    "stories": ("09:00", "12:00", "15:00", "18:00", "20:30"),
    "grusel": ("09:30", "12:30", "15:30", "18:00", "20:30"),  # part 1, part 2, part 1, … also over night
}
# creanex1 is "geschichten" (haunted house); the fox has its own account.
ACCOUNT = {"finance": "finanzen", "toon": "finanzen", "stories": "fuchs", "grusel": "geschichten"}
FIVE_GRUSEL = date(2027, 1, 3)  # before that only the last two times of a day
AHEAD = timedelta(hours=30)
LATE = timedelta(minutes=10)  # a time that has just passed is still used (posted at once), older ones are left out
# First topics: the facts added on 2027-01-01, and the finance topic the old daily formula had reached.
FIRST = {"finance": date(2027, 1, 1).toordinal() * 3, "stories": 59, "grusel": 0, "toon": 0}
KINDS = {"comic": ("toon",), "grusel": ("grusel",), "finanzen": ("finance",), "fuchs": ("stories",), "beide": ("finance", "stories")}


def _slots(kind: str, now: datetime) -> list[datetime]:
    days = [now.date() + timedelta(days=d) for d in (0, 1, 2)]
    every = [datetime.combine(d, time.fromisoformat(t), BERLIN) for d in days for t in TIMES[kind]]
    if kind == "grusel":
        every = [t for t in every if t.date() >= FIVE_GRUSEL or t.strftime("%H:%M") in TIMES[kind][3:]]
    return [t for t in every if now - LATE <= t <= now + AHEAD]


def plan(state: dict, now: datetime, kind: str = "auto") -> dict[str, list[dict]]:
    """Returns {kind: [{"n": topic number, "at": UTC time or "" for now}]} and updates `state`."""
    now = now.astimezone(BERLIN)
    out = {}
    for k in TIMES:
        s = state.setdefault(k, {"done": [], "next": FIRST[k]})
        if "day" in s:  # state of the old version: times of one day
            day = s.pop("day")
            s["done"] = [f"{day} {t}" for t in s["done"]]
            s.pop("last", None)
        s["done"] = [d for d in s["done"] if d[:10] >= (now.date() - timedelta(days=1)).isoformat()]
        out[k] = []
        if kind != "auto":
            if k in KINDS[kind]:
                out[k].append({"n": s["next"], "at": ""})
                s["next"] += 1
            continue
        for t in _slots(k, now):
            key = t.strftime("%Y-%m-%d %H:%M")
            if key in s["done"]:
                continue
            s["done"].append(key)
            out[k].append({"n": s["next"], "at": t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")})
            s["next"] += 1
    return out


def free(state: dict, text: str) -> dict[str, list[dict]]:
    """Plans times again whose video failed for good or was wrong, with the topic number behind "=":
    "stories 2027-01-02 18:00=70, grusel 2027-01-02 20:30=3". The number is a must: the next one would be a wrong part."""
    again = {k: [] for k in TIMES}
    for item in filter(None, (x.strip() for x in text.split(","))):
        kind, rest = item.split(" ", 1)
        key, _, n = rest.partition("=")
        if key not in state[kind]["done"] or not n.isdigit() or int(n) >= state[kind]["next"]:
            raise SystemExit(f"{item}: not planned, or no topic number that was used before")
        t = datetime.strptime(key, "%Y-%m-%d %H:%M").replace(tzinfo=BERLIN)
        again[kind].append({"n": int(n), "at": t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")})
    return again


def ahead(at: str) -> bool:
    """Is this UTC time far enough in the future to hand the video over with a time?"""
    return bool(at) and datetime.fromisoformat(at.replace("Z", "+00:00")) > datetime.now(timezone.utc) + timedelta(minutes=5)


def berlin(at: str) -> str:
    return datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(BERLIN).strftime("%d.%m. %H:%M Uhr")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tiktok.schedule")
    ap.add_argument("--kind", choices=["auto", *KINDS], default="auto")
    ap.add_argument("--state", required=True)
    ap.add_argument("--free", default="", help='times to make again, e.g. "stories 2027-01-02 18:00=70"')
    a = ap.parse_args(argv)
    path = os.path.join(a.state, "schedule.json")
    state = {}
    if os.path.exists(path):
        with open(path) as f:
            state = json.load(f)
    again = free(state, a.free)
    due = {k: again[k] + v for k, v in plan(state, datetime.now(BERLIN), a.kind).items()}
    with open(path, "w") as f:
        json.dump(state, f, indent=1)
    lines = "".join(f"{k}={json.dumps(due[k])}\n" for k in TIMES)
    print(lines, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
