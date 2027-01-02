"""The drawn fox and his scenes: pictures pop up at the moment their word is spoken. Any fact works without extra drawing."""
import json
import math
import os
import re
from functools import lru_cache

import skia

from . import words as W_
from .draw import *  # noqa: F403
from .scenes import ARM, G, chip, pave, rays, room, sky

ORANGE, DARK, CREAM, SOCK, BLUE = '#f97316', '#c2410c', '#fff1dc', '#5b2a14', '#2563eb'


@lru_cache(None)
def _icons():
    with open(os.path.join(os.path.dirname(__file__), 'icons.json'), encoding='utf-8') as f:
        return json.load(f)


@lru_cache(None)
def _image(name):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="640" height="640" viewBox="0 0 32 32">{_icons()[name]}</svg>'
    dom, s = skia.SVGDOM.MakeFromStream(skia.MemoryStream.MakeCopy(svg.encode())), skia.Surface(640, 640)
    dom.setContainerSize(skia.Size(640, 640))
    dom.render(s.getCanvas())
    return s.makeImageSnapshot().withDefaultMipmaps()


SMOOTH = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def icon(c, name, x, y, size, rot=0., sx=1., sy=1., a=1.):
    """centre at (x, y), with a white edge like a sticker so that it stands out everywhere"""
    if size < 2: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(size/640*sx, size/640*sy)
    c.drawImage(_edge(name), -360, -360, SMOOTH, skia.Paint(AntiAlias=True, Alphaf=a))
    c.restore()


@lru_cache(None)
def _edge(name):
    """the picture with its white edge, drawn once"""
    s = skia.Surface(720, 720); cv = s.getCanvas()
    white = skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(skia.ColorWHITE, skia.BlendMode.kSrcIn))
    cv.drawImage(_image(name), 40, 40, SMOOTH, skia.Paint(ImageFilter=skia.ImageFilters.Dilate(13, 13, white)))
    cv.drawImage(_image(name), 40, 40, SMOOTH)
    return s.makeImageSnapshot().withDefaultMipmaps()


