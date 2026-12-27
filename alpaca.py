"""Alpaca market data (free plan: IEX feed) for MarketData and NewsSource.

Needs APCA_API_KEY_ID and APCA_API_SECRET_KEY in the environment. Orders still go
to SimBroker; this module only reads.
"""
from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from typing import Callable

from . import market_hours
from .models import Bar, NewsItem

BASE = "https://data.alpaca.markets"
DEFAULT_WATCHLIST = ("AAPL,MSFT,NVDA,AMD,TSLA,META,AMZN,GOOGL,NFLX,PLTR,"
                     "COIN,SMCI,MU,INTC,BA,UBER,SHOP,SOFI,RIVN,MARA")

Fetch = Callable[[str], dict]


def http_fetch(url: str) -> dict:
    req = urllib.request.Request(url, headers={
        "APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
        "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"],
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def _iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


POSITIVE = re.compile(r"\b(beat|beats|raise[sd]?|upgrade[sd]?|record|approv\w*|wins?|award\w*|"
                      r"contract|partner\w*|surge[sd]?|jump[sd]?|soar\w*|buyback|acquir\w*|"
                      r"outperform|strong|exceed\w*|breakthrough)\b", re.I)
NEGATIVE = re.compile(r"\b(miss|misses|missed|cut[s]?|lower[sd]?|downgrade[sd]?|probe|investigat\w*|"
                      r"lawsuit|sue[sd]?|recall\w*|offering|dilut\w*|bankrupt\w*|delist\w*|fraud|"
                      r"halt\w*|plunge[sd]?|resign\w*|subpoena|warn\w*|layoffs?|default\w*)\b", re.I)


def sentiment(text: str) -> float:
    """Crude keyword score, -1 .. +1. Good enough to catch 'offering' or 'probe'."""
    pos, neg = len(POSITIVE.findall(text)), len(NEGATIVE.findall(text))
    return 0.0 if pos + neg == 0 else (pos - neg) / (pos + neg)


class AlpacaData:
    def __init__(self, fetch: Fetch = http_fetch, watchlist: str | None = None, movers: int = 20):
        self.fetch = fetch
        self.watchlist = [s.strip().upper() for s in
                          (watchlist or os.environ.get("TRADER_SYMBOLS") or DEFAULT_WATCHLIST).split(",") if s.strip()]
        self.movers = movers
        self._snap: dict[str, dict] = {}
        self._bars: dict[tuple[str, date], list[Bar]] = {}

    def _get(self, path: str, **params) -> dict:
        return self.fetch(f"{BASE}{path}?{urllib.parse.urlencode(params)}")

    # MarketData -----------------------------------------------------------

    def universe(self) -> list[str]:
        """Today's top gainers plus the watchlist."""
        syms = list(self.watchlist)
        try:
            for g in self._get("/v1beta1/screener/stocks/movers", top=self.movers).get("gainers", []):
                if g["symbol"] not in syms:
                    syms.append(g["symbol"])
        except Exception as e:  # the screener is a nice-to-have
            print(f"movers unavailable: {e}")
        self._load_snapshots(syms)
        return [s for s in syms if s in self._snap]

    def _load_snapshots(self, syms: list[str]) -> None:
        missing = [s for s in syms if s not in self._snap]
        for i in range(0, len(missing), 100):
            chunk = missing[i:i + 100]
            data = self._get("/v2/stocks/snapshots", symbols=",".join(chunk), feed="iex")
            self._snap.update({k: v for k, v in data.items() if v})

    def _snapshot(self, symbol: str) -> dict:
        self._load_snapshots([symbol])
        return self._snap[symbol]

    def daily_bars(self, symbol: str, until: date, count: int) -> list[Bar]:
        key = (symbol, until)
        if key not in self._bars:
            start = until - timedelta(days=int(count * 1.6) + 10)
            raw, token = [], None
            while True:
                params = dict(timeframe="1Day", start=start.isoformat(), end=until.isoformat(),
                              adjustment="split", feed="iex", limit=1000)
                if token:
                    params["page_token"] = token
                page = self._get(f"/v2/stocks/{symbol}/bars", **params)
                raw += page.get("bars") or []
                token = page.get("next_page_token")
                if not token:
                    break
            bars = [Bar(_ts(b["t"]).astimezone(market_hours.NY).date(), b["o"], b["h"], b["l"], b["c"], int(b["v"]))
                    for b in raw]
            self._bars[key] = [b for b in bars if b.day < until]
        return self._bars[key][-count:]

    def quote(self, symbol: str, at: datetime) -> float:
        s = self._snapshot(symbol)
        return float((s.get("latestTrade") or {}).get("p") or s["dailyBar"]["c"])

    def volume_so_far(self, symbol: str, at: datetime) -> int:
        bar = self._snapshot(symbol).get("dailyBar") or {}
        if not bar or _ts(bar["t"]).astimezone(market_hours.NY).date() != at.astimezone(market_hours.NY).date():
            return 0  # the snapshot still shows yesterday
        return int(bar["v"])

    def price_range(self, symbol: str, start: datetime, end: datetime) -> tuple[float, float] | None:
        """Lowest and highest trade between start and end, from 1-minute bars."""
        page = self._get(f"/v2/stocks/{symbol}/bars", timeframe="1Min", start=_iso(start),
                         end=_iso(end), feed="iex", limit=10000)
        bars = page.get("bars") or []
        if not bars:
            return None
        return min(b["l"] for b in bars), max(b["h"] for b in bars)

    # NewsSource -----------------------------------------------------------

    def news(self, symbol: str, since: datetime) -> list[NewsItem]:
        data = self._get("/v1beta1/news", symbols=symbol, start=_iso(since), limit=50)
        return [NewsItem(symbol, _ts(n["created_at"]), n["headline"], n.get("source", ""),
                         sentiment(f'{n["headline"]} {n.get("summary", "")}'))
                for n in data.get("news", [])]


class NoResearch:
    """No free source for analyst changes and congress trades is wired up yet."""

    def analyst_changes(self, day):
        return []

    def congress_trades(self, day):
        return []
