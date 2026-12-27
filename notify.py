"""Telegram push messages. Without TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID it only prints."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request


def _call(token: str, method: str, **params) -> dict:
    data = urllib.parse.urlencode(params).encode() if params else None
    with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/{method}", data=data, timeout=20) as r:
        return json.loads(r.read())


class Telegram:
    def __init__(self, token: str | None = None, chat_id: str | None = None, send=_call):
        self.token = token or os.environ.get("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID")
        self.send = send

    def __call__(self, text: str) -> None:
        print(text)
        if not (self.token and self.chat_id):
            return
        try:
            self.send(self.token, "sendMessage", chat_id=self.chat_id, text=text)
        except Exception as e:  # a failed message must not stop the alert loop
            print(f"telegram failed: {e}")


def chat_ids(token: str) -> list[tuple[str, str]]:
    """Chats that wrote to the bot lately: (id, name). Write the bot a message first."""
    out = {}
    for u in _call(token, "getUpdates").get("result", []):
        chat = (u.get("message") or u.get("channel_post") or {}).get("chat")
        if chat:
            out[str(chat["id"])] = chat.get("username") or chat.get("title") or chat.get("first_name", "")
    return list(out.items())
