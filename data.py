"""Where the data comes from.

The stages only see these Protocols. `SampleData` is a deterministic offline source
for tests and dry runs; a real feed implements the same methods.
"""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from typing import Protocol

from .models import Bar, NewsItem, ResearchItem


class MarketData(Protocol):
    def universe(self) -> list[str]: ...
    def daily_bars(self, symbol: str, until: date, count: int) -> list[Bar]:
        """Bars of the sessions before `until`, oldest first."""
    def quote(self, symbol: str, at: datetime) -> float: ...
    def volume_so_far(self, symbol: str, at: datetime) -> int: ...
    def price_range(self, symbol: str, start: datetime, end: datetime) -> tuple[float, float] | None:
        """(low, high) of the trades between start and end, None if unknown."""


class NewsSource(Protocol):
    def news(self, symbol: str, since: datetime) -> list[NewsItem]: ...


class ResearchSource(Protocol):
    def analyst_changes(self, day: date) -> list[ResearchItem]: ...
    def congress_trades(self, day: date) -> list[ResearchItem]: ...


class SampleData:
    """Random-walk prices with fixed seeds, so every run gives the same numbers.

    The tickers are made up. Override `quotes` / `news_items` / `research_items`
    in tests to set up a scenario.
    """

    def __init__(self, symbols=("AAA", "BBB", "CCC", "DDD"), seed: int = 7):
        self.symbols = list(symbols)
        self.seed = seed
        self.quotes: dict[str, float] = {}
        self.volumes: dict[str, int] = {}
        self.ranges: dict[str, tuple[float, float]] = {}
        self.news_items: list[NewsItem] = []
        self.research_items: list[ResearchItem] = []

    # MarketData
    def universe(self) -> list[str]:
        return list(self.symbols)

    def daily_bars(self, symbol: str, until: date, count: int) -> list[Bar]:
        rng = random.Random(f"{self.seed}-{symbol}")
        price = rng.uniform(20, 120)
        bars: list[Bar] = []
        day = until - timedelta(days=int(count * 1.6) + 10)
        while day < until:
            if day.weekday() < 5:
                open_ = price * (1 + rng.gauss(0, 0.004))
                close = open_ * (1 + rng.gauss(0.0005, 0.018))
                high = max(open_, close) * (1 + abs(rng.gauss(0, 0.008)))
                low = min(open_, close) * (1 - abs(rng.gauss(0, 0.008)))
                bars.append(Bar(day, round(open_, 2), round(high, 2), round(low, 2),
                                round(close, 2), int(rng.uniform(0.6, 1.4) * 1_000_000)))
                price = close
            day += timedelta(days=1)
        return bars[-count:]

    def quote(self, symbol: str, at: datetime) -> float:
        if symbol in self.quotes:
            return self.quotes[symbol]
        return self.daily_bars(symbol, at.date(), 1)[-1].close

    def volume_so_far(self, symbol: str, at: datetime) -> int:
        return self.volumes.get(symbol, 0)

    def price_range(self, symbol: str, start: datetime, end: datetime) -> tuple[float, float] | None:
        return self.ranges.get(symbol)

    # NewsSource
    def news(self, symbol: str, since: datetime) -> list[NewsItem]:
        return [n for n in self.news_items if n.symbol == symbol and n.published >= since]

    # ResearchSource
    def analyst_changes(self, day: date) -> list[ResearchItem]:
        return [r for r in self.research_items if r.kind == "analyst" and r.day == day]

    def congress_trades(self, day: date) -> list[ResearchItem]:
        return [r for r in self.research_items if r.kind == "pelosi" and r.day == day]
