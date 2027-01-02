"""Figures of the 3D cartoons (Blender as a python module, `pip install bpy`): Man and Cat, built from simple shapes."""
import bpy, math, random
from mathutils import Vector as V, Matrix as M, Euler
def smooth(a,b,t):
    x=max(0,min(1,(t-a)/(b-a))); return x*x*(3-2*x)
def mat(name,rgb,rough=.55,metal=0,emit=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    c=[((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in rgb]+[1]
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    return m
def fin(m,parent=None,sm=True):
    o=bpy.context.object; o.data.materials.append(m)
    if sm: bpy.ops.object.shade_smooth()
    if parent: o.parent=parent
    return o
def ball(m,loc=(0,0,0),s=(1,1,1),parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1,location=loc); o=fin(m,parent); o.scale=s if hasattr(s,'__len__') else (s,)*3; return o
def box(m,loc,size,bev=.03,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); fin(m,parent,False)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4
        for p in o.data.polygons: p.use_smooth=True
    return o
def cyl(m,r1=1,r2=1,h=1,parent=None,loc=(0,0,0),rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=r1,radius2=r2,depth=h,location=loc,rotation=rot); return fin(m,parent)
def empty(loc=(0,0,0),parent=None):
    o=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(o); o.location=loc; o.parent=parent; return o
def text(s,m,loc,size,parent=None,rot=(math.pi/2,0,0),ext=.02):
    bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object; o.data.body=s; o.data.size=size; o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.extrude=min(ext,size*.1); o.data.bevel_depth=min(.006,size*.018)
    o.data.materials.append(m); o.parent=parent; return o
def span(o,a,b):
    d=b-a; o.location=(a+b)/2; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.scale=(1,1,d.length)
class Limb:
    """Upper and lower part with a joint ball; the hand or foot goes to a target."""
    def __init__(s,ma,mb,r,l1,l2,parent):
        s.l1,s.l2=l1,l2; s.u=cyl(ma,r*1.12,r,1,parent); s.j=ball(ma,s=r,parent=parent); s.t=ball(ma,s=r*1.12,parent=parent); s.d=cyl(mb,r*.95,r*.8,1,parent)
    def to(s,a,b,pole):
        a,b,pole=V(a),V(b),V(pole); d=b-a; L=min(d.length,(s.l1+s.l2)*.999); b=a+d.normalized()*L
        x=(s.l1**2-s.l2**2+L*L)/(2*L); h=math.sqrt(max(0,s.l1**2-x*x)); n=d.normalized(); p=(pole-n*pole.dot(n)).normalized(); k=a+n*x+p*h
        span(s.u,a,k); span(s.d,k,b); s.j.location=k; s.t.location=a; return b
MEN = []
class Man:
    """Faces -Y. 1.9 units tall with a big head."""
    def __init__(s,skin,shirt,pants,shoe,hair,kind,x,seed=0):
        S=mat('skin'+kind,skin,.5); C=mat('shirt'+kind,shirt,.8); P=mat('pants'+kind,pants,.85); SH=mat('shoe'+kind,shoe,.4); H=mat('hair'+kind,hair,.6)
        W=mat('white',(250,250,250),.25); K=mat('black',(22,22,26),.3)
        MEN.append(s); s.root=empty((x,0,0)); s.b=empty((0,0,.72),s.root); b=s.b; s.seed=seed
        ball(C,(0,0,.34),(.27,.2,.36),b); ball(P,(0,0,.03),(.255,.195,.15),b); ball(C,(0,0,.1),(.272,.203,.1),b)
        cyl(S,.085,.085,.2,b,(0,0,.72))
        if kind=='ben':
            bpy.ops.mesh.primitive_torus_add(major_radius=.15,minor_radius=.055,location=(0,.03,.66)); fin(C,b)
            for q in (-.05,.05): cyl(W,.011,.011,.16,b,(q,-.2,.5),(.15,0,0))
            box(mat('pocket',(200,45,40),.8),(0,-.185,.2),(.26,.05,.13),.03,b)
        elif kind=='ali':
            ball(W,(0,-.045,.36),(.15,.172,.33),b); cyl(mat('gold',(255,200,60),.25,.7),.1,.1,.02,b,(0,-.02,.655),(.15,0,0))
            for q in (-.13,.13): box(mat('zip',(200,200,205),.3,.6),(q,-.172,.36),(.016,.03,.4),.006,b)
            bpy.ops.mesh.primitive_torus_add(major_radius=.13,minor_radius=.04,location=(0,.02,.66)); fin(C,b)
        elif kind=='amt':
            ball(W,(0,-.045,.4),(.13,.17,.3),b); q=cyl(mat('tie',(200,40,45),.5),.055,.02,.34,b,(0,-.215,.38)); q.rotation_euler=(.06,0,0); ball(mat('tie',(0,0,0)),(0,-.19,.59),(.04,.035,.035),b)
            for q in (-.055,.055): ball(W,(q,-.06,.67),(.075,.06,.035),b).rotation_euler=(0,.5*(1 if q>0 else -1),0)
        elif kind=='uwe':
            box(mat('apron',(35,125,75),.8),(0,-.19,.22),(.36,.05,.5),.02,b); text('UWE',W,(0,-.225,.4),.09,b,ext=.004)
        else:
            for q in (-.055,.055): ball(W,(q,-.06,.67),(.075,.06,.035),b).rotation_euler=(0,.5*(1 if q>0 else -1),0)
            for q in (.25,.38,.5): ball(W,(0,-.2 if q<.45 else -.185,q),.014,b)
        s.h=empty((0,0,.78),b); h=s.h
        ball(S,(0,0,.33),(.37,.34,.39),h); ball(S,(0,-.03,.17),(.31,.28,.2),h)
        for q in (-1,1): ball(S,(q*.37,.01,.3),(.06,.045,.085),h)
        s.nose=ball(mat('nose'+kind,tuple(max(0,int(c*.93)) for c in skin),.45),(0,-.36,.27),(.065,.07,.06),h)
        s.eyes=[];s.brow=[]
        for q in (-1,1):
            e=empty((q*.135,-.285,.38),h); ball(W,(0,0,0),(.1,.075,.115),e); p=ball(K,(0,-.062,0),(.05,.028,.058),e); g=ball(mat('shine',(255,255,255),.1,emit=1.5),(.02,-.088,.025),.014,e)
            lid=ball(S,(0,-.004,.0),(.106,.082,.12),e); s.eyes.append((e,p,g,lid))
            s.brow.append(box(H,(q*.135,-.345,.535),(.19,.055,.068) if kind=='ali' else (.15,.04,.04),.027 if kind=='ali' else .018,h))
        if kind=='tim':
            G=mat('glass',(25,25,30),.25)
            for q in (-1,1):
                bpy.ops.mesh.primitive_torus_add(major_radius=.125,minor_radius=.013,location=(q*.14,-.37,.375),rotation=(math.pi/2,0,0)); fin(G,h)
                cyl(G,.011,.011,.36,h,(q*.3,-.2,.38),(math.pi/2,0,-q*.33))
            cyl(G,.012,.012,.05,h,(0,-.375,.39),(0,math.pi/2,0))
        s.m=empty((0,-.33 if kind=='ali' else -.3,.125),h); ball(mat('mouth',(95,20,30),.5),(0,0,0),(.12,.05,.085),s.m); ball(W,(0,-.018,.045),(.088,.038,.022),s.m); ball(mat('tongue',(225,90,100),.4),(0,-.02,-.045),(.06,.034,.025),s.m)
        bpy.ops.curve.primitive_bezier_curve_add(); o=bpy.context.object; o.data.bevel_depth=.014; o.data.bevel_resolution=6; o.data.use_fill_caps=True; o.data.materials.append(mat('lip',(110,30,35),.5)); o.parent=h; o.location.y=-.03 if kind=='ali' else 0; s.smile=o
        r=random.Random(4)
        if kind=='ben':
            ball(H,(0,.07,.44),(.39,.33,.33),h)
            for i in range(26):
                a=r.uniform(0,2*math.pi); e=r.uniform(.15,1.45); d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))
                if d.y<-.35 and d.z<.75: continue
                c=cyl(H,.1,.0,.24,h,V((0,.05,.42))+V((d.x*.37,d.y*.33,d.z*.36))); c.rotation_euler=(d+V((.25,-.15,.35))).to_track_quat('Z','Y').to_euler()
            for i in range(6):
                c=cyl(H,.085,.0,.24,h,(-.24+i*.096,-.22-.05*math.sin(i/5*3.14),.68)); c.rotation_euler=(V((.35,-.55,.55))).to_track_quat('Z','Y').to_euler()
        elif kind=='ali':
            ball(H,(0,.075,.45),(.388,.335,.325),h)
            for i in range(70):
                a=r.uniform(0,2*math.pi); e=r.uniform(.35,1.5); d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))
                if d.y<-.3 and d.z<.66: continue
                ball(H,V((0,.04,.43))+V((d.x*.37,d.y*.34,d.z*.36)),r.uniform(.055,.085),h)
            ball(H,(0,.13,.24),(.33,.27,.26),h)
            for i in range(26): a=r.uniform(.25,2.9); ball(H,(math.cos(a)*.33,.1+math.sin(a)*.27,r.uniform(.08,.5)),r.uniform(.055,.08),h)
            BE=mat('beard',(30,22,20),.85)
            ball(BE,(0,-.005,.12),(.332,.3,.2),h); ball(BE,(0,-.06,.03),(.24,.245,.14),h)
            for q in (-1,1): z=ball(BE,(q*.325,-.06,.25),(.045,.07,.13),h)
            for q in (-.06,.06): z=ball(BE,(q,-.35,.2),(.085,.032,.03),h); z.rotation_euler=(0,.3*(1 if q>0 else -1),0)
            for q in (-.15,.15): ball(BE,(q,-.31,.1),(.03,.03,.1),h)
        elif kind in ('uwe','amt'):
            for q in (-1,1): ball(H,(q*.3,.1,.36),(.12,.2,.17),h)
            ball(H,(0,.25,.33),(.28,.14,.2),h)
            for q in (-.07,.07): z=ball(H,(q,-.345,.195),(.1,.045,.04),h); z.rotation_euler=(0,.3*(1 if q>0 else -1),0)
        else:
            ball(H,(0,.06,.45),(.395,.345,.335),h); q=ball(H,(.07,-.17,.68),(.27,.16,.11),h); q.rotation_euler=(.35,-.18,0); ball(H,(-.2,-.17,.64),(.13,.12,.1),h)
        s.arm=[Limb(C,S if kind=='ben' and False else C,.075,.27,.27,b) for _ in (0,1)]; s.leg=[Limb(P,P,.095,.34,.34,s.root) for _ in (0,1)]
        if kind=='ali':
            for L,r0 in ((s.arm,.075),(s.leg,.095)):
                for i,l in enumerate(L):
                    for part in (l.u,l.d):
                        for a in (-.35,.35):
                            z=box(W,(0,0,0),(.016,.016,.96),.004,part); z.location=((r0*1.03)*math.cos(a)*(-1 if i==0 else 1),r0*1.03*math.sin(a)-.0,0)
        s.hand=[]; s.foot=[]
        for q in (-1,1):
            a=empty((0,0,0),b); ball(S,(0,0,0),(.082,.07,.085),a); ball(S,(-q*.055,-.045,.025),(.03,.034,.045),a); s.hand.append(a)
            f=empty((0,0,0),s.root); ball(SH,(0,-.055,0),(.095,.17,.075),f); box(W,(0,-.055,-.055),(.17,.31,.035),.017,f); s.foot.append(f)
    def pose(s,t,hl=(-.36,-.05,.1),hr=(.36,-.05,.1),turn=0,lean=0,look=(0,0),talk=0,brow=0,smile=.35,jump=0,tilt=0,walk=0):
        """hl/hr: hands relative to the hips; x<0 is the viewer's left."""
        talk=0  # a narrator tells the story, the figures only act
        br=math.sin(t*2.6+s.seed)*.012; sway=math.sin(t*1.7+s.seed*2)*.018
        s.root.rotation_euler=(0,0,turn); s.root.location.z=jump; s.b.location=(sway,0,.72+br-abs(math.sin(walk))*.0); s.b.rotation_euler=(lean,sway*1.2,0)
        s.h.rotation_euler=(look[1]+math.sin(t*3.1+s.seed)*.03-talk*.05,tilt+math.sin(t*1.9+s.seed)*.05,look[0]+math.sin(t*1.3+s.seed)*.05)
        for i,q in enumerate((-1,1)):
            g=s.arm[i].to((q*.25,0,.53),(hl,hr)[i],(q*.8,.6,-.5)); s.hand[i].location=g
            w=math.sin(walk+(i*math.pi)); f=V((q*.13,w*.24,.08+max(0,math.cos(walk+i*math.pi))*.1*(1 if walk else 0)))
            k=s.leg[i].to((q*.12+sway,0,.72+br),f+V((0,0,.04)),(0,-1,0)); s.foot[i].location=f
            e,p,sh,lid=s.eyes[i]; p.location.x=-look[0]*.05*1+ .0; sh.location.x=.02-look[0]*.05
            bl=((t+s.seed*.7)%2.9); c=1 if bl<.12 else 0
            lid.scale=(.106,.082,.12) if c else (.09,.06,.1); lid.location=(0,-.008,0) if c else (0,.03,0)
            s.brow[i].location.z=.535+brow*.05; s.brow[i].rotation_euler=(0,q*(-.12-.25*brow)*-1 if brow>=0 else q*(.45)*brow*-1*-1,0)
        op=talk>.08; s.m.hide_render=not op
        for o in s.m.children: o.hide_render=not op
        s.smile.hide_render=op
        s.m.scale=(1.05-talk*.25,1,.25+talk*.9)
        p=s.smile.data.splines[0].bezier_points; w=.1+.03*abs(smile)
        for a,q in zip(p,(-1,1)):
            a.handle_left_type=a.handle_right_type='FREE'; a.co=(q*w,-.318,.13+smile*.05); a.handle_right=(q*w-(q*w*.6),-.375,.13-smile*.075); a.handle_left=a.handle_right
        p[1].handle_right=p[1].co; p[0].handle_left=p[0].co
        for i,q in enumerate((-1,1)):
            s.brow[i].location.z=.545+max(0,brow)*.045; s.brow[i].rotation_euler=(0,q*(.14+.1*brow if brow>=0 else .5*brow),0)

