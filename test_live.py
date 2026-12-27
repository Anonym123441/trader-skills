"""Alpaca and Telegram adapters against canned responses (no network)."""
from datetime import date, datetime, time
from urllib.parse import parse_qs, urlparse

from trader import alerts, market_hours
from trader.alpaca import AlpacaData, sentiment
from trader.broker import SimBroker
from trader.context import Context
from trader.data import SampleData
from trader.models import Position
from trader.notify import Telegram

NY = market_hours.NY
MONDAY = date(2026, 12, 28)


def at(h, m, day=MONDAY):
    return datetime.combine(day, time(h, m), NY)


def fake_alpaca(calls):
    def fetch(url):
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        calls.append((u.path, q))
        if u.path.endswith("/movers"):
            return {"gainers": [{"symbol": "ZZZ", "percent_change": 12.0}, {"symbol": "AAPL"}]}
        if u.path == "/v2/stocks/snapshots":
            return {s: {"latestTrade": {"p": 101.5},
                        "dailyBar": {"t": "2026-12-28T05:00:00Z", "o": 100, "h": 102, "l": 99, "c": 101, "v": 5000}}
                    for s in q["symbols"].split(",")}
        if u.path.endswith("/bars") and q["timeframe"] == "1Day":
            if "page_token" not in q:
                return {"bars": [{"t": "2026-12-23T05:00:00Z", "o": 1, "h": 2, "l": 1, "c": 2, "v": 10}],
                        "next_page_token": "p2"}
            return {"bars": [{"t": "2026-12-24T05:00:00Z", "o": 2, "h": 3, "l": 2, "c": 3, "v": 10},
                             {"t": "2026-12-28T05:00:00Z", "o": 3, "h": 4, "l": 3, "c": 4, "v": 10}]}
        if u.path.endswith("/bars"):
            return {"bars": [{"l": 97.0, "h": 103.0}, {"l": 99.0, "h": 104.0}]}
        if u.path == "/v1beta1/news":
            return {"news": [{"headline": "Company announces stock offering", "source": "x",
                              "created_at": "2026-12-28T12:00:00Z", "summary": ""}]}
        raise AssertionError(url)
    return fetch


def test_alpaca_adapter():
    calls = []
    d = AlpacaData(fake_alpaca(calls), watchlist="AAPL,MSFT")
    assert d.universe() == ["AAPL", "MSFT", "ZZZ"]
    assert d.quote("AAPL", at(10, 0)) == 101.5
    assert d.volume_so_far("AAPL", at(10, 0)) == 5000
    assert d.volume_so_far("AAPL", at(10, 0, date(2026, 12, 29))) == 0  # stale snapshot
    bars = d.daily_bars("AAPL", MONDAY, 5)
    assert [b.day for b in bars] == [date(2026, 12, 23), date(2026, 12, 24)]  # paged, today excluded
    assert all(q.get("feed") == "iex" for p, q in calls if p.startswith("/v2"))
    assert d.price_range("AAPL", at(9, 30), at(10, 0)) == (97.0, 104.0)
    [n] = d.news("AAPL", at(0, 0))
    assert n.sentiment < 0 and n.published.tzinfo


def test_sentiment():
    assert sentiment("Acme beats estimates, raises guidance") > 0
    assert sentiment("Acme announces offering; SEC probe") < 0
    assert sentiment("Acme to present at conference") == 0


def test_stop_between_checks_fills_at_stop():
    data = SampleData()
    ctx = Context(market=data, news=data, research_source=data, broker=SimBroker(), notify=lambda m: None)
    ctx.broker.buy(Position("AAA", 10, 100.0, 95.0, 110.0, at(10, 0)))
    data.quotes["AAA"] = 99.0
    data.ranges["AAA"] = (94.0, 100.5)  # dipped through the stop and came back
    [a] = alerts.check(ctx, at(10, 30))
    assert a.kind == "stop" and a.price == 95.0 and a.pnl == -50.0


def test_leftover_position_from_yesterday_is_closed():
    data = SampleData()
    ctx = Context(market=data, news=data, research_source=data, broker=SimBroker(), notify=lambda m: None)
    ctx.broker.buy(Position("AAA", 10, 100.0, 95.0, 110.0, at(15, 0, date(2026, 12, 24))))
    data.quotes["AAA"] = 101.0
    assert [a.kind for a in alerts.check(ctx, at(9, 40))] == ["flat"]


def test_telegram_sends_and_survives_errors(capsys):
    sent = []
    Telegram("tok", "42", send=lambda *a, **k: sent.append((a, k)))("hello")
    assert sent == [(("tok", "sendMessage"), {"chat_id": "42", "text": "hello"})]

    def boom(*a, **k):
        raise OSError("down")
    Telegram("tok", "42", send=boom)("hi")  # must not raise
    assert "telegram failed" in capsys.readouterr().out
    Telegram(None, None, send=boom)("only printed")  # no token: no call
