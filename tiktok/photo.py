"""A picture with a fact and the fox, as a TikTok photo post.

python -m tiktok.photo make --title T --text T --tag tiere --out FILE.jpg
python -m tiktok.photo daily --kind stories --n 66 --out FILE.jpg           # the picture of a day, only made
python -m tiktok.photo post --file FILE.jpg --caption C --account fuchs     # posts it at once
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta

from PIL import ImageDraw

from . import schedule, stories
from .facts import FACTS, Fact
from .mascot import Mascot

# Per kind: the video whose job also plans the picture, and how much earlier or later the picture comes.
WHEN = {"stories": ("09:00", 90), "finance": ("09:15", 120), "grusel": ("18:00", -120)}
SAVINGS = [(m, y) for y in (30, 20, 40, 10) for m in (50, 200, 25, 150, 100)]


def time_for(kind: str, at: str) -> str:
    """UTC time of the picture that belongs to the video planned for `at`, or "" if there is none."""
    if not at or kind not in WHEN or at < "2027-01-04":  # the pictures of 3 January were planned by hand
        return ""
    clock, minutes = WHEN[kind]
    t = datetime.fromisoformat(at.replace("Z", "+00:00"))
    if t.astimezone(schedule.BERLIN).strftime("%H:%M") != clock:
        return ""
    out = (t + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return out if schedule.ahead(out) else ""


def daily(kind: str, n: int, out: str) -> str:
    """Makes the picture that goes with video number `n` and returns its caption."""
    if kind == "stories":  # 5 videos a day; the facts that the videos reach last
        f = FACTS[n // 5 % len(FACTS)]
        make(f.title, f"… dass {f.text}", f.tag, out)
        return f"Wusstest du das? 🦊 {f.title}\n#wusstestdu #fakten #wissen #lernenmittiktok #{f.tag}"
    if kind == "grusel":
        return make_teaser(n, out)
    day = n // 4
    if day % 2:
        monthly, years = SAVINGS[day // 2 % len(SAVINGS)]
        make_savings(monthly, years, 7, out)
        return (f"{monthly} € im Monat, {years} Jahre lang: Das macht der Zinseszins 📈\nRechenbeispiel mit 7 % im Jahr, "
                "nicht garantiert. Keine Anlageberatung.\n#finanzen #geld #sparen #zinseszins #investieren")
    from . import finance, render
    from .__main__ import finance_story
    topics = finance.topics()
    story = finance_story(*topics[(n + len(topics) // 2) % len(topics)])  # the videos show it about a month later
    img = render.Renderer(story).frame(100.0, render.Timing(0.0, 1.0, 101.0), [])
    img.save(out, quality=92)
    return finance.caption(story)


def make_teaser(n: int, out: str) -> str:
    """Haunted house: a scene of tonight's story with its title and time."""
    from . import grusel
    story, part = grusel.by_number(n)
    lines = story.parts[part - 1]
    scene = next((s for s, _ in lines[1:] if s in grusel.SCARY), lines[-1][0])
    r = grusel.Renderer(story, part, [(scene, 0.0, 9.0)], [], 9.0)
    try:
        for i in range(60):
            img = r._scene(i / 30)
    finally:
        r.close()
    d = ImageDraw.Draw(img)
    f, y = stories.font("Black", 96), 200
    for line in stories.wrap(d, story.title, f, stories.W - 160):
        d.text(((stories.W - d.textlength(line, font=f)) / 2, y), line, font=f, fill=(255, 255, 255),
               stroke_width=8, stroke_fill=(0, 0, 0))
        y += 116
    for text, size, y in (("HEUTE 18:00 UHR", 84, 1330), ("Traust du dich?", 64, 1450)):
        f = stories.font("Black", size)
        d.text(((stories.W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=(255, 255, 255),
               stroke_width=8, stroke_fill=(0, 0, 0))
    img.save(out, quality=92)
    return f"Heute 18 Uhr: {story.title} – Teil {part} 👻\n#grusel #gruselgeschichte #spukhaus #animation #fy"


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
    size = 54
    while True:  # long facts get smaller letters, so the box ends above the fox
        f, step = stories.font("SemiBold", size), round(size * 1.37)
        lines = stories.wrap(d, text, f, stories.W - 240)
        top = 620
        if 90 + step * len(lines) <= 480 or size <= 36:
            break
        size -= 2
    d.rounded_rectangle([80, top, stories.W - 80, top + 90 + step * len(lines)], radius=36, fill=(255, 255, 255))
    for i, line in enumerate(lines):
        d.text(((stories.W - d.textlength(line, font=f)) / 2, top + 40 + step * i), line, font=f, fill=(25, 35, 45))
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
    ap.add_argument("step", choices=["make", "savings", "daily", "post"])
    for name in ("title", "text", "file", "caption", "out"):
        ap.add_argument(f"--{name}")
    ap.add_argument("--at", default="", help="UTC time, empty = now")
    ap.add_argument("--kind")
    ap.add_argument("--n", type=int)
    ap.add_argument("--tag", default="tiere")
    ap.add_argument("--account", default="fuchs")
    a = ap.parse_args()
    if a.step == "make":
        make(a.title, a.text, a.tag, a.out)
        return
    if a.step == "savings":
        make_savings(100, 30, 7, a.out)
        return
    if a.step == "daily":
        print(daily(a.kind, a.n, a.out))
        return
    from . import buffer
    from .__main__ import _notify
    try:
        status = buffer.post(a.account, a.file, a.caption, a.at, kind="image")
        print(f"photo {a.account}: {status}")
        _notify(f"TikTok-Foto ({a.account}): {status}")
    except Exception as e:  # noqa: BLE001
        _notify(f"TikTok-Foto FEHLER: {e}")
        sys.exit(f"ERROR: {e}")


if __name__ == "__main__":
    main()
