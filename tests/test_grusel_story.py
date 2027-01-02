import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import grusel  # noqa: E402
from tiktok.voice import Word  # noqa: E402


def test_stories_use_existing_scenes():
    have = {f[:-4] for f in os.listdir(grusel.DIR)}
    assert len({s.title for s in grusel.STORIES}) == len(grusel.STORIES) >= 38
    for s in grusel.STORIES:
        assert s.hook.isupper()
        for i, lines in enumerate(s.parts):
            scenes = [scene for scene, _ in lines]
            assert set(scenes) <= have and len(set(scenes)) == len(scenes), (s.title, i + 1)
            for _, text in lines:
                assert 5 <= len(text.split()) <= 24, text
            if i + 1 < len(s.parts):
                assert f"Teil {('zwei', 'drei', 'vier', 'fünf')[i]} findest du auf meinem Profil." in lines[-1][1]
            else:
                assert "olg mir" in lines[-1][1]


def test_every_day_ends_with_the_end_of_a_story():
    assert [grusel.by_number(n)[0].title for n in (0, 2, 4)] == ["Die Schritte auf dem Dachboden", "Das rote Buch", "Es klopft dreimal"]
    for day in range(7):  # from 2027-01-04 on
        story, part = grusel.by_number(9 + 5 * day + 4)
        assert part == len(story.parts)
    assert "Teil 3 von 5" in grusel.caption(*grusel.by_number(11)) and "Teil 4 findest du" in grusel.caption(*grusel.by_number(11))


def test_cuts_follow_the_voice():
    lines = (("a", "eins zwei"), ("b", "drei vier fünf"))
    words = [Word(str(i), i + 0.5, i + 1.0) for i in range(5)]
    assert grusel.cuts(lines, words, 6) == [("a", 0.0, 2.38), ("b", 2.38, 6)]
    other = grusel.cuts(lines, words[:3], 6)  # word count differs
    assert other[0][1] == 0 and other[0][2] == other[1][1] and other[-1][2] == 6