def fox(c, x, y, s=1., t=0., L=(14, 10), R=(14, 10), mood='happy', look=0., walk=0., talk=False, lean=0.):
    """feet at (x, y), about 760 high; arms like draw.person. returns the hands"""
    c.save(); c.translate(x, y); c.scale(s, s); oval(c, 0, 6, 165, 20, P('#000000', .18))
    # tail
    w = math.sin(t*3.2)*9
    c.save(); c.translate(-60, -120); c.rotate(w)
    curve(c, [(20, 30), (-150, 70), (-215, -60), (-250, -170), (-190, -235), (-150, -120), (30, -60)], P(ORANGE), True)
    curve(c, [(-226, -95), (-252, -180), (-190, -235), (-178, -160), (-152, -122), (-185, -140), (-226, -95)], P(CREAM), True); c.restore()
    sw = math.sin(walk)*30 if walk else 0
    for sd in (-1, 1):
        fx = sd*50+sw*sd; lift = max(0, math.cos(walk+(0 if sd > 0 else math.pi)))*26 if walk else 0
        poly(c, [(sd*44, -190), (sd*48+sw*sd*.4, -100), (fx, -34-lift)], P(ORANGE, 1, 66), False); poly(c, [(lerp(sd*48+sw*sd*.4, fx, .55), -66-lift*.5), (fx, -30-lift)], P(SOCK, 1, 66), False)
        rr(c, fx-46+look*12, -46-lift, fx+46+look*12, 2-lift, 24, P(SOCK))
    c.translate(0, math.sin(t*2.6)*4-(abs(math.cos(walk))*12 if walk else 0)); c.rotate(lean, 0, -200)
    q = skia.Path(); q.moveTo(-88, -165); q.cubicTo(-122, -260, -100, -420, -62, -440); q.lineTo(62, -440); q.cubicTo(100, -420, 122, -260, 88, -165); q.quadTo(0, -130, -88, -165); q.close(); c.drawPath(q, P(ORANGE))
    oval(c, 0, -285, 62, 118, P(CREAM))
    hl = limb(c, -78, -395, *L, 108, 98, 50, ORANGE, SOCK, 32, -1); hr = limb(c, 78, -395, *R, 108, 98, 50, ORANGE, SOCK, 32, 1)
    # head
    c.save(); c.translate(look*8, 0); c.rotate(math.sin(t*1.7)*2+look*3, 0, -450); hy = -585; o = look*18
    for sd in (-1, 1):
        tw = math.sin(t*2.3+sd)*3
        c.save(); c.rotate(tw*sd, sd*90, hy-60)
        curve(c, [(sd*40, hy-95), (sd*95, hy-240), (sd*152, hy-262), (sd*180, hy-120), (sd*138, hy-10)], P(DARK), True)
        curve(c, [(sd*62, hy-88), (sd*100, hy-200), (sd*142, hy-226), (sd*158, hy-120), (sd*128, hy-30)], P('#fcd9b6'), True); c.restore()
    q = skia.Path(); q.moveTo(0, hy-128); q.cubicTo(110, hy-128, 150, hy-60, 196, hy+48); q.cubicTo(150, hy+62, 110, hy+128, 0, hy+132); q.cubicTo(-110, hy+128, -150, hy+62, -196, hy+48); q.cubicTo(-150, hy-60, -110, hy-128, 0, hy-128); q.close(); c.drawPath(q, P(ORANGE))
    c.save(); c.clipPath(q, True)
    for sd in (-1, 1): oval(c, sd*128+o*.4, hy+88, 122, 76, P(CREAM))
    oval(c, o, hy+92, 92, 62, P(CREAM)); c.restore()
    curve(c, [(-24, hy-122), (-22, hy-160), (2, hy-172), (4, hy-150), (30, hy-156), (20, hy-136), (28, hy-122)], P(ORANGE), True)
    blink = (t % 3.3) > 3.17
    for sd in (-1, 1):
        ex = sd*58+o
        if blink or mood == 'laugh': curve(c, [(ex-26, hy+8), (ex, hy-22), (ex+26, hy+8)], P(INK, 1, 10))
        else:
            r = 34 if mood in ('wow', 'scared') else 29
            oval(c, ex, hy-6, r, r+5, P('#ffffff')); oval(c, ex+look*9, hy-4, r*.62, r*.68, P('#92400e')); oval(c, ex+look*9, hy-4, r*.4, r*.44, P(INK)); oval(c, ex+look*9+7, hy-13, 6, 6, P('#ffffff'))
        up = hy-62-(14 if mood in ('wow', 'scared') else 0); tilt = {'sad': -12, 'scared': -12, 'think': 10*sd}.get(mood, 0)
        c.drawLine(ex-sd*24, up+tilt, ex+sd*26, up+(4 if tilt else 2), P(SOCK, 1, 11))
        c.drawCircle(ex, hy-4, 45, P('#d4a017', 1, 7))
    c.drawLine(-13+o, hy-8, 13+o, hy-8, P('#d4a017', 1, 7))
    oval(c, o*1.5, hy+44, 25, 18, P(INK)); oval(c, o*1.5-7, hy+38, 7, 4, P('#ffffff', .5))
    my, op = hy+80, abs(math.sin(t*13))*.7+.3 if talk else 0
    if talk or mood in ('laugh', 'wow'):
        h = 8+28*op if talk else (34 if mood == 'laugh' else 26); ww = 24 if mood == 'wow' and not talk else 38
        q = skia.Path(); q.moveTo(-ww+o, my-6); q.quadTo(o, my+3, ww+o, my-6); q.quadTo(ww-4+o, my+h, o, my+h); q.quadTo(-ww+4+o, my+h, -ww+o, my-6); q.close()
        c.save(); c.clipPath(q, True); c.drawPaint(P('#7f1d1d')); oval(c, o, my+h+3, 24, 15, P('#f87171')); c.restore()
    elif mood in ('sad', 'scared'): curve(c, [(-26+o, my+20), (o, my-8), (26+o, my+20)], P(INK, 1, 9))
    elif mood == 'think': curve(c, [(-20+o, my+8), (4+o, my+2), (26+o, my+10)], P(INK, 1, 9))
    else: curve(c, [(-36+o, my-4), (-18+o, my+20), (o, my), (18+o, my+20), (36+o, my-4)], P(INK, 1, 9))
    c.restore()
    # scarf in front of the chin
    rr(c, -98, -470, 98, -412, 28, P(BLUE)); curve(c, [(-98, -446), (0, -412), (98, -446)], P('#1d4ed8', 1, 8))
    c.save(); c.rotate(math.sin(t*2.6)*4, -52, -430); rr(c, -82, -432, -26, -285, 12, P('#1d4ed8')); c.drawLine(-80, -312, -28, -312, P('#fbbf24', 1, 7)); c.restore(); oval(c, -54, -436, 17, 17, P('#fbbf24'))
    c.restore()
    k, out = math.radians(lean), []
    for hx, hy2 in (hl, hr):
        dy = hy2+200; out.append((x+s*(hx*math.cos(k)-dy*math.sin(k)), y+s*(hx*math.sin(k)+dy*math.cos(k)-200)))
    return out


