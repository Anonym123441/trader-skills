import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import grusel  # noqa: E402
from tiktok.voice import Word  # noqa: E402


def test_stories_use_existing_scenes():
    have = {f[:-4] for f in os.listdir(grusel.DIR)}
    assert len(grusel.STORIES) == 10
    for s in grusel.STORIES:
        for lines in s.parts:
            scenes = [scene for scene, _ in lines]
            assert set(scenes) <= have and len(set(scenes)) == len(scenes)
            assert all(6 <= len(text.split()) <= 22 for _, text in lines)
        assert "Teil zwei findest du auf meinem Profil." in grusel.script(s, 1)


def test_cuts_follow_the_voice():
    lines = (("a", "eins zwei"), ("b", "drei vier fünf"))
    words = [Word(str(i), i + 0.5, i + 1.0) for i in range(5)]
    assert grusel.cuts(lines, words, 6) == [("a", 0.0, 2.38), ("b", 2.38, 6)]
    other = grusel.cuts(lines, words[:3], 6)  # word count differs
    assert other[0][1] == 0 and other[0][2] == other[1][1] and other[-1][2] == 6
