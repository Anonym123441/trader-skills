"""Ali und der Pfandautomat"""
import base
from base import *  # noqa: F403
from base import at as when, fin, math, n, random

def market():
    box(mat('wallM',(95,175,205),.9),(0,2.2,2.5),(14,.1,6),0); skirt()
    cols=[(230,60,80),(60,190,110),(250,200,60),(120,90,210),(255,130,50)]
    for j,z in enumerate((.35,.95,1.55,2.15)):
        box(WHITE,(-1.1,1.95,z),(3.0,.4,.05),.01)
        for i in range(11):
            q=(i*3+j*2)%5; cyl(mat('w%d'%q,cols[q],.35),.085,.085 if j%2 else .05,.34,None,(-2.45+i*.27,1.9,z+.2))
def auto():
    G=mat('auto',(238,240,244),.35); box(G,(1.05,.55,1.05),(1.25,1.0,2.1),.06); box(mat('autoB',(35,140,80),.5),(1.05,.04,1.83),(1.1,.04,.34),.02); text('PFAND',WHITE,(1.05,0.0,1.83),.25)
    bpy.ops.mesh.primitive_torus_add(major_radius=.2,minor_radius=.04,location=(.85,.03,1.02),rotation=(math.pi/2,0,0)); fin(mat('black',(22,22,26)))
    cyl(mat('hole',(8,8,10),.9),.2,.2,.03,None,(.85,.04,1.02),(math.pi/2,0,0)); box(mat('black',(0,0,0)),(1.32,.03,.85),(.3,.04,.05),.01)
sets=[group(market),group(auto)]
red=group(lambda:box(mat('scrR',(225,45,45),.4,emit=.7),(1.38,.03,1.2),(.42,.05,.34),.02)); grn=group(lambda:box(mat('scrG',(50,185,90),.4,emit=.6),(1.38,.03,1.2),(.42,.05,.34),.02))
X=group(lambda:[box(WHITE,(1.38,0.0,1.2),(.26,.02,.05),.005,rot=(0,a,0)) for a in (.785,-.785)]); OK=group(lambda:text('OK',WHITE,(1.38,0,1.2),.17))
VOLL=group(lambda:text('VOLL',WHITE,(1.38,0,1.2),.145))
ali=Man((214,160,118),(34,36,44),(34,36,44),(250,250,250),(24,18,17),'ali',-.45)
uwe=Man((246,200,175),(240,240,240),(70,80,100),(60,50,45),(165,165,170),'uwe',0,5)
ben=Man((250,205,170),(228,62,52),(52,70,100),(245,245,245),(205,80,30),'ben',-1,1); tim=Man((222,168,125),(45,105,215),(120,80,50),(245,180,40),(48,30,24),'tim',-1.6,2)
def bottle(p,nm='pet',rgb=(70,190,120)):
    e=empty((0,0,0),p); m=mat(nm,rgb,.15); cyl(m,.07,.07,.24,e); cyl(m,.07,.028,.1,e,(0,0,.17)); cyl(mat('cap',(230,60,50),.4),.032,.032,.04,e,(0,0,.235)); cyl(WHITE,.072,.072,.09,e,(0,0,.01)); return e
