"""All thresholds in one place."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import time


@dataclass(frozen=True)
class Config:
    # scanner
    min_price: float = 5.0
    min_gap_pct: float = 3.0
    min_rel_volume: float = 2.0
    max_candidates: int = 5
    research_bonus: float = 1.0  # score bonus for a bullish analyst/pelosi hit

    # news
    news_lookback_hours: int = 24
    require_catalyst: bool = True
    min_sentiment: float = 0.0

    # exit
    atr_period: int = 14
    stop_atr: float = 1.0
    reward_risk: float = 2.0

    # timemachine
    backtest_days: int = 60
    min_samples: int = 20
    min_win_rate: float = 0.35
    min_expectancy_r: float = 0.05

    # budget
    risk_per_trade_pct: float = 0.5  # of equity
    max_position_pct: float = 20.0  # of equity

    # risk
    max_open_positions: int = 3
    max_entries_per_day: int = 1
    daily_loss_limit_pct: float = 2.0  # of equity
    no_entries_after: time = time(15, 30)  # New York time

    # alerts
    # New York time; earlier on short days. The scheduled run every 10 minutes must
    # land between this and the close, so leave room.
    flat_by: time = time(15, 45)
