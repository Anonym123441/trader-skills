"""Real prices as a cartoon: Tim put 100 euros into something, Ben did not (finance.Story -> episode)."""
import math
from bisect import bisect_right

from .. import finance
from .draw import *  # noqa: F403
from .fox import icon
from .scenes import ARM, BEN, G, TIM, bubble, chip, note, person, rays, sky

ICONS = {"apple": "red-apple", "nvidia": "video-game", "tesla": "automobile", "amazon": "package", "microsoft": "laptop", "netflix": "clapper-board", "google": "magnifying-glass-tilted-left",
         "meta": "thumbs-up", "cocacola": "cup-with-straw", "mcdonalds": "hamburger", "nike": "running-shoe", "bitcoin": "coin", "gold": "1st-place-medal", "adidas": "running-shoe", "sap": "briefcase"}


def eur(x):
    return f'{x:,.0f}'.replace(',', '.') if x >= 10 else finance.euro(x)


def hook(c, t, d, w, pic, year, name):
    """when it began: the thing falls from the sky, Tim has a note, Ben wonders"""
    sky(c, '#4f46e5', '#db2777'); rays(c, t, W/2, 760, '#ffffff', .12); c.drawRect(skia.Rect(0, 1230, W, H), P('#0f172a', .45))
    z = ease((t-.1)/.4); icon(c, pic, 540, lerp(-300, 560, z)-abs(math.sin(t*3.2))*30*(z == 1), 430, math.sin(t*2)*7)
    hb = person(c, BEN, 215, G+30, .92, t, L=ARM['hip'], R=ARM['down'], mood='calm', look=.7); ht = person(c, TIM, 865, G+30, .92, t+.6, L=(62, 100+8*math.sin(t*5)), R=(14, 10), mood='happy', look=-.7, talk=t < d-.3)
    note(c, ht[0][0], ht[0][1]-30, math.sin(t*5)*8, 1.1); chip(c, str(year), t-.5, 250, '#111827', size=110)
def choice(c, t, d, w, pic, name):
    """Tim puts the note into the thing, Ben carries a shopping bag"""
    sky(c, '#fb923c', '#f43f5e'); rays(c, t, W/2, 800, '#ffffff', .12); c.drawRect(skia.Rect(0, 1230, W, H), P('#0f172a', .45)); b = w('Ben', .5); on = t > b
    k = ease((t-.25)/.35); icon(c, pic, 590, 640, 330*(1+.1*max(0, 1-abs(t-1.15)/.25)), math.sin(t*2)*6)
    h = person(c, TIM, 820, G+20, 1., t, L=(lerp(14, 105, k), lerp(10, 140, k)), R=(14, 10), mood='laugh' if 1. < t < b else 'happy', look=-.5)[0]
    q = clamp((t-.55)/.5); q < 1 and note(c, lerp(h[0], 590, q), lerp(h[1]-20, 640, ease(q)), q*200, 1.1-.8*q)
    hb = person(c, BEN, lerp(-260, 250, ease((t-b+.3)/.5)), G+20, 1., t, L=(28, 14), R=(28, 14), mood='laugh', look=.5, walk=0 if t > b+.3 else t*9)
    for i, h in enumerate(hb): bag(c, h[0], h[1]+10, ('#8b5cf6', '#10b981')[i], 1.1, math.sin(t*4+i)*6)
    chip(c, '100 €' if not on else 'gleich ausgegeben', t-(1.15 if not on else b), 330, '#15803d' if not on else '#b91c1c')


def _find(path):
    """index of the deepest fall: (peak, low)"""
    peak, best, where = 0, 0., (0, 0)
    for i, (_, v) in enumerate(path):
        if v > path[peak][1]: peak = i
        fall = 1-v/path[peak][1]
        if fall > best: best, where = fall, (peak, i)
    return where


