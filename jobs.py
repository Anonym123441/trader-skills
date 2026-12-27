"""Jobs on a schedule: news, analyst, pelosi.

analyst and pelosi feed the research store, which gives the scanner a score bonus.
news looks at the open positions and warns about clearly bad headlines.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from typing import Callable

from . import market_hours
from .context import Context


def news_job(ctx: Context, now: datetime) -> None:
    since = now - timedelta(minutes=45)
    for p in ctx.broker.positions():
        for n in ctx.news.news(p.symbol, since):
            if n.sentiment <= -0.5:
                ctx.notify(f"NEWS   {p.symbol} open position, bad headline: {n.headline} ({n.source})")


def analyst_job(ctx: Context, now: datetime) -> None:
    items = ctx.research_source.analyst_changes(now.date())
    ctx.research.add(items)
    for i in items:
        ctx.notify(f"ANALYST {i.symbol}: {i.detail}")


def pelosi_job(ctx: Context, now: datetime) -> None:
    """Congress trade disclosures (STOCK Act filings arrive with a delay of up to 45 days)."""
    items = ctx.research_source.congress_trades(now.date())
    ctx.research.add(items)
    for i in items:
        ctx.notify(f"PELOSI {i.symbol}: {i.detail}")


@dataclass(frozen=True)
class Job:
    name: str
    times: tuple[time, ...]  # New York time
    run: Callable[[Context, datetime], None]
    trading_days_only: bool = True


JOBS = [
    Job("news", tuple(time(h, m) for h in range(9, 16) for m in (0, 30)), news_job),
    Job("analyst", (time(7, 45),), analyst_job),
    Job("pelosi", (time(18, 30),), pelosi_job, trading_days_only=False),
]


def last_slot(job: Job, now: datetime) -> datetime | None:
    """The latest scheduled time today that is not in the future."""
    day = now.date()
    if job.trading_days_only and market_hours.session(day) is None:
        return None
    past = [market_hours.at_ny(day, t) for t in job.times if market_hours.at_ny(day, t) <= now]
    return max(past) if past else None


def run_due(ctx: Context, now: datetime, jobs=JOBS) -> list[str]:
    """Run each job whose latest slot has not run yet. Missed earlier slots are not caught up."""
    now = now.astimezone(market_hours.NY)
    ran = []
    for job in jobs:
        slot = last_slot(job, now)
        if slot is None:
            continue
        last = ctx.research.last_run.get(job.name)
        if last and datetime.fromisoformat(last) >= slot:
            continue
        job.run(ctx, now)
        ctx.research.mark_run(job.name, now)
        ran.append(job.name)
    return ran
