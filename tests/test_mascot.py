import os
import shutil
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import mascot  # noqa: E402

NAMES = ["clap", "follow", "idea", "talk", "talk2", "think", "wave"]


def test_playlist():
    p = mascot.playlist("a", NAMES, 12)
    assert p == mascot.playlist("a", NAMES, 12)
    assert p[0] == "wave" and len(p) == 12 and "follow" not in p
    assert all(n.startswith("talk") for n in p[1::2])
    assert all(a != b for a, b in zip(p, p[1:]))


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_frames_never_run_out():
    m = mascot.Mascot("x", 10, outro=9)
    frames = [m.next_frame(k / 30) for k in range(330)]
    m.close()
    assert all(f is not None and f.size == (mascot.W, mascot.H) for f in frames)
    assert frames[0].getpixel((3, 3))[3] < 8  # transparent corner
    assert frames[100].getpixel((mascot.W // 2, mascot.H // 2))[3] == 255
