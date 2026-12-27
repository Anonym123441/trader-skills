"""NYSE trading hours.

Holidays and early closes are hard-coded for 2026 and 2027. Check them against the
calendar NYSE publishes before relying on them, and extend the tables each year.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
OPEN = time(9, 30)
CLOSE = time(16, 0)
EARLY_CLOSE = time(13, 0)

HOLIDAYS = {
    # 2026
    date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16), date(2026, 4, 3),
    date(2026, 5, 25), date(2026, 6, 19), date(2026, 7, 3), date(2026, 9, 7),
    date(2026, 11, 26), date(2026, 12, 25),
    # 2027
    date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15), date(2027, 3, 26),
    date(2027, 5, 31), date(2027, 6, 18), date(2027, 7, 5), date(2027, 9, 6),
    date(2027, 11, 25), date(2027, 12, 24),
}
EARLY_CLOSES = {date(2026, 11, 27), date(2026, 12, 24), date(2027, 11, 26)}


@dataclass(frozen=True)
class Session:
    open: datetime
    close: datetime


def session(day: date) -> Session | None:
    """The trading session of a New York calendar day, or None if the market is closed."""
    if day.weekday() >= 5 or day in HOLIDAYS:
        return None
    close = EARLY_CLOSE if day in EARLY_CLOSES else CLOSE
    return Session(datetime.combine(day, OPEN, NY), datetime.combine(day, close, NY))


def is_open(now: datetime) -> bool:
    s = session(now.astimezone(NY).date())
    return s is not None and s.open <= now < s.close


def next_open(now: datetime) -> datetime:
    day = now.astimezone(NY).date()
    for _ in range(14):
        s = session(day)
        if s and now < s.open:
            return s.open
        day += timedelta(days=1)
    raise RuntimeError("no session within two weeks: holiday table looks wrong")


def at_ny(day: date, t: time) -> datetime:
    return datetime.combine(day, t, NY)
