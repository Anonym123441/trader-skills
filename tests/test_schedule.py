import os
import sys
from collections import Counter
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import finance, grusel, schedule, stories  # noqa: E402


def at(day, clock):
    return datetime.fromisoformat(f"2027-01-{day:02}T{clock}").replace(tzinfo=schedule.BERLIN)


def run(state, start, end, step):
    out, now = [], start
    while now <= end:
        out += [(k, n, now) for k, n in schedule.plan(state, now).items()]
        now += timedelta(minutes=step)
    return out


def test_first_run_does_not_catch_up():
    assert schedule.plan({}, at(1, "14:00")) == {}


def test_normal_month():
    state = {}
    schedule.plan(state, at(1, "23:00"))
    out = run(state, at(2, "00:00"), at(31, "23:59"), 15)
    per_day = Counter((k, t.date()) for k, _, t in out)
    assert all(per_day[("stories", d)] == 3 and per_day[("grusel", d)] == 2 and per_day[("finance", d)] == 3 for d in {t.date() for *_, t in out})
    topics = finance.topics()
    used = [topics[n % len(topics)] for k, n, _ in out if k == "finance"]
    assert len(set(used)) == len(used)
    shown = [stories.by_number(n) for k, n, _ in out if k == "stories"][:90]
    assert len({f.title for f in shown}) == 90
    parts = [(grusel.by_number(n)[1], t.hour) for k, n, t in out if k == "grusel"]
    assert set(parts) == {(1, 18), (2, 20)}  # part 2 follows on the same evening
    assert [f.kind for f in shown[:5]] == ["fact", "whatif", "fact", "fact", "whatif"]


def test_late_runs_are_caught_up_with_a_gap():
    state = {}
    schedule.plan(state, at(1, "23:00"))
    out = [t for k, _, t in run(state, at(2, "14:00"), at(2, "23:59"), 10) if k != "finance"]
    assert len(out) == 5
    assert all(b - a >= schedule.GAP for a, b in zip(out, out[1:]))
    assert schedule.plan(state, at(3, "03:00")) == {}


def test_same_time_is_never_used_twice():
    state = {}
    schedule.plan(state, at(1, "23:00"))
    assert set(schedule.plan(state, at(2, "09:20"))) == {"finance", "stories"}
    assert schedule.plan(state, at(2, "09:21")) == {}


def test_manual_run_takes_the_next_topic():
    state = {}
    first = schedule.plan(state, at(2, "08:00"), "geschichten")
    assert first == {"stories": schedule.FIRST["stories"]}
    assert schedule.plan(state, at(2, "10:00"))["stories"] == first["stories"] + 1
