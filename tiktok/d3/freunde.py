"""Ben und Tim: zwei Freunde, 100 Euro"""
import base
from base import *  # noqa: F403
from base import at as when, fin, math, n, random

def office():
    box(mat('wallA',(88,160,200),.9),(0,2.2,2.5),(14,.1,6),0); skirt()
    box(mat('wood',(150,100,62),.5),(0,1.75,.45),(3.4,.6,.9),.03)
    for x in (-1.1,0,1.1): box(mat('monitor',(40,42,50),.3),(x,1.6,1.22),(.62,.06,.42),.03); box(mat('screen',(150,215,255),.3,emit=.6),(x,1.565,1.22),(.55,.01,.35),0); cyl(mat('monitor',(0,0,0)),.03,.03,.16,None,(x,1.65,.95))
    cyl(WHITE,.35,.35,.05,None,(0,2.12,2.75),(math.pi/2,0,0)); box(mat('black',(22,22,26)),(0,2.08,2.84),(.03,.02,.2),0); box(mat('black',(0,0,0)),(.07,2.08,2.75),(.15,.02,.03),0)
def shop():
    box(mat('wallB',(250,150,60),.9),(0,2.2,2.5),(14,.1,6),0); skirt()
    cols=[(230,60,80),(60,190,170),(250,215,70),(120,90,210),(255,255,255)]
    for j,z in enumerate((.75,1.45,2.15)):
        box(mat('wood',(150,100,62),.5),(0,1.9,z),(3.4,.45,.06),.015)
        for i in range(6):
            k=cols[(i*2+j)%5]; x=-1.4+i*.56; m=mat('ware%d'%((i*2+j)%5),k,.4)
            if (i+j)%3==0: box(m,(x,1.85,z+.19),(.34,.28,.3),.03)
            elif (i+j)%3==1: ball(m,(x,1.8,z+.12),(.1,.17,.09)); box(WHITE,(x,1.8,z+.045),(.18,.33,.035),.015); cyl(m,.08,.085,.13,None,(x,1.87,z+.2))
            else: box(mat('black',(22,22,26)),(x,1.85,z+.22),(.19,.03,.36),.02); box(mat('screen',(150,215,255)),(x,1.83,z+.22),(.16,.01,.31),0)
    text('SALE',mat('sale',(255,255,255),.4,emit=.5),(0,2.1,2.85),.62)
def home():
    box(mat('wallC',(70,170,125),.9),(0,2.2,2.5),(14,.1,6),0); skirt()
    box(WHITE,(1.05,2.12,2.1),(1.15,.08,1.25),.03); box(mat('sky',(165,220,255),.5,emit=.7),(1.05,2.09,2.1),(1.0,.05,1.1),0); box(WHITE,(1.05,2.06,2.1),(.05,.04,1.1),0); box(WHITE,(1.05,2.06,2.1),(1.0,.04,.05),0)
    cyl(mat('pot',(215,110,70),.7),.16,.22,.36,None,(-1.35,1.5,.18)); 
    for i in range(9): a=i*.7; o=ball(mat('leaf',(50,140,70),.6),(-1.35+math.cos(a)*.2,1.5+math.sin(a)*.2,.75+.12*(i%3)),(.07,.03,.34)); o.rotation_euler=(math.sin(a)*-.6,math.cos(a)*.6,0)
    cyl(mat('wood',(150,100,62)),.52,.52,.07,None,(.42,-.35,.62)); cyl(mat('wood',(150,100,62)),.06,.06,.6,None,(.42,-.35,.3)); cyl(mat('wood',(150,100,62)),.3,.26,.05,None,(.42,-.35,.025))
sets=[group(office),group(shop),group(home)]
ben=Man((250,205,170),(228,62,52),(52,70,100),(245,245,245),(205,80,30),'ben',-.52); tim=Man((222,168,125),(45,105,215),(120,80,50),(245,180,40),(48,30,24),'tim',.52,2)
def note(p): 
    e=empty((0,0,0),p); box(mat('note',(85,190,120),.6),(0,0,0),(.34,.015,.17),.006,e); box(mat('note2',(225,245,230),.6),(0,-.008,0),(.29,.012,.125),.004,e); text('100',mat('noteT',(30,120,65),.6),(0,-.017,0),.12,e,ext=.002); return e
nb,nt=note(ben.hand[0]),note(tim.hand[1])
for e in (nb,nt): e.location=(0,-.07,.1)
def bag(p,rgb,nm):
    e=empty((0,-.02,-.05),p); m=mat(nm,rgb,.5); box(m,(0,0,-.32),(.34,.17,.4),.012,e)
    for y in (-.05,.05):
        bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.01,location=(0,y,-.11),rotation=(math.pi/2,0,0)); _=bpy.context.object; _.data.materials.append(WHITE); _.parent=e
    return e
