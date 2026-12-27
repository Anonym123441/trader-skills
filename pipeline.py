"""Run the stages once and place at most one trade."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from . import market_hours, stages
from .context import Context
from .models import Rejected, TradeIdea


@dataclass
class RunResult:
    trade: TradeIdea | None = None
    rejected: list[tuple[str, Rejected]] = field(default_factory=list)  # (symbol, why)
    reason: str = ""


def run_once(ctx: Context, now: datetime) -> RunResult:
    now = now.astimezone(market_hours.NY)
    if not market_hours.is_open(now):
        return RunResult(reason=f"market closed, next open {market_hours.next_open(now):%a %d.%m. %H:%M} New York")

    candidates = stages.scanner(ctx, now)
    if not candidates:
        return RunResult(reason="scanner found nothing")

    result = RunResult()
    for c in candidates:
        idea = TradeIdea(c)
        try:
            for stage in stages.PIPELINE:
                idea = stage(idea, ctx, now)
        except Rejected as why:
            result.rejected.append((c.symbol, why))
            continue
        result.trade = idea
        bt = idea.backtest
        ctx.notify(f"BUY {idea.quantity} {idea.symbol} @ {idea.entry:.2f}  stop {idea.stop:.2f}  "
                   f"target {idea.target:.2f}  (backtest {bt.win_rate:.0%}, {bt.expectancy_r:+.2f}R)")
        return result
    result.reason = "every candidate was rejected"
    return result
