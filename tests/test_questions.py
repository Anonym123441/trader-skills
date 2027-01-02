import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import facts, grusel, stories  # noqa: E402


def test_every_video_asks_something():
    for f in [*facts.FACTS, *facts.WHAT_IFS]:
        text = stories.script(f)
        assert "?" in text[-2] and "Schreib" in text[-2] and text[-2] in stories.caption(f)
        assert text[-1].split() == ["Folg", "mir", "für", "mehr!"]  # make_video finds the closing scene with it
    for n in range(len(grusel.NUMBERS)):
        story, part = grusel.by_number(n)
        assert "?" in (grusel.caption(story, part) if part < len(story.parts) else story.parts[-1][-1][1])
