"""While a position is open: stop, target, flat by the close.

The checks run every few minutes, not tick by tick. So besides the current price they
look at the low and high since the entry: a stop that was touched between two checks
still counts, and the simulated fill is at the stop (or target) price.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from . import market_hours
from .context import Context


@dataclass(frozen=True)
class Alert:
    symbol: str
    kind: str  # "stop" | "target" | "flat"
    price: float
    pnl: float


def flat_time(ctx: Context, now: datetime) -> datetime | None:
    s = market_hours.session(now.astimezone(market_hours.NY).date())
    if s is None:
        return None
    configured = market_hours.at_ny(s.open.date(), ctx.config.flat_by)
    return min(configured, s.close - timedelta(minutes=10))  # short days close at 13:00


def check(ctx: Context, now: datetime, act: bool = True) -> list[Alert]:
    """One pass over the open positions. With act=True the position is closed too."""
    now = now.astimezone(market_hours.NY)
    flat_at = flat_time(ctx, now)
    alerts = []
    for p in ctx.broker.positions():
        price = ctx.market.quote(p.symbol, now)
        low, high = ctx.market.price_range(p.symbol, p.opened, now) or (price, price)
        low, high = min(low, price), max(high, price)
        if low <= p.stop:  # if both were touched, assume the stop came first
            kind, fill = "stop", min(p.stop, price)
        elif high >= p.target:
            kind, fill = "target", p.target
        elif flat_at is not None and now >= flat_at:
            kind, fill = "flat", price
        elif p.opened.astimezone(market_hours.NY).date() < now.date():
            kind, fill = "flat", price  # left over from an earlier day
        else:
            continue
        alert = Alert(p.symbol, kind, fill, round(p.quantity * (fill - p.entry), 2))
        if act:
            ctx.broker.close(p.symbol, fill, now, kind)
        ctx.notify(f"{kind.upper():6} {p.symbol} @ {fill:.2f}  P/L {alert.pnl:+.2f}")
        alerts.append(alert)
    return alerts
