"""Speech via ElevenLabs, with per-word timings for the subtitles."""
from __future__ import annotations

import base64
import os
import time
from dataclasses import dataclass

import requests

DEFAULT_VOICE = "IeQubAjK1ujbppIdhJw4"  # "Markus - Young Natural German" (voice library)
FALLBACK_VOICE = "JBFqnCBsd6RMkjVDRZzb"  # "George", built into every account


@dataclass
class Word:
    text: str
    start: float
    end: float


def words_from_alignment(chars: list[str], starts: list[float], ends: list[float]) -> list[Word]:
    out, cur, t0, t1 = [], "", 0.0, 0.0
    for c, s, e in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                out.append(Word(cur, t0, t1))
            cur = ""
            continue
        if not cur:
            t0 = s
        cur += c
        t1 = e
    if cur:
        out.append(Word(cur, t0, t1))
    return out


def speak(text: str, out_mp3: str, voice: str | None = None) -> list[Word]:
    voice = voice or os.environ.get("ELEVENLABS_VOICE_ID") or DEFAULT_VOICE
    headers = {"Content-Type": "application/json"}
    key = os.environ.get("ELEVENLABS_API_KEY")
    if key:
        headers["xi-api-key"] = key
    for v in dict.fromkeys([voice, FALLBACK_VOICE]):
        r = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps",
            params={"output_format": "mp3_44100_128"}, headers=headers, timeout=120,
            json={"text": text, "model_id": "eleven_multilingual_v2",
                  "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3}})
        if r.status_code < 400 or r.status_code in (401, 429):  # else: voice not usable here
            break
        print(f"voice {v} not available ({r.status_code}), trying the next one")
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:300]}")
    d = r.json()
    with open(out_mp3, "wb") as f:
        f.write(base64.b64decode(d["audio_base64"]))
    a = d["alignment"]
    return words_from_alignment(a["characters"], a["character_start_times_seconds"],
                                a["character_end_times_seconds"])


EDGE_VOICE = "de-DE-ConradNeural"
EDGE_WAITS = (15, 45, 90, 180)  # seconds between the attempts


def speak_edge(text: str, out_mp3: str, voice: str | None = None, rate: str = "+8%", pitch: str = "+0Hz") -> list[Word]:
    """Free Microsoft neural voice (edge-tts), also with word timings."""
    import asyncio

    import edge_tts

    words: list[Word] = []

    async def run():
        comm = edge_tts.Communicate(text, voice or os.environ.get("EDGE_VOICE") or EDGE_VOICE,
                                    rate=rate, pitch=pitch, boundary="WordBoundary")
        with open(out_mp3, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    t0 = chunk["offset"] / 1e7
                    words.append(Word(chunk["text"], t0, t0 + chunk["duration"] / 1e7))

    for wait in (*EDGE_WAITS, None):  # the free service refuses now and then
        words.clear()
        try:
            asyncio.run(run())
            return _punctuate(words, text)
        except Exception as e:  # noqa: BLE001
            if wait is None:
                raise
            print(f"voice failed ({type(e).__name__}), trying again in {wait} s")
            time.sleep(wait)
    raise AssertionError("unreachable")


def _punctuate(words: list[Word], text: str) -> list[Word]:
    """edge-tts drops punctuation; put it back from the script so subtitles break nicely."""
    tokens = text.split()
    if len(tokens) != len(words):
        return words
    return [Word(tok, w.start, w.end) for tok, w in zip(tokens, words)]


def speak_any(text: str, out_mp3: str, engine: str = "elevenlabs", **edge) -> list[Word]:
    if engine == "edge":
        return speak_edge(text, out_mp3, **edge)
    return speak(text, out_mp3)
