"""Flat cartoon figures and props, drawn in code with skia (so a video costs nothing)."""
import math
import os

import skia

from .. import render

W,H,FPS=1080,1920,30
def col(c,a=1.0):
    return skia.Color(int(c[1:3],16),int(c[3:5],16),int(c[5:7],16),int(255*a))
def P(c,a=1.0,stroke=0,cap=True):
    p=skia.Paint(AntiAlias=True,Color=col(c,a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def back(x):
    x=clamp(x); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,t): return a+(b-a)*t
def mixc(a,b,t): return '#'+''.join('%02x'%int(lerp(int(a[i:i+2],16),int(b[i:i+2],16),t)) for i in (1,3,5))
def oval(c,x,y,rx,ry,p): c.drawOval(skia.Rect(x-rx,y-ry,x+rx,y+ry),p)
def rr(c,l,t,r,b,rad,p): c.drawRoundRect(skia.Rect(l,t,r,b),rad,rad,p)
def poly(c,pts,p,close=True):
    q=skia.Path(); q.moveTo(*pts[0])
    for a in pts[1:]: q.lineTo(*a)
    if close: q.close()
    c.drawPath(q,p)
def curve(c,pts,p,close=False):
    q=skia.Path(); q.moveTo(*pts[0])
    for i in range(1,len(pts)-1,2): q.quadTo(*pts[i],*pts[i+1])
    if close:q.close()
    c.drawPath(q,p)
_f={}
def font(size,w='Black'):
    k=(round(size),w)
    if k not in _f:
        render.find_font_dir()
        paths=[f'{render.FONT_DIR}Inter-{w}.{e}' for e in ('otf','ttf')]+['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
        _f[k]=skia.Font(skia.Typeface.MakeFromFile(next(p for p in paths if os.path.exists(p))),k[0])
    return _f[k]
def text(c,s,x,y,size,color='#ffffff',stroke=0,w='Black',a=1.0,align=.5,sc='#111827'):
    f=font(size,w); x-=f.measureText(s)*align
    if stroke: c.drawString(s,x,y,f,P(sc,a,stroke))
    c.drawString(s,x,y,f,P(color,a))

INK='#1f2937'
def note(c,x,y,rot=0,s=1.):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    rr(c,-70,-38,70,38,8,P('#16a34a')); rr(c,-60,-28,60,28,6,P('#4ade80')); oval(c,0,0,24,24,P('#16a34a'))
    text(c,'100',0,11,28,'#ffffff'); c.restore()
def coin(c,x,y,r=26,ph=0.):
    k=abs(math.cos(ph))*.85+.15
    oval(c,x,y,r*k,r,P('#d97706')); oval(c,x,y,r*k*.8,r*.8,P('#fbbf24'))
    if k>.5: text(c,'€',x,y+r*.38,r*1.1,'#b45309')
def phone(c,x,y,rot=0,s=1.,color='#111827',broken=False,glow=False):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    rr(c,-34,-64,34,64,12,P(color)); rr(c,-27,-52,27,52,5,P('#60a5fa' if glow else '#475569'))
    oval(c,0,57,4,4,P('#94a3b8'))
    if broken:
        for a in ((-20,-45,5,-5),(5,-5,-15,30),(5,-5,24,10)): c.drawLine(*a,P('#cbd5e1',1,3))
    c.restore()
def shoe(c,x,y,color,s=1.,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    curve(c,[(-50,-50),(-20,-40),(-8,-45),(10,-10),(60,-6),(78,4),(72,24),(0,26),(-54,24),(-58,-10),(-50,-50)],P(color),True)
    rr(c,-58,18,76,34,8,P('#ffffff')); 
    for i in range(3): c.drawLine(4+i*13,-20+i*8,-6+i*13,-8+i*7,P('#ffffff',1,5))
    c.restore()
def bag(c,x,y,color,s=1.,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    curve(c,[(-25,0),(-22,-45),(0,-45),(22,-45),(25,0)],P(INK,1,7)); poly(c,[(-58,0),(58,0),(66,130),(-66,130)],P(color))
    oval(c,0,68,24,24,P('#ffffff',.85)); c.restore()

BEN=dict(shirt='#ef4444',dark='#b91c1c',pants='#334155',skin='#f6c7a1',hair='#c2410c',style='wild',shoes='#f8fafc')
TIM=dict(shirt='#2563eb',dark='#1d4ed8',pants='#78553a',skin='#e9b48a',hair='#3b2417',style='part',shoes='#fbbf24',glasses=True)
def limb(c,x,y,a1,a2,l1,l2,w1,c1,hand,hr,side):
    """angles in degrees: 0 hangs down, positive swings outwards/up. returns the hand position"""
    r1,r2=math.radians(a1),math.radians(a2)
    ex,ey=x+side*l1*math.sin(r1),y+l1*math.cos(r1); hx,hy=ex+side*l2*math.sin(r2),ey+l2*math.cos(r2)
    poly(c,[(x,y),(ex,ey),(hx,hy)],P(c1,1,w1),False)
    ux,uy=(hx-ex)/l2,(hy-ey)/l2
    oval(c,hx+ux*20,hy+uy*20,hr,hr,P(hand)); return hx+ux*26,hy+uy*26
def person(c,who,x,y,s=1.,t=0.,L=(12,8),R=(12,8),mood='happy',look=0.,walk=0.,talk=False,age=0.,flip=False,lean=0.,bob=True,front='both'):
    """feet at (x,y). L/R = (upper, lower) arm angles of the left/right arm on the screen. returns hands."""
    hair=mixc(who['hair'],'#d6d3d1',age)
    c.save(); c.translate(x,y); c.scale(s,s)
    oval(c,0,6,150,20,P('#000000',.16))
    sw=math.sin(walk)*34 if walk else 0
    b=(abs(math.cos(walk))*-12 if walk else 0)
    for sd in (-1,1):
        fx=sd*48+sw*sd; lift=max(0,math.cos(walk+(0 if sd>0 else math.pi)))*26 if walk else 0
        poly(c,[(sd*42,-255+b),(sd*46+sw*sd*.4,-130),(fx,-34-lift)],P(who['pants'],1,72),False)
        rr(c,fx-44+look*10,-44-lift,fx+44+look*10,2-lift,22,P(who['shoes'])); rr(c,fx-44+look*10,-12-lift,fx+44+look*10,2-lift,6,P('#94a3b8'))
    br=math.sin(t*2.6)*4 if bob else 0
    c.translate(0,b+br); c.rotate(lean,0,-250)
    # torso
    q=skia.Path(); q.moveTo(-92,-225); q.cubicTo(-112,-330,-118,-500,-70,-520); q.lineTo(70,-520); q.cubicTo(118,-500,112,-330,92,-225); q.close()
    c.drawPath(q,P(who['shirt'])); rr(c,-94,-246,94,-218,14,P(who['dark']))
    if who['style']=='wild':
        rr(c,-46,-345,46,-285,16,P(who['dark'])); c.drawLine(-22,-512,-22,-455,P('#ffffff',1,6)); c.drawLine(22,-512,22,-455,P('#ffffff',1,6))
    else:
        for i in range(3): c.drawLine(-88,-420+i*52,88,-420+i*52,P('#93c5fd',.55,10,False))
    # neck + head
    rr(c,-30,-560,30,-500,20,P(mixc(who['skin'],'#8a4b2a',.22)))
    c.save(); c.translate(look*6,0); c.rotate(math.sin(t*1.7)*1.6+look*2,0,-530)
    hy=-645; sk=who['skin']
    for sd in (-1,1): oval(c,sd*104-look*8,hy+8,22,28,P(mixc(sk,'#8a4b2a',.12)))
    q=skia.Path(); q.moveTo(-102,hy-30); q.cubicTo(-104,hy-130,104,hy-130,102,hy-30); q.cubicTo(106,hy+70,60,hy+118,0,hy+118); q.cubicTo(-60,hy+118,-106,hy+70,-102,hy-30); q.close(); c.drawPath(q,P(sk))
    o=look*20
    sad=mood in('sad','scared'); blink=(t%3.1)>2.98
    for sd in (-1,1):
        ex=sd*40+o; r=(25 if mood in('scared','wow') else 21)
        if blink or mood=='laugh': curve(c,[(ex-20,hy+6),(ex,hy-16),(ex+20,hy+6)],P(INK,1,9))
        else:
            oval(c,ex,hy-2,r,r+5,P('#ffffff')); oval(c,ex+look*8,hy,11 if mood!='scared' else 8,13 if mood!='scared' else 9,P(INK)); oval(c,ex+look*8+4,hy-5,4,4,P('#ffffff'))
        up={'happy':-44,'laugh':-46,'wow':-56,'scared':-54,'sad':-44,'smug':-42,'calm':-42}[mood]
        t1=(10*sd if sad else 0)+(-8 if mood=='smug' and sd>0 else 0)
        c.drawLine(ex-20,hy+up+(t1 if sd>0 else t1+ (0)) - (0 if not sad else sd*10)+(0),ex+20,hy+up+(sd*10 if sad else 0)+(-8 if mood=='smug' and sd>0 else 0),P(mixc(hair,'#000000',.15),1,10))
        if mood in('happy','laugh','smug'): oval(c,sd*66+o,hy+40,15,10,P('#fb7185',.4))
    oval(c,o*1.25,hy+24,13,11,P(mixc(sk,'#8a4b2a',.28)))
    if who.get('glasses'):
        for sd in(-1,1): c.drawCircle(sd*40+o,hy,34,P('#0f172a',1,6))
        c.drawLine(-6+o,hy-2,6+o,hy-2,P('#0f172a',1,6))
    my=hy+62; op=(abs(math.sin(t*13))*.7+.3) if talk else 0
    if mood=='laugh' or talk:
        h=34 if mood=='laugh' and not talk else 8+28*op
        q=skia.Path(); q.moveTo(-34+o,my-6); q.quadTo(o,my-14 if sad else my+2,34+o,my-6); q.quadTo(30+o,my+h,o,my+h); q.quadTo(-30+o,my+h,-34+o,my-6); q.close()
        c.save(); c.clipPath(q,True); c.drawPaint(P('#7f1d1d')); oval(c,o,my+h+4,22,16,P('#f87171')); rr(c,-40+o,my-16,40+o,my+3,2,P('#ffffff')); c.restore()
    elif mood=='happy': curve(c,[(-30+o,my-2),(o,my+30),(30+o,my-2)],P(INK,1,9))
    elif mood=='smug': curve(c,[(-22+o,my+8),(10+o,my+18),(32+o,my-6)],P(INK,1,9))
    elif mood=='calm': curve(c,[(-20+o,my+4),(o,my+14),(20+o,my+4)],P(INK,1,9))
    elif mood=='wow': oval(c,o,my+10,16,22,P('#7f1d1d'))
    elif mood=='scared': curve(c,[(-30+o,my+14),(-15+o,my-6),(o,my+10),(15+o,my+24),(30+o,my+4)],P(INK,1,9))
    else: curve(c,[(-26+o,my+18),(o,my-10),(26+o,my+18)],P(INK,1,9))
    if age>.5:
        for sd in(-1,1): curve(c,[(sd*78+o,hy+2),(sd*88+o,hy+8),(sd*84+o,hy+20)],P(mixc(sk,'#8a4b2a',.35),1,5))
    # hair
    if who['style']=='wild':
        pts=[(-112,hy-10),(-128,hy-70),(-98,hy-84),(-104,hy-138),(-58,hy-124),(-36,hy-172),(-4,hy-134),(38,hy-172),(54,hy-126),(104,hy-140),(96,hy-86),(128,hy-68),(110,hy-10),(92,hy-58),(50,hy-76),(20,hy-58),(-14,hy-80),(-52,hy-58),(-90,hy-62)]
        poly(c,pts,P(hair)); c.drawPath(_outline(pts),P(hair,1,14))
    else:
        q=skia.Path(); q.moveTo(-112,hy-8); q.cubicTo(-136,hy-150,-20,hy-172,30,hy-150); q.cubicTo(120,hy-150,124,hy-60,110,hy-8); q.quadTo(98,hy-62,60,hy-78); q.quadTo(-20,hy-62,-60,hy-96); q.quadTo(-94,hy-64,-112,hy-8); q.close(); c.drawPath(q,P(hair))
    if mood=='scared':
        k=(t*1.3)%1; oval(c,96+o*.3,hy-40+k*60,9,14,P('#7dd3fc',1-k*.6))
    c.restore()
    hl=limb(c,-88,-478,*L,125,112,58,who['shirt'],sk,33,-1); hr=limb(c,88,-478,*R,125,112,58,who['shirt'],sk,33,1)
    c.restore()
    k=math.radians(lean)
    def out(h):
        X,Y=h[0],h[1]+250; X,Y=X*math.cos(k)-Y*math.sin(k),X*math.sin(k)+Y*math.cos(k)-250
        return x+s*X,y+s*(Y+b+br)
    return out(hl),out(hr)
def _outline(pts):
    q=skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*a) for a in pts[1:]]; q.close(); return q
def pig(c,x,y,s,t,mood='happy',sick=0.,look=-1.,squash=0.,coins=0):
    """feet at (x,y), looking to the left"""
    c.save(); c.translate(x,y); c.scale(s*(1+squash*.5),s*(1-squash)); 
    body=mixc('#f9a8c4','#b9c7a0',sick); dk=mixc('#ec6f9c','#8a9a72',sick)
    oval(c,0,4,190,20,P('#000000',.16)); br=1+math.sin(t*3)*.012
    curve(c,[(168,-170),(215,-200),(205,-160),(190,-130),(222,-140)],P(dk,1,13))
    for lx in(-95,-35,45,105): rr(c,lx-28,-70,lx+28,2,18,P(dk if lx in(-35,45) else body)); 
    c.scale(1,br); oval(c,10,-165,178,138,P(body)); oval(c,40,-95,120,55,P(dk,.18)); oval(c,50,-245,80,24,P('#ffffff',.28))
    rr(c,-10,-306,80,-292,7,P('#831843'))
    w=math.sin(t*4)*4
    for ex in(-130,-40): poly(c,[(ex-28,-262),(ex+32,-272),(ex-8+w,-338)],P(dk)); 
    o=0
    for ex in(-128,-62):
        if mood=='laugh' or (t%2.7)>2.58: curve(c,[(ex-16,-198),(ex,-218),(ex+16,-198)],P(INK,1,9))
        elif mood=='ill':
            oval(c,ex,-205,17,19,P('#ffffff')); oval(c,ex-3,-198,8,9,P(INK)); c.drawLine(ex-20,-222+(6 if ex<-100 else -4),ex+20,-222+(-4 if ex<-100 else 6),P(dk,1,10))
        else: oval(c,ex,-205,18,21,P('#ffffff')); oval(c,ex-4,-204,10,12,P(INK)); oval(c,ex,-209,4,4,P('#ffffff'))
    oval(c,-120,-158,52,38,P(dk)); oval(c,-138,-158,8,13,P('#831843')); oval(c,-106,-158,8,13,P('#831843'))
    if mood=='ill': curve(c,[(-112,-98),(-88,-116),(-62,-98)],P('#831843',1,8))
    else: curve(c,[(-115,-112),(-84,-82),(-52,-116)],P('#831843',1,8))
    oval(c,-30,-165,18,12,P('#fb7185',.5*(1-sick)))
    c.restore()
    if sick>.4:
        k=(t*1.1)%1; oval(c,x-165*s,y-s*(260-k*70),9*s+4,14*s+5,P('#7dd3fc',1-k*.6))

def cup(c,x,y,s=1.,rot=0,colr='#b45309'):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    poly(c,[(-42,-60),(42,-60),(32,70),(-32,70)],P('#f8fafc')); poly(c,[(-39,-20),(39,-20),(34,40),(-34,40)],P(colr)); rr(c,-48,-78,48,-56,8,P(INK)); c.restore()
def ticket(c,x,y,s=1.,rot=0,colr='#facc15'):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); rr(c,-46,-64,46,64,8,P(colr)); rr(c,-38,-56,38,-34,4,P('#dc2626'))
    for i in range(4):
        for j in range(4): rr(c,-34+i*18,-24+j*19,-22+i*18,-12+j*19,2,P('#ffffff'))
    for i,j in((0,1),(2,0),(3,2),(1,3)): c.drawLine(-34+i*18,-24+j*19,-22+i*18,-12+j*19,P('#1e3a8a',1,4)); c.drawLine(-22+i*18,-24+j*19,-34+i*18,-12+j*19,P('#1e3a8a',1,4))
    c.restore()
def card(c,x,y,s=1.,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); rr(c,-80,-50,80,50,12,P('#7c3aed')); rr(c,-80,-28,80,-8,0,P('#1e1b4b')); rr(c,-62,8,-30,32,5,P('#fbbf24')); text(c,'KREDIT',26,32,22); c.restore()
def tv(c,x,y,s=1.,rot=0,broken=False,t=0.):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); rr(c,-20,70,20,104,2,P('#334155')); rr(c,-70,98,70,112,6,P('#334155')); rr(c,-135,-82,135,78,10,P('#0f172a'))
    if broken:
        rr(c,-123,-70,123,66,4,P('#1f2937'))
        for a in((-10,-10,-90,-60),(-10,-10,80,-50),(-10,-10,-60,60),(-10,-10,100,40),(-10,-10,10,66)): c.drawLine(*a,P('#e2e8f0',1,4))
    else:
        rr(c,-123,-70,123,66,4,P('#38bdf8')); oval(c,60,-25,20,20,P('#fde047')); c.save(); c.clipRect(skia.Rect(-123,-70,123,66)); oval(c,-50,78,90,60,P('#22c55e')); oval(c,70,84,90,50,P('#16a34a')); c.restore()
    c.restore()
