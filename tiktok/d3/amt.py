"""Ali gegen das Finanzamt"""
import base
from base import *  # noqa: F403
from base import at as when, fin, math, n, random

def cube(nm,rgb,loc,size,bev=.02,parent=None,**k): return box(mat(nm,rgb,k.pop('r',.5),emit=k.pop('e',0)),loc,size,bev,parent,**k)
def flat():
    cube('wallF',(235,120,95),(0,2.2,2.5),(14,.1,6),0); skirt()
    S=(60,120,130); cube('sofa',S,(-1.25,1.55,.32),(1.9,.75,.4),.1); cube('sofa',S,(-1.25,1.9,.75),(1.9,.28,.75),.12)
    for x in (-2.2,-.3): cube('sofa',S,(x,1.5,.5),(.24,.8,.6),.1)
    cube('kissen',(250,200,70),(-1.7,1.55,.7),(.42,.18,.4),.08,rot=(-.2,.15,0))
    for x,c in ((-1.6,(90,170,220)),(-.85,(250,210,90))): cube('frame',(245,245,240),(x,2.12,1.95),(.5,.05,.62),.015); cube('bild%d'%(x*10),c,(x,2.085,1.95),(.4,.02,.52),0)
    cyl(mat('pot',(240,240,240),.5),.15,.2,.34,None,(1.9,1.6,.17))
    for i in range(9): q=i*.7; o=ball(mat('leaf',(50,140,70),.6),(1.9+math.cos(q)*.2,1.6+math.sin(q)*.2,.75+.13*(i%3)),(.07,.03,.36)); o.rotation_euler=(math.sin(q)*-.6,math.cos(q)*.6,0)
def bath():
    cube('wallB2',(120,205,215),(0,2.2,2.5),(14,.1,6),0)
    for i in range(-8,9): cube('fuge',(225,245,247),(i*.5,2.14,1.5),(.02,.02,6),0)
    for j in range(10): cube('fuge',(0,0,0),(0,2.14,.25+j*.5),(14,.02,.02),0)
def office():
    cube('wallO',(150,160,175),(0,2.2,2.5),(14,.1,6),0); skirt()
    cube('schild',(40,60,110),(.1,2.1,2.35),(2.3,.06,.45),.02); text('FINANZAMT',WHITE,(.1,2.06,2.35),.33)
    for x in (-1.9,1.75): 
        cube('schrank',(110,120,135),(x,1.75,.85),(.75,.6,1.7),.03)
        for z in (.35,.85,1.35): cube('fach',(140,150,165),(x,1.44,z),(.64,.03,.42),.01); cube('griff',(60,65,75),(x,1.41,z+.08),(.2,.03,.03),.01)
