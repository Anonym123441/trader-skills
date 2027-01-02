"""The stories of Ben and Tim. A line is (scene, its settings, spoken text).

All sums: money paid in at the end of every month, 7 % a year on average (interest every month); see
tests/test_toon.py, which works them out again.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import scenes as s
from .draw import card, cup, ticket, tv

CALC = "Das ist ein Rechenbeispiel mit sieben Prozent im Schnitt. Garantiert ist das nie."


@dataclass(frozen=True)
class Episode:
    title: str
    caption: str
    lines: tuple


def _tv(broken=False):
    return lambda c, x, y, k, rot: tv(c, x, y, k, rot, broken)


EPISODES = [
    Episode("Zwei Freunde, 100 Euro", "Ben oder Tim: Wer bist du? 🐷", (
        (s.start, {}, "Zwei Freunde. Derselbe Job. Dasselbe Gehalt."),
        (s.notes, {}, "Am Monatsende haben beide hundert Euro übrig."),
        (s.shop, {}, "Ben geht damit shoppen. Neue Schuhe, neues Handy, jeden Monat etwas anderes."),
        (s.feed, {}, "Tim füttert damit sein Sparschwein. Er legt das Geld an. Jeden Monat, ganz automatisch."),
        (s.laugh, {}, "Nach einem Jahr lacht Ben ihn aus: Dein Schwein ist ja winzig!"),
        (s.ten, {}, "Nach zehn Jahren sind schon rund siebzehntausend Euro drin."),
        (s.crash, dict(v0=17308), "Doch dann kommt der Crash. Ein Drittel ist plötzlich weg."),
        (s.panic, {}, "Hol dein Geld da raus, ruft Ben. Aber Tim füttert einfach weiter."),
        (s.heal, {}, "Und ganz langsam erholt sich das Schwein."),
        (s.cellar, {}, "Dreißig Jahre später. Bens Keller ist voll mit alten Handys."),
        (s.giant, {}, "Tim hat sechsunddreißigtausend Euro eingezahlt. Daraus wurden rund hundertzweiundzwanzigtausend."),
        (s.why, {}, "Nicht, weil er mehr verdient hat. Sondern weil er früh angefangen und nicht aufgegeben hat."),
        (s.calc, {}, CALC),
        (s.ask, {}, "Und wer bist du: Ben oder Tim? Schreib es mir!"),
    )),
    Episode("Der Kaffee", "Was kostet ein Kaffee am Tag in 20 Jahren? ☕", (
        (s.hold, dict(thing=cup, size=2.6, word="Kaffee", label="3,50 €", lword="Drei", talk="Ist", bub="IST DOCH NICHTS!"),
         "Ben holt sich jeden Morgen einen Kaffee zum Mitnehmen. Drei Euro fünfzig. Ist doch nichts, sagt er."),
        (s.hold, dict(who="tim", thing=cup, size=2.1, word="Kaffee", label="spart 3 € am Tag", lword="spart", top="#38bdf8", bot="#6366f1"),
         "Tim macht seinen Kaffee zu Hause, für fünfzig Cent. So spart er drei Euro am Tag."),
        (s.notes, dict(label="90 € im Monat"), "Drei Euro am Tag, das sind rund neunzig Euro im Monat."),
        (s.feed, dict(label="legt 90 € an"), "Und genau die legt Tim an. Monat für Monat."),
        (s.duo, dict(ben="laugh", tim="calm", br="point", speaks="ben", word="Wegen", bub="VOM KAFFEE?", after=("laugh", "sad")),
         "Ben lacht nur: Wegen einem Kaffee wirst du doch nicht reich!"),
        (s.grow, dict(v0=0, v1=15578, label="JAHR 10", mood="calm"), "Nach zehn Jahren sind schon über fünfzehntausend Euro im Schwein."),
        (s.cellar, dict(label="JAHR 20", thing=cup, age=.5), "Nach zwanzig Jahren hat Ben über siebentausend Becher getrunken."),
        (s.giant, dict(paid=21600, total=47000, age=.5), "Tim hat etwa zweiundzwanzigtausend Euro eingezahlt. Daraus wurden rund siebenundvierzigtausend."),
        (s.duo, dict(top="#0f766e", bot="#22c55e", ben="sad", tim="happy", word="Nein", after=("happy", "happy"), label="Nie wieder Kaffee?", tr="shrug"),
         "Heißt das, du sollst nie wieder Kaffee kaufen? Nein! Gönn dir, was dich wirklich glücklich macht."),
        (s.why, dict(first="", turn="Aber", chips=(("klein + jeden Tag = groß", "Beträge"),)),
         "Aber kleine Beträge sind auf Dauer viel größer, als man denkt."),
        (s.calc, dict(title="90 € im Monat · 20 Jahre · 7 %", years=20, top=48000,
                      lines=((lambda y: s.val(y) * .9, "#22c55e", ""), (lambda y: 1080 * y, "#60a5fa", "eingezahlt"))), CALC),
        (s.ask, dict(left="", right=""), "Wofür gibst du jeden Tag Geld aus, ohne es zu merken? Schreib es mir!"),
    )),
    Episode("Wer früh anfängt", "10 Jahre sparen schlägt 30 Jahre sparen? 🤯", (
        (s.duo, dict(ben="smug", tim="happy", speaks="ben", word="Dafür", bub="SPÄTER!", label="BEIDE SIND 20", bl="shrug"),
         "Tim fängt mit zwanzig an zu sparen. Ben sagt: Dafür ist später noch Zeit."),
        (s.feed, {}, "Tim legt jeden Monat hundert Euro an. Zehn Jahre lang."),
        (s.grow, dict(label="TIM IST 30"), "Mit dreißig hat er zwölftausend Euro eingezahlt. Und dann hört er auf. Komplett."),
        (s.feed, dict(who=s.BEN, label="100 € · 30 Jahre lang", word="hundert", s=.42), "Jetzt fängt Ben an. Auch hundert Euro im Monat. Und er zieht dreißig Jahre durch."),
        (s.duo, dict(top="#f59e0b", bot="#ef4444", ben="smug", tim="calm", speaks="ben", word="Ich", bub="ICH HOL DICH EIN!", br="point"),
         "Ben ist sich sicher: Ich hole dich locker ein!"),
        (s.grow, dict(v0=17308, v1=140000, s0=.7, s1=1.15, sleep=True, mood="smug", age=.5), "Tim zahlt in der Zeit keinen Cent mehr ein. Sein Schwein wächst trotzdem weiter."),
        (s.duo, dict(age=.9, label="BEIDE SIND 60", ben="happy", tim="happy", top="#7c3aed", bot="#db2777"), "Mit sechzig vergleichen die beiden. Wer hat mehr?"),
        (s.bars, dict(ben=122, tim=.1, bl="122.000 €", bw="rund", age=.9, mb="happy", mt="calm", title="Ben: 36.000 € eingezahlt"),
         "Ben hat sechsunddreißigtausend Euro eingezahlt. Er hat jetzt rund hundertzweiundzwanzigtausend."),
        (s.bars, dict(ben=122, tim=140, bl="122.000 €", tl="140.000 €", tw="rund", age=.9, mb="sad", mt="laugh", title="Tim: 12.000 € eingezahlt"),
         "Tim hat nur zwölftausend eingezahlt. Und er hat trotzdem rund hundertvierzigtausend!"),
        (s.why, dict(first="", turn="Tims", chips=(("10 Jahre mehr Zeit", "Zeit"), ("Zinsen auf Zinsen", "selbst"))),
         "Warum? Tims Geld hatte zehn Jahre mehr Zeit. Und Zinsen bringen selbst wieder Zinsen."),
        (s.calc, dict(title="7 % im Jahr, von 20 bis 60", years=40, top=145000,
                      lines=((lambda y: s.val(y) if y <= 10 else s.val(10) * (1 + .07 / 12) ** (12 * (y - 10)), "#3b82f6", "Tim"),
                             (lambda y: s.val(y - 10) if y > 10 else 0, "#ef4444", "Ben"))), CALC),
        (s.ask, dict(left="", right=""), "Mit wie viel Jahren hast du angefangen zu sparen? Schreib es mir!"),
    )),
    Episode("Der Fernseher auf Raten", "Nur 25 € im Monat? Rechne mal nach 📺", (
        (s.hold, dict(thing=_tv(), size=1.75, word="Fernseher", label="2.000 €", lword="Zweitausend", after="wow"),
         "Ben will einen riesigen Fernseher. Zweitausend Euro. Die hat er aber nicht."),
        (s.hold, dict(thing=card, size=2.6, word="Kauf", label="nur 25 € im Monat?", lword="Nur", top="#a855f7", bot="#ec4899"),
         "Kein Problem, sagt die Werbung. Kauf jetzt, zahl später! Nur fünfundzwanzig Euro im Monat."),
        (s.duo, dict(ben="laugh", tim="calm", speaks="tim", word="Und", bub="UND DIE ZINSEN?", tl="shrug", after=("wow", "calm")), "Ben freut sich. Tim fragt: Und wie hoch sind die Zinsen?"),
        (s.debt, dict(v0=2000, v1=1995, s0=.6, s1=.85, label="20 € davon sind Zinsen", word="zwanzig"), "Zwölf Prozent im Jahr. Von Bens ersten fünfundzwanzig Euro sind zwanzig nur Zinsen."),
        (s.debt, dict(v0=1995, v1=1937, s0=.85, s1=1.1, label="300 € bezahlt", word="dreihundert"), "Nach einem Jahr hat er dreihundert Euro bezahlt. Und seine Schulden? Fast gleich geblieben!"),
        (s.feed, dict(label="100 € im Monat", word="hundert"), "Tim will denselben Fernseher. Er legt hundert Euro im Monat zurück. Nach zwanzig Monaten bezahlt er ihn auf einmal."),
        (s.hold, dict(thing=_tv(True), size=1.75, word="kaputt", label="JAHR 8", mood="happy", after="scared", top="#475569", bot="#1e293b", age=.3),
         "Nach acht Jahren geht Bens Fernseher kaputt. Aber die Raten laufen weiter."),
        (s.bars, dict(ben=4000, tim=2000, bl="4.000 €", tl="2.000 €", bw="viertausend", tw="Tim", mb="sad", mt="laugh", age=.4, title="derselbe Fernseher"),
         "Erst nach über dreizehn Jahren ist Ben fertig. Er hat rund viertausend Euro bezahlt. Tim nur zweitausend."),
        (s.why, dict(first="", turn="Nur", chips=(("Schulden wachsen auch", "Schulden"),)), "Schulden wachsen genauso wie Erspartes. Nur leider in die falsche Richtung."),
        (s.calc, dict(title="2.000 € · 12 % Zinsen · 25 € im Monat", years=13.5, top=4200, note="Rechenbeispiel. Zinsen sind je nach Angebot anders.", note2="Keine Finanzberatung.",
                      lines=((lambda y: 300 * y, "#ef4444", "bezahlt"), (lambda y: max(0, 2000 * 1.01 ** (12 * y) - 25 * (1.01 ** (12 * y) - 1) / .01), "#a855f7", "Schulden"))),
         "Das ist ein Rechenbeispiel. Schau vor jeder Ratenzahlung auf die Zinsen."),
        (s.ask, dict(left="JA", right="NEIN", lw="Ja", rw="Nein"), "Hast du schon mal etwas auf Raten gekauft? Schreib Ja oder Nein!"),
    )),
    Episode("Lotto", "30 Jahre Lotto oder 30 Jahre anlegen? 🎰", (
        (s.hold, dict(thing=ticket, size=2.7, word="Lotto", label="40 € im Monat", lword="vierzig", talk="Irgendwann", bub="JACKPOT!"),
         "Ben spielt jede Woche Lotto. Ungefähr vierzig Euro im Monat. Irgendwann knacke ich den Jackpot, sagt er!"),
        (s.duo, dict(top="#1e1b4b", bot="#7c3aed", ben="happy", tim="calm", word="eins", label="1 zu 140 Millionen", after=("wow", "calm")), "Die Chance auf den Jackpot? Ungefähr eins zu hundertvierzig Millionen."),
        (s.feed, dict(label="legt 40 € an"), "Tim nimmt auch vierzig Euro im Monat. Aber er legt sie an."),
        (s.hold, dict(thing=ticket, size=2.2, word="neue", label="+ 12 € gewonnen", lword="gewinnt", top="#22c55e", bot="#0d9488", mood="laugh"),
         "Ab und zu gewinnt Ben ein paar Euro. Die steckt er sofort in neue Scheine."),
        (s.duo, dict(ben="laugh", tim="calm", speaks="ben", word="Dein", bub="WIE LANGWEILIG!", br="point", top="#f59e0b", bot="#ef4444"), "Und er lacht über Tim: Dein Sparschwein ist ja so langweilig!"),
        (s.crash, dict(), "Dann kommt auch noch ein Crash. Tims Geld verliert ein Drittel. Tim schluckt, aber er bleibt dabei."),
        (s.cellar, dict(thing=ticket), "Dreißig Jahre später. Ben hat über vierzehntausend Euro für Lotto ausgegeben. Übrig sind nur die Scheine."),
        (s.giant, dict(paid=14400, total=49000, word="eingezahlt"), "Tim hat genauso viel eingezahlt. Daraus wurden rund neunundvierzigtausend."),
        (s.why, dict(first="kein Glück", turn="Geduld", chips=(("Geduld", "Geduld"),)), "Tim hatte kein Glück. Er hatte einfach nur Geduld."),
        (s.calc, dict(title="40 € im Monat · 30 Jahre · 7 %", top=50000, note2="Kurse schwanken. Glücksspiel kann süchtig machen.",
                      lines=((lambda y: s.val(y) * .4, "#22c55e", ""), (lambda y: 480 * y, "#60a5fa", "eingezahlt"))), CALC),
        (s.ask, dict(left="JA", right="NEIN", lw="Ja", rw="Nein"), "Spielst du Lotto? Schreib Ja oder Nein!"),
    )),
    Episode("Geld unter der Matratze", "Wer stiehlt Bens Geld? 🛏️", (
        (s.mattress, dict(label="10.000 €", word="zehntausend"), "Ben traut keiner Bank. Er steckt zehntausend Euro unter seine Matratze."),
        (s.mattress, dict(talk="Da", bub="TOTAL SICHER!"), "Da ist es sicher, sagt er. Da geht kein einziger Euro verloren."),
        (s.feed, dict(label="legt 10.000 € an", s=.7), "Tim legt seine zehntausend Euro an. Breit gestreut. Und dann lässt er sie in Ruhe."),
        (s.prices, {}, "Doch jedes Jahr wird alles ein kleines bisschen teurer. Nur zwei Prozent. Das merkt man kaum."),
        (s.crash, dict(word="fallen"), "Zwischendurch fallen die Kurse. Tim wird nervös, aber er verkauft nicht."),
        (s.mattress, dict(label="JAHR 20", word="zwanzig", age=.6, mood="happy", shrink=True), "Nach zwanzig Jahren holt Ben sein Geld heraus. Es sind immer noch zehntausend Euro."),
        (s.hold, dict(thing=s.note_big, size=2., word="nur", label="wert wie 6.700 €", lword="sechstausendsiebenhundert", mood="happy", after="sad", top="#475569", bot="#1e293b", age=.6),
         "Aber er bekommt dafür nur noch so viel wie früher für rund sechstausendsiebenhundert."),
        (s.duo, dict(ben="scared", tim="calm", age=.6, label="Ein Drittel ist weg!", top="#7f1d1d", bot="#ea580c", word="niemand"), "Ein Drittel ist weg. Und niemand hat es gestohlen. Das nennt man Inflation."),
        (s.giant, dict(paid=10000, total=39000, word="zehntausend", age=.6), "Tims zehntausend Euro haben gearbeitet. Daraus wurden rund neununddreißigtausend. Auch die sind weniger wert, aber es bleibt ein dickes Plus."),
        (s.why, dict(first="", turn="Aber", chips=(("Notgroschen: ja!", "Notgroschen"), ("alles liegen lassen: nein", "herumliegt"))), "Einen Notgroschen solltest du immer haben. Aber Geld, das nur herumliegt, wird jedes Jahr weniger wert."),
        (s.calc, dict(title="10.000 € · 20 Jahre", years=20, top=40000, note="Rechenbeispiel: 7 % Rendite, 2 % Inflation, ohne Steuern.",
                      lines=((lambda y: 10000 * 1.07 ** y, "#22c55e", "angelegt"), (lambda y: 10000 / 1.02 ** y, "#ef4444", "Matratze"))), CALC),
        (s.ask, dict(left="", right=""), "Und wo liegt dein Geld: auf dem Konto, unter der Matratze oder angelegt? Schreib es mir!"),
    )),
]
