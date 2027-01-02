"""Haunted house series: two-part stories cut from a collection of ready-made moving scenes.

The scenes (clips/grusel/*.mp4) are reused, so a new video costs nothing. A story is a list of
(scene, spoken text); each scene is shown while its text is spoken.
"""
from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass

from PIL import Image, ImageDraw

from . import fx
from .grusel_mehr import FIVE, MORE, THREE
from .render import FPS, GOLD, H, W, WHITE, chunks, find_font_dir, font
from .stories import wrap
from .voice import Word

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips", "grusel")
CLIP_LEN = 5.1
SCARY = ("flur_schreck", "schatten_naeher", "schatten_weg", "bibliothek_geheim", "dachboden_truhe")
ACCENT = (150, 120, 255)
Line = tuple[str, str]


@dataclass(frozen=True)
class Story:
    title: str
    hook: str
    parts: tuple[tuple[Line, ...], ...]


STORIES = [
    Story("Die Schritte auf dem Dachboden", "HIER WOHNT\nNIEMAND …", ((
        ("haus_licht", "Dieses Haus steht seit hundert Jahren leer. Trotzdem geht jede Nacht oben ein Licht an."),
        ("tuer_auf", "Mila wollte nur kurz nachsehen. Da ging die Tür auf. Ganz von allein."),
        ("treppe_treffen", "Drinnen wartete ein Gespenst. Doch Mila lief nicht weg. Sie winkte ihm zu."),
        ("luke_horchen", "Plötzlich hörten beide Schritte über sich. Bist du das? flüsterte Mila."),
        ("flur_schreck", "Das Gespenst zitterte. Nein. Ich wohne hier ganz allein."),
        ("luke_auf", "Da nahm Mila ihren Mut zusammen und öffnete die Luke."),
        ("erzaehler_2", "Was oben auf sie wartete? Teil zwei findest du auf meinem Profil."),
    ), (
        ("dachboden_suchen", "Mila und das Gespenst standen auf dem Dachboden. Die Schritte waren verstummt."),
        ("dachboden_truhe", "Da öffnete sich eine alte Truhe. Darin lag ein Brief, hundert Jahre alt."),
        ("maedchen_schreck", "Auf dem Brief stand ihr Name. Mila. Und darunter: Dreh dich nicht um."),
        ("schatten_naeher", "Hinter ihnen wuchs ein Schatten mit einem Hut. Ganz langsam verbeugte er sich."),
        ("schatten_weg", "Dann gingen alle Kerzen aus. Und der Schatten war verschwunden."),
        ("erzaehler_3", "Wer hat den Brief geschrieben? Schreib es in die Kommentare und folg mir für mehr!"),
    ))),
    Story("Das rote Buch", "FASS ES\nNICHT AN!", ((
        ("haus_licht", "In diesem Haus gibt es ein Buch, das niemand lesen darf."),
        ("treppe_treffen", "Das Gespenst warnte Mila sofort. Alles darfst du anfassen. Nur nicht das rote Buch."),
        ("maedchen_mutig", "Aber Mila war viel zu neugierig und lief los."),
        ("bibliothek_geheim", "Sie zog das rote Buch heraus. Da schwang das ganze Regal zur Seite."),
        ("erzaehler_2", "Dahinter war ein Gang. Und darin atmete jemand. Teil zwei findest du auf meinem Profil."),
    ), (
        ("maedchen_schreck", "Mila hörte das Atmen ganz deutlich. Es kam immer näher."),
        ("schatten_naeher", "Am Ende des Ganges stand ein Mann mit Hut. Er sagte nur einen Satz."),
        ("flur_schreck", "Endlich. Ich warte seit neunzig Jahren auf das Ende der Geschichte."),
        ("schatten_weg", "Mila las ihm die letzte Seite vor. Da lächelte er und verschwand."),
        ("erzaehler_3", "Seitdem sind alle Seiten im Buch leer. Was stand wohl auf der letzten? Schreib es mir und folg mir für mehr!"),
    ))),
    Story("Es klopft dreimal", "MACH NICHT\nAUF!", ((
        ("tuer_auf", "Jede Nacht um drei klopft es an dieser Tür. Dreimal. Und jede Nacht steht niemand davor."),
        ("maedchen_schreck", "Heute wollte Mila wissen, wer das ist. Sie blieb wach und wartete."),
        ("treppe_treffen", "Warst du das? fragte sie das Gespenst. Es schüttelte den Kopf."),
        ("flur_schreck", "Dann klopfte es wieder. Aber nicht an der Haustür."),
        ("erzaehler_2", "Es klopfte von innen. Teil zwei findest du auf meinem Profil."),
    ), (
        ("luke_horchen", "Das Klopfen kam von oben, aus dem Dachboden. Dreimal. Dann war es still."),
        ("luke_auf", "Mila kletterte hinauf und öffnete die Luke. Das Gespenst kam zitternd hinterher."),
        ("dachboden_truhe", "Es klopfte in der alten Truhe. Langsam ging der Deckel auf. Sie war leer."),
        ("schatten_weg", "Da klopfte es noch einmal. Direkt hinter ihnen. Und alle Kerzen gingen aus."),
        ("erzaehler_3", "Hättest du die Truhe geöffnet? Ja oder nein? Schreib es mir und folg mir für mehr!"),
    ))),
    Story("Der Mann mit dem Hut", "ER STEHT\nHINTER DIR!", ((
        ("schatten_naeher", "Siehst du diesen Schatten? Seit hundert Jahren wandert er durch unser Haus."),
        ("erzaehler_1", "Niemand hat je den Mann dazu gesehen. Es gibt nur den Schatten. Sonst nichts."),
        ("treppe_treffen", "Mila glaubte mir kein Wort. Ein Schatten ohne Mensch? Das gibt es nicht."),
        ("treppe_hoch", "Also suchten wir ihn zusammen. Stufe für Stufe. Zimmer für Zimmer."),
        ("erzaehler_2", "Dann bemerkte ich etwas an Milas eigenem Schatten. Teil zwei findest du auf meinem Profil."),
    ), (
        ("maedchen_schreck", "Milas Schatten trug plötzlich einen Hut. Sie selbst hatte gar keinen auf."),
        ("flur_schreck", "Ich wollte schreien, aber ich bekam keinen Ton heraus."),
        ("maedchen_mutig", "Mila blieb ganz ruhig. Du suchst nur jemanden, zu dem du gehörst, sagte sie."),
        ("schatten_weg", "Da löste sich der Schatten von ihr und war weg."),
        ("erzaehler_3", "Schau heute Abend mal auf deinen eigenen Schatten. Trägt er einen Hut? Folg mir für mehr!"),
    ))),
    Story("Die verbotene Truhe", "ÖFFNE SIE\nNIEMALS!", ((
        ("dachboden_suchen", "Auf unserem Dachboden steht eine Truhe ohne Schlüssel. Und nachts bewegt sie sich."),
        ("erzaehler_1", "Jeden Morgen steht sie ein Stück näher an der Luke. Ich habe es nachgemessen."),
        ("haus_licht", "In der letzten Nacht ging oben plötzlich das Licht an."),
        ("luke_horchen", "Mila und ich hörten, wie etwas Schweres über den Boden schabte."),
        ("erzaehler_2", "Dann war es still. Genau über uns. Teil zwei findest du auf meinem Profil."),
    ), (
        ("luke_auf", "Mila stieg nach oben. Die Truhe stand direkt neben der Luke."),
        ("dachboden_truhe", "Der Deckel ging auf, und warmes Licht kam heraus. Ganz unten lag ein Foto."),
        ("maedchen_schreck", "Auf dem Foto waren Mila und ich. Genau hier. Genau in diesem Moment."),
        ("schatten_naeher", "Und hinter uns stand jemand, den wir nicht gesehen hatten."),
        ("erzaehler_3", "Wer hat das Foto gemacht? Schreib mir deine Idee und folg mir für mehr!"),
    ))),
    Story("Das Zimmer, das es nicht gibt", "ZÄHL DIE\nTÜREN!", ((
        ("flur_schweben", "In diesem Flur gibt es sechs Türen. Ich wohne hier, ich muss es wissen."),
        ("flur_schreck", "Aber heute Nacht waren es sieben. Und die siebte ging langsam auf."),
        ("treppe_treffen", "Ich holte sofort Mila. Allein gehe ich da nicht rein, sagte ich."),
        ("maedchen_mutig", "Mila nahm ihre Taschenlampe und ging einfach hinein."),
        ("erzaehler_2", "Dann fiel die Tür hinter ihr zu. Und war weg. Teil zwei findest du auf meinem Profil."),
    ), (
        ("flur_schweben", "Ich suchte den ganzen Flur ab. Sechs Türen. Keine Mila."),
        ("bibliothek_geheim", "Dabei stand sie längst in der Bibliothek. Das siebte Zimmer hat einen zweiten Ausgang."),
        ("treppe_treffen", "Ich war nur eine Minute weg, sagte sie. Aber draußen wurde es schon wieder Nacht."),
        ("haus_licht", "Im siebten Zimmer vergeht die Zeit anders. Und manchmal brennt dort noch Licht."),
        ("erzaehler_3", "Würdest du hineingehen? Schreib es in die Kommentare und folg mir für mehr!"),
    ))),
    Story("Wer hat Angst vor wem?", "DAS GESPENST\nHAT ANGST!", ((
        ("erzaehler_1", "Ich bin ein Gespenst. Und ich habe schreckliche Angst. Vor Menschen."),
        ("tuer_auf", "Eines Nachts ging unten die Tür auf, und jemand stand im Haus."),
        ("flur_schreck", "Ich versteckte mich hinter meiner Lampe und hielt die Luft an."),
        ("treppe_treffen", "Es war ein Mädchen. Sie winkte mir und sagte: Da bist du ja endlich."),
        ("erzaehler_2", "Woher kannte sie mich? Teil zwei findest du auf meinem Profil."),
    ), (
        ("treppe_hoch", "Mila führte mich durch mein eigenes Haus. Sie kannte jeden Winkel."),
        ("bibliothek_geheim", "Sie öffnete sogar eine Geheimtür, von der ich nichts wusste."),
        ("dachboden_truhe", "Und in der Truhe lag ein gelber Regenmantel. Uralt. Genau wie ihrer."),
        ("maedchen_schreck", "Wie lange wohnst du schon hier? fragte ich. Mila überlegte sehr lange."),
        ("erzaehler_3", "Wer von uns beiden ist hier das Gespenst? Schreib es mir und folg mir für mehr!"),
    ))),
    Story("Der Brief aus der Zukunft", "DATUM:\nMORGEN!", ((
        ("dachboden_truhe", "In dieser alten Truhe fand Mila einen Brief. Das Papier war gelb und brüchig."),
        ("maedchen_schreck", "Aber das Datum darauf war von morgen. Mila bekam eine Gänsehaut."),
        ("erzaehler_1", "Im Brief standen nur drei Dinge. Erstens: Die Lichter gehen aus."),
        ("schatten_weg", "Im selben Moment ging eine Kerze nach der anderen aus."),
        ("erzaehler_2", "Zweitens: Er ist schon im Haus. Teil zwei findest du auf meinem Profil."),
    ), (
        ("schatten_naeher", "Da war er. Ein langer Schatten mit Hut, der immer größer wurde."),
        ("maedchen_mutig", "Mila schloss die Augen und erinnerte sich an den dritten Satz."),
        ("treppe_treffen", "Drittens: Habt keine Angst, er will nur seinen Brief zurück."),
        ("bibliothek_geheim", "Also steckte sie den Brief in ein rotes Buch. Und der Geheimgang ging auf."),
        ("erzaehler_3", "Was würdest du dir selbst aus der Zukunft schreiben? Sag es mir und folg mir für mehr!"),
    ))),
    Story("Das Versteckspiel", "ZÄHL\nBIS ZEHN!", ((
        ("treppe_treffen", "Mila und ich spielten Verstecken. In einem Haus mit vierzig Zimmern."),
        ("flur_schweben", "Ich zählte bis zehn und suchte sie. Im Flur. In der Küche. Überall."),
        ("luke_horchen", "Dann fand ich sie. Zu zweit hörten wir von oben jemanden zählen."),
        ("flur_schreck", "Sieben. Acht. Neun. Dabei spielte außer uns niemand mit."),
        ("erzaehler_2", "Dann sagte die Stimme: Zehn. Ich komme. Teil zwei findest du auf meinem Profil."),
    ), (
        ("bibliothek_geheim", "Mila kannte das beste Versteck. Ein Zug am roten Buch, und das Regal ging auf."),
        ("schatten_naeher", "Wir warteten im Dunkeln. Da kam der Schatten. Ganz langsam, Schritt für Schritt."),
        ("maedchen_schreck", "Mila hielt die Luft an. Dann hörte sie ein leises Flüstern."),
        ("schatten_weg", "Gefunden, sagte die Stimme. Jetzt seid ihr dran. Und alles wurde dunkel."),
        ("erzaehler_3", "Wir suchen ihn bis heute. Wo würdest du dich verstecken? Folg mir für mehr!"),
    ))),
    Story("Das Licht im obersten Fenster", "SCHAU\nNACH OBEN!", ((
        ("haus_licht", "Siehst du das Licht im obersten Fenster? Dort oben gibt es gar kein Zimmer."),
        ("tuer_auf", "Mila sah es von der Straße aus. Und als sie näher kam, ging die Tür auf."),
        ("treppe_hoch", "Wir stiegen zusammen die Treppe hinauf. Bis ganz nach oben."),
        ("luke_horchen", "Am Ende war nur noch diese Luke. Und dahinter hörten wir Musik."),
        ("erzaehler_2", "Ein Lied, das ich seit hundert Jahren nicht gehört hatte. Teil zwei findest du auf meinem Profil."),
    ), (
        ("luke_auf", "Mila öffnete die Luke, und die Musik wurde lauter."),
        ("dachboden_suchen", "Oben war niemand. Nur alte Möbel, Staub und dieses leise Lied."),
        ("dachboden_truhe", "In der Truhe lag eine Spieluhr. Darauf stand ein Name. Es war mein eigener."),
        ("erzaehler_1", "Da fiel mir alles wieder ein. Das Licht brennt jede Nacht, damit ich nach Hause finde."),
        ("erzaehler_3", "Hast du auch ein Lied, das dich an früher erinnert? Schreib es mir und folg mir für mehr!"),
    ))),
]


