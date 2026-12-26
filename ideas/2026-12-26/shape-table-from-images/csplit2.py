import csv,collections,json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
rows=list(csv.DictReader(open('manual.csv')))
bands={}
for p in ['f2r','f17r','f78r','f100r','f103r']:
    b=collections.defaultdict(list)
    for r in csv.DictReader(open('outN_%s/units.csv'%p)): b[int(r['line'])].append((int(r['abs_y0']),int(r['abs_y1'])))
    bands[p]={l:(min(a for a,_ in v),max(bb for _,bb in v)) for l,v in b.items()}
bands['f111r']={i:(c-40,c+40) for i,c in enumerate([260,534,763,962,1255,1499,1681,1878,2214,2374,2615,2878,3176])}
feat=[]
for p in ['f2r','f17r','f78r','f100r','f103r','f111r']:
    img=Image.open('/workspace/pages/%s_full.jpg'%p)
    for r in rows:
        if r['page']!=p or r['label'].rstrip('?')!='c': continue
        l=int(r['line']); x0=int(r['x0']); x1=int(r['x1'])
        bt,bb=bands[p][l]
        box=(x0-3,bt,x1+3,bb)
        a=np.asarray(img.crop(box).convert('L')).astype(float)
        if a.shape[0]<8 or a.shape[1]<4: continue
        thr=a.mean()-0.7*a.std(); m=a<thr
        if m.sum()<8: continue
        lab,n=ndimage.label(m)
        objs=ndimage.find_objects(lab)
        keep=[]
        for i,sl in enumerate(objs):
            ys,xs=sl; cx=(xs.start+xs.stop)/2+x0-3
            if x0-2<=cx<=x1+2:
                comp=(lab[sl]==i+1).sum()
                if comp>=10: keep.append(i+1)
        if not keep: continue
        mm=np.isin(lab,keep)
        ys,xs=np.where(mm)
        y0,y1,x0b,x1b=ys.min(),ys.max(),xs.min(),xs.max()
        sub=mm[y0:y1+1, x0b:x1b+1]
        h=int(y1-y0+1); w=int(x1b-x0b+1)
        pad=np.pad(sub,1); lab2,n2=ndimage.label(~pad); bg=lab2[0,0]
        holes=int(len(set(lab2.ravel())-{bg,0}))
        feat.append(dict(page=p,line=l,idx=int(r['idx']),conf=r['conf'],h=h,w=w,
            aspect=float(w/h),fill=float(sub.mean()),holes=holes,
            box=[int(x0b+x0-3),int(y0+bt),int(x1b+x0-3),int(y1+bt)]))
print('measured',len(feat))
X=np.array([[f['h'],f['aspect'],f['fill'],f['holes']] for f in feat],float)
mu=X.mean(0); sd=X.std(0); Z=(X-mu)/sd
rng=np.random.default_rng(11); K=5; best=None
for it in range(40):
    C=Z[rng.choice(len(Z),K,replace=False)]
    for _ in range(100):
        d=((Z[:,None,:]-C[None,:,:])**2).sum(2); a=d.argmin(1)
        for k in range(K):
            if (a==k).sum(): C[k]=Z[a==k].mean(0)
    inert=((Z-C[a])**2).sum()
    if best is None or inert<best[0]: best=(inert,a)
inert,a=best
print('k=5 inertia %.1f'%inert)
for k in range(K):
    idx=[i for i in range(len(feat)) if a[i]==k]
    hs=[feat[i]['h'] for i in idx]; asp=[feat[i]['aspect'] for i in idx]; fl=[feat[i]['fill'] for i in idx]; ho=[feat[i]['holes'] for i in idx]
    pg=collections.Counter(feat[i]['page'] for i in idx)
    print('C%d n=%3d %5.1f%%  h=%4.1f w=%4.1f aspect=%.2f fill=%.2f holes=%d%%  %s'%(k,len(idx),100*len(idx)/len(feat),
        np.median(hs),np.median([feat[i]['w'] for i in idx]),np.median(asp),np.median(fl),100*sum(1 for x in ho if x>0)/len(idx),
        ' '.join('%s:%d'%(p,c) for p,c in pg.most_common())))
CH,CW=130,100
sheet=Image.new('L',(CW*12,CH*K),255); dr=ImageDraw.Draw(sheet)
for k in range(K):
    idx=sorted([i for i in range(len(feat)) if a[i]==k], key=lambda i:feat[i]['h'])
    pick=idx[::max(1,len(idx)//12)][:12]
    for j,i in enumerate(pick):
        f=feat[i]; im=Image.open('/workspace/pages/%s_full.jpg'%f['page']).crop(tuple(f['box']))
        s=min((CW-8)/im.width,(CH-14)/im.height)
        im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
        sheet.paste(im,(j*CW+4,k*CH+10))
        dr.text((j*CW+2,k*CH+1),'%s L%d'%(f['page'],f['line']),fill=0)
    dr.line([(0,k*CH),(CW*12,k*CH)],fill=128)
sheet.save('/workspace/shape/c_clusters.png')
json.dump({'assign':[int(x) for x in a],'feat':feat},open('/tmp/cclust.json','w'))
print('sheet /workspace/shape/c_clusters.png')
