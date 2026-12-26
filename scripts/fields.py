"""Bake seamless scalar fields for the GLSL material samplers."""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from pathlib import Path
Path('.cache').mkdir(exist_ok=True)
rng=np.random.default_rng(427)
rand=rng.random
S=1536
y,x=np.indices((S,S),dtype='f')/S
def fbm(n,decay=.58):
    a=np.zeros_like(x)
    w=1
    while n<=S:
        a+=w*map_coordinates(rng.normal(size=(n,n)).astype('f'),[y*n,x*n],mode='grid-wrap',order=3)
        w*=decay
        n*=2
    return a/a.std()
def save(name,*fields):
    Image.fromarray(np.uint8(np.clip(np.stack(fields,axis=-1),0,255))).save('.cache/'+name+'.png',compress_level=2)
a,b=fbm(7,.66),fbm(11,.7)
c,d=fbm(6,.61),fbm(5,.62)
def warp(field,w):
    return map_coordinates(field,[(y+w*c)*S,(x+w*d)*S],mode='grid-wrap',order=1)
p=np.column_stack(((x+.022*a+.009*b).ravel(),(y+.018*b+.008*c).ravel()))%1
D=cKDTree(rand((110,2)),boxsize=1).query(p,k=2)[0]
crack=np.exp(-2100*(D[:,1]-D[:,0]).reshape(x.shape)**1.35)
save('fields',127+49*warp(a,.009),127+46*warp(b,.035),127+45*c,255*crack)
save('noise',127+46*fbm(18,.65),127+48*fbm(13,.7),127+43*fbm(8,.62))
# Longitude sectors with recursively subdivided access panels, vents and ports.
W,H=6144,3072
metal=Image.new('L',(W,H),124)
m=ImageDraw.Draw(metal)
lit=Image.new('L',(W,H))
l=ImageDraw.Draw(lit)
def plate(x,y,w,h,v):
    if w<2 or h<2:return
    k=int(v+rng.normal()*14)
    m.rectangle((x,y,x+w-1,y+h-1),fill=k)
    if w>12 and h>9 and rand()<.82:
        if w/h>rng.uniform(.6,2.3):
            s=int(w*rng.uniform(.23,.8))
            plate(x,y,s-1,h,k); plate(x+s,y,w-s,h,k)
        else:
            s=int(h*rng.uniform(.24,.75))
            plate(x,y,w,s-1,k); plate(x,y+s,w,h-s,k)
    elif w>6 and h>4:
        if rand()<.2:
            m.rectangle((x+1,y+1,x+w-2,y+h-2),k//2)
            for i in range(x+2,x+w-2,3):m.line((i,y+2,i,y+h-2),k)
        if rand()<.15:
            for i in range(x+1,x+w-3,4):
                if rand()<.74:l.line((i,y+2,i+2,y+2),int(rng.uniform(65,255)))
Y=0
while Y<H:
    h=int(rng.uniform(25,110))
    X=-int(rand()*150)
    while X<W:
        w=int(rng.uniform(45,260))
        v=rng.uniform(80,168)
        m.rectangle((X,Y,X+w,Y+h),30)
        plate(X+2,Y+1,w-3,h-2,v)
        X+=w
    Y+=h
a=np.array(metal,dtype='f')
a+=rng.normal(0,5,a.shape).astype('f')
save('hull',a,128+.72*(a-np.roll(a,1,axis=1)),128+.72*(a-np.roll(a,1,axis=0)),np.array(lit))
