"""Simulated broker. No real orders, no real money.

The state lives in one JSON file so the trade run, the alert loop and the jobs can
be separate processes. A real broker implements the same methods.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from typing import Protocol

from .models import Fill, Position


class Broker(Protocol):
    def equity(self) -> float: ...
    def cash(self) -> float: ...
    def positions(self) -> list[Position]: ...
    def realized_pnl(self, day: date) -> float: ...
    def entries(self, day: date) -> int: ...
    def buy(self, position: Position) -> Fill: ...
    def close(self, symbol: str, price: float, at: datetime, reason: str) -> Fill: ...


class SimBroker:
    def __init__(self, path: Path | None = None, starting_cash: float = 25_000.0):
        self.path = path
        self.state = {"cash": starting_cash, "positions": {}, "fills": [], "pnl": {}}
        if path and path.exists():
            self.state = json.loads(path.read_text())

    def _save(self) -> None:
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.state, indent=2, default=str))

    def cash(self) -> float:
        return self.state["cash"]

    def equity(self) -> float:
        # Positions at entry price: good enough for sizing, the sim has no live marks.
        return self.cash() + sum(p.quantity * p.entry for p in self.positions())

    def positions(self) -> list[Position]:
        out = []
        for p in self.state["positions"].values():
            out.append(Position(**{**p, "opened": datetime.fromisoformat(p["opened"])}))
        return out

    def realized_pnl(self, day: date) -> float:
        return self.state["pnl"].get(day.isoformat(), 0.0)

    def entries(self, day: date) -> int:
        return sum(f["side"] == "buy" and datetime.fromisoformat(f["at"]).date() == day
                   for f in self.state["fills"])

    def _record(self, fill: Fill) -> Fill:
        self.state["fills"].append({**asdict(fill), "at": fill.at.isoformat()})
        self._save()
        return fill

    def buy(self, position: Position) -> Fill:
        cost = position.quantity * position.entry
        if position.symbol in self.state["positions"]:
            raise ValueError(f"already holding {position.symbol}")
        if cost > self.cash():
            raise ValueError("not enough cash")
        self.state["cash"] -= cost
        self.state["positions"][position.symbol] = {
            **asdict(position), "opened": position.opened.isoformat()}
        return self._record(Fill(position.symbol, "buy", position.quantity,
                                 position.entry, position.opened, "entry"))

    def close(self, symbol: str, price: float, at: datetime, reason: str) -> Fill:
        p = self.state["positions"].pop(symbol)
        self.state["cash"] += p["quantity"] * price
        key = at.date().isoformat()
        self.state["pnl"][key] = self.state["pnl"].get(key, 0.0) + p["quantity"] * (price - p["entry"])
        return self._record(Fill(symbol, "sell", p["quantity"], price, at, reason))