Fl,Ba,Of=group(flat),group(bath),group(office)
# things
tv=empty((.95,.5,0)); cube('tvt',(120,80,50),(0,0,.22),(1.1,.5,.44),.03,tv); cube('tvg',(30,32,38),(0,0,.95),(1.15,.14,.82),.05,tv); scr=cube('tvs',(120,200,240),(0,-.07,.97),(1.02,.02,.66),0,tv,e=.35)
tve=[]
for q in (-.2,.2): ball(WHITE,(q,-.1,1.08),(.1,.04,.12),tv); tve.append(ball(mat('black',(22,22,26),.3),(q,-.135,1.07),(.045,.02,.055),tv))
tvm=ball(mat('mouth',(95,20,30),.5),(0,-.09,.84),(.14,.03,.05),tv)
o=cyl(mat('tie',(200,40,45),.5),.1,.035,.42,tv,(0,-.28,.38)); ball(mat('tie',(0,0,0)),(0,-.2,.6),(.07,.05,.05),tv)
badge=empty((.36,-.12,.72),tv); cube('white',(0,0,0),(0,0,0),(.42,.02,.16),.01,badge); text('MITARBEITER',mat('ink',(30,30,35),.6),(0,-.014,0),.058,badge,ext=.002)
desk=empty((0,0,0)); cube('tisch',(165,110,68),(0,0,.62),(1.5,.62,.07),.02,desk)
for x in (-.66,.66): cube('tisch',(0,0,0),(x,0,.3),(.08,.5,.6),.02,desk)
lap=empty((-.38,-.05,.66),desk); cube('lap',(70,74,84),(0,0,.015),(.42,.28,.025),.01,lap); cube('lap',(0,0,0),(0,.16,.16),(.42,.025,.28),.01,lap,rot=(-.2,0,0))
tel=empty((.45,-.05,.66),desk); cube('tel',(200,40,45),(0,0,.06),(.26,.2,.11),.04,tel); q=cyl(mat('tel',(0,0,0)),.03,.03,.3,tel,(0,0,.15),(0,math.pi/2,0))
for x in (-.14,.14): ball(mat('tel',(0,0,0)),(x,0,.14),(.05,.06,.045),tel)
sek=empty((0,-.33,.5),desk); cube('white',(0,0,0),(0,0,0),(.72,.02,.17),.01,sek); sekT=text('SEKRETÄRIN',mat('ink',(0,0,0)),(0,-.014,0),.11,sek,ext=.002); chefT=text('CHEFIN',mat('ink',(0,0,0)),(0,-.014,0),.11,sek,ext=.002)
tub=empty((0,0,0)); o=ball(WHITE,(0,0,.5),(.95,.5,.44),tub)
for p in o.data.vertices: p.co.z=min(.0,p.co.z); q=max(0,-p.co.z); p.co.x*=1+.25*q; p.co.y*=1+.25*q
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.055,location=(0,0,.52)); o=fin(WHITE,tub); o.scale=(.95,.5,1.1); ball(mat('wasser',(110,200,240),.1),(0,0,.5),(.9,.45,.05),tub)
r_=random.Random(2)
for i in range(22): q=r_.uniform(0,6.28); R=r_.uniform(.35,.95); ball(mat('schaum',(255,255,255),.6),(math.cos(q)*.8*R,math.sin(q)*.38*R,.55),r_.uniform(.06,.12),tub)
pl=empty((-.1,-.52,.28),tub); cube('white',(0,0,0),(0,0,0),(.62,.03,.17),.01,pl); text('ALI-1',mat('ink',(0,0,0)),(.03,-.02,0),.15,pl,ext=.002); cube('eu',(30,70,170),(-.275,-.006,0),(.06,.03,.16),.004,pl); pl.rotation_euler=(.25,0,0)
bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.025,location=(.34,-.12,.86),rotation=(.3,.95,0)); fin(mat('black',(0,0,0)),tub); cyl(mat('black',(0,0,0)),.02,.02,.3,tub,(.43,-.1,.7),(0,-.6,0))
feet=[ball(mat('gold',(255,200,60),.25,.7),(x,y,.06),(.08,.08,.07),tub) for x in (-.6,.6) for y in (-.25,.25)]
wheels=[]
for x in (-.62,.62):
    w_=empty((x,-.42,.02),tub); cyl(mat('black',(0,0,0)),.2,.2,.13,w_,rot=(math.pi/2,0,0)); cyl(mat('felge',(210,215,220),.25,.8),.11,.11,.15,w_,rot=(math.pi/2,0,0))
    for q in range(3): cube('black',(0,0,0),(0,-.08,0),(.19,.01,.025),0,w_,rot=(0,q*1.047,0))
    wheels.append(w_)