b1=bag(ben.hand[1],(120,90,210),'bag1')
ph=empty((0,-.08,.1),ben.hand[0]); box(mat('black',(22,22,26)),(0,0,0),(.17,.025,.32),.02,ph); box(mat('screen',(150,215,255)),(0,-.014,0),(.145,.006,.28),0,ph)
pig=empty((.42,-.35,.655)); PK=mat('pig',(250,150,175),.35); ball(PK,(0,0,.29),(.33,.25,.25),pig); ball(PK,(-.27,-.06,.33),(.19,.18,.18),pig); ball(mat('snout',(235,115,145),.4),(-.43,-.1,.31),(.05,.08,.065),pig)
for q in (-.03,.03): ball(mat('pignose',(150,50,80)),(-.475,-.1+q,.315),.013,pig)
for y in (-.2,.04): ball(mat('black',(0,0,0)),(-.375 if y<0 else -.38,y,.4),(.022,.022,.03),pig)
for y in (-.13,.08): o=cyl(PK,.06,.0,.12,pig,(-.24,y,.52))
for x in (-.17,.17):
    for y in (-.12,.12): cyl(PK,.065,.06,.14,pig,(x,y,.07))
box(mat('pignose',(0,0,0)),(0,0,.535),(.16,.035,.02),.004,pig)
coins=[]
for i in range(7):
    e=empty((.42,-.35,1.2)); G=mat('gold',(255,200,60),.25,.7); cyl(G,.085,.085,.025,e,rot=(math.pi/2,0,0)); text('€',mat('gold2',(190,120,10),.4),(0,-.014,0),.12,e,ext=.003); coins.append(e)
def put(t):
    k=max(i for i in range(4) if t>=T[i] or i==0); u=t-T[k]; L=T[k+1]-T[k]; g=u/L; m=talk(t)
    st=[0,0,1,2][k]
    for i,s in enumerate(sets):
        for o in s: o.hide_render=i!=st
    for man,on in ((ben,k!=3),(tim,k!=2)): show(man.root,on)
    show(nb,k==1); show(nt,k==1); show(b1,k==2); show(ph,k==2); show(pig,k==3)
    for e in coins: show(e,False)
    if k==0:
        wv=math.sin(u*9)*.1
        h=smooth(.15,.6,u)
        ben.root.location.x=-.52; tim.root.location.x=.52
        ben.pose(t,hl=(-.4-.14*h+wv*h,-.12,.1+.85*h),look=(.3*smooth(1.2,1.6,u),0),turn=.12,smile=1,brow=.6,jump=abs(math.sin(u*5))*.07*(u<1.25))
        h2=smooth(1.1,1.6,u); tim.pose(t,hr=(.4+.14*h2-wv*h2,-.12,.1+.85*h2),look=(-.3*smooth(.5,.9,u)*(1-smooth(2,2.4,u)),0),turn=-.12,smile=.9,brow=.4)
        look((0,-6.6+.9*g,1.5),(0,0,1.06))
    if k==1:
        h=smooth(.2,.7,u)
        ben.pose(t,hl=(-.38,-.3,.15+.5*h+math.sin(u*6)*.03),look=(-.35*h*(1-smooth(2,2.4,u)),.1*h),turn=.1,smile=1,brow=1*h)
        tim.pose(t,hr=(.38,-.3,.15+.5*h+math.sin(u*5+1)*.03),look=(.35*h*(1-smooth(2.2,2.6,u)),.1*h),turn=-.1,smile=.7,brow=.3)
        look((math.sin(g*2-1)*.5,-5.2,1.45),(0,0,1.12))
    if k==2:
        x=-1.5+1.5*smooth(0,1.4,u); wk=u*9 if u<1.3 else 0
        ben.root.location.x=x; f=smooth(1.2,1.5,u); up=smooth(1.5,2,u)
        ben.pose(t,hl=(-.4+.05*up,-.25-.05*up,.15+.62*up),hr=(.46,-.12,.12+.45*up+abs(math.sin(u*5))*.05*up),turn=1.1*(1-f),look=(-.25*up,0),smile=1,brow=1,walk=wk,jump=abs(math.sin((u-1.4)*6))*.13*(u>1.4)*(u<2.9),talk=0)
        look((.2-.3*g,-5.3+.9*g,1.35),(0,0,1.05))
    if k==3:
        tim.root.location.x=-.38; cyc=(u%1.15)/1.15; i=int(u/1.15)
        d=smooth(0,.35,cyc)-smooth(.7,1,cyc)
        hz=.55+.32*d; tim.pose(t,hr=(.5+.1*d,-.32,hz),hl=(-.36,-.1,.1),turn=.25,look=(.3,.12),smile=1,brow=.5)
        e=coins[0]; show(e,True); z=1.55+.05*d; fall=smooth(.35,.62,cyc)
        e.location=(.34+.08*min(1,fall*2),-.37,1.72-.0*d-fall*.55) ; show(e,cyc>.08 and fall<.97); e.rotation_euler=(0,0,cyc*9)
        sq=math.exp(-((cyc-.66)/.07)**2); gr=1+.07*(i+smooth(.6,.8,cyc)); pig.scale=(gr*(1+.07*sq),gr*(1+.07*sq),gr*(1-.1*sq)); pig.rotation_euler=(0,0,.35+math.sin(u*3)*.03)
        look((.05,-4.9+.5*g,1.5),(.05,0,1.05))

base.run(put)
