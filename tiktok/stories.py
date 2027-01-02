"""'Wusstest du …?' story videos: big title, karaoke subtitles, moving background."""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from . import fx
from .facts import FACTS, WHAT_IFS, Fact
from .mascot import Mascot
from .render import FPS, GOLD, H, W, WHITE, chunks, find_font_dir, font, mix
from .voice import Word

PER_DAY = 3
PALETTES = {  # top colour, bottom colour, accent
    "tiere": ((6, 40, 30), (10, 80, 60), (52, 211, 153)),
    "weltall": ((5, 5, 25), (30, 20, 80), (167, 139, 250)),
    "geschichte": ((40, 20, 5), (90, 50, 15), (251, 191, 36)),
    "deutschland": ((20, 20, 20), (70, 15, 15), (250, 204, 21)),
    "technik": ((5, 20, 40), (10, 60, 100), (56, 189, 248)),
    "körper": ((40, 5, 20), (100, 20, 50), (244, 114, 182)),
}
DEFAULT_PALETTE = ((10, 15, 40), (35, 40, 90), (96, 165, 250))
HOOKS = ["DAS GLAUBT\nDIR KEINER!", "VERRÜCKT,\nABER WAHR!", "DAS WUSSTEST\nDU NICHT!", "KRASS, ODER?"]
WHATIF_HOOKS = ["STELL DIR\nDAS MAL VOR!", "WAS WÜRDE\nPASSIEREN?", "DAS ENDE\nÜBERRASCHT!"]
# Asked at the end, so that people write comments (spoken, and shown as subtitles)
QUESTIONS = ["Wusstest du das schon? Schreib Ja oder Nein!", "Hättest du das gedacht? Schreib es mir!",
             "Welches Tier oder Thema soll ich als Nächstes erklären? Schreib es mir!"]
WHATIF_QUESTIONS = ["Hättest du das gedacht? Schreib Ja oder Nein!",  # neutral: some of them are sad or dangerous
                    "Was soll ich mir als Nächstes vorstellen? Schreib es mir!"]
FIRST_NEW = 59  # running number (and fact) at which the mix of both formats starts


def hook_text(f: Fact) -> str:
    hooks = WHATIF_HOOKS if f.kind == "whatif" else HOOKS
    return hooks[sum(map(ord, f.title)) % len(hooks)]


def question(f: Fact) -> str:
    asks = WHATIF_QUESTIONS if f.kind == "whatif" else QUESTIONS
    return asks[sum(map(ord, f.title)) % len(asks)]


