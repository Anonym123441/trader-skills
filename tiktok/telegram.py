"""Send the finished video to the owner's Telegram chat, ready to post."""
from __future__ import annotations

import os

import requests


def send_video(path: str, caption: str, token: str | None = None, chat_id: str | None = None) -> None:
    token = token or os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = chat_id or os.environ["TELEGRAM_CHAT_ID"]
    with open(path, "rb") as f:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendVideo",
                          data={"chat_id": chat_id, "caption": caption, "supports_streaming": "true",
                                "width": 1080, "height": 1920},
                          files={"video": ("video.mp4", f, "video/mp4")}, timeout=(15, 120))
    if r.status_code != 200:
        raise RuntimeError(f"telegram sendVideo failed: {r.status_code} {r.text[:200]}")