def _lines(block: str) -> tuple[Line, ...]:
    return tuple(tuple(x.split(": ", 1)) for x in block.strip().split("\n"))


def _order(old: list[Story]) -> list[Story]:
    """Number 6 to 8: a story of three parts for 2027-01-03. Since 2027-01-04 (number 9) a day has one story of
    five parts, or one of two and one of three."""
    five, three, more = ([Story(title, hook, tuple(map(_lines, parts))) for title, hook, *parts in x] for x in (FIVE, THREE, MORE))
    two, out = old[3:] + more, old[:3] + [three.pop(0)]
    for i, story in enumerate(three):
        if i % 2 == 0 and five:
            out.append(five.pop(0))
        out += [two.pop(0), story]
    return out + five + two


STORIES = _order(STORIES)
NUMBERS = [(story, part) for story in STORIES for part in range(1, len(story.parts) + 1)]


def by_number(n: int) -> tuple[Story, int]:
    """Story and part for a running number: all parts of a story, then the next story."""
    return NUMBERS[n % len(NUMBERS)]


def script(story: Story, part: int) -> str:
    return " ".join(text for _, text in story.parts[part - 1])


def caption(story: Story, part: int) -> str:
    last = part == len(story.parts)
    more = f"Teil {1 if last else part + 1} findest du auf meinem Profil 👻"
    more += "" if last else "\nWas glaubst du, wie es ausgeht? Schreib es mir!"
    return f"{story.title} – Teil {part}{f' von {len(story.parts)}' if len(story.parts) > 2 else ''}\n{more}\n#grusel #gruselgeschichte #geschichte #animation #fy"


