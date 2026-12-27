"""Command line.

    python -m trader status              is the market open?
    python -m trader trade               scanner -> ... -> broker, at most one trade
    python -m trader alerts [--loop 60]  stop / target / flat by the close
    python -m trader jobs   [--loop 60]  news / analyst / pelosi when due
    python -m trader tick                jobs, alerts, trade: one pass (what the schedule runs)
    python -m trader demo                one made-up day, start to finish
    python -m trader telegram-chat-id    find your chat id after writing to your bot

With APCA_API_KEY_ID / APCA_API_SECRET_KEY set, prices and news come from Alpaca;
otherwise from the offline sample data. Orders always go to the simulated broker.
With TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID set, messages also go to Telegram.
State goes to ./state (broker.json, research.json); --now sets the clock.
"""
from __future__ import annotations

import argparse
import os
import time as systime
from datetime import datetime, timedelta
from pathlib import Path

from . import alerts, jobs, market_hours, pipeline
from .broker import SimBroker
from .context import Context, ResearchStore
from .data import SampleData
from .models import NewsItem
from .notify import Telegram, chat_ids


def build(state: Path) -> Context:
    if os.environ.get("APCA_API_KEY_ID"):
        from .alpaca import AlpacaData, NoResearch
        data = AlpacaData()
        research = NoResearch()
    else:
        print("no APCA_API_KEY_ID: using offline sample data")
        data = research = SampleData()
    return Context(market=data, news=data, research_source=research,
                   broker=SimBroker(state / "broker.json"),
                   research=ResearchStore(state / "research.json"),
                   notify=Telegram())


def tick(ctx: Context, now: datetime) -> None:
    try:
        jobs.run_due(ctx, now)
        alerts.check(ctx, now)
        if market_hours.is_open(now):
            print_run(pipeline.run_once(ctx, now))
        else:
            print(status(now))
    except Exception as e:
        ctx.notify(f"ERROR  trader stopped: {type(e).__name__}: {e}")
        raise


def status(now: datetime) -> str:
    ny = now.astimezone(market_hours.NY)
    if market_hours.is_open(now):
        s = market_hours.session(ny.date())
        return f"NYSE open, closes {s.close:%H:%M} New York ({ny:%H:%M} now)"
    return f"NYSE closed ({ny:%a %H:%M} New York), next open {market_hours.next_open(now):%a %d.%m. %H:%M}"


def print_run(r: pipeline.RunResult) -> None:
    for sym, why in r.rejected:
        print(f"  skip {sym:5} {why}")
    if not r.trade:
        print(f"  no trade: {r.reason}")


def demo() -> None:
    data = SampleData()
    ctx = Context(market=data, news=data, research_source=data, broker=SimBroker())
    day = datetime(2026, 12, 28, tzinfo=market_hours.NY)  # a Monday
    at = lambda h, m: day.replace(hour=h, minute=m)  # noqa: E731
    sym = "AAA"
    prev = data.daily_bars(sym, day.date(), 1)[-1].close
    data.quotes[sym] = round(prev * 1.05, 2)
    data.volumes[sym] = 900_000
    data.news_items.append(NewsItem(sym, at(8, 15), "AAA raises full-year guidance", "sample", 0.8))
    ctx.config = type(ctx.config)(min_win_rate=0.0, min_expectancy_r=-1.0)  # random-walk data

    print(f"10:00  {status(at(10, 0))}")
    print_run(pipeline.run_once(ctx, at(10, 0)))
    print("11:00  alerts"); alerts.check(ctx, at(11, 0))
    data.quotes[sym] = round(data.quotes[sym] * 1.012, 2)  # drifted up, below the target
    print("15:45  alerts"); alerts.check(ctx, at(15, 45))
    print(f"day P/L {ctx.broker.realized_pnl(day.date()):+.2f}, cash {ctx.broker.cash():.2f}")


def main() -> None:
    ap = argparse.ArgumentParser(prog="trader")
    ap.add_argument("command", choices=["status", "trade", "alerts", "jobs", "tick", "demo", "telegram-chat-id"])
    ap.add_argument("--now", help="ISO time, e.g. 2026-12-28T10:00-05:00 (default: the real clock)")
    ap.add_argument("--state", default="state", help="directory for the JSON state files")
    ap.add_argument("--loop", type=int, metavar="SECONDS", help="repeat alerts/jobs every N seconds")
    a = ap.parse_args()

    if a.command == "demo":
        return demo()
    if a.command == "telegram-chat-id":
        for cid, name in chat_ids(os.environ["TELEGRAM_BOT_TOKEN"]):
            print(cid, name)
        return
    clock = (lambda: datetime.fromisoformat(a.now)) if a.now else (lambda: datetime.now(market_hours.NY))
    if a.command == "status":
        return print(status(clock()))

    step = {"trade": lambda ctx: print_run(pipeline.run_once(ctx, clock())),
            "alerts": lambda ctx: alerts.check(ctx, clock()),
            "jobs": lambda ctx: jobs.run_due(ctx, clock()),
            "tick": lambda ctx: tick(ctx, clock())}[a.command]
    while True:
        step(build(Path(a.state)))  # fresh each pass: no stale quotes, state re-read
        if not a.loop:
            break
        systime.sleep(a.loop)


if __name__ == "__main__":
    main()