def by_number(n: int) -> Fact:
    """Topic for a running number: every third video is "Was wäre, wenn …?"."""
    block, pos = divmod(n - FIRST_NEW, 3)
    if pos == 1:
        return WHAT_IFS[block % len(WHAT_IFS)]
    return FACTS[(FIRST_NEW + block * 2 + pos // 2) % len(FACTS)]


def fact_for(day, slot: int = 0) -> Fact:
    return FACTS[(day.toordinal() * PER_DAY + slot) % len(FACTS)]


def script(f: Fact) -> list[str]:
    start = "Was wäre, wenn" if f.kind == "whatif" else "Wusstest du, dass"
    return [f"{start} {f.text}", question(f), "Folg mir für mehr!"]


def caption(f: Fact) -> str:
    if f.kind == "whatif":
        return (f"Was wäre, wenn …? 🤔 {f.title}\n{question(f)}\n"
                f"#waswärewenn #wissen #lernenmittiktok #fy #{f.tag}")
    return (f"Wusstest du das? 🤯 {f.title}\n{question(f)}\n"
            f"#wusstestdu #fakten #lernenmittiktok #fy #{f.tag}")


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


class StoryRenderer:
    def __init__(self, fact: Fact, mascot: Mascot | None = None):
        find_font_dir()
        self.mascot = mascot
        self.cap_y = 760 if mascot else 1000  # with the fox the subtitles move up
        self.f = fact
        self.top, self.bottom, self.accent = PALETTES.get(fact.tag, DEFAULT_PALETTE)
        self.f_label = font("ExtraBold", 64)
        self.f_title = font("Black", 92)
        self.f_cap = font("Black", 96)
        self.f_small = font("SemiBold", 40)
        self.bg = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(self.bg)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=mix(self.top, self.bottom, y / H))
        self.reveal = 0.0  # second at which the title (the answer) may be shown
        self.beats: list[float] = []  # sentence starts: short zoom
        self.bubbles = [(140 + 260 * (i % 4), 300 + 420 * (i // 4), 90 + 40 * (i % 3), i) for i in range(12)]

    def frame(self, t: float, dur: float, caps: list[list[Word]]) -> Image.Image:
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        for x, y, r, i in self.bubbles:  # slowly floating soft circles
            yy = (y - 60 * t * (0.6 + 0.1 * (i % 4))) % (H + 400) - 200
            xx = x + 40 * math.sin(t * 0.7 + i)
            base = mix(self.top, self.bottom, max(0, min(1, yy / H)))
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=mix(base, self.accent, 0.12))
        for i in range(12):  # light rays that turn slowly behind the figure
            a = t * 0.12 + i * math.pi / 6
            d.polygon([(W / 2, 1250)] + [(W / 2 + 2200 * math.cos(a + s), 1250 + 2200 * math.sin(a + s))
                                         for s in (-0.09, 0.09)], fill=mix(self.bottom, self.accent, 0.13))
        label = "WAS WÄRE, WENN …?" if self.f.kind == "whatif" else "WUSSTEST DU …?"
        waiting = t < self.reveal
        f_label, y_label = (self.f_title, 330) if waiting else (self.f_label, 200)
        d.text(((W - d.textlength(label, font=f_label)) / 2, y_label), label, font=f_label,
               fill=self.accent, stroke_width=6, stroke_fill=(0, 0, 0))
        y = 320
        for ln in wrap(d, self.f.title, self.f_title, W - 160)[:3] if not waiting else []:
            d.text(((W - d.textlength(ln, font=self.f_title)) / 2, y), ln, font=self.f_title,
                   fill=WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
            y += 110
        fox = self.mascot.next_frame(t) if self.mascot else None
        if fox:
            img.paste(fox, ((W - fox.width) // 2, 1655 - 660), fox)  # the feet stand on the bar
        cur = None
        for k, c in enumerate(caps):
            nxt = caps[k + 1][0].start if k + 1 < len(caps) else c[-1].end + 0.6
            if c[0].start - 0.05 <= t < nxt:
                cur = c
                break
        if cur and t >= fx.HOOK_LEN:
            active = None
            for w in cur:
                if w.start <= t:
                    active = w
            texts = [w.text.upper() for w in cur]
            lines = wrap(d, " ".join(texts), self.f_cap, W - 140)
            yy = self.cap_y - (40 if self.mascot else 60) * (len(lines) - 1)
            idx = 0
            space = d.textlength(" ", font=self.f_cap)
            for ln in lines:
                parts = ln.split()
                total = d.textlength(ln, font=self.f_cap)
                x = (W - total) / 2
                for p in parts:
                    w = cur[idx]
                    idx += 1
                    d.text((x, yy), p, font=self.f_cap, fill=GOLD if w is active else WHITE,
                           stroke_width=7, stroke_fill=(0, 0, 0))
                    x += d.textlength(p, font=self.f_cap) + space
                yy += 120
        # progress bar
        d.rounded_rectangle([140, 1640, W - 140, 1656], radius=8, fill=mix(self.bottom, (0, 0, 0), 0.4))
        d.rounded_rectangle([140, 1640, 140 + (W - 280) * min(1, t / dur), 1656], radius=8, fill=self.accent)
        fx.hook(img, t, hook_text(self.f), 820 if self.mascot else 1000, mix(self.accent, (0, 0, 0), 0.25), font)
        if t < fx.HOOK_LEN + 0.45 or 0 <= t - self.reveal <= 0.45:
            return fx.punch(img, t, fx.HOOK_LEN if t < self.reveal or not self.reveal else self.reveal)
        since = min((t - b for b in self.beats if b <= t), default=9)
        if since < 0.5:
            k = 0.05 * (1 - since / 0.5) ** 2
            img = img.resize((W, H), Image.BILINEAR, box=(W * k / 2, H * k / 2, W * (1 - k / 2), H * (1 - k / 2)))
        return img


def make_video(fact: Fact, words: list[Word], audio: str, audio_len: float, out: str) -> None:
    dur = audio_len + 0.8
    # the closing sentence "Folg mir für mehr!" has four words
    outro = words[-4].start - 0.5 if len(words) > 8 else None
    mascot = Mascot(fact.title, dur, outro)
    r = StoryRenderer(fact, mascot if mascot.files else None)
    caps = chunks(words)
    ends = [i for i, w in enumerate(words[:-1]) if w.text[-1:] in ".!?"]
    r.beats = [words[i + 1].start for i in ends]
    if fact.kind == "fact" and r.beats:
        r.reveal = r.beats[0]  # the title would give the answer away before the question is asked
    effects = out + ".sfx.wav"
    fx.sfx(dur, effects, [("whoosh", 0.0), ("pop", fx.HOOK_LEN)] + [("thud", r.reveal)] * bool(r.reveal))
    try:
        fx.encode(lambda k: r.frame(k / FPS, dur, caps), int(dur * FPS), W, H, FPS, audio, effects, dur, out, "fuchs.mp3")
    finally:
        mascot.close()