# backgrounds ------------------------------------------------------------------------------------------------------
def meadow(c, t, n=0):
    sky(c, *(('#7cc8f5', '#e7f8ff'), ('#fdba74', '#fef3c7'), ('#a5b4fc', '#fce7f3'))[n % 3], 1230); oval(c, 880, 330, 88, 88, P('#fde047', .95))
    for k in range(3): x = (t*20+k*430) % 1400-160; oval(c, x, 480+k*95, 105, 32, P('#ffffff', .9)); oval(c, x+35, 455+k*95, 58, 42, P('#ffffff', .9))
    curve(c, [(-50, 1260), (230, 930), (620, 1260)], P('#86d19a')); curve(c, [(430, 1260), (850, 870), (1250, 1260)], P('#6cc084')); c.drawRect(skia.Rect(0, 1215, W, H), P('#4caf62'))
    for i in range(16): x = (i*173) % W; y = 1290+(i*97) % 560; k = math.sin(t*2+i)*5; poly(c, [(x-10, y), (x-4+k, y-34), (x+2, y)], P('#3d9350')); poly(c, [(x, y), (x+10+k, y-26), (x+14, y)], P('#3d9350'))
def sea(c, t, n=0):
    sky(c, '#22b8e6', '#0b3a75')
    for i in range(5): x = 120+i*230+math.sin(t*.5+i)*40; poly(c, [(x, 0), (x+90, 0), (x-60, 1250), (x-260, 1250)], P('#ffffff', .06))
    c.drawRect(skia.Rect(0, 1250, W, H), P('#e8c98a')); curve(c, [(-20, 1262), (260, 1170), (560, 1262)], P('#e8c98a')); curve(c, [(500, 1262), (840, 1190), (1120, 1262)], P('#e8c98a'))
    for i in range(14): q = (t*.16*(1+i % 3*.3)+i*.137) % 1; r = 9+i % 4*5; c.drawCircle((i*211) % W+math.sin(t*2+i)*14, 1900-q*2000, r, P('#ffffff', .5, 4))
    for x, k in ((70, 1.), (1000, 1.25), (930, .8)):
        for j in range(3): b = math.sin(t*1.6+j+x)*26; curve(c, [(x+j*26-26, 1300), (x+j*26-26+b, 1300-110*k), (x+j*26-26-b, 1300-(220+j*40)*k)], P('#1f9d6b', 1, 20))
def space(c, t, n=0):
    sky(c, *(('#0b1030', '#3b1f78'), ('#071a33', '#14527a'), ('#1a0b2e', '#7a1f5c'))[n % 3])
    for i in range(70): x, y = (i*397) % W, (i*631) % 1300; c.drawCircle(x, y, 2+i % 3*1.6, P('#ffffff', .35+.6*abs(math.sin(t*1.4+i))))
    oval(c, W/2, 1760, 900, 540, P('#4b4f78')); oval(c, 240, 1400, 90, 24, P('#3c406a')); oval(c, 830, 1480, 130, 32, P('#3c406a')); oval(c, 520, 1640, 170, 40, P('#3c406a'))
