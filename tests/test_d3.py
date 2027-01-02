import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok.d3 import make  # noqa: E402
from tiktok.voice import Word  # noqa: E402


def test_words_that_the_voice_joins_still_get_their_time():
    words = [Word("Herr Ali", 1.0, 1.7), Word("klopft", 2.0, 2.5)]
    out, times = make.timing(["Herr Ali,", "klopft!"], words)
    assert [w[3] for w in out] == ["Herr", "Ali,", "klopft!"] and times == [0, 1.88, 3.2]
    assert abs(out[1][0] - 1.4) < 0.01 and [w[2] for w in out] == [0, 0, 1]


def test_every_episode_has_its_text():
    names = [f[:-4] for f in os.listdir(make.HERE) if f.endswith(".txt")]
    assert len(names) >= 3
    for name in names:
        code = open(os.path.join(make.HERE, name + ".py"), encoding="utf-8").read()
        compile(code, name, "exec")
        assert f"range({len(make.text(name))})" in code, name
