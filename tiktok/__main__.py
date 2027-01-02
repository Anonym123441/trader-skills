"""python -m tiktok finance|stories|grusel|toon [--date YYYY-MM-DD] [--slot N] [--asset NAME --year YYYY] [--sample] [--send]"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date

from . import finance, prices, render, schedule, voice


def find_asset(name: str) -> finance.Asset:
    for a in finance.ASSETS:
        if name.lower() in (a.yahoo.lower(), a.tag.lower()) or name.lower() in a.name.lower():
            return a
    raise SystemExit(f"unknown asset {name!r}")


def pick_slot(args) -> int:
    if args.slot is not None:
        return args.slot
    from datetime import datetime, timezone  # manual start: pick the slot by time of day
    h = datetime.now(timezone.utc).hour
    return 0 if h < 11 else 1 if h < 15 else 2


def build_story(args) -> tuple[str, str]:
    from . import stories, toon
    day = date.fromisoformat(args.date) if args.date else date.today()
    slot = pick_slot(args)
    fact = stories.by_number(args.index) if args.index is not None else stories.fact_for(day, slot)
    episode = toon.fact_episode(fact)  # drawn cartoon since 2027-01-02
    text = toon.script(episode)
    print(text)
    os.makedirs(args.out, exist_ok=True)
    stem = f"{args.out}/{day.isoformat()}-story-{slot if args.index is None else args.index}"
    engine = args.tts or os.environ.get("STORY_TTS") or "edge"
    words = voice.speak_any(text, stem + ".mp3", engine)
    toon.make_video(episode, words, stem + ".mp3", render.audio_length(stem + ".mp3"), stem + ".mp4")
    print(f"video: {stem}.mp4 (voice: {engine})")
    return stem + ".mp4", stories.caption(fact)


def build_grusel(args) -> tuple[str, str]:
    from . import grusel
    n = args.index or 0
    story, part = grusel.by_number(n)
    text = grusel.script(story, part)
    print(text)
    os.makedirs(args.out, exist_ok=True)
    stem = f"{args.out}/{args.date or date.today().isoformat()}-grusel-{n}"
    engine = args.tts or os.environ.get("STORY_TTS") or "edge"
    words = voice.speak_any(text, stem + ".mp3", engine, rate="+2%", pitch="-8Hz")  # calmer and deeper
    grusel.make_video(story, part, words, stem + ".mp3", render.audio_length(stem + ".mp3"), stem + ".mp4")
    print(f"video: {stem}.mp4 (voice: {engine})")
    return stem + ".mp4", grusel.caption(story, part)


def build_toon(args) -> tuple[str, str]:
    from . import toon
    n = args.index or 0
    episode = toon.by_number(n)
    text = toon.script(episode)
    print(text)
    os.makedirs(args.out, exist_ok=True)
    stem = f"{args.out}/{args.date or date.today().isoformat()}-comic-{n}"
    engine = args.tts or os.environ.get("STORY_TTS") or "edge"
    words = voice.speak_any(text, stem + ".mp3", engine, rate="+6%")
    toon.make_video(episode, words, stem + ".mp3", render.audio_length(stem + ".mp3"), stem + ".mp4")
    print(f"video: {stem}.mp4 (voice: {engine})")
    return stem + ".mp4", toon.caption(episode)


def build(args) -> tuple[str, str]:
    if args.kind == "stories":
        return build_story(args)
    if args.kind == "grusel":
        return build_grusel(args)
    if args.kind == "toon":
        return build_toon(args)
    day = date.fromisoformat(args.date) if args.date else date.today()
    if args.asset:
        asset, year = find_asset(args.asset), args.year or 2010
    elif args.index is not None:
        topics = finance.topics()
        asset, year = topics[args.index % len(topics)]
    else:
        asset, year = finance.topic_for(day, pick_slot(args))
    if args.sample:
        story = finance.compute(asset, prices.sample(date(year, 1, 1), growth=args.sample_growth), None)
    else:
        story = finance_story(asset, year)
    from . import toon
    episode = toon.price_episode(story)  # drawn cartoon with Ben and Tim since 2027-01-02
    text = toon.script(episode)
    print(text)
    os.makedirs(args.out, exist_ok=True)
    stem = f"{args.out}/{day.isoformat()}-{asset.tag or asset.yahoo}-{year}"
    mp3 = stem + ".mp3"
    words = voice.speak_any(text, mp3, args.tts or os.environ.get("FINANCE_TTS") or "edge", rate="+6%")
    toon.make_video(episode, words, mp3, render.audio_length(mp3), stem + ".mp4")
    cap = finance.caption(story)
    with open(stem + ".txt", "w") as f:
        f.write(cap + "\n")
    print(f"video: {stem}.mp4")
    return stem + ".mp4", cap


def finance_story(asset, year: int):
    """The real development of 100 € since January of that year."""
    since = date(year, 1, 1)
    series = prices.monthly(asset.yahoo, since, asset.stooq)
    return finance.compute(asset, series, prices.monthly("EURUSD=X", since) if asset.currency == "USD" else None)


def _notify(text: str) -> None:
    if os.environ.get("TELEGRAM_BOT_TOKEN"):
        try:
            import requests
            requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
                          data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": text[:3000]}, timeout=30)
        except Exception:  # noqa: BLE001
            pass


def post_tiktok(args, path: str, cap: str) -> None:
    from . import buffer, poster
    poster = buffer if buffer.enabled() else poster  # never both, or videos would appear twice
    account = schedule.ACCOUNT[args.kind]
    try:
        status = buffer.post(account, path, cap, args.at) if poster is buffer else poster.post(account, path, cap)
    except Exception as e:  # noqa: BLE001
        print(f"TikTok ERROR: {e}", file=sys.stderr)
        _notify(f"TikTok ({account}) FEHLER: {e}")
        return
    if status:
        print(f"tiktok {account}: {status}")
        _notify(f"TikTok ({account}): {status}")
    else:
        print(f"tiktok {account}: not connected")


def post_photo(args) -> None:
    """Once a day a picture as well, planned together with one of the videos (photo.WHEN)."""
    from . import buffer, photo
    at = photo.time_for(args.kind, args.at)
    if not at or not buffer.enabled():
        return
    account = schedule.ACCOUNT[args.kind]
    try:
        path = f"{args.out}/photo-{args.index}.jpg"
        text = photo.daily(args.kind, args.index, path)
        status = buffer.post(account, path, text, at, kind="image")
        print(f"photo {account}: {status}")
        _notify(f"TikTok-Foto ({account}): {status}")
    except Exception as e:  # noqa: BLE001
        print(f"Photo ERROR: {e}", file=sys.stderr)
        _notify(f"TikTok-Foto ({account}) FEHLER: {e}")


def post_youtube(args, path: str, cap: str) -> None:
    from . import youtube
    if args.index is None or args.index in youtube.UPLOADED or not youtube.enabled():
        return
    try:
        _notify(f"YouTube: {youtube.post(path, youtube.title(args.index), cap, args.at)}")
        print("youtube: uploaded")
    except Exception as e:  # noqa: BLE001
        print(f"YouTube ERROR: {type(e).__name__}", file=sys.stderr)
        _notify(f"YouTube FEHLER: {e}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tiktok")
    ap.add_argument("kind", choices=["finance", "stories", "grusel", "toon"])
    ap.add_argument("--tts", choices=["elevenlabs", "edge"], help="voice engine")
    ap.add_argument("--date")
    ap.add_argument("--asset")
    ap.add_argument("--year", type=int)
    ap.add_argument("--slot", type=int, default=int(os.environ["SLOT"]) if os.environ.get("SLOT") else None,
                    help="which video of the day (0, 1, 2)")
    ap.add_argument("--index", type=int, help="running topic number from tiktok.schedule")
    ap.add_argument("--at", default="", help="publish at this UTC time instead of now")
    ap.add_argument("--out", default="videos")
    ap.add_argument("--sample", action="store_true", help="made-up prices, no data download")
    ap.add_argument("--sample-growth", type=float, default=40.0)
    ap.add_argument("--send", action="store_true", help="send the video to Telegram")
    ap.add_argument("--post", action="store_true", help="also post it to TikTok (if connected)")
    args = ap.parse_args(argv)
    try:
        path, cap = build(args)
        if args.send:
            from .telegram import send_video
            try:
                send_video(path, cap)
                print("sent to telegram")
            except Exception as e:  # noqa: BLE001
                # Only the owner's copy: a slow Telegram must not stop the posts below.
                print(f"Telegram ERROR: {type(e).__name__}", file=sys.stderr)
        if args.post and (os.environ.get("BUFFER_API_KEY") or os.environ.get("TIKTOK_CLIENT_SECRET")):
            post_tiktok(args, path, cap)
        if args.post and args.kind == "grusel":
            post_youtube(args, path, cap)
        if args.post:
            post_photo(args)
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
