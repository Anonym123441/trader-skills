"""Everything a stage, the alert loop or a job needs, bundled once."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Callable

from .broker import Broker
from .config import Config
from .data import MarketData, NewsSource, ResearchSource
from .models import ResearchItem


class ResearchStore:
    """What the scheduled jobs found, kept for the scanner. JSON file, or memory only."""

    def __init__(self, path: Path | None = None):
        self.path = path
        self.items: list[ResearchItem] = []
        self.last_run: dict[str, str] = {}
        if path and path.exists():
            raw = json.loads(path.read_text())
            self.items = [ResearchItem(**{**r, "day": date.fromisoformat(r["day"])})
                          for r in raw.get("items", [])]
            self.last_run = raw.get("last_run", {})

    def add(self, items: list[ResearchItem]) -> None:
        known = {(i.kind, i.symbol, i.day, i.detail) for i in self.items}
        self.items += [i for i in items if (i.kind, i.symbol, i.day, i.detail) not in known]
        self.save()

    def bullish_symbols(self, since: date) -> set[str]:
        return {i.symbol for i in self.items if i.bullish and i.day >= since}

    def mark_run(self, job: str, at: datetime) -> None:
        self.last_run[job] = at.isoformat()
        self.save()

    def save(self) -> None:
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps({
                "items": [{**asdict(i), "day": i.day.isoformat()} for i in self.items],
                "last_run": self.last_run,
            }, indent=2))


@dataclass
class Context:
    market: MarketData
    news: NewsSource
    research_source: ResearchSource
    broker: Broker
    config: Config = field(default_factory=Config)
    research: ResearchStore = field(default_factory=ResearchStore)
    notify: Callable[[str], None] = print
