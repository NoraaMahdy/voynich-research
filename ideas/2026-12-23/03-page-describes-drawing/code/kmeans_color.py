import numpy as np, json
from scipy import ndimage
from colormeasure import load, hsv
SEED=20261223; K=6
def pigment_px(path):
    a=load(path); h,s,v=hsv(a)
    bg=ndimage.uniform_filter(v,size=61)
    m=((bg-v)>0.10)&(s>=0.15)&(v>=0.25)
    r=4; yy,xx=np.ogrid[-r:r+1,-r:r+1]; st=(yy*yy+xx*xx)<=r*r
    m=ndimage.binary_opening(m,st)
    return h[m],s[m],v[m]
def feats(h,s,v):
    hr=np.deg2rad(h)
    return np.stack([np.sin(hr),np.cos(hr),s,v],axis=1)
rng=np.random.default_rng(SEED)
allF=[]; per=[]
for i in range(75):
    h,s,v=pigment_px(f'bodl/img/{i:03d}.jpg'); per.append((h,s,v)); allF.append(feats(h,s,v))
F=np.concatenate(allF,0)
idx=rng.choice(len(F), size=min(200000,len(F)), replace=False); S=F[idx]
C=[S[rng.integers(len(S))]]
for _ in range(1,K):
    d=np.min(((S-np.array(C)[:,None])**2).sum(-1),axis=0); p=d/d.sum()
    C.append(S[rng.choice(len(S),p=p)])
C=np.array(C)
for it in range(60):
    d=((S[:,None,:]-C[None,:,:])**2).sum(-1); lab=d.argmin(1)
    new=np.array([S[lab==k].mean(0) if (lab==k).any() else C[k] for k in range(K)])
    if np.allclose(new,C): C=new; break
    C=new
anch={'red':0,'orange':30,'yellow':55,'green':120,'cyan':180,'blue':240,'purple':300,'magenta':330}
info=[]
for k in range(K):
    v=C[k]; hue=(np.degrees(np.arctan2(v[0],v[1]))+360)%360; sat=v[2]; val=v[3]
    dists={n:min(abs(hue-a),360-abs(hue-a)) for n,a in anch.items()}
    near=min(dists,key=dists.get)
    name='unnamed' if (sat<0.15 or dists[near]>40) else near
    info.append(dict(k=k,hue=round(float(hue),1),sat=round(float(sat),3),val=round(float(val),3),name=name,dist=round(float(dists[near]),1)))
print(json.dumps(info,indent=1))
json.dump(dict(centers=C.tolist(),info=info,seed=SEED,k=K),open('cluster_model.json','w'),indent=1)
res=[]
for i,(h,s,v) in enumerate(per):
    f=feats(h,s,v)
    if len(f)==0: res.append(dict(canvas=i,n=0)); continue
    d=((f[:,None,:]-C[None,:,:])**2).sum(-1); lab=d.argmin(1)
    row=dict(canvas=i,n=int(len(f)))
    for k in range(K): row[f'c{k}']=round(float((lab==k).mean()),3)
    res.append(row)
json.dump(res,open('page_clusters.json','w'),indent=1)
for r in res[:6]: print(r)
