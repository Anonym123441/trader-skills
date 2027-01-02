"""Cartoon series about money with the friends Ben and Tim, for geld.zeitreise. Needs skia-python and numpy."""
from __future__ import annotations

from dataclasses import dataclass

from PIL import Image

from .. import fx, render
from ..voice import Word
from .words import figure

# The voice reads number words better; the subtitles show figures.
SHOW = {"hundert": "100", "zehntausend": "10.000", "zwölftausend": "12.000", "siebzehntausend": "17.000",
        "fünfzehntausend": "15.000", "vierzehntausend": "14.000", "viertausend": "4.000", "zweitausend": "2.000",
        "Zweitausend": "2.000", "zweiundzwanzigtausend": "22.000", "sechsunddreißigtausend": "36.000",
        "neununddreißigtausend": "39.000", "siebenundvierzigtausend": "47.000", "neunundvierzigtausend": "49.000",
        "hundertzweiundzwanzigtausend": "122.000", "hundertvierzigtausend": "140.000", "hundertvierzig": "140",
        "sechstausendsiebenhundert": "6.700", "siebentausend": "7.000", "fünfundzwanzig": "25", "dreihundert": "300",
        "vierzig": "40", "neunzig": "90", "sieben": "7", "fünfzig": "50"}


def by_number(n: int):
    from .episodes import EPISODES
    return EPISODES[n % len(EPISODES)]


def script(ep) -> str:
    return " ".join(text for _, _, text in ep.lines)


def caption(ep) -> str:
    return (f"{ep.caption}\nBen und Tim: {ep.title}. {ep.lines[-1][2]}\nRechenbeispiel, keine Anlageberatung.\n"
            "#finanzen #geld #sparen #geschichte #animation")


def fit(words: list[Word], text: str) -> list[Word]:
    """One entry per written word, also if the voice split the words differently."""
    tokens = text.split()
    if len(tokens) == len(words):
        return [Word(tok, w.start, w.end) for tok, w in zip(tokens, words)]
    k = len(words) / len(tokens)
    return [Word(tok, words[int(i * k)].start, words[int(i * k)].end) for i, tok in enumerate(tokens)]


def _bare(text: str) -> str:
    return text.strip(".,:!?")


def _shown(word: str) -> str:
    return SHOW.get(word) or figure(word) or word


class Player:
    def __init__(self, ep, words: list[Word], audio_len: float):
        import skia

        from . import draw
        self.draw, self.skia = draw, skia
        words = fit(words, script(ep))
        self.dur, self.plan, n = audio_len + 0.9, [], 0
        for scene, settings, text in ep.lines:
            part = words[n:n + len(text.split())]
            n += len(part)
            self.plan.append([scene, settings, max(0.0, part[0].start - 0.1) if self.plan else 0.0, part])
        for i, p in enumerate(self.plan):
            p.append(self.plan[i + 1][2] if i + 1 < len(self.plan) else self.dur)
            if p[0].__module__.endswith(".fox"):  # its pictures and figures appear with their word
                from .fox import hits
                pics, figs = hits(ep.lines[i][2])
                p[1] = {**p[1], "pics": [(x, p[3][j].start - p[2]) for j, x in pics], "figs": [(x, p[3][j].start - p[2]) for j, x in figs]}
        shown = [Word(w.text.replace(_bare(w.text), _shown(_bare(w.text))), w.start, w.end) for w in words]
        self.caps = render.chunks(shown, 3)
        self.surface = skia.Surface(draw.W, draw.H)

    def sounds(self) -> list[tuple[str, float]]:
        out = []
        for i, (scene, _, a, words, b) in enumerate(self.plan):
            out.append(("whoosh", max(0.0, a - 0.1)))
            kind = {"giant": "kaching", "notes": "kaching", "grow": "kaching", "ten": "kaching", "crash": "thud", "debt": "thud",
                    "bars": "pop", "hold": "pop", "ask": "pop", "feed": "pop"}.get(scene.__name__)
            settings = self.plan[i][1]
            for x in (settings.get("figs") or settings.get("pics", ()))[:3]:
                out.append(("pop", max(0.0, a + x[1])))
            if kind:
                out.append((kind, b - 0.9 if kind == "kaching" and scene.__name__ != "notes" else a + (b - a) * 0.4))
        return out

    def frame(self, k: int) -> Image.Image:
        d, skia = self.draw, self.skia
        t = k / d.FPS
        scene, settings, a, words, b = next(p for p in reversed(self.plan) if t >= p[2] - 1e-6)
        c = self.surface.getCanvas()

        def when(word: str, default: float) -> float:
            """Second of the scene at which `word` is spoken, else `default` (a share of the scene, or seconds)."""
            hit = next((w.start - a for w in words if _bare(w.text).lower() == word.lower()), None)
            return max(0.05, hit if hit is not None else default * (b - a) if default <= 1 else default)

        c.save()
        zoom = 1 + 0.035 * (t - a) / (b - a)  # slow push in
        c.translate(d.W / 2, 960)
        c.scale(zoom, zoom)
        c.translate(-d.W / 2, -960)
        scene(c, t - a, b - a, when, **settings)
        c.restore()
        if a and t - a < 0.16:  # short flash on the cut
            c.drawRect(skia.Rect(0, 0, d.W, d.H), d.P("#ffffff", 0.55 * (1 - (t - a) / 0.16)))
        self._captions(c, t)
        return Image.fromarray(self.surface.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].copy())

    def _captions(self, c, t: float) -> None:
        d = self.draw
        cur = next((g for i, g in enumerate(self.caps) if g[0].start - 0.05 <= t
                    < (self.caps[i + 1][0].start - 0.05 if i + 1 < len(self.caps) else self.dur)), None)
        if not cur:
            return
        f = d.font(88)
        space, rows = f.measureText(" "), [[]]
        for w in cur:
            if rows[-1] and sum(f.measureText(v.text) + space for v in rows[-1]) + f.measureText(w.text) > d.W - 130:
                rows.append([])
            rows[-1].append(w)
        active = next((w for w in reversed(cur) if w.start <= t), None)
        y = 1455
        for row in rows:
            x = (d.W - sum(f.measureText(w.text) for w in row) - space * (len(row) - 1)) / 2
            for w in row:
                d.text(c, w.text, x, y, 88, "#fde047" if w is active else "#ffffff", stroke=18, align=0)
                x += f.measureText(w.text) + space
            y += 104


@dataclass(frozen=True)
class Episode:
    title: str
    lines: list


def fact_episode(fact) -> Episode:
    """A fact of the fox as a cartoon."""
    from .. import stories
    from .fox import lines
    return Episode(fact.title, lines(fact, stories.script(fact)))


def price_episode(story) -> Episode:
    """What became of 100 euros (finance.Story) as a cartoon with Ben and Tim."""
    from .prices import lines
    return Episode(f"100 € in {story.asset.short}", lines(story))


def make_video(ep, words: list[Word], audio: str, audio_len: float, out: str) -> None:
    p = Player(ep, words, audio_len)
    effects = out + ".sfx.wav"
    fx.sfx(p.dur, effects, p.sounds())
    fx.encode(p.frame, int(p.dur * p.draw.FPS), p.draw.W, p.draw.H, p.draw.FPS, audio, effects, p.dur, out, "fuchs.mp3")