def bed(c,x,y,s=1.,lift=0.):
    c.save(); c.translate(x,y); c.scale(s,s); rr(c,-230,-60,230,-10,10,P('#92400e')); rr(c,-240,-200,-210,0,8,P('#78350f')); rr(c,210,-110,240,0,8,P('#78350f'))
    for i in range(6): note(c,-150+i*60,-72,(i%3-1)*5,.7)
    c.save(); c.translate(0,-lift); c.rotate(-lift*.12,210,-70); rr(c,-212,-135,212,-72,22,P('#e0e7ff')); rr(c,-90,-145,212,-85,20,P('#6366f1')); rr(c,-204,-168,-100,-122,20,P('#ffffff')); c.restore(); c.restore()
def monster(c,x,y,s,t):
    """debt: grows and eats"""
    c.save(); c.translate(x,y); c.scale(s,s); b=1+math.sin(t*4)*.025; c.scale(1/b,b); oval(c,0,4,190,20,P('#000000',.2))
    q=skia.Path(); q.moveTo(-170,0); q.cubicTo(-210,-190,-150,-360,0,-360); q.cubicTo(150,-360,210,-190,170,0)
    for i in range(4): q.quadTo(170-85*i-21,-34,170-85*(i+1),0)
    q.close(); c.drawPath(q,P('#7c3aed'))
    for sd in(-1,1): poly(c,[(sd*60,-345),(sd*110,-322),(sd*118,-420)],P('#4c1d95')); oval(c,sd*55,-245,36,40,P('#ffffff')); oval(c,sd*55-10,-238,15,17,P(INK)); c.drawLine(sd*20,-278,sd*95,-305,P('#4c1d95',1,14))
    o=abs(math.sin(t*5))*34+20; q=skia.Path(); q.addOval(skia.Rect(-95,-170,95,-130+o)); c.drawPath(q,P('#2e1065')); c.save(); c.clipPath(q,True)
    for i in range(6): poly(c,[(-95+i*34,-175),(-61+i*34,-175),(-78+i*34,-138)],P('#ffffff'))
    c.restore(); text(c,'ZINSEN',0,-55,44,'#ddd6fe'); c.restore()
