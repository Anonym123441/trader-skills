"""Monthly price history: Yahoo Finance, with Stooq as a fallback for US stocks."""
from __future__ import annotations

import csv
import io
import math
import random
from datetime import date, datetime, timezone

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; finance-video-bot)"}
Series = list[tuple[date, float]]


def yahoo(symbol: str, since: date) -> Series:
    start = int(datetime(since.year, since.month, 1, tzinfo=timezone.utc).timestamp())
    r = requests.get(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
        params={"period1": start, "period2": int(datetime.now(timezone.utc).timestamp()),
                "interval": "1mo", "events": "div,split"},
        headers=UA, timeout=30)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    ind = res["indicators"]
    closes = (ind.get("adjclose") or [{}])[0].get("adjclose") or ind["quote"][0]["close"]
    out = []
    for ts, px in zip(res["timestamp"], closes):
        if px is not None and px > 0:
            out.append((datetime.fromtimestamp(ts, timezone.utc).date().replace(day=1), float(px)))
    return _dedupe(out)


def stooq(symbol: str, since: date) -> Series:
    r = requests.get("https://stooq.com/q/d/l/", params={"s": symbol, "i": "m"}, headers=UA, timeout=30)
    r.raise_for_status()
    out = []
    for row in csv.DictReader(io.StringIO(r.text)):
        d = date.fromisoformat(row["Date"]).replace(day=1)
        if d >= since.replace(day=1) and row.get("Close"):
            out.append((d, float(row["Close"])))
    return _dedupe(out)


def _dedupe(series: Series) -> Series:
    seen: dict[date, float] = {}
    for d, p in series:
        seen[d] = p  # the last value of a month wins
    return sorted(seen.items())


def monthly(yahoo_symbol: str, since: date, stooq_symbol: str | None = None) -> Series:
    try:
        s = yahoo(yahoo_symbol, since)
        if len(s) >= 12:
            return s
    except Exception as e:  # noqa: BLE001 - fall back below
        print(f"yahoo {yahoo_symbol} failed: {e}")
    if stooq_symbol:
        return stooq(stooq_symbol, since)
    raise RuntimeError(f"no price data for {yahoo_symbol}")


def sample(since: date, growth: float = 40.0, seed: int = 1) -> Series:
    """Offline stand-in: a bumpy path that ends at `growth` times the start."""
    rnd = random.Random(seed)
    today = date.today().replace(day=1)
    months = (today.year - since.year) * 12 + today.month - since.month
    drift = math.log(growth) / months
    logp, out = 0.0, []
    for i in range(months + 1):
        y, m = divmod(since.month - 1 + i, 12)
        out.append((date(since.year + y, m + 1, 1), math.exp(logp)))
        logp += drift + rnd.gauss(0, 0.07)
    bend = math.log(growth) - math.log(out[-1][1])  # bend the path to end exactly at `growth`
    return [(d, p * math.exp(bend * i / months)) for i, (d, p) in enumerate(out)]
