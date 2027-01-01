"""Eye-catchers: a big hook text in the first second, shake + flash on the big moment,
and synthesized sound effects (whoosh, ka-ching, pop). Everything is generated here,
so no third-party sounds or images are used."""
from __future__ import annotations

import array
import math
import os
import random
import subprocess
import wave

from PIL import Image, ImageDraw

RATE = 44100
MUSIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
HOOK_LEN = 1.7  # seconds the hook text stays on screen


# ---------- picture ----------

def hook(img: Image.Image, t: float, text: str, y: int, accent, font_fn, base: int = 112) -> None:
    """Big text that slams in (zoom from 1.6x), wobbles a little and slides away."""
    if t >= HOOK_LEN:
        return
    d = ImageDraw.Draw(img)
    grow = min(1.0, t / 0.22)
    lines = text.split("\n")
    # never wider than the picture: TikTok shows the very first frame as the preview
    fit = (img.width - 60) / (max(d.textlength(ln, font=font_fn("Black", base)) for ln in lines) + 80)
    scale = min(fit, 1.6 - 0.6 * (1 - (1 - grow) ** 3))
    out = max(0.0, (t - (HOOK_LEN - 0.25)) / 0.25)  # last 0.25 s: slide up and away
    size = int(base * scale)
    f = font_fn("Black", size)
    tilt = 6 * math.sin(t * 18) * (1 - grow) + 0
    widths = [d.textlength(ln, font=f) for ln in lines]
    box_w = max(widths) + 80
    box_h = len(lines) * size * 1.15 + 50
    cx = img.width / 2 + tilt
    cy = y - 300 * out ** 2
    # label behind the text, in the accent colour
    d.rounded_rectangle([cx - box_w / 2, cy - box_h / 2, cx + box_w / 2, cy + box_h / 2],
                        radius=28, fill=accent)
    ty = cy - box_h / 2 + 25
    for ln, w in zip(lines, widths):
        d.text((cx - w / 2, ty), ln, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        ty += size * 1.15


def punch(img: Image.Image, t: float, t0: float) -> Image.Image:
    """Shake and a white flash for 0.45 s after the moment t0."""
    dt = t - t0
    if dt < 0 or dt > 0.45:
        return img
    k = 1 - dt / 0.45
    rnd = random.Random(int(t * 1000))
    dx, dy = int(rnd.uniform(-18, 18) * k), int(rnd.uniform(-18, 18) * k)
    zoom = 1 + 0.04 * k
    w, h = img.size
    big = img.resize((int(w * zoom), int(h * zoom)))
    left = (big.width - w) // 2 + dx
    top = (big.height - h) // 2 + dy
    img = big.crop((left, top, left + w, top + h))
    if dt < 0.12:
        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), 0.55 * (1 - dt / 0.12))
    return img


# ---------- sound ----------

def _whoosh(buf, at: float, length: float = 0.55, vol: float = 0.35) -> None:
    rnd = random.Random(7)
    n = int(length * RATE)
    lp = 0.0
    start = int(at * RATE)
    for i in range(n):
        p = i / n
        env = math.sin(math.pi * p) ** 2
        a = 0.02 + 0.5 * p  # filter opens up: low rumble -> airy hiss
        lp += a * (rnd.uniform(-1, 1) - lp)
        j = start + i
        if j < len(buf):
            buf[j] += vol * env * lp * 3


def _bell(buf, at: float, freq: float, length: float, vol: float) -> None:
    start = int(at * RATE)
    for i in range(int(length * RATE)):
        t = i / RATE
        env = math.exp(-t * 6) * min(1, t * 400)
        s = math.sin(2 * math.pi * freq * t) + 0.4 * math.sin(2 * math.pi * freq * 2.76 * t)
        j = start + i
        if j < len(buf):
            buf[j] += vol * env * s


def _click(buf, at: float, vol: float = 0.5) -> None:
    rnd = random.Random(3)
    start = int(at * RATE)
    for i in range(int(0.02 * RATE)):
        j = start + i
        if j < len(buf):
            buf[j] += vol * rnd.uniform(-1, 1) * (1 - i / (0.02 * RATE))


def _thud(buf, at: float, vol: float = 0.5) -> None:
    start = int(at * RATE)
    for i in range(int(0.5 * RATE)):
        t = i / RATE
        f = 120 - 70 * min(1, t / 0.4)
        j = start + i
        if j < len(buf):
            buf[j] += vol * math.exp(-t * 7) * math.sin(2 * math.pi * f * t)


def _pop(buf, at: float, vol: float = 0.45) -> None:
    start = int(at * RATE)
    for i in range(int(0.12 * RATE)):
        t = i / RATE
        f = 500 + 900 * t / 0.12
        j = start + i
        if j < len(buf):
            buf[j] += vol * math.exp(-t * 35) * math.sin(2 * math.pi * f * t)


def sfx(duration: float, out_wav: str, events: list[tuple[str, float]]) -> None:
    """events: ("whoosh"|"kaching"|"thud"|"pop", time in s)."""
    buf = [0.0] * int((duration + 0.5) * RATE)
    for kind, at in events:
        if kind == "whoosh":
            _whoosh(buf, at)
        elif kind == "kaching":
            _click(buf, at, 0.4)
            _bell(buf, at + 0.02, 1318.5, 0.9, 0.22)   # E6
            _bell(buf, at + 0.11, 1975.5, 1.0, 0.18)   # B6
        elif kind == "thud":
            _thud(buf, at)
        elif kind == "pop":
            _pop(buf, at)
    pcm = array.array("h", (int(max(-1.0, min(1.0, x)) * 32000) for x in buf))
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())


def encode(frames, n_frames: int, w: int, h: int, fps: int, voice: str, effects: str | None,
           duration: float, out: str, music: str | None = None) -> None:
    """Pipe frames to ffmpeg; mix voice, effects and music, at the loudness usual on TikTok."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
           "-i", voice]
    graph, parts = ["[1:a]aresample=44100,aformat=channel_layouts=stereo[voice]"], ["[voice]"]
    if effects:
        cmd += ["-i", effects]
        graph.append("[2:a]aresample=44100,aformat=channel_layouts=stereo[e]")
        parts.append("[e]")
    if music:
        n = 3 if effects else 2
        cmd += ["-stream_loop", "-1", "-i", os.path.join(MUSIC, music)]
        # the music gets quieter while somebody speaks
        graph[0] = "[1:a]aresample=44100,aformat=channel_layouts=stereo,apad,asplit[voice][key]"
        graph.append(f"[{n}:a]volume=0.22,atrim=0:{duration:.2f},afade=t=out:st={max(0.0, duration - 0.8):.2f}:d=0.8[m0]")
        graph.append("[m0][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=350[m]")
        parts.append("[m]")
    graph.append("".join(parts) + f"amix=inputs={len(parts)}:duration=longest:normalize=0,"
                 "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]")
    cmd += ["-filter_complex", ";".join(graph), "-map", "0:v", "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-t", f"{duration:.2f}", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin
    for k in range(n_frames):
        proc.stdin.write(frames(k).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    if effects:
        os.remove(effects)