def chart(c, t, d, w, path, pic, until, since=0, kind='grow', word='', say=''):
    """the real line, drawn up to index `until`; the friends stand in front of it"""
    bad = kind == 'crash'; a = w(word, .35) if word else 0.; z = ease((t-.1)/max(.6, d*.62)); m = lerp(since, until, z); i = int(m); f = m-i
    vals = [v for _, v in path]; v = vals[i] if i+1 >= len(vals) else lerp(vals[i], vals[i+1], f); seen = vals[:i+1]+[v]
    hot = bad and z > .55; sh = math.sin(t*60)*10*(hot and z < 1)
    sky(c, *(('#1f2937', '#7f1d1d') if bad else ('#0f172a', '#14532d') if vals[-1] >= 100 else ('#0f172a', '#4c1d1d'))); c.drawRect(skia.Rect(0, 1230, W, H), P('#020617', .55))
    c.save(); c.translate(sh, 0); rr(c, 60, 420, 1020, 1010, 34, P('#ffffff', .08)); top = max(seen+[130])*1.12; x0, x1, y0, y1 = 100, 960, 470, 960
    for g in range(4): c.drawLine(x0, y0+g*(y1-y0)/3, x1, y0+g*(y1-y0)/3, P('#ffffff', .12, 3))
    px = lambda j: lerp(x0, x1, j/max(1, m)); py = lambda u: y1-(y1-y0)*u/top; pts = [(px(j), py(u)) for j, u in enumerate(seen[:-1])]+[(px(m), py(v))]
    colr = '#ef4444' if bad and z > .05 and v < max(seen)*.9 or v < 100 else '#22c55e'
    if len(pts) > 1: poly(c, [(x0, y1), *pts, (pts[-1][0], y1)], P(colr, .25)); poly(c, pts, P(colr, 1, 11), False)
    c.drawLine(x0, py(100), x1, py(100), P('#ffffff', .55, 4)); text(c, '100 €', x0+8, py(100)-14, 34, '#ffffff', w='Bold', align=0)
    icon(c, pic, min(950, pts[-1][0]), pts[-1][1], 130, math.sin(t*6)*8); c.restore()
    text(c, str(path[i][0].year), W/2, 400, 50, '#cbd5e1', w='Bold'); rr(c, 200, 180, 880, 340, 44, P('#ffffff')); text(c, eur(v)+' €', W/2, 302, 116, '#dc2626' if colr == '#ef4444' else '#15803d')
    end = z > .97 and until == len(vals)-1; win = vals[-1] >= 100
    if bad: mb, mt, L, R = 'scared', 'calm', (105+math.sin(t*16)*14, 150), (105-math.sin(t*16)*14, 150)
    elif win: mb, mt, L, R = ('wow' if z > .4 else 'calm'), ('laugh' if end else 'happy'), ARM['down'], ARM['down']
    else: mb, mt, L, R = ('laugh' if end else 'calm'), ('sad' if z > .4 else 'calm'), ARM['hip'], ARM['hip']
    tu = ARM['up'] if end and win and not bad else ARM['hip']
    person(c, BEN, 245, G+90, .62, t, L=L, R=R, mood=mb, look=.6, talk=bool(say) and t > a); person(c, TIM, 835, G+90, .62, t+.5, L=tu, R=tu, mood=mt, look=-.4)
    if say and t > a: bubble(c, 300, 720, say, t-a, 76)
    if not bad and win:
        for j in range(18 if end else 0): q = (t*.7+j*.137) % 1; coin(c, (j*211) % W, -60+q*1400, 18+j % 3*8, t*6+j)
def truth(c, t, d, w, chips=()):
    """calm end: nobody knew it"""
    sky(c, '#312e81', '#0f766e'); rays(c, t, W/2, 900, '#ffffff', .07); c.drawRect(skia.Rect(0, 1230, W, H), P('#042f2e', .7))
    person(c, BEN, 290, G, 1., t, L=ARM['shrug'], R=ARM['shrug'], mood='calm', look=.4); person(c, TIM, 790, G, 1., t+.6, L=ARM['shrug'], R=ARM['shrug'], mood='calm', look=-.4, talk=t < d-.3)
    for i, (s, x) in enumerate(chips): chip(c, s, t-w(x, .2+.4*i), 230+140*i, '#111827', size=54)


def lines(s):
    """(scene, settings, text) for the development of one finance.Story"""
    from . import scenes
    a, year = s.asset, s.start.year; pic = ICONS.get(a.tag, 'chart-increasing'); path, n = s.path, len(s.path); peak, low = _find(path)
    out = [(hook, dict(pic=pic, year=year, name=a.short), f"Stell dir vor, du hättest hundert Euro in {a.name} gesteckt. Und zwar schon im Jahr {year}!"),
           (choice, dict(pic=pic, name=a.short), "Tim steckt seine hundert Euro hinein und fasst sie nicht mehr an. Ben gibt sein Geld lieber sofort aus.")]
    fall, since = round(s.max_drawdown*100), 0
    if fall >= 25:
        out.append((chart, dict(path=path, pic=pic, until=low, since=min(peak, max(0, low-1)), kind='crash', word='Raus', say='RAUS DA!'),
                    f"Zwischendurch geht es steil bergab: {fall} Prozent weniger als am Höhepunkt. Raus da, ruft Ben. Aber Tim macht gar nichts."))
        since = low if low < n-2 else 0
    else: out.append((chart, dict(path=path, pic=pic, until=n//2, kind='half'), "Mal geht es hoch, mal geht es runter. Ben schaut nur zu. Und Tim wartet einfach ab."))
    if s.value >= 100:
        more = f"Das ist das {finance.mult_text(s.multiple)}-Fache!" if s.multiple >= 2 else f"Ein Plus von {round(s.value-100)} Prozent."
        out.append((chart, dict(path=path, pic=pic, until=n-1, since=since), f"Und heute? Aus hundert Euro wären {eur(s.value)} Euro geworden. {more}"))
        out.append((truth, dict(chips=(('vorher wusste das keiner', 'vorher'), ('keine Anlageberatung', 'Keine'))), "Klar ist aber auch: Das konnte vorher niemand wissen. Es hätte genauso schiefgehen können. Keine Anlageberatung."))
    else:
        out.append((chart, dict(path=path, pic=pic, until=n-1, since=since), f"Und heute? Von den hundert Euro wären nur noch {eur(s.value)} Euro übrig. Ein Minus von {round(100-s.value)} Prozent."))
        out.append((truth, dict(chips=(('nicht alles auf eine Karte', 'Karte'), ('keine Anlageberatung', 'Keine'))), "Darum setzt man besser nie alles auf eine einzige Karte. Keine Anlageberatung."))
    out.append((scenes.ask, {}, "Hättest du es gemacht wie Ben oder wie Tim? Schreib es mir und folg mir für mehr!"))
    return out
