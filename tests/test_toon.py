import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def value(monthly, years, rate=7):
    v = 0.0
    for _ in range(years * 12):
        v = v * (1 + rate / 1200) + monthly
    return v


def test_the_sums_of_the_stories():
    def near(x, said, by=0.015):
        return abs(x - said) <= by * said
    assert round(value(100, 10)) == 17308 and near(value(100, 30), 122000)
    assert near(value(90, 20), 47000) and round(value(90, 10)) == 15578 and 90 * 240 == 21600
    assert near(value(100, 10) * (1 + 0.07 / 12) ** 360, 140000)
    assert near(value(40, 30), 49000) and 40 * 360 == 14400
    assert near(10000 / 1.02 ** 20, 6700) and near(10000 * 1.07 ** 20, 39000)
    debt, paid, months, after_a_year = 2000.0, 0.0, 0, 0
    while debt > 0:
        debt = debt * 1.01
        rate = min(25, debt)
        debt, paid, months = debt - rate, paid + rate, months + 1
        after_a_year = debt if months == 12 else after_a_year
    assert round(after_a_year) == 1937 and 13 * 12 < months < 14 * 12 and near(paid, 4000)


def test_every_scene_can_be_drawn():
    pytest.importorskip("skia")
    from tiktok import toon
    from tiktok.toon.episodes import EPISODES
    from tiktok.voice import Word
    for ep in EPISODES:
        words, t = [], 0.1
        for w in toon.script(ep).split():
            words.append(Word(w, t, t + 0.3))
            t += 0.45
        p = toon.Player(ep, words, t)
        assert p.dur > 60 and len(toon.caption(ep)) < 2200 and "?" in ep.lines[-1][2]
        for _, _, a, _, b in p.plan:
            assert p.frame(int((a + b) / 2 * 30)).size == (1080, 1920)
        # the voice may split numbers differently; the scenes still get their times
        assert len(toon.fit(words[:-3], toon.script(ep))) == len(words)
