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


def make_savings(monthly: int, years: int, rate: float, out: str) -> None:
    """Chart: paid in against paid in plus compound interest (interest added every month)."""
    from PIL import Image

    w, h, font = stories.W, stories.H, stories.font
    stories.find_font_dir()
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=stories.mix((8, 12, 30), (18, 28, 64), y / h))
    values = [0.0]
    for _ in range(years * 12):
        values.append(values[-1] * (1 + rate / 1200) + monthly)
    paid = monthly * years * 12
    euro = lambda v: f"{v:,.0f}".replace(",", ".") + " €"  # noqa: E731

    def center(text, y, f, color):
        d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=color)

    green, grey = (34, 197, 94), (148, 163, 184)
    center("WAS WÄRE, WENN …?", 200, font("ExtraBold", 54), green)
    center(f"{monthly} € im Monat", 290, font("Black", 110), (255, 255, 255))
    center(f"{years} Jahre lang angelegt", 430, font("SemiBold", 56), grey)
    x0, x1, y0, y1 = 120, w - 120, 620, 1130
    px = lambda i: x0 + (x1 - x0) * i / (len(values) - 1)  # noqa: E731
    py = lambda v: y1 - (y1 - y0) * v / values[-1]  # noqa: E731
    line = [(px(i), py(v)) for i, v in enumerate(values)]
    d.polygon([*line, (x1, y1), (x0, y1)], fill=(17, 74, 66))
    d.polygon([(x0, y1), (x1, py(paid)), (x1, y1)], fill=(51, 65, 85))
    d.line(line, fill=green, width=10, joint="curve")
    d.ellipse([x1 - 16, y0 - 16, x1 + 16, y0 + 16], fill=(255, 255, 255))
    center(f"rund {euro(round(values[-1], -3))}", 1190, font("Black", 130), green)
    center(f"davon selbst eingezahlt: {euro(paid)}", 1350, font("SemiBold", 52), (255, 255, 255))
    center("Der Rest ist Zinseszins.", 1430, font("SemiBold", 52), (250, 204, 21))
    center(f"Rechenbeispiel mit {rate:g} % im Jahr, ohne Steuern,", 1560, font("SemiBold", 34), grey)
    center("Kosten und Inflation. Nicht garantiert. Keine Anlageberatung.", 1606, font("SemiBold", 34), grey)
    img.save(out, quality=92)


def main() -> None:
    ap = argparse.ArgumentParser(prog="tiktok.photo")
    ap.add_argument("step", choices=["make", "savings", "post"])
    for name in ("title", "text", "file", "caption", "out"):
        ap.add_argument(f"--{name}")
    ap.add_argument("--tag", default="tiere")
    ap.add_argument("--account", default="fuchs")
    a = ap.parse_args()
    if a.step == "make":
        make(a.title, a.text, a.tag, a.out)
        return
    if a.step == "savings":
        make_savings(100, 30, 7, a.out)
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
