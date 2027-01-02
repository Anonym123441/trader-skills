"""Stage of the 3D cartoons: reads the spoken words, sets up light and camera and renders the pictures.

python <episode>.py <folder> <part> <parts> [samples] [width] [times in seconds, comma separated]
The folder holds words.json ([start, end, line, word], …) and times.json (start of every line, then the end).
"""
import json
import math
import os
import random
import sys
import time

import bpy
from fig import *  # noqa: F403
from fig import fin

FPS = 12
ARG = sys.argv[1:4] + (sys.argv[4:] + ["6", "540"][len(sys.argv) - 4:] if len(sys.argv) < 6 else sys.argv[4:])
DIR = ARG[0]
words = json.load(open(f"{DIR}/words.json"))
T = json.load(open(f"{DIR}/times.json"))
WT = {}
def talk(t):
    for a,b,*_ in words:
        if a<=t<b: return .35+.45*abs(math.sin((t-a)*17))
    return 0
_n={}
for a,b,k,w in words:
    _n[k,w]=_n.get((k,w),0)+1; WT.setdefault((k,w),a); WT.setdefault((k,w.strip('.,:!?')+'#%d'%_n[k,w]),a)
    WT[k,w.strip('.,:!?')]=WT.get((k,w.strip('.,:!?')),a)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=int(ARG[3]); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; sc.render.use_persistent_data=True; 
sc.render.resolution_x,sc.render.resolution_y=int(ARG[4]),int(ARG[4])*16//9; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background'].inputs; n[0].default_value=(.75,.85,1,1); n[1].default_value=.55
def light(loc,e,size,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(V((0,0,1))-V(loc)).to_track_quat('-Z','Y').to_euler()
light((-3,-4,5),340,2.2,(1,.95,.86)); light((4,-3,3),90,3,(.8,.88,1)); light((1,1.9,4.2),120,1.5,(1,.85,.7))
box(mat('floor',(196,160,125),.6),(0,0,-.05),(14,12,.1),0)
def group(fn):
    before=set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in before]
WHITE=mat('white',(250,250,250),.3)
def skirt(): box(mat('skirt',(245,245,245),.5),(0,2.12,.12),(14,.06,.24),.02)


def show(e,on):
    for o in [e,*e.children_recursive]: o.hide_render=not on
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=50
def look(a,b): co.location=a; co.rotation_euler=(V(b)-V(a)).to_track_quat('-Z','Y').to_euler()
def at(k,w,d=0):
    """Second within line k at which the word is spoken ('Uwe#2': the second one)."""
    return WT.get((k,w),T[k]+d)-T[k]
def run(put):
    os.makedirs(f"{DIR}/pics",exist_ok=True); part,parts=int(ARG[1]),int(ARG[2]); N=int(T[-1]*FPS)
    ks=[int(float(x)*FPS) for x in ARG[5].split(',')] if len(ARG)>5 else range(part,N,parts)
    for k in ks:
        put(k/FPS)
        for man in MEN:  # pose() switches the mouth on, also for somebody who is not in the scene
            if man.root.hide_render: show(man.root,False)
        sc.render.filepath=os.path.abspath(f"{DIR}/pics/{k:04d}.png"); a=time.time(); bpy.ops.render.render(write_still=True); print('TIME',k,round(time.time()-a,1),flush=True)
