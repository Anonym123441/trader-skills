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


def _spoken(text):
    from tiktok.voice import Word
    words, t = [], 0.1
    for w in text.split():
        words.append(Word(w, t, t + 0.3))
        t += 0.4
    return words, t


def test_numbers_and_pictures_of_words():
    import json

    from tiktok import facts
    from tiktok.toon import words as w
    assert [w.number(x) for x in ("zweihundertdreiundvierzig", "dreizehnhundertfünfundzwanzig", "achtundzwanzigtausend", "Hund")] == [243, 1325, 28000, None]
    assert w.figure("dreitausend", "Jahre") == "3.000 Jahre" and w.figure("Zweitausendsieben", "wurden") == "2007" and w.figure("zwei", "Hunde") == ""
    assert w.picture("Honig") == "honey-pot" and w.picture("hundert") == "" and w.picture("Hundes") == "dog-face"
    with open(os.path.join(os.path.dirname(w.__file__), "icons.json"), encoding="utf-8") as f:
        icons = json.load(f)
    for fact in facts.FACTS + facts.WHAT_IFS:
        assert all(w.picture(x) in icons for x in fact.text.split() if w.picture(x)) and w.MAIN.get(fact.tag, "light-bulb") in icons


def test_fox_and_price_cartoons_can_be_drawn():
    pytest.importorskip("skia")
    from datetime import date

    from tiktok import finance, prices, stories, toon
    from tiktok.toon.prices import ICONS, lines
    episodes = [toon.fact_episode(stories.by_number(n)) for n in range(73, 88, 2)]
    for tag, growth in (("apple", 40.0), ("dax", 0.5), ("bitcoin", 300.0)):
        asset = next(a for a in finance.ASSETS if a.tag == tag)
        story = finance.compute(asset, prices.sample(date(2019, 1, 1), growth=growth))
        assert "Keine Anlageberatung" in toon.script(toon.price_episode(story)) and len(lines(story)) == 6
        episodes.append(toon.price_episode(story))
    assert set(ICONS) | {"sp500", "dax"} == {a.tag for a in finance.ASSETS}
    for ep in episodes:
        p = toon.Player(ep, *_spoken(toon.script(ep)))
        for _, _, a, _, b in p.plan:
            assert p.frame(int((a + b) / 2 * 30)).size == (1080, 1920)
        assert p.sounds()
