import os
import sys
from collections import Counter
from datetime import datetime, timedelta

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
    assert all((days["stories", d], days["grusel", d], days["finance", d], days["toon", d]) == (5, 2, 3, 1) for d in full)
    assert len({(k, t) for k, _, t in out}) == len(out)
    topics = finance.topics()
    used = [topics[n % len(topics)] for k, n, _ in out if k == "finance"]
    assert len(set(used)) == len(used)
    assert len({stories.by_number(n).title for k, n, _ in out[:] if k == "stories" and n < schedule.FIRST["stories"] + 90}) == 90
    parts = {(grusel.by_number(n)[1], t.strftime("%H:%M")) for k, n, t in out if k == "grusel"}
    assert parts == {(1, "18:00"), (2, "20:30")}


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
    assert [(n, t.strftime("%d %H:%M")) for k, n, t in out if k == "finance"][:2] == [(7, "02 13:15"), (8, "02 17:15")]
    assert run(state, [at(2, "13:21")]) == []


def test_missed_part_1_moves_the_story_to_the_next_day():
    out = [(n, t.strftime("%d %H:%M")) for k, n, t in run({}, [at(2, "19:00")]) if k == "grusel"]
    assert out == [(0, "03 18:00"), (1, "03 20:30")]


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
    n = state["grusel"]["next"]
    schedule.free(state, "stories 2027-01-02 18:00, grusel 2027-01-02 20:30, grusel 2027-01-03 18:00")
    out = [(k, v, t.strftime("%d %H:%M")) for k, v, t in run(state, [at(2, "13:10")])]
    assert [(k, t) for k, _, t in out] == [("stories", "02 18:00"), ("grusel", "02 20:30"), ("grusel", "03 18:00")]
    assert [v for k, v, _ in out if k == "grusel"] == [n - 2, n - 1]