def museum(c, t, n=0):
    wall = ('#e7c89a', '#d9b38c', '#cbbf9b')[n % 3]; c.drawRect(skia.Rect(0, 0, W, 1230), P(wall))
    for x in (20, 890): rr(c, x, 260, x+170, 1230, 6, P('#f7ead2')); rr(c, x-22, 220, x+192, 285, 10, P('#fdf6e6')); rr(c, x-22, 1180, x+192, 1236, 10, P('#fdf6e6')); [c.drawLine(x+35+j*50, 300, x+35+j*50, 1170, P('#e0cda8', 1, 10)) for j in range(3)]
    c.drawRect(skia.Rect(0, 1230, W, H), P('#a9764a')); [c.drawLine(-200+i*260, H, 140+i*135, 1232, P('#94653d', 1, 6)) for i in range(7)]
def lab(c, t, n=0):
    a = (('#dbeafe', '#64748b'), ('#dcfce7', '#5b7a6a'), ('#fae8ff', '#77658a'))[n % 3]; room(c, *a, t=t)
def stage(c, t, n=0):
    a = (('#6366f1', '#0ea5e9'), ('#f97316', '#f43f5e'), ('#10b981', '#0e7490'), ('#8b5cf6', '#ec4899'))[n % 4]; sky(c, *a); rays(c, t, W/2, 820, '#ffffff', .11); c.drawRect(skia.Rect(0, 1230, W, H), P('#0f172a', .4))
