"""The scenes: every function draws one moment t (of d seconds). w(word, default) is when a word is spoken."""
import math
import random

import skia

from .draw import *  # noqa: F403
def sky(c,top,bot,h=H):
    c.drawRect(skia.Rect(0,0,W,h),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,h)],[col(top),col(bot)])))
def room(c,wall='#fde7c8',floor='#c98f5a',t=0,night=0.,who='tim'):
    w=mixc(wall,'#1e293b',night*.75); f=mixc(floor,'#1f2937',night*.7)
    c.drawRect(skia.Rect(0,0,W,1230),P(w)); c.drawRect(skia.Rect(0,1230,W,H),P(f)); c.drawRect(skia.Rect(0,1214,W,1240),P(mixc(w,'#000000',.18)))
    for i in range(7): c.drawLine(-200+i*260,H,140+i*135,1240,P(mixc(f,'#000000',.1),1,5))
    # window
    rr(c,90,420,390,790,16,P(mixc('#ffffff','#64748b',night))); 
    c.save(); c.clipRect(skia.Rect(112,442,368,768)); sky2=mixc('#7dd3fc','#0f172a',night); c.drawRect(skia.Rect(112,442,368,768),P(sky2))
    if night<.5:
        for k in range(2): 
            x=(t*14+k*190)%420+30
            oval(c,x,540+k*80,60,22,P('#ffffff',.9)); oval(c,x+25,525+k*80,34,24,P('#ffffff',.9))
    else:
        for k in range(9): 
            x=130+k*29; y=(t*900+k*137)%400+430; c.drawLine(x,y,x-10,y+44,P('#93c5fd',.7,4))
    c.restore(); c.drawLine(240,442,240,768,P(mixc('#ffffff','#64748b',night),1,14)); c.drawLine(112,600,368,600,P(mixc('#ffffff','#64748b',night),1,14))
def street(c,t):
    sky(c,'#7cc8f5','#dff3ff',1230)
    for k in range(3):
        x=(t*18+k*420)%1400-160; oval(c,x,330+k*70,110,34,P('#ffffff',.9)); oval(c,x+40,305+k*70,60,42,P('#ffffff',.9))
def shopfront(c,x,name,colr,t):
    rr(c,x,480,x+560,1232,10,P('#f1f5f9')); rr(c,x+30,560,x+530,650,14,P(INK)); text(c,name,x+280,628,58,'#ffffff')
    rr(c,x+40,780,x+330,1130,8,P('#bae6fd')); rr(c,x+370,800,x+520,1232,8,P('#94a3b8')); oval(c,x+392,1020,9,9,P(INK))
    for i in range(7): poly(c,[(x-10+i*83,670),(x+73+i*83,670),(x+73+i*83,750),(x-10+i*83,750)],P(colr if i%2==0 else '#ffffff')); oval(c,x+31+i*83,750,41,26,P(colr if i%2==0 else '#ffffff'))
def pave(c,off=0):
    c.drawRect(skia.Rect(0,1230,W,H),P('#94a3b8')); c.drawRect(skia.Rect(0,1230,W,1252),P('#64748b'))
    for i in range(-1,8): x=i*220-(off%220); c.drawLine(x,1252,x-120,H,P('#7b8ba1',1,5))
def chip(c,s,t,y=250,colr='#111827',fg='#ffffff',size=62):
    k=back(t/.35)
    if k<=0: return
    c.save(); c.translate(W/2,y); c.scale(k,k); w=font(size).measureText(s)/2+44; rr(c,-w,-56,w,56,56,P(colr,.92)); text(c,s,0,size*.36,size,fg); c.restore()
def euro(v): return f"{v:,.0f}".replace(',','.')+' €'
def rays(c,t,x,y,colr,a=.35):
    for i in range(14):
        k=t*.15+i*math.pi/7; poly(c,[(x,y),(x+2200*math.cos(k-.1),y+2200*math.sin(k-.1)),(x+2200*math.cos(k+.1),y+2200*math.sin(k+.1))],P(colr,a))
def val(y): return 100*((1+.07/12)**(12*y)-1)/(.07/12)

