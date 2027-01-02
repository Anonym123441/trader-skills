"""Sound and final video of a 3D cartoon; the pictures in between come from Blender (base.py).

python -m tiktok.d3.make voice <episode> <folder>   -> voice.mp3, words.json, times.json
python -m tiktok.d3.make mix <episode> <folder>     -> video.mp4 from the folder's pics/*.png
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 12  # pictures per second, as in base.py (which only runs inside Blender)
SOUNDS = {"nicht": "thud", "klopft.": "thud", "verraten.": "thud", "versteuern!": "kaching"}


def _norm(text: str) -> str:
    return re.sub(r"\W", "", text).lower()


def text(name: str) -> list[str]:
    return open(os.path.join(HERE, name + ".txt"), encoding="utf-8").read().strip().split("\n")


def timing(lines: list[str], words) -> tuple[list, list]:
    """Gives every written word its time; the voice may join or split words."""
    chars = [(c, w.start + (w.end - w.start) * i / len(_norm(w.text)), w.start + (w.end - w.start) * (i + 1) / len(_norm(w.text)))
             for w in words for i, c in enumerate(_norm(w.text))]
    out, starts, i = [], [], 0
    for k, line in enumerate(lines):
        starts.append(round(max(0.0, chars[i][1] - 0.12), 2) if k else 0)
        for token in line.split():
            n = len(_norm(token))
            if "".join(c for c, _, _ in chars[i:i + n]) != _norm(token):
                raise ValueError(f"the voice said something else at {token!r}")
            out.append([chars[i][1], chars[i + n - 1][2], k, token])
            i += n
    return out, [*starts, round(out[-1][1] + 0.7, 2)]


def voice(name: str, folder: str) -> None:
    from ..voice import speak_any

    os.makedirs(folder, exist_ok=True)
    lines = text(name)
    words, times = timing(lines, speak_any(" ".join(lines), f"{folder}/voice.mp3", "edge", rate="+12%"))
    json.dump(words, open(f"{folder}/words.json", "w"))
    json.dump(times, open(f"{folder}/times.json", "w"))


def mix(name: str, folder: str) -> str:
    from PIL import Image, ImageDraw

    from .. import fx
    from ..render import GOLD, WHITE, H, W, chunks, find_font_dir, font
    from ..stories import wrap
    from ..voice import Word

    find_font_dir()
    raw, times = (json.load(open(f"{folder}/{f}.json")) for f in ("words", "times"))
    words = [Word(w, a, b) for a, b, _, w in raw]
    caps, f, last = chunks(words), font("Black", 88), int(times[-1] * FPS) - 1

    def frame(k: int) -> Image.Image:
        t = k / 24
        img = Image.open(f"{folder}/pics/{min(int(t * FPS), last):04d}.png").convert("RGB").resize((W, H), Image.LANCZOS)
        d = ImageDraw.Draw(img)
        cur = [c for c in caps if c[0].start - 0.05 <= t]
        if cur:
            active, i, y = max((i for i, w in enumerate(cur[-1]) if w.start <= t), default=-1), 0, 1430
            for line in wrap(d, " ".join(w.text.upper() for w in cur[-1]), f, W - 160):
                x = (W - d.textlength(line, font=f)) / 2
                for word in line.split():
                    d.text((x, y), word, font=f, fill=GOLD if i == active else WHITE, stroke_width=8, stroke_fill=(0, 0, 0))
                    x += d.textlength(word + " ", font=f)
                    i += 1
                y += 104
        return img

    sounds = [("whoosh", max(0.0, t - 0.1)) for t in times[1:-1]]
    sounds += [(SOUNDS[w.text.lower()], w.start) for w in words if w.text.lower() in SOUNDS]
    out = f"{folder}/video.mp4"
    fx.sfx(times[-1], f"{folder}/effects.wav", sounds)
    fx.encode(frame, int(times[-1] * 24), W, H, 24, f"{folder}/voice.mp3", f"{folder}/effects.wav", times[-1], out, "fuchs.mp3")
    return out


if __name__ == "__main__":
    {"voice": voice, "mix": mix}[sys.argv[1]](*sys.argv[2:4])