def street(c, t, n=0):
    from .scenes import street as s
    s(c, t)
    for i, (x, h, k) in enumerate(((-30, 560, '#f8b4a6'), (190, 690, '#a7c7e7'), (420, 500, '#f6d186'), (640, 640, '#b5d8b0'), (870, 540, '#d8b4e2'))):
        c.drawRect(skia.Rect(x, 1232-h, x+214, 1232), P(k)); poly(c, [(x-12, 1232-h), (x+107, 1232-h-120), (x+226, 1232-h)], P('#9a4a3c'))
        for r in range(int((h-130)//130)): [rr(c, x+32+j*88, 1262-h+r*130, x+94+j*88, 1342-h+r*130, 6, P('#fff7d6')) for j in range(2)]
    pave(c)


PLACE = {'tiere': meadow, 'natur': meadow, 'weltall': space, 'geschichte': museum, 'deutschland': street, 'technik': lab, 'körper': lab}
WET = re.compile(r'\b(Meer|Ozean|Fisch|Hai|Wal\b|Wale|\w*wal\b|Krebs |Qualle|Oktopus|Krake|Seestern|Seepferd|Delfin|Pistolenkrebs|Clownfisch|Goldfisch|tauchen|Meeresgrund)')


def place(fact):
    return sea if fact.tag in ('tiere', 'natur') and WET.search(fact.text) else PLACE.get(fact.tag, stage)


# scenes: pics = [(picture, second)], figs = [(text, second)] --------------------------------------------------------
def _big(c, name, x, y, size, t, n):
    """the main picture, always in motion"""
    z = back(t/.45)
    if n % 4 == 0: icon(c, name, x, y-abs(math.sin(t*3.4))*46, size*z, math.sin(t*3.4)*4, 1+.05*max(0, math.cos(t*6.8)), 1-.05*max(0, math.cos(t*6.8)))  # hops
    elif n % 4 == 1: icon(c, name, x+math.sin(t*1.5)*42, y+math.sin(t*2.9)*18, size*z, math.sin(t*1.5)*9)  # sways
    elif n % 4 == 2: k = 1+.05*math.sin(t*5); icon(c, name, x, y, size*z*k, math.sin(t*2)*6)  # breathes
    else: icon(c, name, lerp(x+620, x, ease(t/.7)), y+math.sin(t*4)*16, size, math.sin(t*4)*5)  # comes in from the side


SPOTS = (((270, 470), (540, 390), (810, 470)), ((800, 520), (520, 400), (250, 530)))
def _pops(c, t, pics, n, size=235, at1=(540, 420)):
    for i, (name, at) in enumerate(pics[:3]):
        z = back((t-at)/.4); x, y = SPOTS[n % 2][i] if len(pics) > 1 else at1
        if z > 0: q = clamp((t-at)/.5); c.drawCircle(x, y, 90+130*q, P('#ffffff', .6*(1-q), 12)) if q < 1 else None; icon(c, name, x, y+math.sin(t*3+i*2)*12, size*z, math.sin(t*2.4+i)*7)
def _figure(c, t, figs, y=330, x=W/2, room=1500):
    cur = [f for f in figs if t >= f[1]-.05]
    if cur:
        s, at = cur[-1]; z = back((t-at+.05)/.35); size = min(170, int(room/max(7, len(s)))); c.save(); c.translate(x, y); c.scale(z, z); c.rotate(-3+math.sin(t*3))
        w = font(size).measureText(s)/2+50; rr(c, -w, -size*.66, w, size*.62, 44, P('#ffffff')); text(c, s, 0, size*.34, size, '#ea580c'); c.restore()


def intro(c, t, d, w, bg=stage, n=0, main='light-bulb', pics=(), figs=(), label='WUSSTEST DU …?'):
    bg(c, t, n); _big(c, main, 735, 830, 450, t-.15, n); on = t > d*.55
    k = back(t/.5); fox(c, lerp(-300, 285, k), G+40, 1.06, t, L=ARM['hip'], R=(70, 120+8*math.sin(t*7)), mood='wow' if on else 'happy', look=.7, talk=not on or math.sin(t*2) > 0)
    chip(c, label, t-.05, 240, '#ea580c', size=70); _pops(c, t, [p for p in pics if p[0] != main][:1], n, 220, (770, 440)) if not figs else _figure(c, t, figs, 460, 750, 820)
def side(c, t, d, w, bg=stage, n=0, main='light-bulb', pics=(), figs=(), mood='happy'):
    """fox beside the big picture, the others pop up above"""
    bg(c, t, n); right = n % 2 == 0; xf, xb = (270, 750) if right else (810, 330); rest = [p for p in pics if p[0] != main]
    _big(c, main, xb, 930, 430, t, n); a = (64, 105+9*math.sin(t*5)); up = figs or rest and t > rest[0][1]
    fox(c, xf, G+40, 1., t, L=ARM['hip'] if right else a, R=a if right else ARM['hip'], mood='wow' if up and math.sin(t) > .2 else mood, look=.8 if right else -.8, talk=t < d-.25)
    _figure(c, t, figs) if figs else _pops(c, t, rest, n, at1=(xb, 470))
def parade(c, t, d, w, bg=stage, n=0, main='light-bulb', pics=(), figs=(), mood='happy'):
    """every picture gets the whole stage when its word comes; the small fox looks up"""
    bg(c, t, n); ps = list(pics[:4]) or [(main, 0.)]; i = max([j for j, p in enumerate(ps) if t >= p[1]-.05], default=0); name, at = ps[i]
    if i: q = ease((t-at)/.3); icon(c, ps[i-1][0], 540-900*q, 600, 440, -25*q)
    _big(c, name, 540, 600, 440, t-(at if i else 0), n+i); k = math.sin(t*1.1)
    fox(c, 540+k*210, G+80, .6, t, L=(110, 160) if i % 2 else (14, 10), R=(14, 10) if i % 2 else (110, 160), mood='laugh' if t-at > .3 and i else 'wow', look=.5*math.cos(t*1.1), walk=t*7, talk=False); _figure(c, t, figs)
def run(c, t, d, w, bg=stage, n=0, main='light-bulb', pics=(), figs=(), mood='laugh'):
    """the fox runs after the picture"""
    bg(c, t, n); q = t/d; x = lerp(200, 480, q); rest = [p for p in pics if p[0] != main]
    icon(c, main, x+430+math.sin(t*2)*40, 1010-abs(math.sin(t*6))*90, 360, math.sin(t*6)*10); [oval(c, x-170-i*55, G+25-i*12, 22-i*5, 14-i*3, P('#ffffff', .55)) for i in range(3)]
    fox(c, x, G+40, .95, t, L=(60+30*math.sin(t*10), 60), R=(60-30*math.sin(t*10), 110), mood=mood, look=.9, walk=t*11, lean=7); _figure(c, t, figs) if figs else _pops(c, t, rest, n)
def finish(c, t, d, w, bg=stage, n=0, main='light-bulb', pics=(), figs=(), yes=True):
    """question for the viewers and goodbye"""
    f = w('Folg', .7); stage(c, t, n); by = t > f
    if not by:
        if yes:
            for s, x, k, at in (('JA', 290, '#16a34a', w('Ja', .45)), ('NEIN', 790, '#dc2626', w('Nein', .6))):
                z = back((t-.2)/.4); b = 1+.16*max(0, 1-abs(t-at-.2)/.3); c.save(); c.translate(x, 400); c.scale(max(.01, z*b), max(.01, z*b)); rr(c, -195, -100, 195, 100, 50, P('#ffffff')); rr(c, -180, -85, 180, 85, 42, P(k)); text(c, s, 0, 34, 96); c.restore()
        else: icon(c, 'speech-balloon', 700, 400, 340*back(t/.4), math.sin(t*3)*5); text(c, '?', 700, 430, 140, '#ea580c')
        icon(c, main, 860, 1090, 300, math.sin(t*3)*8)
    else: q = back((t-f)/.4); icon(c, 'red-heart', 800, 640, 250*q*(1+.08*math.sin(t*9)), math.sin(t*3)*8); icon(c, 'thumbs-up', 850, 1010, 260*q, math.sin(t*4)*8); chip(c, '+ FOLGEN', t-f, 330, '#e11d48', size=96)
    fox(c, lerp(500 if yes else 320, 340, ease((t-f)/.3)), G+40, lerp(.86 if yes else 1., 1.05, ease((t-f)/.3)), t, L=ARM['shrug'] if not by else ARM['hip'], R=ARM['shrug'] if not by else (92, 155+16*math.sin(t*11)), mood='laugh' if by else 'happy', look=.3, talk=t < d-.9)


@lru_cache(None)
def hits(text):
    """[(index of the word, picture)], [(index, figure)] of one sentence, every picture once"""
    ws, pics, figs, seen = text.split(), [], [], set()
    for i, x in enumerate(ws):
        p, f = W_.picture(x), W_.figure(x, ws[i+1] if i+1 < len(ws) else '')
        if p == 'drop-of-blood' and re.search('Kiemen|blau', text): p = 'droplet'  # the blue blood of an octopus
        if p and p not in seen: seen.add(p); pics.append((i, p))
        if f: figs.append((i, f))
    return pics, figs


SAD = re.compile(r'sterb|stirbt|erstick|krachen|unter Wasser|knapp|kaputt|Schaden|Gefahr|dunkel|erfrier|verhunger|aussterb|nicht überleb|kein Leben|Tod\b', re.I)


def lines(fact, sentences):
    """(scene, settings, text) for every sentence of a fact video"""
    ss = [s for part in sentences for s in re.split(r'(?<=[.!?]) ', part)]
    end = len(re.split(r'(?<=[.!?]) ', ' '.join(sentences[1:]))); body, tail = ss[:-end], ' '.join(ss[-end:])
    seed = sum(map(ord, fact.title)); bg = place(fact); first = next((p for s in body for _, p in hits(s)[0]), W_.MAIN.get(fact.tag, 'light-bulb'))
    out = [(intro, dict(bg=bg, n=seed, main=first, label='WAS WÄRE, WENN …?' if fact.kind == 'whatif' else 'WUSSTEST DU …?'), body[0])]
    for i, s in enumerate(body[1:]):
        own = [p for _, p in hits(s)[0]]; main = first if first in own or not own else own[0]
        scene = (side, parade, run)[(seed+i) % 3]
        if scene is run and (SAD.search(s) or len(s.split()) < 6): scene = side
        if scene is parade and len(own) < 2: scene = side
        st = dict(bg=stage if (seed+i) % 3 == 1 and bg is not sea else bg, n=seed+i+1, main=main)
        if scene is not run and SAD.search(s): st['mood'] = 'scared'
        out.append((scene, st, s))
    out.append((finish, dict(n=seed+3, main=first, yes='Ja oder Nein' in tail), tail))
    return out
