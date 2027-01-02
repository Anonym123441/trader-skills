"""A picture with a fact and the fox, as a TikTok photo post.

python -m tiktok.photo make --title T --text T --tag tiere --out FILE.jpg
python -m tiktok.photo post --file FILE.jpg --caption C --account fuchs     # posts it at once
"""
from __future__ import annotations

import argparse
import sys

from PIL import ImageDraw

from . import stories
from .facts import Fact
from .mascot import Mascot


def make(title: str, text: str, tag: str, out: str) -> None:
    fox = Mascot(title, 6.0)
    r = stories.StoryRenderer(Fact(title, text, tag), fox)
    img = None
    for i in range(45):  # 1.5 s in: the first clip is the greeting
        img = fox.next_frame(i / 30) or img
    figure = img
    r.mascot = None
    card = r.frame(3.0, 10.0, [])
    d = ImageDraw.Draw(card)
    d.rectangle([0, 1630, stories.W, stories.H], fill=stories.mix(r.bottom, (0, 0, 0), 0.35))  # floor, hides the progress bar
    f = stories.font("SemiBold", 54)
    lines = stories.wrap(d, text, f, stories.W - 260)
    top = 620
    d.rounded_rectangle([80, top, stories.W - 80, top + 90 + 74 * len(lines)], radius=36, fill=(255, 255, 255))
    for i, line in enumerate(lines):
        d.text(((stories.W - d.textlength(line, font=f)) / 2, top + 40 + 74 * i), line, font=f, fill=(25, 35, 45))
    if figure:
        card.paste(figure, ((stories.W - figure.width) // 2, 1720 - 660), figure)
    card.save(out, quality=92)


def main() -> None:
    ap = argparse.ArgumentParser(prog="tiktok.photo")
    ap.add_argument("step", choices=["make", "post"])
    for name in ("title", "text", "file", "caption", "out"):
        ap.add_argument(f"--{name}")
    ap.add_argument("--tag", default="tiere")
    ap.add_argument("--account", default="fuchs")
    a = ap.parse_args()
    if a.step == "make":
        make(a.title, a.text, a.tag, a.out)
        return
    from . import buffer
    from .__main__ import _notify
    try:
        status = buffer.post(a.account, a.file, a.caption, kind="image")
        print(f"photo {a.account}: {status}")
        _notify(f"TikTok-Foto ({a.account}): {status}")
    except Exception as e:  # noqa: BLE001
        _notify(f"TikTok-Foto FEHLER: {e}")
        sys.exit(f"ERROR: {e}")


if __name__ == "__main__":
    main()
