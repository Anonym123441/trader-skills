import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import voice  # noqa: E402


def service(monkeypatch, failures):
    tries = []

    class Communicate:
        def __init__(self, text, name, **kw):
            tries.append(name)

        async def stream(self):
            yield {"type": "WordBoundary", "offset": 0, "duration": 1e7, "text": "Hallo"}
            if len(tries) <= failures:
                raise ConnectionError("closed")
            yield {"type": "audio", "data": b"mp3"}

    monkeypatch.setitem(sys.modules, "edge_tts", types.SimpleNamespace(Communicate=Communicate))
    monkeypatch.setattr(voice.time, "sleep", lambda s: None)
    return tries


def test_free_voice_is_tried_again(monkeypatch, tmp_path):
    tries = service(monkeypatch, 2)
    words = voice.speak_edge("Hallo!", str(tmp_path / "a.mp3"))
    assert [w.text for w in words] == ["Hallo!"] and tries == list(voice.EDGE_VOICES)
    assert (tmp_path / "a.mp3").read_bytes() == b"mp3"


def test_free_voice_gives_up_in_the_end(monkeypatch, tmp_path):
    tries = service(monkeypatch, 99)
    with pytest.raises(ConnectionError):
        voice.speak_edge("Hallo!", str(tmp_path / "a.mp3"))
    assert len(tries) == len(voice.EDGE_WAITS) + 1 and len(set(tries)) == 3


def test_own_key_comes_first_and_the_free_way_helps_out(monkeypatch, tmp_path):
    out = str(tmp_path / "a.mp3")
    monkeypatch.setattr(voice, "speak_edge", lambda *a, **k: "edge")
    monkeypatch.setattr(voice, "speak_azure", lambda *a, **k: "azure")
    monkeypatch.delenv("AZURE_SPEECH_KEY", raising=False)
    assert voice.speak_any("Hallo", out, "edge") == "edge"
    monkeypatch.setenv("AZURE_SPEECH_KEY", "k")
    assert voice.speak_any("Hallo", out, "edge", rate="+2%") == "azure"
    monkeypatch.setattr(voice, "speak_azure", lambda *a, **k: 1 / 0)
    assert voice.speak_any("Hallo", out, "edge") == "edge"