def cuts(lines: tuple[Line, ...], words: list[Word], duration: float) -> list[tuple[str, float, float]]:
    """(scene, start, end): a scene starts just before the first word of its text."""
    counts = [len(text.split()) for _, text in lines]
    if sum(counts) == len(words):
        starts, n = [], 0
        for c in counts:
            starts.append(max(0.0, words[n].start - 0.12))
            n += c
    else:  # the voice split the words differently: divide the time by text length
        sizes = [len(text) for _, text in lines]
        starts = [duration * sum(sizes[:i]) / sum(sizes) for i in range(len(sizes))]
    starts[0] = 0.0
    ends = starts[1:] + [duration]
    return [(scene, a, b) for (scene, _), a, b in zip(lines, starts, ends)]


def speed(length: float) -> float:
    """Factor by which a scene is stretched when its text is longer than the clip."""
    return max(1.0, length / CLIP_LEN)


def sound(plan: list[tuple[str, float, float]], duration: float, out: str) -> None:
    """The clips' own noises, quiet, under the voice. The narrator clips stay silent."""
    cmd, graph, names = ["ffmpeg", "-y", "-loglevel", "error"], [], []
    for scene, a, b in plan:
        if scene.startswith("erzaehler"):
            continue
        i, length = len(names), min(b - a, CLIP_LEN)
        cmd += ["-i", os.path.join(DIR, scene + ".mp4")]
        graph.append(f"[{i}:a]atrim=0:{length:.3f},afade=t=in:d=0.1,"
                     f"afade=t=out:st={max(0.0, length - 0.3):.3f}:d=0.3,volume=0.3,"
                     f"adelay={int(a * 1000)}:all=1[a{i}]")
        names.append(f"[a{i}]")
    booms = out + ".boom.wav"  # a deep thud when a scary scene starts
    fx.sfx(duration, booms, [("thud", a) for scene, a, _ in plan if scene in SCARY or a == 0])
    cmd += ["-i", booms]
    names.append(f"[{len(names)}:a]")
    graph.append("".join(names) + f"amix=inputs={len(names)}:duration=longest:normalize=0,apad[a]")
    cmd += ["-filter_complex", ";".join(graph), "-map", "[a]", "-t", f"{duration:.2f}", "-ar", "44100", out]
    subprocess.run(cmd, check=True)
    os.remove(booms)


