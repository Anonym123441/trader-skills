"""python -m tiktok finance [--date YYYY-MM-DD] [--asset NAME --year YYYY] [--sample] [--send]"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date

from . import finance, prices, render, voice


def find_asset(name: str) -> finance.Asset:
    for a in finance.ASSETS:
        if name.lower() in (a.yahoo.lower(), a.tag.lower()) or name.lower() in a.name.lower():
            return a
    raise SystemExit(f"unknown asset {name!r}")


def build(args) -> tuple[str, str]:
    day = date.fromisoformat(args.date) if args.date else date.today()
    if args.asset:
        asset, year = find_asset(args.asset), args.year or 2010
    else:
        slot = args.slot
        if slot is None:  # manual start: pick the slot by time of day
            from datetime import datetime, timezone
            h = datetime.now(timezone.utc).hour
            slot = 0 if h < 11 else 1 if h < 15 else 2
        asset, year = finance.topic_for(day, slot)
    since = date(year, 1, 1)
    if args.sample:
        series, fx = prices.sample(since, growth=args.sample_growth), None
    else:
        series = prices.monthly(asset.yahoo, since, asset.stooq)
        fx = prices.monthly("EURUSD=X", since) if asset.currency == "USD" else None
    story = finance.compute(asset, series, fx)
    sentences = finance.script(story)
    text = " ".join(sentences)
    print(text)
    os.makedirs(args.out, exist_ok=True)
    stem = f"{args.out}/{day.isoformat()}-{asset.tag or asset.yahoo}-{year}"
    mp3 = stem + ".mp3"
    words = voice.speak(text, mp3)
    render.make_video(story, sentences, words, mp3, render.audio_length(mp3), stem + ".mp4")
    cap = finance.caption(story)
    with open(stem + ".txt", "w") as f:
        f.write(cap + "\n")
    print(f"video: {stem}.mp4")
    return stem + ".mp4", cap


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tiktok")
    ap.add_argument("kind", choices=["finance"])
    ap.add_argument("--date")
    ap.add_argument("--asset")
    ap.add_argument("--year", type=int)
    ap.add_argument("--slot", type=int, default=int(os.environ["SLOT"]) if os.environ.get("SLOT") else None,
                    help="which video of the day (0, 1, 2)")
    ap.add_argument("--out", default="videos")
    ap.add_argument("--sample", action="store_true", help="made-up prices, no data download")
    ap.add_argument("--sample-growth", type=float, default=40.0)
    ap.add_argument("--send", action="store_true", help="send the video to Telegram")
    args = ap.parse_args(argv)
    try:
        path, cap = build(args)
        if args.send:
            from .telegram import send_video
            send_video(path, cap)
            print("sent to telegram")
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: {e}", file=sys.stderr)
        if args.send and os.environ.get("TELEGRAM_BOT_TOKEN"):
            try:
                import requests
                requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
                              data={"chat_id": os.environ["TELEGRAM_CHAT_ID"],
                                    "text": f"Video-Bot FEHLER: {e}"[:3000]}, timeout=30)
            except Exception:  # noqa: BLE001
                pass
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
