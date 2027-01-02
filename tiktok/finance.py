"""Pick today's topic, compute what 100 € became, and write the spoken script."""
from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date

from . import prices


@dataclass(frozen=True)
class Asset:
    name: str          # spoken name
    yahoo: str
    currency: str      # USD or EUR
    first_year: int    # first year with data
    stooq: str | None = None
    emoji: str = "📈"
    tag: str = ""
    short_name: str = ""   # for the title, if `name` is long

    @property
    def short(self) -> str:
        return self.short_name or self.name


ASSETS = [
    Asset("Apple", "AAPL", "USD", 1990, "aapl.us", "🍎", "apple"),
    Asset("Nvidia", "NVDA", "USD", 2000, "nvda.us", "🎮", "nvidia"),
    Asset("Tesla", "TSLA", "USD", 2011, "tsla.us", "🚗", "tesla"),
    Asset("Amazon", "AMZN", "USD", 2000, "amzn.us", "📦", "amazon"),
    Asset("Microsoft", "MSFT", "USD", 1990, "msft.us", "💻", "microsoft"),
    Asset("Netflix", "NFLX", "USD", 2003, "nflx.us", "🎬", "netflix"),
    Asset("Google", "GOOGL", "USD", 2005, "googl.us", "🔎", "google"),
    Asset("Meta, also Facebook", "META", "USD", 2013, "meta.us", "👍", "meta", "Meta"),
    Asset("Coca-Cola", "KO", "USD", 1990, "ko.us", "🥤", "cocacola"),
    Asset("McDonald's", "MCD", "USD", 1990, "mcd.us", "🍔", "mcdonalds"),
    Asset("Nike", "NKE", "USD", 1990, "nke.us", "👟", "nike"),
    Asset("Bitcoin", "BTC-USD", "USD", 2015, None, "₿", "bitcoin"),
    Asset("Gold", "GC=F", "USD", 2001, None, "🥇", "gold"),
    Asset("den amerikanischen Aktienmarkt, also den S&P 500", "^GSPC", "USD", 1990, None, "🇺🇸", "sp500", "S&P 500"),
    Asset("den DAX", "^GDAXI", "EUR", 1990, None, "🇩🇪", "dax", "DAX"),
    Asset("Adidas", "ADS.DE", "EUR", 2000, None, "👟", "adidas"),
    Asset("SAP", "SAP.DE", "EUR", 2000, None, "💼", "sap"),
]
YEARS = [2008, 2010, 2012, 2014, 2015, 2016, 2018, 2019, 2020, 2021, 2022, 2023]
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


def topics() -> list[tuple[Asset, int]]:
    combos = [(a, y) for a in ASSETS for y in YEARS if y >= a.first_year]
    random.Random(42).shuffle(combos)  # fixed order, so no state is needed
    return combos


PER_DAY = 3


def topic_for(day: date, slot: int = 0) -> tuple[Asset, int]:
    """`slot` 0..PER_DAY-1: each video of a day gets its own topic."""
    t = topics()
    return t[(day.toordinal() * PER_DAY + slot) % len(t)]


@dataclass
class Story:
    asset: Asset
    start: date
    end: date
    path: list[tuple[date, float]]   # value of the 100 € over time, in €
    value: float                      # value today, in €
    low: float                        # lowest value along the way
    max_drawdown: float               # biggest fall from a peak, 0..1

    @property
    def multiple(self) -> float:
        return self.value / 100


def compute(asset: Asset, series: prices.Series, fx: prices.Series | None = None,
            amount: float = 100.0) -> Story:
    """`fx` is USD per EUR (EURUSD). Without it, a USD asset is taken as if in €."""
    fxmap = dict(fx or [])
    path, last_fx = [], None
    p0 = series[0][1]
    for d, p in series:
        rate = fxmap.get(d, last_fx)
        last_fx = rate
        if asset.currency == "USD" and fx:
            r0 = fxmap.get(series[0][0]) or fx[0][1]
            v = amount * r0 * (p / p0) / (rate or r0)
        else:
            v = amount * p / p0
        path.append((d, v))
    peak, mdd = path[0][1], 0.0
    for _, v in path:
        peak = max(peak, v)
        mdd = max(mdd, 1 - v / peak)
    return Story(asset, series[0][0], series[-1][0], path, path[-1][1],
                 min(v for _, v in path), mdd)


def euro(x: float) -> str:
    if x >= 100:
        s = f"{x:,.0f}"
    else:
        s = f"{x:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def mult_text(m: float) -> str:
    return f"{m:.0f}" if m >= 10 else f"{m:.1f}".replace(".", ",")


def script(s: Story) -> list[str]:
    """Sentences to speak; the video syncs the chart to sentence 2 → 3."""
    name = s.asset.name
    month = MONTHS[s.start.month - 1]
    out = [f"Hättest du im {month} {s.start.year} hundert Euro in {name} gesteckt: "
           f"Wie viel wäre das heute wert?"]
    if s.max_drawdown >= 0.25:
        out.append(f"Zwischendurch ist der Wert um {round(s.max_drawdown * 100)} Prozent eingebrochen.")
    else:
        out.append("Mal sehen, was daraus wurde.")
    if s.value >= 100:
        if s.multiple >= 2:
            out.append(f"Heute wären daraus {euro(s.value)} Euro geworden. "
                       f"Das ist das {mult_text(s.multiple)}-Fache!")
        else:
            out.append(f"Heute wären daraus {euro(s.value)} Euro geworden. "
                       f"Ein Plus von {round(s.value - 100)} Prozent.")
    else:
        out.append(f"Heute wären davon nur noch {euro(s.value)} Euro übrig. "
                   f"Ein Minus von {round(100 - s.value)} Prozent.")
    out.append("Keine Anlageberatung. Was rechne ich als Nächstes aus? Folg mir!")
    return out


def caption(s: Story) -> str:
    tag = f" #{s.asset.tag}" if s.asset.tag else ""
    short = s.asset.short
    return (f"100 € in {short} im Jahr {s.start.year} – heute {euro(s.value)} € {s.asset.emoji}\n"
            f"Was soll ich als Nächstes ausrechnen? Schreib es mir!\nKeine Anlageberatung.\n"
            f"#finanzen #geld #aktien #investieren #wusstestdu{tag}")