G=1290
def start(c,t,d,w,say=None):
    sky(c,'#fbbf24','#fb7185'); rays(c,t,W/2,900,'#ffffff',.14); c.drawRect(skia.Rect(0,1230,W,H),P('#7c2d12',.55))
    a,b=back(t/.5),back((t-.18)/.5)
    wave=150+14*math.sin(t*11) if t<d*.45 else lerp(150,14,ease((t-d*.45)/.3))
    person(c,BEN,lerp(-250,310,a),G,1.0,t,L=(70 if wave>40 else 14,wave),R=(14,10),mood='happy',look=.5)
    person(c,TIM,lerp(W+250,770,b),G,1.0,t+.7,L=(14,10),R=(70 if wave>40 else 14,wave),mood='happy',look=-.5)
    for n,x,colr,k in(('BEN',310,'#dc2626',.35),('TIM',770,'#1d4ed8',.5)):
        z=back((t-k)/.35)
        if z>0: c.save(); c.translate(x,395); c.scale(z,z); rr(c,-110,-50,110,50,26,P(colr)); text(c,n,0,24,66); c.restore()
def notes(c,t,d,w,label='+ 100 € im Monat'):
    sky(c,'#34d399','#0ea5e9'); rays(c,t,W/2,900,'#ffffff',.12); c.drawRect(skia.Rect(0,1230,W,H),P('#065f46',.6))
    k=ease((t-.15)/.45); up=lerp(12,62,k); lo=lerp(8,150,k)
    hb=person(c,BEN,310,G,1.,t,L=(up*.55,lo),R=(14,10),mood='wow' if t<d*.35 else 'happy',look=.4)
    ht=person(c,TIM,770,G,1.,t+.7,L=(14,10),R=(up*.55,lo),mood='wow' if t<d*.35 else 'happy',look=-.4)
    for h,s in((hb[0],1),(ht[1],-1)):
        z=ease((t-.1)/.5); note(c,h[0]+s*0,lerp(-100,h[1]-26,z),math.sin(t*5)*6+(1-z)*200,1.15)
    chip(c,label,t-.5,300,'#064e3b')
