"""Tileable multiband fields. R density, G detail, B Voronoi fault distance."""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
from pathlib import Path
Path('.cache').mkdir(exist_ok=True)
rng=np.random.default_rng(11771)
n=1536
y,x=np.mgrid[:n,:n].astype('f')/n
def fbm(start,fall):
    out=0
    for i in range(9):
        size=start*2**i
        grid=rng.standard_normal((size,size),dtype='f')
        out+=map_coordinates(grid,[y*size,x*size],order=1,mode='grid-wrap')*fall**i
        if size>=n: break
    return np.clip(.5+.205*out,0,1)
r=fbm(5,.69)
g=fbm(24,.65)
pts=cKDTree(rng.random((168,2)),boxsize=1)
d=pts.query(np.stack([x,y],-1),k=2)[0]
b=np.clip(15*(d[:,:,1]-d[:,:,0]),0,1)
Image.fromarray((np.stack([r,g,b],-1)*255).astype('uint8')).save('.cache/field.png',compress_level=1)