bt=bottle(None); sack=empty((-.95,-.25,0)); box(mat('ikea',(40,90,200),.6),(0,0,.25),(.62,.42,.5),.06,sack)
for i in range(9): q=bottle(sack,'pet%d'%(i%3),[(70,190,120),(120,190,240),(235,235,235)][i%3]); q.location=(-.2+.2*(i%3),-.12+.12*(i//3),.52+.05*(i%2)); q.rotation_euler=(.3*((i%3)-1),.35*((i//3)-1),0)
chair=group(lambda:[box(mat('crate',(200,60,50),.6),(0,.1,.3),(.75,.5,.6),.03),box(mat('wood',(150,100,62),.5),(.75,0,.62),(.5,.5,.05),.02),cyl(mat('wood',(0,0,0)),.04,.04,.6,None,(.75,0,.3)),cyl(WHITE,.09,.08,.03,None,(.75,-.05,.66))])
mug=empty((0,-.09,.06),uwe.hand[0]); cyl(mat('mug',(70,130,220),.3),.075,.065,.15,mug)
bon=empty((0,-.07,.13),ali.hand[1]); box(WHITE,(0,0,.05),(.24,.01,.34),.003,bon); text('0,08 €',mat('ink',(30,30,35),.6),(0,-.008,.09),.085,bon,ext=.001); text('PFAND',mat('ink',(0,0,0)),(0,-.008,.17),.045,bon,ext=.001)

def put(t):
    k=max(i for i in range(8) if t>=T[i] or i==0); u=t-T[k]; L=T[k+1]-T[k]; g=u/L; m=talk(t); W=WT.get
    at=lambda w,d=0: when(k,w,d)
    for s in sets: 
        for o in s: o.hide_render=False
    for s in (red,grn,X,OK,VOLL,chair): 
        for o in s: o.hide_render=True
    def on(*ss):
        for s in ss:
            for o in s: o.hide_render=False
    for o in sets[1]: o.hide_render=k in (0,5,6,7) and k!=0
    if k==5: on(chair)
    show(ali.root,k!=5); show(uwe.root,k==5); show(mug,k==5); show(ben.root,k==3); show(tim.root,k==3); show(bt,k in (1,2)); show(sack,k in (0,1,2,3)); show(bon,k==6)
    a=ali; a.root.location=(-.35,0,0); beat=abs(math.sin(u*6.5))
    if k==0:
        on(grn,OK); h=smooth(at('beschweren.',1.6)-.3,at('beschweren.',1.6),u); p=smooth(at('Pfandautomaten!',3)-.5,at('Pfandautomaten!',3),u)
        a.pose(t,hl=(-.42,-.3,.3+.3*h*beat),hr=(.42+.12*p,-.3+.2*p,.3+.35*h*beat*(1-p)+.3*p),look=(.45*p,-.05),talk=m,brow=-.8*h,turn=.15*p,smile=.6-1.2*h)
        look((.42,-6.3+.9*g,1.5),(.42,0,1.1))
    if k in (1,2):
        # the bottle goes in and comes out again every time
        ts=[at('Nicht#1',1.6)] if k==1 else [at('Nicht#1',1),at('Nicht#2',3)]
        a.root.location.x=.05; rej=0; wait=0
        for q in ts: rej=max(rej,math.exp(-max(0,u-q)*1.6)*(u>=q)); wait=max(wait,smooth(q-.55,q-.25,u)*(u<q))
        out=smooth(0,.35,1-rej) if rej else 1
        on(red,X) if rej>.18 else on(grn,OK)
        hx=.6-.1*rej; hand=(.42+.2*wait,-.28+.12*wait,.3+.06*wait)
        stroke=(k==2 and ts[0]+.7<u<ts[1]-.5); 
        a.pose(t,hr=hand,hl=(.18+math.sin(u*8)*.1,-.42,.5) if stroke else (-.38,-.25,.25+.35*rej),turn=.55,look=(.35-.6*rej,-.02),talk=m,brow=-1 if rej>.2 else (.8 if stroke else .1),smile=-.8 if rej>.2 else .9,tilt=.15*stroke)
        bpy.context.view_layer.update(); hp=a.hand[1].matrix_world.translation.copy(); hole=V((.85,-.1,1.02)); q=smooth(.2,1,wait); pop=max(0,min(1,(1-rej)*2.2)) if rej else 1
        pos=(hp+V((0,-.06,.08))).lerp(hole,q if not rej else 0); pos.z+=math.sin(pop*math.pi)*.35*(rej>0); 
        if rej: pos=hole.lerp(hp+V((0,-.06,.08)),pop)+V((0,-.25*math.sin(pop*math.pi),.35*math.sin(pop*math.pi)))
        bt.location=pos; spin=(u*7 if (k==2 and u<ts[0]-.6) else 0); bt.rotation_euler=(1.57*q*(not rej)-(1-pop)*7*(rej>0)*-1,0,spin) if not spin else (0,spin,0)
        look((.72,-5.3+.4*g,1.5),(.72,0,1.1))
    if k==3:
        on(red,X); a.root.location.x=.15; xs=at('atmen.',2.2); br=max(0,math.sin((u-xs+.7)*4.2))*(u>xs-.7)
        a.pose(t,hr=(.4,-.2,.2),turn=-.35,look=(-.5,0),talk=m*(u<xs),brow=.9,smile=-.7)
        for i,(man,x) in enumerate(((ben,-.72),(tim,-1.5))):
            man.root.location=(x,.35+.25*i,0); man.pose(t,turn=.35,look=(.2,-.15*br),talk=0 if br<.3 else .5,brow=-.8,smile=-.9,jump=.05*br); man.b.scale=(1+.13*br,1+.16*br,1+.03*br)
        sack.location=(-.28,-.75,0); look((-.55,-6.5+.3*g,1.5),(-.55,0,1.05))
    else: sack.location=(-.95,-.25,0)
    if k==4:
        v=at('Angenommen!',3); d=smooth(at('stecke',.4),at('hinein.',1.8),u); ok=u>=v; on(grn,OK) if ok else on(red,X)
        a.root.location=(.45+.4*d,-.55-.2*d,0); wig=math.sin(u*16)*.09*(d>.95)
        a.pose(t,hl=(-.5,-.42,.2+.3*d),hr=(.5,-.42,.2+.3*d),turn=.5+2.64*d+wig,lean=1.22*d,look=(.3*(1-d),0),talk=m*(d<.3),brow=.9,smile=.6,jump=.12*beat*ok)
        look((.55-.5*d,-4.6-.3*d,1.5),(.75,0,1.1))
    if k==5:
        sip=smooth(at('Uwe#2',1.4),at('Uwe#2',1.4)+.5,u)*(1-smooth(L-.35,L,u)); uwe.root.location=(0,-.05,-.1)
        uwe.pose(t,hl=(-.3+.16*sip,-.3-.14*sip,.38+.42*sip),hr=(.5,-.18,.18),look=(0,-.1*sip),brow=.2,smile=1); look((.25,-4.4+.5*g,1.35),(.2,0,1.0))
    if k==6:
        h=smooth(.1,.5,u); M=at('Meine',2.9); r=smooth(M-.1,M+.25,u); a.root.location.x=0
        a.pose(t,hr=(.36,-.38,.2+.46*h-.35*r),hl=(-.42,-.3,.25+.45*r*(.6+.4*beat)),look=(.35*(1-r)*h,0),talk=m,brow=1-1.9*r,smile=.2-1.1*r,tilt=.1*r); look((.1,-4.7+1.1*g,1.5),(.08,0,1.2))
    if k==7:
        h=smooth(at('Schreib',1.9)-.2,at('Schreib',1.9)+.15,u); a.root.location.x=0
        a.pose(t,hl=(-.4,-.28,.3+.3*beat*(1-h)),hr=(.34-.1*h,-.3-.2*h,.35+.2*h+.05*beat*h),look=(0,-.03),talk=m,brow=.7,smile=1); look((0,-4.7+.4*g,1.5),(0,0,1.15))

base.run(put)
