import json
import os
import sys
from collections import Counter
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import finance, grusel, schedule, stories  # noqa: E402


def at(day, clock):
    return datetime.fromisoformat(f"2027-01-{day:02}T{clock}").replace(tzinfo=schedule.BERLIN)


def run(state, times):
    """All planned videos as (kind, number, Berlin time)."""
    return [(k, v["n"], datetime.fromisoformat(v["at"].replace("Z", "+00:00")).astimezone(schedule.BERLIN))
            for now in times for k, vs in schedule.plan(state, now).items() for v in vs]


def check_month(out):
    days = Counter((k, t.date()) for k, _, t in out)
    full = [at(d, "12:00").date() for d in range(3, 30)]
    assert all((days["stories", d], days["grusel", d], days["finance", d], days["toon", d]) == (5, 5, 4, 1) for d in full)
    assert len({(k, t) for k, _, t in out}) == len(out)
    topics = finance.topics()
    used = [topics[n % len(topics)] for k, n, _ in out if k == "finance"]
    assert len(set(used)) == len(used)
    assert len({stories.by_number(n).title for k, n, _ in out[:] if k == "stories" and n < schedule.FIRST["stories"] + 90}) == 90
    haunted = [(t, n) for k, n, t in out if k == "grusel"]
    assert [n for _, n in sorted(haunted)] == list(range(len(haunted)))  # part 2 always comes right after part 1


def test_one_run_a_day_is_enough():
    check_month(run({}, [at(d, "21:11") for d in range(1, 31)]))
    check_month(run({}, [at(d, "14:11") for d in range(1, 31)]))


def test_many_runs_plan_nothing_twice():
    check_month(run({}, [at(1, "00:00") + timedelta(minutes=30 * i) for i in range(48 * 30)]))


def test_old_state_and_missed_times():
    state = {"finance": {"day": "2027-01-02", "done": ["09:15"], "last": "x", "next": 7},
             "stories": {"day": "2027-01-02", "done": ["09:00"], "last": "x", "next": 63},
             "grusel": {"day": "2027-01-02", "done": [], "last": None, "next": 2}}
    out = run(state, [at(2, "13:20")])
    assert [(n, t.strftime("%d %H:%M")) for k, n, t in out if k == "stories"][:3] == [(63, "02 15:00"), (64, "02 18:00"), (65, "02 20:30")]
    assert [(n, t.strftime("%d %H:%M")) for k, n, t in out if k == "finance"][:2] == [(7, "02 13:15"), (8, "02 15:15")]
    assert run(state, [at(2, "13:21")]) == []


def test_haunted_house_goes_on_in_order_after_a_missed_time():
    out = [(n, t.strftime("%d %H:%M")) for k, n, t in run({}, [at(2, "19:00")]) if k == "grusel"]
    assert out == [(0, "02 20:30"), *((i + 1, f"03 {t}") for i, t in enumerate(("09:30", "12:30", "15:30", "18:00", "20:30")))]


def test_manual_run_takes_the_next_topic():
    state = {}
    first = schedule.plan(state, at(2, "08:00"), "fuchs")
    assert first["stories"] == [{"n": schedule.FIRST["stories"], "at": ""}] and first["finance"] == []
    assert schedule.plan(state, at(2, "08:00"))["stories"][0]["n"] == schedule.FIRST["stories"] + 1


def test_ahead():
    assert not schedule.ahead("") and not schedule.ahead("2020-01-01T00:00:00.000Z") and schedule.ahead("2999-01-01T00:00:00.000Z")
    assert schedule.berlin("2027-01-02T14:00:00.000Z") == "02.01. 15:00 Uhr"


def test_failed_times_are_planned_again():
    state = {}
    run(state, [at(2, "13:00")])
    assert run(state, [at(2, "13:05")]) == []
    before = json.dumps(state)
    again = schedule.free(state, "stories 2027-01-02 18:00=61, grusel 2027-01-02 20:30=1")
    assert again["stories"] == [{"n": 61, "at": "2027-01-02T17:00:00.000Z"}]
    assert again["grusel"] == [{"n": 1, "at": "2027-01-02T19:30:00.000Z"}] and again["finance"] == []
    assert json.dumps(state) == before  # the numbers of all other videos stay
    for wrong in ("grusel 2027-01-02 20:30", "grusel 2027-01-02 20:30=99", "grusel 2027-01-09 20:30=1"):
        with pytest.raises(SystemExit):
            schedule.free(state, wrong)
