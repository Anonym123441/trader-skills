import os
import sys

import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiktok import fx, grusel, render, stories  # noqa: E402

TEXTS = [*stories.HOOKS, *stories.WHATIF_HOOKS, *(s.hook for s in grusel.STORIES), "DAS HÄTTE DICH\nREICH GEMACHT!"]


@pytest.mark.parametrize("text", TEXTS)
def test_hook_is_never_cut_off(text):
    render.find_font_dir()
    for t in (0, 0.1, 0.22, 1.0):
        img = Image.new("RGB", (render.W, render.H))
        fx.hook(img, t, text, 1000, (255, 0, 0), render.font)
        left, _, right, _ = img.getbbox()
        assert left > 0 and right < render.W
