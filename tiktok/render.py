"""Draw the 1080x1920 video frame by frame with Pillow and encode it with ffmpeg."""
from __future__ import annotations

import subprocess
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

from . import fx
from .finance import MONTHS, Story, euro
from .voice import Word

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/inter/"
GREEN, RED, GOLD, WHITE, GREY = (34, 197, 94), (239, 68, 68), (250, 204, 21), (255, 255, 255), (148, 163, 184)
BG_TOP, BG_BOTTOM = (8, 12, 28), (20, 30, 60)
CHART = (190, 560, 940, 1140)  # left, top, right, bottom
HOOK_PINK = (236, 72, 153)


def hook_text(s: Story) -> str:
    """Curiosity line for the first second, without giving away the result."""
    if s.value < 100 or s.multiple < 1.5:
        return "GEWINN ODER\nVERLUST?"
    if s.multiple >= 10:
        return "DAS HÄTTE DICH\nREICH GEMACHT!"
    if s.multiple >= 3:
        return "DAS GLAUBT\nDIR KEINER!"
    return "LOHNT SICH\nDAS?"


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for path in (f"{FONT_DIR}Inter-{weight}.otf", f"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def find_font_dir() -> None:
    """Use Inter where it is installed (here) or DejaVu (GitHub runners)."""
    import glob
    global FONT_DIR
    for d in ("/usr/share/fonts/opentype/inter/", "/usr/share/fonts/truetype/inter/"):
        if glob.glob(d + "Inter-*.otf") or glob.glob(d + "Inter-*.ttf"):
            FONT_DIR = d
            return


@dataclass
class Timing:
    start: float     # chart starts moving
    reveal: float    # final value is reached
    duration: float


def timing(words: list[Word], sentences: list[str], audio_len: float) -> Timing:
    counts = [len(s.split()) for s in sentences]
    first2 = counts[0]
    first3 = counts[0] + counts[1]
    start = words[first2].start if len(words) > first2 else 1.5
    reveal = start + 4
    for w in words[first3:first3 + 8]:
        if any(ch.isdigit() for ch in w.text):
            reveal = w.start + 0.2
            break
    return Timing(start, max(reveal, start + 1.5), audio_len + 0.8)


def chunks(words: list[Word], max_words: int = 3) -> list[list[Word]]:
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or w.text[-1] in ".,:!?":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def ease(p: float) -> float:
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 2


def nice_step(raw: float) -> float:
    import math
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


class Renderer:
    def __init__(self, story: Story):
        find_font_dir()
        self.s = story
        self.accent = GREEN if story.value >= 100 else RED
        self.f_label = font("Bold", 44)
        self.f_title = font("Black", 104)
        self.f_sub = font("SemiBold", 50)
        self.f_value = font("Black", 150)
        self.f_date = font("SemiBold", 46)
        self.f_caption = font("ExtraBold", 76)
        self.f_small = font("Regular", 30)
        self.f_axis = font("Regular", 30)
        values = [v for _, v in story.path]
        self.vmax = max(values) * 1.08
        step = nice_step(self.vmax / 4)
        self.ticks = [step * k for k in range(int(self.vmax / step) + 1)]
        l, t, r, b = CHART
        n = len(values) - 1
        self.pts = [(l + (r - l) * i / n, b - (b - t) * v / self.vmax) for i, v in enumerate(values)]
        self.base = self._background()
        self.hook = hook_text(story)

    def _background(self) -> Image.Image:
        img = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(img)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=mix(BG_TOP, BG_BOTTOM, y / H))
        short = self.s.asset.short
        self._center(d, 170, "WAS WÄRE WENN …?", self.f_label, self.accent)
        size = 104 if len(short) <= 10 else 84
        self._center(d, 240, f"100 € in {short}", font("Black", size), WHITE)
        self._center(d, 380, f"seit {MONTHS[self.s.start.month - 1]} {self.s.start.year}", self.f_sub, GREY)
        l, t, r, b = CHART
        for v in self.ticks:
            y = b - (b - t) * v / self.vmax
            d.line([(l, y), (r, y)], fill=(40, 52, 85), width=2)
            lbl = (f"{v:,.0f}".replace(",", ".") if v == int(v) else euro(v)) + " €"
            d.text((l - 16 - d.textlength(lbl, font=self.f_axis), y - 18), lbl,
                   font=self.f_axis, fill=(100, 116, 150))
        d.text((l, b + 14), str(self.s.start.year), font=self.f_axis, fill=GREY)
        end_lbl = str(self.s.end.year)
        d.text((r - d.textlength(end_lbl, font=self.f_axis), b + 14), end_lbl, font=self.f_axis, fill=GREY)
        self._center(d, 1835, "Keine Anlageberatung · gerundet, ohne Gebühren und Steuern",
                     self.f_small, (100, 116, 150))
        return img

    @staticmethod
    def _center(d, y, text, f, fill, stroke=0):
        w = d.textlength(text, font=f)
        d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

    def frame(self, t: float, tm: Timing, caps: list[list[Word]]) -> Image.Image:
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        p = ease((t - tm.start) / (tm.reveal - tm.start))
        n = len(self.pts) - 1
        pos = p * n
        i = int(pos)
        pts = self.pts[: i + 1]
        if i < n:
            (x0, y0), (x1, y1) = self.pts[i], self.pts[i + 1]
            f = pos - i
            pts = pts + [(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)]
        _, _, _, b = CHART
        if len(pts) >= 2:
            d.polygon(pts + [(pts[-1][0], b), (pts[0][0], b)], fill=mix(BG_BOTTOM, self.accent, 0.22))
            d.line(pts, fill=self.accent, width=8, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=WHITE, outline=self.accent, width=6)

        # counter
        vals = self.s.path
        j = min(int(round(pos)), n)
        value = vals[min(i, n)][1] + (vals[min(i + 1, n)][1] - vals[min(i, n)][1]) * (pos - i if i < n else 0)
        when = vals[j][0]
        pop = max(0.0, 1 - (t - tm.reveal) / 0.35) if t >= tm.reveal else 0.0
        fv = font("Black", int(150 * (1 + 0.15 * pop)))
        color = self.accent if t >= tm.reveal else WHITE
        self._center(d, 1215 - 12 * pop, f"{euro(value)} €", fv, color)
        lbl = "heute" if t >= tm.reveal else f"{MONTHS[when.month - 1]} {when.year}"
        self._center(d, 1400, lbl, self.f_date, GREY)

        # subtitles
        cur = None
        for k, c in enumerate(caps):
            nxt = caps[k + 1][0].start if k + 1 < len(caps) else c[-1].end + 0.6
            if c[0].start - 0.05 <= t < nxt:
                cur = c
                break
        if cur:
            self._caption(d, cur, t)
        fx.hook(img, t, self.hook, 850, HOOK_PINK, font, 92)
        return fx.punch(img, t, tm.reveal)

    def _caption(self, d, ws: list[Word], t: float):
        f = self.f_caption
        texts = [w.text.upper() for w in ws]
        space = d.textlength(" ", font=f)
        lines, line, width = [], [], 0.0
        active = None
        for w in ws:
            if w.start <= t:
                active = w
        for w, txt in zip(ws, texts):
            tw = d.textlength(txt, font=f)
            if line and width + space + tw > W - 140:
                lines.append(line)
                line, width = [], 0.0
            line.append((w, txt, tw))
            width += (space if len(line) > 1 else 0) + tw
        if line:
            lines.append(line)
        y = 1520
        for ln in lines:
            total = sum(x[2] for x in ln) + space * (len(ln) - 1)
            x = (W - total) / 2
            for w, txt, tw in ln:
                fill = GOLD if w is active else WHITE
                d.text((x, y), txt, font=f, fill=fill, stroke_width=6, stroke_fill=(0, 0, 0))
                x += tw + space
            y += 96


def make_video(story: Story, sentences: list[str], words: list[Word], audio: str,
               audio_len: float, out: str) -> None:
    r = Renderer(story)
    tm = timing(words, sentences, audio_len)
    caps = chunks(words)
    effects = out + ".sfx.wav"
    fx.sfx(tm.duration, effects, [("whoosh", 0.0), ("pop", tm.start),
                                  ("kaching" if story.value >= 100 else "thud", tm.reveal)])
    fx.encode(lambda k: r.frame(k / FPS, tm, caps), int(tm.duration * FPS), W, H, FPS,
              audio, effects, tm.duration, out)


def audio_length(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())
