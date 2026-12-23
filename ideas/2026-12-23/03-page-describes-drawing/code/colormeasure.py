"""قِياس اللون — البارامترات مقفولة في color/ctrl/CONTROLS.lock.json"""
import numpy as np
from PIL import Image

S_MIN=0.35; V_MIN=0.25; PAGE_V_MIN=0.55; SHARE=0.15
BINS={'red':[(0,20),(340,360)],'orange':[(20,45)],'yellow':[(45,70)],
      'green':[(70,170)],'blue':[(170,270)],'purple':[(270,340)]}
TESTED=['red','green','purple','yellow']

def load(path,width=2000):
    im=Image.open(path).convert('RGB'); w,h=im.size
    if w!=width: im=im.resize((width,int(round(h*width/w))), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)/255.0

def hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=a.max(axis=-1); mn=a.min(axis=-1); d=mx-mn
    s=np.where(mx>0,d/np.maximum(mx,1e-9),0)
    h=np.zeros_like(mx)
    m=(mx==r)&(d>0); h[m]=((60*((g-b)/np.maximum(d,1e-9)))[m]+360)%360
    m=(mx==g)&(d>0); h[m]=(60*((b-r)/np.maximum(d,1e-9))+120)[m]
    m=(mx==b)&(d>0); h[m]=(60*((r-g)/np.maximum(d,1e-9))+240)[m]
    return h,s,mx

def shares(a, region=None):
    if region is not None:
        y0,y1,x0,x1=region; a=a[y0:y1,x0:x1]
    h,s,v=hsv(a)
    page=v>=PAGE_V_MIN
    pig=page&(s>=S_MIN)&(v>=V_MIN)
    n=int(pig.sum())
    out={k:0.0 for k in BINS}; out['_pigment_px']=n; out['_page_px']=int(page.sum())
    if n==0: return out
    for k,ranges in BINS.items():
        m=np.zeros_like(pig)
        for lo,hi in ranges: m|=(h>=lo)&(h<hi)
        out[k]=float((pig&m).sum())/n
    return out

def shares_file(path, region=None, width=2000):
    return shares(load(path,width), region)