class Renderer:
    def __init__(self, story: Story, part: int, plan: list[tuple[str, float, float]], words: list[Word], dur: float):
        find_font_dir()
        self.story, self.part, self.plan, self.dur = story, part, list(plan), dur
        self.caps = chunks(words)
        self.cut = 0.0
        # every part but the last ends with a big pointer to the next one ("Teil zwei findest du auf meinem Profil.")
        self.pointer = words[-7].start if part < len(story.parts) and len(words) > 7 else None
        self.f_title, self.f_part, self.f_cap = font("Black", 62), font("Black", 54), font("Black", 88)
        self.proc: subprocess.Popen | None = None
        self.last: Image.Image | None = None

    def _scene(self, t: float) -> Image.Image:
        if self.plan and t >= self.plan[0][1]:
            self.close()
            scene, a, b = self.plan.pop(0)
            self.cut = a
            self.proc = subprocess.Popen(
                ["ffmpeg", "-loglevel", "fatal", "-i", os.path.join(DIR, scene + ".mp4"), "-vf",
                 f"setpts={speed(b - a):.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
                 f"crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        data = self.proc.stdout.read(W * H * 3)
        if len(data) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), data)
        since = t - self.cut
        k = min(0.08, 0.013 * since)  # slow push in, so the picture never stands still
        img = self.last.resize((W, H), Image.BILINEAR, box=(W * k / 2, H * k / 2, W * (1 - k / 2), H * (1 - k / 2)))
        if self.cut and since < 0.12:  # short flash on the cut
            img = Image.blend(img, Image.new("RGB", (W, H), (205, 215, 255)), 0.5 * (1 - since / 0.12))
        return img

    def close(self) -> None:
        if self.proc:
            self.proc.stdout.close()
            self.proc.kill()
            self.proc.wait()
            self.proc = None

    def frame(self, k: int) -> Image.Image:
        t = k / FPS
        img = self._scene(t)
        d = ImageDraw.Draw(img)
        y = 170
        for ln in wrap(d, self.story.title, self.f_title, W - 200)[:2]:
            d.text(((W - d.textlength(ln, font=self.f_title)) / 2, y), ln, font=self.f_title,
                   fill=WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
            y += 76
        label = f"TEIL {self.part}" + (f" VON {len(self.story.parts)}" if len(self.story.parts) > 2 else "")
        w = d.textlength(label, font=self.f_part)
        d.rounded_rectangle([(W - w) / 2 - 34, y + 14, (W + w) / 2 + 34, y + 92], radius=24, fill=ACCENT)
        d.text(((W - w) / 2, y + 20), label, font=self.f_part, fill=WHITE, stroke_width=5, stroke_fill=(0, 0, 0))
        if self.pointer and t >= self.pointer:
            self._pointer(d, t - self.pointer)
        elif t >= fx.HOOK_LEN or self.part > 1:
            self._captions(d, t)
        if self.part == 1:
            fx.hook(img, t, self.story.hook, 1400, ACCENT, font)
        return img

    def _pointer(self, d: ImageDraw.ImageDraw, since: float) -> None:
        size = int(108 * (1 + 0.5 * max(0.0, 1 - since / 0.2)))
        f, y = font("Black", size), 1340
        for ln, color in ((f"TEIL {self.part + 1}", GOLD), ("AUF MEINEM PROFIL", WHITE)):
            f = f if color == GOLD else font("Black", int(size * 0.72))
            d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=color, stroke_width=9, stroke_fill=(0, 0, 0))
            y += int(size * 1.1)

    def _captions(self, d: ImageDraw.ImageDraw, t: float) -> None:
        cur = None
        for k, c in enumerate(self.caps):
            end = self.caps[k + 1][0].start if k + 1 < len(self.caps) else c[-1].end + 0.6
            if c[0].start - 0.05 <= t < end:
                cur = c
                break
        if not cur:
            return
        active = max((i for i, w in enumerate(cur) if w.start <= t), default=-1)
        lines = wrap(d, " ".join(w.text.upper() for w in cur), self.f_cap, W - 160)
        y, i, space = 1400 - 50 * (len(lines) - 1), 0, d.textlength(" ", font=self.f_cap)
        for ln in lines:
            x = (W - d.textlength(ln, font=self.f_cap)) / 2
            for word in ln.split():
                d.text((x, y), word, font=self.f_cap, fill=GOLD if i == active else WHITE,
                       stroke_width=8, stroke_fill=(0, 0, 0))
                x += d.textlength(word, font=self.f_cap) + space
                i += 1
            y += 108


def make_video(story: Story, part: int, words: list[Word], audio: str, audio_len: float, out: str) -> None:
    dur = audio_len + 0.8
    plan = cuts(story.parts[part - 1], words, dur)
    noises = out + ".sfx.wav"
    sound(plan, dur, noises)
    r = Renderer(story, part, plan, words, dur)
    try:
        fx.encode(r.frame, int(dur * FPS), W, H, FPS, audio, noises, dur, out, "spuk.mp3")
    finally:
        r.close()
