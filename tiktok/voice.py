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


# Microsoft refuses single voices for a while now and then, so the next one is tried. All male and German.
EDGE_VOICES = ("de-DE-ConradNeural", "de-DE-FlorianMultilingualNeural", "de-DE-KillianNeural")
# Seconds between the attempts. On 2 Jan 2027 only about one request in eight got through, whatever the voice or text.
EDGE_WAITS = (5, 5, 15) + (15, 15, 20) * 8


def speak_edge(text: str, out_mp3: str, voice: str | None = None, rate: str = "+8%", pitch: str = "+0Hz") -> list[Word]:
    """Free Microsoft neural voice (edge-tts), also with word timings."""
    import asyncio

    import edge_tts

    words: list[Word] = []
    first = voice or os.environ.get("EDGE_VOICE")
    voices = [*([first] if first else []), *(v for v in EDGE_VOICES if v != first)]

    async def run(name: str):
        comm = edge_tts.Communicate(text, name,
                                    rate=rate, pitch=pitch, boundary="WordBoundary")
        with open(out_mp3, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    t0 = chunk["offset"] / 1e7
                    words.append(Word(chunk["text"], t0, t0 + chunk["duration"] / 1e7))

    for i, wait in enumerate((*EDGE_WAITS, None)):
        name = voices[i % len(voices)]
        words.clear()
        try:
            asyncio.run(run(name))
            print(f"voice: {name}")
            return _punctuate(words, text)
        except Exception as e:  # noqa: BLE001
            if wait is None:
                raise
            print(f"voice {name} failed ({type(e).__name__}), next one in {wait} s")
            time.sleep(wait)
    raise AssertionError("unreachable")


def speak_azure(text: str, out_mp3: str, rate: str = "+8%", pitch: str = "+0Hz") -> list[Word]:
    """The same Microsoft voice with an own key (free tariff F0: 500,000 characters a month)."""
    from html import escape

    import azure.cognitiveservices.speech as sp

    name = os.environ.get("EDGE_VOICE") or EDGE_VOICES[0]
    config = sp.SpeechConfig(subscription=os.environ["AZURE_SPEECH_KEY"].strip(),
                             region=os.environ.get("AZURE_SPEECH_REGION") or "germanywestcentral")
    config.set_speech_synthesis_output_format(sp.SpeechSynthesisOutputFormat.Audio24Khz96KBitRateMonoMp3)
    words: list[Word] = []

    def boundary(e):
        if e.boundary_type == sp.SpeechSynthesisBoundaryType.Word:
            t0 = e.audio_offset / 1e7
            words.append(Word(e.text, t0, t0 + e.duration.total_seconds()))

    synthesizer = sp.SpeechSynthesizer(config, audio_config=None)
    synthesizer.synthesis_word_boundary.connect(boundary)
    result = synthesizer.speak_ssml_async(
        f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="de-DE"><voice name="{name}">'
        f'<prosody rate="{rate}" pitch="{pitch}">{escape(text)}</prosody></voice></speak>').get()
    if result.reason != sp.ResultReason.SynthesizingAudioCompleted:
        details = result.cancellation_details
        # only the kind of error: its text can hold parts of the request
        raise RuntimeError(f"Azure voice: {details.error_code if details else result.reason}")
    if not words:
        raise RuntimeError("Azure voice: no word times")
    with open(out_mp3, "wb") as f:
        f.write(result.audio_data)
    print(f"voice: {name} (Azure)")
    return _punctuate(sorted(words, key=lambda w: w.start), text)


def _punctuate(words: list[Word], text: str) -> list[Word]:
    """edge-tts drops punctuation; put it back from the script so subtitles break nicely."""
    tokens = text.split()
    if len(tokens) != len(words):
        return words
    return [Word(tok, w.start, w.end) for tok, w in zip(tokens, words)]


def speak_any(text: str, out_mp3: str, engine: str = "elevenlabs", **edge) -> list[Word]:
    if engine == "edge":
        if os.environ.get("AZURE_SPEECH_KEY"):
            try:
                return speak_azure(text, out_mp3, **edge)
            except Exception as e:  # noqa: BLE001
                print(f"{type(e).__name__}: {str(e)[:120]}; trying the voice without a key")
        return speak_edge(text, out_mp3, **edge)
    return speak(text, out_mp3)
