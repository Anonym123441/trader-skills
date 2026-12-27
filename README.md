# TikTok-Videos

## trader

Skeleton of a day-trading bot. **Simulated only**: offline sample data and a fake broker, no real orders.

```
scanner -> news -> entry -> exit -> timemachine -> budget -> risk -> broker   (one trade)   trader/stages.py, pipeline.py
alerts: stop, target, flat by the close                                       (while open)  trader/alerts.py
news / analyst / pelosi                                                        (schedule)    trader/jobs.py
```

| Stage | Does | Rejects when |
|---|---|---|
| scanner | gap vs. previous close, relative volume, bonus for analyst/pelosi hits | below `min_gap_pct` / `min_rel_volume` / `min_price` |
| news | headlines of the last 24 h | no catalyst, a clearly negative or a mostly negative headline |
| entry | entry at the current quote | the gap has closed |
| exit | stop = entry − 1×ATR(14), target = 2R | no sensible stop |
| timemachine | replays the same bracket on the last 60 sessions | too few sessions, win rate or expectancy too low |
| budget | shares = min(0.5 % equity at risk, 20 % equity, cash) | not one share fits |
| risk | market open, no entry after 15:30, 1 entry a day, max 3 positions, daily loss limit 2 %, not already held | any of those |
| broker | places the order (simulated) | — |

All thresholds are in `trader/config.py`. NYSE holidays and short days for 2026–2027 are in `trader/market_hours.py`; check them against the NYSE calendar.

```bash
python -m trader demo                  # one made-up day, start to finish
python -m trader status                # is the NYSE open?
python -m trader trade                 # at most one trade
python -m trader alerts --loop 60      # watch open positions
python -m trader jobs --loop 60        # news / analyst / pelosi when due
python -m pytest
```

## Automatisch laufen lassen (GitHub Actions)

`.github/workflows/trader.yml` startet `python -m trader tick` während der Handelszeit alle 10 Minuten,
dazu die Jobs analyst (07:45) und pelosi (18:30 New York). Kurse und News kommen von Alpaca,
Nachrichten gehen an Telegram. **Orders bleiben simuliert** (25 000 $ Spielgeld). Konto und Positionen
liegen im Branch `trader-state`.

Einmal einrichten:

1. **Alpaca:** auf alpaca.markets ein kostenloses Konto anlegen, im Paper-Dashboard unter *API Keys* einen Key erzeugen.
2. **Telegram:** in Telegram `@BotFather` schreiben, `/newbot`, Token kopieren. Dem neuen Bot einmal „hallo“ schreiben.
   Chat-ID holen: `TELEGRAM_BOT_TOKEN=... python -m trader telegram-chat-id`
   (oder im Browser `https://api.telegram.org/bot<TOKEN>/getUpdates` öffnen und `"chat":{"id":...}` ablesen).
3. **GitHub:** im Repo *Settings → Secrets and variables → Actions → New repository secret*:
   `APCA_API_KEY_ID`, `APCA_API_SECRET_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
   Optional unter *Variables*: `TRADER_SYMBOLS` (z. B. `AAPL,NVDA,TSLA`), sonst eine Standardliste plus die Top-Gewinner des Tages.
4. Der Workflow muss im Branch `main` liegen, sonst startet GitHub ihn nicht.
5. Test: *Actions → trader → Run workflow*. Außerhalb der Handelszeit meldet er nur „NYSE closed“.

Gut zu wissen:
- GitHub startet geplante Läufe oft einige Minuten zu spät. Stop und Ziel werden deshalb aus den Minutenkerzen seit dem Einstieg geprüft, die Telegram-Nachricht kann aber bis zu ~15 Minuten später kommen.
- Ein privates Repo hat 2000 kostenlose Action-Minuten im Monat; dieser Workflow braucht etwa 1200.
- Höchstens ein Einstieg pro Tag (`max_entries_per_day`), alles wird um 15:45 New York glattgestellt.
- Für analyst und pelosi ist noch keine Datenquelle angebunden; die Jobs laufen, finden aber nichts.
- Fehler kommen als `ERROR` per Telegram, und der Lauf wird in GitHub rot.

## Eigene Datenquellen

To go live, implement `MarketData`, `NewsSource`, `ResearchSource` (`trader/data.py`) and `Broker` (`trader/broker.py`) for real providers; the stages only see those interfaces.
