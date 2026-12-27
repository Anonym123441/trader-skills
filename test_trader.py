from dataclasses import replace
from datetime import date, datetime, time

import pytest

from trader import alerts, jobs, market_hours, pipeline, stages
from trader.broker import SimBroker
from trader.config import Config
from trader.context import Context, ResearchStore
from trader.data import SampleData
from trader.models import Bar, NewsItem, Position, Rejected, ResearchItem, TradeIdea

NY = market_hours.NY
MONDAY = date(2026, 12, 28)
LOOSE = Config(min_win_rate=0.0, min_expectancy_r=-1.0)  # sample data is a random walk


def at(h, m, day=MONDAY):
    return datetime.combine(day, time(h, m), NY)


@pytest.fixture
def setup():
    data = SampleData()
    msgs = []
    ctx = Context(market=data, news=data, research_source=data, broker=SimBroker(),
                  config=LOOSE, notify=msgs.append)
    return ctx, data, msgs


def gap_up(data, sym="AAA", pct=5, news=0.8):
    prev = data.daily_bars(sym, MONDAY, 1)[-1].close
    data.quotes[sym] = round(prev * (1 + pct / 100), 2)
    data.volumes[sym] = 900_000
    if news is not None:
        data.news_items.append(NewsItem(sym, at(8, 0), "headline", "test", news))


# market hours --------------------------------------------------------------

def test_market_hours():
    assert not market_hours.is_open(datetime(2026, 12, 27, 12, 0, tzinfo=NY))  # Sunday
    assert not market_hours.is_open(datetime(2026, 12, 25, 12, 0, tzinfo=NY))  # Christmas
    assert market_hours.is_open(at(9, 30)) and not market_hours.is_open(at(16, 0))
    assert market_hours.session(date(2026, 12, 24)).close.hour == 13
    assert market_hours.next_open(datetime(2026, 12, 24, 14, 0, tzinfo=NY)) == at(9, 30, date(2026, 12, 28))


# pipeline ------------------------------------------------------------------

def test_one_trade_end_to_end(setup):
    ctx, data, msgs = setup
    gap_up(data, "AAA")
    gap_up(data, "BBB", pct=6)
    r = pipeline.run_once(ctx, at(10, 0))
    assert r.trade is not None
    assert len(ctx.broker.positions()) == 1  # one trade, not two
    p = ctx.broker.positions()[0]
    assert p.stop < p.entry < p.target
    assert p.quantity * (p.entry - p.stop) <= 25_000 * 0.005 + 0.01
    assert msgs and msgs[0].startswith("BUY")


def test_closed_market_does_nothing(setup):
    ctx, data, _ = setup
    gap_up(data)
    r = pipeline.run_once(ctx, datetime(2026, 12, 27, 12, 0, tzinfo=NY))
    assert r.trade is None and "closed" in r.reason


@pytest.mark.parametrize("news, stage", [(None, "news"), (-0.9, "news")])
def test_news_veto(setup, news, stage):
    ctx, data, _ = setup
    gap_up(data, news=news)
    r = pipeline.run_once(ctx, at(10, 0))
    assert r.trade is None and r.rejected[0][1].stage == stage


def test_no_entry_late_in_the_day(setup):
    ctx, data, _ = setup
    gap_up(data)
    data.volumes["AAA"] = 5_000_000  # enough relative volume this late
    r = pipeline.run_once(ctx, at(15, 40))
    assert r.trade is None and r.rejected[0][1].stage == "risk"


def test_daily_loss_limit(setup):
    ctx, data, _ = setup
    ctx.broker.state["pnl"][MONDAY.isoformat()] = -600.0
    gap_up(data)
    r = pipeline.run_once(ctx, at(10, 0))
    assert "loss limit" in r.rejected[0][1].reason


def test_timemachine_veto(setup):
    ctx, data, _ = setup
    ctx.config = replace(LOOSE, min_win_rate=0.99)
    gap_up(data)
    r = pipeline.run_once(ctx, at(10, 0))
    assert r.rejected[0][1].stage == "timemachine"


def test_backtest_counts_both_touched_as_loss():
    flat = [Bar(date(2026, 1, 1), 100, 101, 99, 100, 1) for _ in range(15)]
    wide = Bar(date(2026, 2, 1), 100, 120, 80, 100, 1)  # touches stop and target
    r = stages.backtest(flat + [wide], days=1, period=14, stop_atr=1, rr=2)
    assert r.samples == 1 and r.expectancy_r == -1.0