door=empty((.95,1.9,0)); cube('dr',(250,250,250),(0,.06,1.15),(1.25,.12,2.3),.02,door); hole=cube('flur',(120,105,95),(0,-.005,1.1),(1.05,.02,2.15),0,door); dl=empty((-.5,-.03,0),door); cube('tuer',(70,110,80),(.5,0,1.08),(1.0,.06,2.1),.02,dl); ball(mat('gold',(0,0,0)),(.9,-.06,1.02),.05,dl)
ali=Man((214,160,118),(34,36,44),(34,36,44),(250,250,250),(24,18,17),'ali',0)
uwe=Man((246,200,175),(95,100,115),(70,75,88),(40,35,32),(165,165,170),'amt',0,5)
cat=Cat()
case=empty((0,-.02,-.05),uwe.hand[0]); cube('koffer',(105,65,40),(0,0,-.2),(.14,.5,.32),.03,case); 
wurst=empty((0,-.06,.1),uwe.hand[1]); cyl(mat('glasw',(205,120,105),.35),.1,.1,.17,wurst); cyl(mat('deckel',(200,40,45),.4),.105,.105,.04,wurst,(0,0,.1)); cube('white',(0,0,0),(0,-.1,0),(.15,.01,.09),.004,wurst); text('WURST',mat('ink',(0,0,0)),(0,-.108,0),.045,wurst,ext=.001)
brief=empty((0,-.08,.16),ali.hand[1]); cube('white',(0,0,0),(0,0,.1),(.36,.012,.48),.004,brief); text('FINANZAMT',mat('rot',(190,30,35),.5),(0,-.01,.28),.05,brief,ext=.001)
for i in range(5): cube('ink',(0,0,0),(-.03*(i%2),-.008,.2-.06*i),(.26-.06*(i%2),.002,.012),0,brief)
futter=empty((0,-.1,.08),ali.hand[1]); cyl(mat('dose',(60,140,210),.3,.3),.12,.12,.2,futter); text('KATZE',WHITE,(0,-.125,0),.065,futter,ext=.004)
lamp=empty((.15,-.1,1.75)); cyl(mat('lampe',(40,90,60),.4),.3,.08,.22,lamp); ball(mat('birne',(255,240,190),.3,emit=4),(0,0,-.08),.09,lamp); cyl(mat('black',(0,0,0)),.01,.01,1.5,lamp,(0,0,.85))
L0=[o for o in bpy.data.objects if o.type=='LIGHT']; E0=[o.data.energy for o in L0]
sl=bpy.data.lights.new('s','SPOT'); sl.energy=0; sl.spot_size=1.3; sl.color=(1,.9,.65); so=bpy.data.objects.new('s',sl); sc.collection.objects.link(so); so.location=(.15,-.25,2.3)
ALL=dict(tv=tv,desk=desk,tub=tub,door=door,ali=ali.root,uwe=uwe.root,cat=cat.root,brief=brief,futter=futter,lamp=lamp,wurst=wurst,case=case)
def put(t):
    k=max(i for i in range(9) if t>=T[i] or i==0); u=t-T[k]; L=T[k+1]-T[k]; g=u/L; m=talk(t); beat=abs(math.sin(u*6.5)); a=ali
    at=lambda w,d=0: when(k,w,d)
    def scene(st,*names):
        for s in (Fl,Ba,Of):
            for o in s: o.hide_render=s is not st
        for n_,e in ALL.items(): show(e,n_ in names)
        # things held by a hidden hand stay hidden
        for o in cat.glass.children: o.hide_render=True
        if 'tub' in names:
            for l in ali.leg:
                for o in (l.u,l.j,l.t,l.d,*l.u.children,*l.d.children): o.hide_render=True
            for f in ali.foot: show(f,False)
    dark=1; sl.energy=0
    a.root.location=(0,0,0); a.root.rotation_euler=(0,0,0); lamp.rotation_euler=(0,0,0)
    if k==0:
        h=smooth(at('beschweren.',1.6)-.3,at('beschweren.',1.6),u); p=smooth(at('Finanzamt!',3)-.4,at('Finanzamt!',3),u); scene(Fl,'ali','brief')
        a.pose(t,hl=(-.43,-.3,.3+.38*h*beat),hr=(.4,-.35,.15+.5*p+.06*beat*p),look=(.3*p*(1-smooth(L-.6,L-.3,u)),0),talk=m,brow=.5-1.5*h,smile=-.7,jump=.05*beat*p); look((.05,-5.6+1.2*g,1.5),(.05,0,1.1))
    if k==1:
        scene(Fl,'ali','tv'); tv.location=(.62,.15,0); M_=at('Mitarbeiter!',2.9); j=smooth(M_-.1,M_+.15,u); a.root.location.x=-.55
        a.pose(t,hr=(.5,-.2,.4+.1*beat),hl=(-.4,-.25,.2+.5*j),turn=.25,look=(.35*(1-j),0),talk=m,brow=.9,smile=1)
        tv.location.z=abs(math.sin(u*7))*.07*j; tv.rotation_euler=(0,math.sin(u*7)*.04*j,0); badge.scale=(1+.35*math.exp(-max(0,u-M_)*4)*(u>M_),)*3
        for q,e in zip((-.2,.2),tve): e.location.x=q-.035+.07*smooth(1.5,1.8,u)*(1-j)+.035*j
        tvm.scale=(.14,.03,.02+.06*j); look((.3,-6.5+.8*g,1.45),(.3,0,1.0))
    if k==2:
        B=at('meine#2',2.7)-.15
        if u<B:
            scene(Fl,'desk','cat'); desk.location=(0,-.3,0); cat.root.location=(.02,.0,.62); show(sekT,True); show(chefT,False)
            for o in cat.glass.children: o.hide_render=False
            cat.pose(t,look=(math.sin(u*2.2)*.25,.12),hop=abs(math.sin(u*8))*.02); look((.02,-4.1+.3*u,1.2),(0,0,.68))
        else:
            v=u-B; scene(Ba,'ali','tub'); bump=abs(math.sin(v*9))*.05; tub.location=(0,0,bump); tub.rotation_euler=(0,math.sin(v*9)*.03,0)
            for w_ in wheels: show(w_,False)
            a.root.location=(-.2,.05,-.35+bump); st=math.sin(v*5)*.12
            a.pose(t,hr=(.42,-.3,.48+st),hl=(.3,-.42,.55-st),turn=.5,look=(-.3*math.sin(v*2),0),talk=m,brow=.9,smile=1,tilt=st*.5); look((0,-5.2+.3*v,1.45),(0,0,.95))
    if k==3:
        B=at('Ich',4)-.15; N_=at('Noch',5.5)-.1
        if u<N_:
            scene(Fl,'ali','brief'); r=smooth(B,B+.3,u)
            a.pose(t,hr=(.36,-.46,.22),hl=(-.38,-.25,.2+.6*r*(.7+.3*beat)),look=(.22*(1-r),.18*(1-r)),talk=m,brow=-.2-.9*r,smile=-.9); look((.05,-4.3+.5*g,1.5),(.05,0,1.18))
        else:
            v=u-N_; scene(Ba,'ali','tub'); x=-2.6+2.6*smooth(0,.7,v); bump=abs(math.sin(v*12))*.05; tub.location=(x,0,.18+bump); tub.rotation_euler=(0,-.12*(1-smooth(0,.9,v)),0)
            for w_ in wheels: w_.rotation_euler=(0,x*5,0)
            a.root.location=(x-.2,.05,-.17+bump); a.pose(t,hr=(.42,-.3,.5),hl=(-.45,-.1,1.05),turn=.35,talk=max(m,.5),brow=-.6,smile=1); look((0,-5.2,1.5),(0,0,1.05))
    if k==4:
        scene(Fl,'ali','uwe','door','case'); K1=at('klopft',.3); op=smooth(at('Uwe',1.3)-.3,at('Uwe',1.3)+.2,u); kn=math.exp(-((u*6)%2)*3)*(u<1.2)*.02
        door.location=(.72+kn,1.3,0); dl.rotation_euler=(0,0,-1.9*op); uwe.root.location=(.78,1.1-.35*op,0)
        show(uwe.root,op>.6); show(case,op>.6); show(wurst,False); hole.hide_render=False
        uwe.pose(t,hl=(-.4,-.12,.05),turn=-.25,look=(-.3,0),smile=-.3,brow=-.3)
        a.root.location=(-.55,-.1,0); w3=at('Katze',4); q=smooth(w3-.2,w3,u); a.pose(t,hl=(-.4,-.3,.2+.45*q*beat),hr=(.42,-.25,.25+.4*q),turn=.6*(1-q),look=(.5*(1-q),0),talk=m,brow=1-1.6*q,smile=-.6); look((.1,-5.6+.5*g,1.5),(.1,0,1.1))
    if k==5:
        S_=at('Uwe',2)-.1; s_=u>=S_; W2=at('Leberwurst',3.6); r=smooth(W2-.25,W2,u); scene(Fl,'ali','uwe','case','wurst','cat'); a.root.location=(-.62,0,0); uwe.root.location=(.62,0,0)
        cat.root.location=(0,-.75,0); cat.pose(t,look=(.45*r,-.25*r),hop=.04*r*beat,talk=r*beat)
        a.pose(t,hr=(.5,-.3,.55) if not s_ else (.38,-.15,.15),hl=(-.38,-.25,.3+.3*beat*(not s_)),turn=.35,look=(.3,0),talk=m if not s_ else .0+.6*r,brow=-1 if not s_ else .2+r,smile=-.8)
        uwe.pose(t,hr=(.3,-.42,.25+.5*r),hl=(-.4,-.12,.05),turn=-.25,look=(-.25,0),talk=m if s_ else 0,brow=.8*r,smile=.3+.7*r); look((.02,-6+.5*g,1.45),(.02,0,1.0))
    if k==6:
        scene(Fl,'ali','uwe','desk','cat','lamp'); dark=.13; sl.energy=230; desk.location=(.15,-.15,0); show(sek,False); show(lap,False); show(tel,False)
        cat.root.location=(.15,-.12,.66); cat.pose(t,look=(0,-.05),talk=(.3+.7*beat) if u>at('Hat',1.2) else 0,hop=.015*beat); lamp.rotation_euler=(0,math.sin(u*3)*.12,0)
        so.location.x=.15-math.sin(u*3)*.1; uwe.root.location=(.95,.4,0); uwe.pose(t,hr=(.2,-.35,.45),turn=-.5,look=(-.3,.1),brow=.5,smile=.8)
        b_=smooth(at('Sogar',3),at('Sogar',3)+.2,u); a.root.location=(-.75,.3,0); a.pose(t,hl=(-.33-.05*b_,-.15,.2+.95*b_),hr=(.33+.05*b_,-.15,.2+.95*b_),turn=.35,look=(.25*(1-b_),0),talk=m,brow=1,smile=-1); look((.08,-6.1+.8*g,1.55),(.08,0,1.05))
    if k==7:
        F=at('Und',2.3); f=smooth(F-.1,F+.3,u); scene(Of,'ali','desk','cat','futter'); desk.location=(.5,.1,0); show(sekT,False); show(chefT,True); cat.root.location=(.5,.3,.62)
        for o in cat.glass.children: o.hide_render=False
        cat.pose(t,look=(-.35*f,.05),hop=.01*beat,talk=.5*beat*(u<F)); a.root.location=(-.78,-.25,0)
        a.pose(t,hr=(.36,-.42,.2+.5*f),hl=(-.4,-.25,.2+.65*f*(.6+.4*beat)),turn=.5*(1-f),look=(.4*(1-f),0),talk=m,brow=-1.1*f,smile=-1); look((-.05,-6.5+.5*g,1.5),(-.05,0,1.05))
    if k==8:
        h=smooth(at('Schreib',1.9)-.2,at('Schreib',1.9)+.15,u); scene(Fl,'ali','cat'); a.root.location.x=-.12; cat.root.location=(.62,-.35,0); cat.pose(t,look=(-.3*(1-h),-.1),hop=.01)
        a.pose(t,hl=(-.4,-.28,.3+.35*beat*(1-h)),hr=(.34-.1*h,-.3-.2*h,.35+.2*h+.06*beat*h),talk=m,brow=.7-1.3*h,smile=1); look((.08,-4.9+.4*g,1.5),(.08,0,1.12))
    for o,e in zip(L0,E0): o.data.energy=e*dark
    n[1].default_value=.55*(dark if dark==1 else .3)

base.run(put)
