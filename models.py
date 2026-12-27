"""Data passed between the stages."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(frozen=True)
class Bar:
    """One daily bar."""
    day: date
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass(frozen=True)
class NewsItem:
    symbol: str
    published: datetime
    headline: str
    source: str
    sentiment: float  # -1 (bad) .. +1 (good)


@dataclass(frozen=True)
class ResearchItem:
    """Output of the scheduled jobs (analyst rating changes, congress trades)."""
    kind: str  # "analyst" | "pelosi"
    symbol: str
    day: date
    detail: str
    bullish: bool


@dataclass
class Candidate:
    symbol: str
    price: float
    gap_pct: float
    rel_volume: float
    score: float
    bars: list[Bar]  # history, oldest first, the last bar is the previous session


@dataclass
class BacktestResult:
    samples: int
    win_rate: float
    expectancy_r: float  # average result in multiples of the risk (R)


@dataclass
class TradeIdea:
    """One trade as it moves through the pipeline. Each stage fills in its part."""
    candidate: Candidate
    news: list[NewsItem] = field(default_factory=list)
    entry: float | None = None
    stop: float | None = None
    target: float | None = None
    backtest: BacktestResult | None = None
    quantity: int = 0
    notes: list[str] = field(default_factory=list)

    @property
    def symbol(self) -> str:
        return self.candidate.symbol

    @property
    def risk_per_share(self) -> float:
        assert self.entry is not None and self.stop is not None
        return self.entry - self.stop


@dataclass
class Position:
    symbol: str
    quantity: int
    entry: float
    stop: float
    target: float
    opened: datetime


@dataclass(frozen=True)
class Fill:
    symbol: str
    side: str  # "buy" | "sell"
    quantity: int
    price: float
    at: datetime
    reason: str


class Rejected(Exception):
    """A stage vetoes the trade."""

    def __init__(self, stage: str, reason: str):
        super().__init__(f"{stage}: {reason}")
        self.stage = stage
        self.reason = reason
