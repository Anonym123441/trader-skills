"""The fox: short transparent clips (clips/fox/*.webm) that play one after another in the video.

All clips start and end in the same pose, so they can be joined in any order.
"""
from __future__ import annotations

import glob
import os
import random
import subprocess

from PIL import Image

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips", "fox")
W, H = 540, 720
LENGTH = 4.1  # seconds used of each clip; after that the fox only stands still


def playlist(seed: str, names: list[str], count: int) -> list[str]:
    """Wave first, talk in every second clip, never the same clip twice in a row."""
    rng = random.Random(seed)
    talk = [n for n in names if n.startswith("talk")]
    other = [n for n in names if n not in talk and n not in ("wave", "follow")]
    pools: dict[int, list[str]] = {0: [], 1: []}
    out = ["wave"] if "wave" in names else []
    while len(out) < count:
        i = len(out) % 2
        if not pools[i]:
            pools[i] = list((talk if i else other) or talk or names)
            rng.shuffle(pools[i])
        out.append(pools[i].pop())
    return out[:count]


class Mascot:
    def __init__(self, seed: str, duration: float, outro: float | None = None):
        """`outro`: second at which the "follow" clip starts."""
        self.files = {os.path.basename(p)[:-5]: p for p in sorted(glob.glob(os.path.join(DIR, "*.webm")))}
        self.names = playlist(seed, list(self.files), int(duration / LENGTH) + 2) if self.files else []
        self.outro = outro if "follow" in self.files else None
        self.proc: subprocess.Popen | None = None
        self.last: Image.Image | None = None

    def _open(self, name: str) -> None:
        self.close()
        self.proc = subprocess.Popen(
            ["ffmpeg", "-loglevel", "fatal", "-c:v", "libvpx-vp9", "-i", self.files[name],
             "-t", str(LENGTH), "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)

    def _read(self) -> Image.Image | None:
        if not self.proc:
            return None
        data = self.proc.stdout.read(W * H * 4)
        return Image.frombytes("RGBA", (W, H), data) if len(data) == W * H * 4 else None

    def next_frame(self, t: float) -> Image.Image | None:
        """The picture for the next video frame (frames must be asked for in order)."""
        if self.outro is not None and t >= self.outro:
            self.outro = None
            self.names = []
            self._open("follow")
        img = self._read()
        while img is None and self.names:
            self._open(self.names.pop(0))
            img = self._read()
        self.last = img or self.last
        return self.last

    def close(self) -> None:
        if self.proc:
            self.proc.stdout.close()
            self.proc.kill()
            self.proc.wait()
            self.proc = None