def test_budget_caps_by_position_size(setup):
    ctx, data, _ = setup
    idea = TradeIdea(stages.Candidate("X", 50, 5, 3, 1, []), entry=50.0, stop=49.99)
    stages.budget(idea, ctx, at(10, 0))
    assert idea.quantity == 100  # 20% of 25k / 50, not 0.5% / 0.01


def test_budget_rejects_when_nothing_fits(setup):
    ctx, _, _ = setup
    idea = TradeIdea(stages.Candidate("X", 1e6, 5, 3, 1, []), entry=1e6, stop=9e5)
    with pytest.raises(Rejected):
        stages.budget(idea, ctx, at(10, 0))


# alerts --------------------------------------------------------------------

def open_position(ctx, sym="AAA"):
    ctx.broker.buy(Position(sym, 10, 100.0, 95.0, 110.0, at(10, 0)))


@pytest.mark.parametrize("price, when, kind", [
    (94.0, at(11, 0), "stop"),
    (111.0, at(11, 0), "target"),
    (101.0, at(15, 55), "flat"),
    (101.0, at(12, 55, date(2026, 12, 24)), "flat"),  # short day: 5 min before 13:00
])
def test_alerts(setup, price, when, kind):
    ctx, data, _ = setup
    open_position(ctx)
    data.quotes["AAA"] = price
    a = alerts.check(ctx, when)
    assert [x.kind for x in a] == [kind]
    assert ctx.broker.positions() == []


def test_no_alert_in_the_middle(setup):
    ctx, data, _ = setup
    open_position(ctx)
    data.quotes["AAA"] = 101.0
    assert alerts.check(ctx, at(11, 0)) == []
    assert len(ctx.broker.positions()) == 1


# jobs ----------------------------------------------------------------------

def test_jobs_run_once_per_slot(setup):
    ctx, data, msgs = setup
    data.research_items.append(ResearchItem("analyst", "CCC", MONDAY, "upgrade to buy", True))
    assert "analyst" in jobs.run_due(ctx, at(8, 0))
    assert "analyst" not in jobs.run_due(ctx, at(8, 5))
    assert "CCC" in ctx.research.bullish_symbols(MONDAY)
    assert any("CCC" in m for m in msgs)


def test_research_boosts_scanner(setup):
    ctx, data, _ = setup
    gap_up(data, "AAA")
    gap_up(data, "BBB")
    first, second = [c.symbol for c in stages.scanner(ctx, at(10, 0))]
    ctx.research.add([ResearchItem("pelosi", second, MONDAY, "purchase", True)])
    ctx.config = replace(LOOSE, research_bonus=100)
    assert stages.scanner(ctx, at(10, 0))[0].symbol == second


def test_news_job_warns_on_open_position(setup):
    ctx, data, msgs = setup
    open_position(ctx)
    data.news_items.append(NewsItem("AAA", at(9, 50), "SEC opens probe", "test", -0.9))
    jobs.run_due(ctx, at(10, 0))
    assert any("bad headline" in m for m in msgs)


# state ---------------------------------------------------------------------

def test_state_survives_restart(tmp_path):
    b = SimBroker(tmp_path / "broker.json")
    b.buy(Position("AAA", 10, 100.0, 95.0, 110.0, at(10, 0)))
    b2 = SimBroker(tmp_path / "broker.json")
    assert b2.positions()[0].symbol == "AAA"
    b2.close("AAA", 105.0, at(15, 55), "flat")
    assert SimBroker(tmp_path / "broker.json").realized_pnl(MONDAY) == 50.0

    s = ResearchStore(tmp_path / "research.json")
    s.add([ResearchItem("analyst", "CCC", MONDAY, "upgrade", True)])
    s.mark_run("analyst", at(8, 0))
    s2 = ResearchStore(tmp_path / "research.json")
    assert s2.bullish_symbols(MONDAY) == {"CCC"} and "analyst" in s2.last_run


def test_one_entry_per_day(setup):
    ctx, data, _ = setup
    gap_up(data, "AAA")
    gap_up(data, "BBB")
    assert pipeline.run_once(ctx, at(10, 0)).trade
    r = pipeline.run_once(ctx, at(10, 10))
    assert r.trade is None and all("today" in w.reason or "holding" in w.reason for _, w in r.rejected)