class Cat:
    """Sits facing -Y, .75 high."""
    def __init__(s,loc=(0,0,0),parent=None):
        F=mat('fur',(240,150,60),.7); W=mat('white',(250,250,250),.25); K=mat('black',(22,22,26),.3); P=mat('pignose',(230,110,130),.5)
        s.root=empty(loc,parent); r=s.root; ball(F,(0,.05,.2),(.19,.2,.23),r); ball(W,(0,-.075,.2),(.11,.1,.15),r)
        for q in (-.08,.08): ball(F,(q,-.14,.1),(.05,.055,.12),r); ball(W,(q,-.17,.03),(.06,.08,.035),r)
        s.tail=empty((.14,.16,.07),r)
        for i in range(8): ball(F if i<6 else W,(.05*i**.8,.0,.035*i+.01*i*i*.35),.045,s.tail)
        s.h=empty((0,-.03,.47),r); h=s.h; ball(F,(0,0,.1),(.225,.195,.18),h)
        for q in (-1,1):
            e=cyl(F,.085,.0,.17,h,(q*.135,.0,.27)); e.rotation_euler=(0,q*.28,0); e=cyl(P,.045,.0,.1,h,(q*.135,-.045,.25)); e.rotation_euler=(0,q*.28,0)
            ball(W,(q*.085,-.15,.13),(.062,.05,.07),h); ball(W,(q*.035,-.185,.045),(.045,.035,.032),h)
            for z in (-.2,.12): b=cyl(K,.004,.004,.2,h,(q*.16,-.17,.05)); b.rotation_euler=(0,math.pi/2+z*q,0)
        s.pu=[ball(K,(q*.085,-.192,.13),(.026,.016,.046),h) for q in (-1,1)]
        ball(P,(0,-.215,.07),(.022,.016,.016),h); s.m=ball(mat('mouth',(95,20,30),.5),(0,-.19,.012),(.04,.03,.02),h)
        s.glass=empty((0,0,0),h)
        for q in (-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=.078,minor_radius=.01,location=(q*.088,-.212,.13),rotation=(math.pi/2,0,0)); fin(mat('glass',(25,25,30),.25),s.glass)
    def pose(s,t,look=(0,0),talk=0,hop=0,turn=0):
        talk=0
        s.root.rotation_euler=(0,0,turn); s.h.rotation_euler=(look[1]+math.sin(t*2.3)*.04,math.sin(t*1.7)*.06,look[0]); s.tail.rotation_euler=(0,math.sin(t*4)*.25,0); s.m.scale=(.04,.03,.012+.04*talk); s.h.location.z=.47+hop