def shop(c,t,d,w):
    a=w('Schuhe',.4); b=w('Handy',.55); e=w('jeden',.7)
    street(c,t); off=t*330
    for i,(n,co) in enumerate((('SCHUHE','#f43f5e'),('HANDYS','#8b5cf6'),('MODE','#f59e0b'),('SALE','#ef4444'),('TECHNIK','#0ea5e9'))): shopfront(c,120+i*760-off,n,co,t)
    pave(c,off)
    hl,hr=person(c,BEN,500,G+10,1.05,t,L=(28,14),R=(28,14),mood='laugh' if t>a else 'happy',look=.8,walk=t*9)
    n=1+(t>a)+(t>b)+sum(t>e+i*.25 for i in range(3))
    cs=['#f43f5e','#8b5cf6','#f59e0b','#10b981','#0ea5e9','#ec4899']
    for i in range(n):
        h=(hl,hr)[i%2]; z=back((t-[0,a,b,e,e+.25,e+.5][i])/.3); bag(c,h[0]+(-1 if i%2==0 else 1)*(i//2)*34,h[1]+10,cs[i],max(.01,z)*1.1,math.sin(t*9+i)*7)
    for at,f in((a,lambda y,z:shoe(c,780,y,'#22c55e',1.7*z,-12)),(b,lambda y,z:phone(c,810,y,12,1.9*z,glow=True))):
        if at<t<at+.95: q=(t-at)/.95; f(700-70*q,max(.01,back(q*3))*(1 if q<.8 else max(.01,(1-q)*5)))
    for i in range(3):
        q=((t*1.1+i*.33)%1); note(c,500+math.sin(i*2+t)*60-q*330,620-q*330,q*260,.7*(1-q)+.01)
def feed(c,t,d,w,label='legt 100 € an',who=TIM,word='legt',s=.62,age=0.):
    room(c,t=t); chip(c,label,t-w(word,.45),300,'#1d4ed8')
    per=.95; q=(t%per)/per; gulp=max(0,1-abs(q-.8)/.12)*.1 if t>.3 else 0
    lift=ease(q*2.4)*(1-ease((q-.72)*5))
    pig(c,770,G,s+.02*min(4,int(t/per)),t,'happy',squash=gulp)
    _,h=person(c,who,300,G,1.,t,L=(14,10),R=(lerp(20,68,lift),lerp(20,96,lift)),mood='happy',look=.9,age=age)
    if q<.36: note(c,h[0]+8,h[1]-20,-8,.95)
    elif q<.8:
        z=(q-.36)/.44; note(c,lerp(h[0]+8,792,z),lerp(h[1]-20,1095,z)-170*math.sin(z*math.pi),-8+z*98,lerp(.95,.55,z))
def laugh(c,t,d,w):
    room(c,t=t); s=w('Dein',.5); k=ease((t-.5)/.35)
    pig(c,560,G+40,.42,t,'ill' if t>s else 'happy')
    person(c,TIM,880,G,1.,t,L=(14,10),R=(14,10),mood='sad' if t>s else 'calm',look=-.6)
    sh=math.sin(t*26)*3
    person(c,BEN,235,G+sh,1.,t,L=(lerp(14,40,k),lerp(10,-60,k)),R=(lerp(12,48,k),lerp(8,52,k)),mood='laugh',look=.8,talk=t>s,lean=-5*k+sh*.5)
    if t>s: bubble(c,300,430,'HAHA!',t-s)
    chip(c,'JAHR 1',t-.1,300)
def bubble(c,x,y,s,t,size=84):
    z=back(t/.3)
    if z<=0: return
    w=font(size).measureText(s)/2+46; to=x; x=clamp(x,w+45,W-w-45)
    c.save(); c.translate(x,y); c.scale(z,z); c.rotate(-3+math.sin(t*9)*2)
    poly(c,[(to-x-30,60),(to-x+40,60),(to-x,125)],P('#ffffff')); rr(c,-w,-78,w,78,60,P('#ffffff')); text(c,s,0,size*.36,size,'#dc2626'); c.restore()
def counter(c,v,t,colr='#15803d',y=300,size=92,lab='Tims Geld'):
    rr(c,190,y-110,890,y+74,40,P('#ffffff',.96)); text(c,lab,W/2,y-52,42,'#64748b',w='Bold'); text(c,euro(v),W/2,y+46,size,colr)
def ten(c,t,d,w):
    room(c,t=t); e=w('siebzehntausend',.7)+.1; z=clamp(t/e); y=1+9*z**1.0
    s=lerp(.46,.98,ease(z)); pig(c,720,G+20,s,t,'laugh' if t>e else 'happy',squash=.03*math.sin(t*9)*(t<e))
    person(c,TIM,235,G,1.,t,L=(lerp(14,120,ease((t-e)/.3)),lerp(10,160,ease((t-e)/.3))),R=(14,10) if t<e else (120,165),mood='laugh' if t>e else 'wow',look=.7)
    for i in range(6):
        q=(t*.9+i*.17)%1; coin(c,700+math.sin(i*9)*120,460+q*(1290-300*s-460),24,t*6+i)
    counter(c,val(y) if t<e else 17308,t); chip(c,f'JAHR {int(y+.001) if t<e else 10}',t+1,460,size=52)
def crash(c,t,d,w,v0=0,word='Crash'):
    a=w(word,.35); n=ease((t-a)/.25); k=ease((t-w('Drittel',.55))/1.)
    sh=max(0,1-(t-a)/.7)*16 if t>a else 0
    c.save(); c.translate(math.sin(t*70)*sh,math.cos(t*57)*sh)
    room(c,t=t,night=n)
    if n>0:
        rr(c,470,560,1000,880,18,P('#0f172a')); pts=[(500,640),(560,610),(620,650),(680,620),(730,700),(780,680),(840,790),(890,770),(965,850)]
        m=clamp((t-a)/.8)*(len(pts)-1); i=int(m); q=pts[:i+1]+([(lerp(pts[i][0],pts[i+1][0],m-i),lerp(pts[i][1],pts[i+1][1],m-i))] if i<len(pts)-1 else [])
        if len(q)>1: poly(c,q,P('#ef4444',1,14),False)
    pig(c,720,G+20,lerp(.98,.66,k),t,'ill' if t>a else 'happy',sick=k*.9,squash=.05*math.sin(t*30)*(0<k<1))
    sc=t>a
    person(c,TIM,235,G,1.,t,L=(150,-150+360) if sc else (14,10),R=(150,210) if sc else (14,10),mood='scared' if sc else 'calm',look=.7)
    if 0<k<1:
        for i in range(8): q=(t*1.6+i/8)%1; coin(c,720+math.cos(i*2.4)*330*q,1120-math.sin(q*3.14)*330+q*200,24,t*9+i)
    if 0<t-a<.09 or .16<t-a<.22: c.drawRect(skia.Rect(-50,-50,W+50,H+50),P('#ffffff',.75))
    c.restore(); v0 and counter(c,lerp(v0,v0*2/3,k),t,'#dc2626' if t>a else '#15803d')
def panic(c,t,d,w):
    a=w('Aber',.5); n=1-.25*ease((t-a)/1.5); room(c,t=t,night=n)
    k=ease((t-a)/.3); q=((t-a)%1.05)/1.05 if t>a else 0; lift=ease(q*2.4)*(1-ease((q-.72)*5)) if t>a else 0
    pig(c,620,G+30,.66,t,'ill',sick=.9-.25*k,squash=max(0,1-abs(q-.8)/.12)*.08 if t>a else 0)
    hb=person(c,BEN,lerp(900,960,k),G,.98,t,L=(105+math.sin(t*16)*14,150) if t<a else (30,140),R=(105-math.sin(t*16)*14,150) if t<a else (14,10),mood='scared' if t<a else 'wow',look=-.8,talk=.2<t<w('ruft',.3))
    _,h=person(c,TIM,215,G,1.,t,L=(14,10),R=(lerp(20,68,lift),lerp(20,96,lift)),mood='scared' if t<a else 'calm',look=.9)
    if t<a: bubble(c,720,430,'RAUS DA!',t-.15,80)
    elif q<.36: note(c,h[0]+8,h[1]-20,-8,.95)
    elif q<.8: z=(q-.36)/.44; note(c,lerp(h[0]+8,640,z),lerp(h[1]-20,1080,z)-170*math.sin(z*math.pi),-8+z*98,lerp(.95,.55,z))
def heal(c,t,d,w):
    z=ease(t/(d*.8)); room(c,t=t,night=.75*(1-z)); rays(c,t,720,1100,'#fde68a',.25*z)
    pig(c,720,G+20,lerp(.66,1.05,z),t,'ill' if z<.45 else 'laugh',sick=.65*(1-z),squash=.03*math.sin(t*9))
    person(c,TIM,235,G,1.,t,L=(14,10),R=(lerp(14,62,z),lerp(10,80,z)),mood='calm' if z<.5 else 'happy',look=.8)
    counter(c,lerp(11539,22000,z),t,mixc('#dc2626','#15803d',z))
def cellar(c,t,d,w,label='JAHR 30',thing=None,age=.9):
    c.drawRect(skia.Rect(0,0,W,H),P('#57534e'))
    for r in range(11):
        for i in range(6): x=i*220-(r%2)*110; rr(c,x+6,r*116+6,x+214,r*116+110,8,P('#6b645e'))
    c.drawRect(skia.Rect(0,1230,W,H),P('#3f3a36')); sw=math.sin(t*1.8)*40
    poly(c,[(W/2+sw,330),(W/2+sw-560,1300),(W/2+sw+560,1300)],P('#fde68a',.16)); c.drawLine(W/2,0,W/2+sw,270,P('#1c1917',1,8)); oval(c,W/2+sw,305,36,44,P('#fde68a'))
    rnd=random.Random(4)
    for i in range(95):
        x=rnd.uniform(380,1060); top=1330-430*math.sin(clamp((x-340)/740)*math.pi)**.7; y=rnd.uniform(top,1330); k=clamp((t-i*.012)/.25)
        colr=rnd.choice(['#111827','#7f1d1d','#1e3a8a','#e2e8f0','#854d0e']); rot=rnd.uniform(-80,80)
        if k>0 and thing: thing(c,x,y-500*(1-k),1.0,rot)
        elif k>0: (phone(c,x,y-500*(1-k),rot,1.15,colr,broken=i%3==0) if i%6 else shoe(c,x,y-500*(1-k),colr,1.,rot/3))
    person(c,BEN,230,G+20,1.,t,L=(40,-60),R=(70,140),mood='sad',look=.7,age=age); chip(c,label,t-.1,300)
def giant(c,t,d,w,paid=36000,total=122000,age=.8,word='Euro'):
    sky(c,'#38bdf8','#e0f2fe',1230); rays(c,t,620,900,'#ffffff',.25)
    curve(c,[(-50,1240),(200,960),(560,1240)],P('#86c98b')); curve(c,[(430,1240),(820,900),(1200,1240)],P('#6fb977')); c.drawRect(skia.Rect(0,1225,W,H),P('#4d9f57'))
    a=w('Daraus',.5); b=w('rund',.6)+1.3; z=ease((t-a)/(b-a))
    # a small house for size
    rr(c,70,1010,260,1235,4,P('#fef3c7')); poly(c,[(45,1020),(165,910),(285,1020)],P('#dc2626')); rr(c,140,1130,195,1235,4,P('#92400e'))
    s=lerp(1.25,1.95,back(z) if z<1 else 1); pig(c,690,G+40,s,t,'laugh' if t>b else 'happy',squash=.02*math.sin(t*10)*(a<t<b))
    up=t>b; person(c,TIM,225,G+55,.72,t,L=(120,165) if up else(14,10),R=(120,165) if up else (40,120),mood='laugh' if up else 'happy',look=.7,age=age)
    if t>a:
        for i in range(26): q=((t-a)*.55+i*.137)%1; coin(c,(i*211)%W,-60+q*1400,18+(i%3)*8,t*6+i)
    if t<a: counter(c,paid*ease(t/w(word,.35)),t,'#1d4ed8',lab='selbst eingezahlt')
    else: counter(c,lerp(paid,total,z),t,lab='daraus wurden rund',size=104)
def why(c,t,d,w,first='gleiches Gehalt',turn='Sondern',chips=(('früh angefangen','früh'),('nicht aufgegeben','aufgegeben')),win=True):
    sky(c,'#312e81','#0f766e'); b=w(turn,.35); rays(c,t,W/2,1000,'#ffffff',.07)
    c.drawRect(skia.Rect(0,1230,W,H),P('#042f2e',.7))
    k=ease((t-b)/.4)
    person(c,BEN,lerp(300,235,k),G,lerp(1.,.86,k),t,L=(14,10),R=(14,10),mood=('sad' if win else 'happy') if t>b else 'calm',look=.5)
    person(c,TIM,lerp(780,700,k),G,lerp(1.,1.12,k),t+.5,L=(14,10),R=(lerp(14,112,k),lerp(10,168,k)),mood='happy',look=-.3 if t<b else 0)
    if t<b and first: chip(c,first,t-.1,330,'#ffffff','#111827')
    for i,(x,q) in enumerate(chips): chip(c,x,t-max(.05,w(q,.5+.3*i)-.3),215+130*i,'#16a34a',size=56)
def calc(c,t,d,w,title='100 € im Monat · 30 Jahre · 7 %',lines=((lambda y:val(y),'#22c55e',''),(lambda y:1200*y,'#60a5fa','eingezahlt')),years=30,top=125000,note='Rechenbeispiel, ohne Steuern, Kosten und Inflation.',note2='Kurse schwanken. Keine Anlageberatung.'):
    sky(c,'#0f172a','#1e3a5f'); text(c,title,W/2,330,54,'#ffffff',w='Bold')
    x0,x1,y0,y1=130,950,480,1120; n=90; m=max(2,int(n*ease(t/(d*.55)))); px=lambda i:lerp(x0,x1,i/n); py=lambda v:y1-(y1-y0)*v/top
    for k,(f,colr,lab) in enumerate(lines):
        wob=lambda i:1+(.1*math.sin(i*.55)*math.sin(i*.21)*(i<n)*(1-i/n*.3) if k==0 else 0)
        pts=[(px(i),py(f(years*i/n)*wob(i))) for i in range(m+1)]
        poly(c,[(x0,y1),*pts,(pts[-1][0],y1)],P(colr,.24 if k==0 else .4)); poly(c,pts,P(colr,1,12 if k==0 else 7),False); oval(c,*pts[-1],14,14,P('#ffffff'))
        if lab and m>80: text(c,lab,x1-20,pts[-1][1]-30,38,'#ffffff',w='Bold',align=1)
    text(c,note,W/2,1196,36,'#cbd5e1',w='SemiBold'); text(c,note2,W/2,1246,36,'#cbd5e1',w='SemiBold')
def ask(c,t,d,w,left='BEN',right='TIM',lw='Ben',rw='Tim'):
    c.drawRect(skia.Rect(0,0,W/2,H),P('#ef4444')); c.drawRect(skia.Rect(W/2,0,W,H),P('#2563eb')); rays(c,t,W/2,960,'#ffffff',.08)
    b,e=w(lw,.3),w(rw,.5); kb=max(0,1-abs(t-b-.25)/.35)*.1; kt=max(0,1-abs(t-e-.25)/.35)*.1
    person(c,dict(BEN,shirt='#fca5a5',dark='#f87171'),275,G,1.+kb,t,L=(35,-50),R=(50,150+10*math.sin(t*9)) ,mood='laugh' if t>b else 'happy',look=.2)
    person(c,dict(TIM,shirt='#93c5fd',dark='#60a5fa'),805,G,1.+kt,t+.6,L=(50,150+10*math.sin(t*9+1)),R=(35,-50),mood='laugh' if t>e else 'happy',look=-.2)
    text(c,left,275,450,(120 if len(left)<5 else 76)*(1+kb),stroke=14); text(c,right,805,450,(120 if len(right)<5 else 76)*(1+kt),stroke=14); text(c,'oder' if left else 'Schreib es mir!',W/2,330,70 if left else 92,'#fde047',stroke=12)

ARM={'down':(14,10),'up':(120,165),'hip':(40,-60),'point':(62,80),'shrug':(40,120),'hold':(60,110)}
def note_big(c,x,y,k,rot): [note(c,x+i*16*k,y+i*46*k,rot+i*6-6,k) for i in range(3)]
def duo(c,t,d,w,top='#6366f1',bot='#0ea5e9',ben='calm',tim='calm',bl='down',br='down',tl='down',tr='down',speaks='',word='',bub='',label='',age=0.,after=None):
    """both friends; `speaks` talks from `word` on and gets the bubble `bub`; `after` = moods from then on"""
    a=w(word,.4) if word else .2; on=t>a; k=ease((t-a+.1)/.3)
    sky(c,top,bot); rays(c,t,W/2,900,'#ffffff',.11); c.drawRect(skia.Rect(0,1230,W,H),P('#0f172a',.45)); mb,mt=after if after and on else (ben,tim)
    ar=lambda n:tuple(lerp(x,y,k) for x,y in zip(ARM['down'],ARM[n]))
    person(c,BEN,290,G,1.,t,L=ar(bl),R=ar(br),mood=mb,look=.6,talk=speaks=='ben' and on,age=age); person(c,TIM,790,G,1.,t+.7,L=ar(tl),R=ar(tr),mood=mt,look=-.6,talk=speaks=='tim' and on,age=age*.9)
    if bub and on: bubble(c,330 if speaks=='ben' else 750,420,bub,t-a,min(84,int(1150/len(bub))))
    if label: chip(c,label,t-.1,230)
def hold(c,t,d,w,who='ben',thing=None,size=2.,word='',label='',lword='',mood='happy',after=None,top='#fb923c',bot='#f43f5e',talk='',age=0.,bub='',px=770,py=900):
    """one friend next to a big thing that pops up when `word` is spoken"""
    a=w(word,.3) if word else .25; on=t>a; z=back((t-a)/.4); sky(c,top,bot); rays(c,t,px,py,'#ffffff',.14); c.drawRect(skia.Rect(0,1230,W,H),P('#0f172a',.45))
    k=ease((t-a)/.3); tk=talk and w(talk,.6)<t<w(talk,.6)+1.6
    person(c,BEN if who=='ben' else TIM,270,G,1.05,t,L=ARM['hip'],R=(lerp(14,66,k),lerp(10,98,k)),mood=after if after and on else mood,look=.8,talk=bool(tk),age=age)
    if z>0: thing(c,px,py+math.sin(t*3)*12,size*max(.01,z),math.sin(t*2.2)*5)
    if bub and tk: bubble(c,330,420,bub,t-w(talk,.6),min(84,int(1150/len(bub))))
    if label: chip(c,label,t-(w(lword,.5) if lword else .1),230)
def debt(c,t,d,w,v0=2000,v1=2000,s0=.8,s1=1.3,label='',word='',lab='Bens Schulden',age=0.):
    z=ease(t/(d*.8)); room(c,'#ddd6fe','#6b7280',t,night=.45); monster(c,740,G+20,lerp(s0,s1,z),t)
    k=(t*.8)%1; h=person(c,BEN,225,G,1.,t,L=ARM['hip'],R=(66,98),mood='scared',look=.8,age=age)[1]; note(c,lerp(h[0],720,ease(k*1.5)),lerp(h[1]-20,G-230*lerp(s0,s1,z),ease(k*1.5)),k*90,max(.01,.95*(1-k)))
    counter(c,lerp(v0,v1,z),t,'#dc2626',lab=lab)
    if label: chip(c,label,t-w(word,.5),460,size=50)
def grow(c,t,d,w,v0=0,v1=17308,s0=.46,s1=.98,label='',who='tim',mood='happy',age=0.,lab='Tims Geld',sleep=False):
    z=ease(t/(d*.85)); room(c,t=t); rays(c,t,720,1100,'#fde68a',.14); s=lerp(s0,s1,z); pig(c,720,G+20,s,t,'laugh' if z>.95 or sleep else 'happy',squash=.03*math.sin(t*(3 if sleep else 9)))
    person(c,TIM if who=='tim' else BEN,235,G,1.,t,L=ARM['hip'] if sleep else (14,10),R=(14,10),mood='laugh' if z>.95 else mood,look=.7,age=age)
    for i in range(5): q=(t*.8+i*.2)%1; coin(c,700+math.sin(i*9)*120,480+q*(1290-300*s-480),24,t*6+i)
    counter(c,lerp(v0,v1,z),t,lab=lab); label and chip(c,label,t-.1,460,size=52)
def bars(c,t,d,w,ben=1.,tim=1.,bl='',tl='',bw='',tw='',mb='happy',mt='happy',age=0.,title=''):
    """the friends stand on pillars as high as their result"""
    sky(c,'#1e1b4b','#0e7490'); rays(c,t,W/2,900,'#ffffff',.06); c.drawRect(skia.Rect(0,1330,W,H),P('#020617',.6)); m=max(ben,tim)
    for who,x,v,lab,word,colr,mood in((BEN,300,ben,bl,bw,'#ef4444',mb),(TIM,780,tim,tl,tw,'#2563eb',mt)):
        a=w(word,.4) if word else .2; z=back((t-a)/.9); hh=60+420*v/m*max(0,z); rr(c,x-170,1330-hh,x+170,1332,12,P(colr)); rr(c,x-170,1330-hh,x+170,1350-hh,10,P('#ffffff',.3))
        if t>a: text(c,lab,x,1330-hh/2+22 if hh>130 else 1318,58,'#ffffff')
        up=t>a+.7 and mood=='laugh'; person(c,who,x,1330-hh,.62,t,L=ARM['up'] if up else ARM['down'],R=ARM['up'] if up else ARM['down'],mood=mood if t>a+.5 else 'calm',look=.5 if x<540 else -.5,age=age)
    if title: chip(c,title,t-.1,230)
def mattress(c,t,d,w,label='',word='',mood='smug',age=0.,talk='',bub='',shrink=False):
    room(c,'#e9d5ff','#a16207',t); k=ease(t/.5)*(1 if shrink else 1-ease((t-d*.6)/.4)); bed(c,715,G+30,1.25,60+110*k); tk=talk and w(talk,.6)<t
    person(c,BEN,215,G,1.,t,L=ARM['hip'],R=(lerp(14,62,k),lerp(10,80,k)),mood=mood,look=.8,talk=bool(tk),age=age)
    if bub and tk: bubble(c,330,420,bub,t-w(talk,.6),70)
    if label: chip(c,label,t-w(word,.4),300)
def prices(c,t,d,w,label='+ 2 % pro Jahr'):
    sky(c,'#fef9c3','#fdba74',1230); rr(c,90,1080,990,1240,10,P('#b45309')); c.drawRect(skia.Rect(0,1230,W,H),P('#78716c'))
    for i,(n,p) in enumerate((('Brot',2.0),('Kaffee',3.0),('Kino',9.0))):
        x=240+i*300; v=p*1.02**(20*ease(t/(d*.9)))
        if i==0: rr(c,x-95,930,x+95,1080,60,P('#d97706')); [c.drawLine(x-50+j*45,960,x-25+j*45,1000,P('#92400e',1,9)) for j in range(3)]
        elif i==1: cup(c,x,985,1.35)
        else: rr(c,x-90,960,x+90,1080,10,P('#dc2626')); text(c,'KINO',x,1040,50)
        s=1+.06*abs(math.sin(t*6+i)); rr(c,x-120,720,x+120,860,24,P('#ffffff')); text(c,n,x,770,38,'#64748b',w='Bold'); text(c,f'{v:.2f} €'.replace('.',','),x,836,58*s,'#dc2626')
    chip(c,label,t-w('Prozent',.6)+.4,300,'#dc2626')
