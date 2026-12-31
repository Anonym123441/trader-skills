"""'Wusstest du …?' story videos: big title, karaoke subtitles, moving background."""
from __future__ import annotations

import math
import subprocess

from PIL import Image, ImageDraw

from .facts import FACTS, Fact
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


def fact_for(day, slot: int = 0) -> Fact:
    return FACTS[(day.toordinal() * PER_DAY + slot) % len(FACTS)]


def script(f: Fact) -> list[str]:
    return [f"Wusstest du, dass {f.text}", "Folg mir für mehr!"]


def caption(f: Fact) -> str:
    return (f"Wusstest du das? 🤯 {f.title}\n"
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
    def __init__(self, fact: Fact):
        find_font_dir()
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
        self.bubbles = [(140 + 260 * (i % 4), 300 + 420 * (i // 4), 90 + 40 * (i % 3), i) for i in range(12)]

    def frame(self, t: float, dur: float, caps: list[list[Word]]) -> Image.Image:
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        for x, y, r, i in self.bubbles:  # slowly floating soft circles
            yy = (y - 60 * t * (0.6 + 0.1 * (i % 4))) % (H + 400) - 200
            xx = x + 40 * math.sin(t * 0.7 + i)
            base = mix(self.top, self.bottom, max(0, min(1, yy / H)))
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=mix(base, self.accent, 0.12))
        label = "WUSSTEST DU …?"
        d.text(((W - d.textlength(label, font=self.f_label)) / 2, 200), label, font=self.f_label,
               fill=self.accent, stroke_width=4, stroke_fill=(0, 0, 0))
        y = 320
        for ln in wrap(d, self.f.title, self.f_title, W - 160)[:3]:
            d.text(((W - d.textlength(ln, font=self.f_title)) / 2, y), ln, font=self.f_title,
                   fill=WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
            y += 110
        cur = None
        for k, c in enumerate(caps):
            nxt = caps[k + 1][0].start if k + 1 < len(caps) else c[-1].end + 0.6
            if c[0].start - 0.05 <= t < nxt:
                cur = c
                break
        if cur:
            active = None
            for w in cur:
                if w.start <= t:
                    active = w
            texts = [w.text.upper() for w in cur]
            lines = wrap(d, " ".join(texts), self.f_cap, W - 140)
            yy = 1000 - 60 * (len(lines) - 1)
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
        return img


def make_video(fact: Fact, words: list[Word], audio: str, audio_len: float, out: str) -> None:
    r = StoryRenderer(fact)
    dur = audio_len + 0.8
    caps = chunks(words)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", audio, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin
    for k in range(int(dur * FPS)):
        proc.stdin.write(r.frame(k / FPS, dur, caps).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
