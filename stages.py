"""The eight stages of one trade:

    scanner -> news -> entry -> exit -> timemachine -> budget -> risk -> broker

The scanner returns candidates. Every later stage takes a TradeIdea, fills in its part,
and either returns the idea or raises Rejected with a reason.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta

from . import market_hours
from .context import Context
from .models import BacktestResult, Bar, Candidate, Position, Rejected, TradeIdea


def atr(bars: list[Bar], period: int) -> float:
    """Average true range of the last `period` bars."""
    if len(bars) < period + 1:
        raise ValueError("not enough bars for ATR")
    trs = [max(b.high - b.low, abs(b.high - prev.close), abs(b.low - prev.close))
           for prev, b in zip(bars[-period - 1:-1], bars[-period:])]
    return sum(trs) / period


# 1. scanner ---------------------------------------------------------------

def scanner(ctx: Context, now: datetime) -> list[Candidate]:
    cfg = ctx.config
    s = market_hours.session(now.astimezone(market_hours.NY).date())
    elapsed = 0.05
    if s:
        elapsed = max(elapsed, min(1.0, (now - s.open) / (s.close - s.open)))
    watch = ctx.research.bullish_symbols(now.date() - timedelta(days=7))
    history = cfg.backtest_days + cfg.atr_period + 1

    out = []
    for sym in ctx.market.universe():
        bars = ctx.market.daily_bars(sym, now.date(), history)
        if len(bars) < history:
            continue
        price = ctx.market.quote(sym, now)
        if price < cfg.min_price:
            continue
        gap = (price / bars[-1].close - 1) * 100
        avg_vol = sum(b.volume for b in bars[-20:]) / 20
        rel_vol = ctx.market.volume_so_far(sym, now) / (avg_vol * elapsed)
        if gap < cfg.min_gap_pct or rel_vol < cfg.min_rel_volume:
            continue
        score = gap + rel_vol + (cfg.research_bonus if sym in watch else 0)
        out.append(Candidate(sym, price, round(gap, 2), round(rel_vol, 2), score, bars))
    out.sort(key=lambda c: c.score, reverse=True)
    return out[:cfg.max_candidates]


# 2. news ------------------------------------------------------------------

def news(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    cfg = ctx.config
    items = ctx.news.news(idea.symbol, now - timedelta(hours=cfg.news_lookback_hours))
    if not items and cfg.require_catalyst:
        raise Rejected("news", "no catalyst: the gap has no headline behind it")
    if any(n.sentiment <= -0.5 for n in items):
        raise Rejected("news", "a clearly negative headline")
    if items and sum(n.sentiment for n in items) / len(items) < cfg.min_sentiment:
        raise Rejected("news", "headlines lean negative")
    idea.news = items
    return idea


# 3. entry -----------------------------------------------------------------

def entry(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    price = ctx.market.quote(idea.symbol, now)
    prev_close = idea.candidate.bars[-1].close
    if price <= prev_close:
        raise Rejected("entry", "the gap has closed since the scan")
    idea.entry = round(price, 2)
    return idea


# 4. exit ------------------------------------------------------------------

def exit_(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    cfg = ctx.config
    a = atr(idea.candidate.bars, cfg.atr_period)
    idea.stop = round(idea.entry - cfg.stop_atr * a, 2)
    if idea.stop <= 0 or idea.stop >= idea.entry:
        raise Rejected("exit", "no sensible stop")
    idea.target = round(idea.entry + cfg.reward_risk * (idea.entry - idea.stop), 2)
    return idea


# 5. timemachine -----------------------------------------------------------

def backtest(bars: list[Bar], days: int, period: int, stop_atr: float, rr: float) -> BacktestResult:
    """Replay the same bracket (enter at the open, ATR stop, R:R target, flat at the
    close) on each of the last `days` sessions.

    One daily bar cannot say whether the stop or the target was hit first, so a day
    that touched both counts as a loss.
    """
    results = []
    for i in range(max(period + 1, len(bars) - days), len(bars)):
        b = bars[i]
        risk = stop_atr * atr(bars[:i], period)
        stop, target = b.open - risk, b.open + rr * risk
        if b.low <= stop:
            results.append(-1.0)
        elif b.high >= target:
            results.append(rr)
        else:
            results.append((b.close - b.open) / risk)
    if not results:
        return BacktestResult(0, 0.0, 0.0)
    return BacktestResult(len(results), sum(r > 0 for r in results) / len(results),
                          sum(results) / len(results))


def timemachine(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    cfg = ctx.config
    r = backtest(idea.candidate.bars, cfg.backtest_days, cfg.atr_period, cfg.stop_atr, cfg.reward_risk)
    idea.backtest = r
    if r.samples < cfg.min_samples:
        raise Rejected("timemachine", f"only {r.samples} past sessions to test")
    if r.win_rate < cfg.min_win_rate:
        raise Rejected("timemachine", f"win rate {r.win_rate:.0%} in the past {r.samples} sessions")
    if r.expectancy_r < cfg.min_expectancy_r:
        raise Rejected("timemachine", f"expectancy {r.expectancy_r:+.2f}R in the past {r.samples} sessions")
    return idea


# 6. budget ----------------------------------------------------------------

def budget(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    cfg = ctx.config
    equity = ctx.broker.equity()
    by_risk = equity * cfg.risk_per_trade_pct / 100 / idea.risk_per_share
    by_size = equity * cfg.max_position_pct / 100 / idea.entry
    by_cash = ctx.broker.cash() / idea.entry
    idea.quantity = math.floor(min(by_risk, by_size, by_cash))
    if idea.quantity < 1:
        raise Rejected("budget", "not even one share fits the budget")
    return idea


# 7. risk ------------------------------------------------------------------

def risk(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    cfg = ctx.config
    positions = ctx.broker.positions()
    equity = ctx.broker.equity()
    if not market_hours.is_open(now):
        raise Rejected("risk", "market is closed")
    s = market_hours.session(now.astimezone(market_hours.NY).date())
    cutoff = min(market_hours.at_ny(s.open.date(), cfg.no_entries_after), s.close - timedelta(minutes=30))
    if now >= cutoff:
        raise Rejected("risk", "too close to the close for a new entry")
    if any(p.symbol == idea.symbol for p in positions):
        raise Rejected("risk", "already holding it")
    if ctx.broker.entries(now.date()) >= cfg.max_entries_per_day:
        raise Rejected("risk", f"already {cfg.max_entries_per_day} trade(s) today")
    if len(positions) >= cfg.max_open_positions:
        raise Rejected("risk", f"{len(positions)} positions open already")
    if ctx.broker.realized_pnl(now.date()) <= -equity * cfg.daily_loss_limit_pct / 100:
        raise Rejected("risk", "daily loss limit reached")
    at_risk = idea.quantity * idea.risk_per_share
    if at_risk > equity * cfg.risk_per_trade_pct / 100 * 1.01:
        raise Rejected("risk", f"{at_risk:.2f} at risk is over the per-trade limit")
    return idea


# 8. broker ----------------------------------------------------------------

def broker(idea: TradeIdea, ctx: Context, now: datetime) -> TradeIdea:
    fill = ctx.broker.buy(Position(idea.symbol, idea.quantity, idea.entry,
                                   idea.stop, idea.target, now))
    idea.notes.append(f"filled {fill.quantity} @ {fill.price:.2f}")
    return idea


PIPELINE = [news, entry, exit_, timemachine, budget, risk, broker]
