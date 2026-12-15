#!/usr/bin/env python3
"""Content type (illustration) and hand vs the drift."""
import sys, json, re
import numpy as np
from collections import Counter, defaultdict
sys.path.insert(0,'/downloads/scripts')
from invariants import su
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k: (re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'Q':g('Q'),'I':g('I'),'H':g('H'),'L':g('L'),'lines':[]}
        pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
rec=[]
for i,p in enumerate(pages):
    c=Counter(); n=0
    for L in p['lines']:
        for w in L:
            u=su(w)
            if len(u)>=2: n+=1; c[''.join(u[-2:])]+=1
    if n<40: continue
    rec.append(dict(pos=i,I=p['I'],H=p['H'],Q=p['Q'],L=p['L'],n=n,
                    ey=c['ey']/n,al=c['al']/n,ol=c['ol']/n,dy=c['dy']/n))
def sp(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    if len(a)<8 or a.std()==0 or b.std()==0: return None
    return float(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1])
def perm_p(sub,k,N=2000,seed=9):
    if len(sub)<10: return None
    obs=sp([r['pos'] for r in sub],[r[k] for r in sub])
    if obs is None: return None
    rng=np.random.default_rng(seed); c=0
    for _ in range(N):
        yy=[r[k] for r in sub]; rng.shuffle(yy)
        if abs(sp([r['pos'] for r in sub],yy))>=abs(obs): c+=1
    return round(obs,3),round(c/N,3)
print("== by illustration type (content) ==")
byI=defaultdict(list)
for r in rec: byI[r['I']].append(r)
for I in sorted(byI,key=lambda x:-len(byI[x])):
    sub=byI[I]; w=sum(r['n'] for r in sub)
    ey=sum(r['ey']*r['n'] for r in sub)/w*100; al=sum(r['al']*r['n'] for r in sub)/w*100
    pp=perm_p(sub,'ey')
    print(f"  {I}: {len(sub):3d} صفحات {w:6d} كلمة  ey={ey:4.1f}% al={al:4.1f}%  pos-rho(ey)={pp}")
print("== by hand ==")
byH=defaultdict(list)
for r in rec: byH[r['H']].append(r)
for H in sorted(byH,key=lambda x:-len(byH[x])):
    sub=byH[H]; w=sum(r['n'] for r in sub)
    ey=sum(r['ey']*r['n'] for r in sub)/w*100; al=sum(r['al']*r['n'] for r in sub)/w*100
    pp=perm_p(sub,'ey')
    print(f"  hand {H}: {len(sub):3d} صفحات {w:6d} كلمة  ey={ey:4.1f}% al={al:4.1f}%  pos-rho(ey)={pp}")
herbal=[r for r in rec if r['I']=='H']
print(f"\n== herbal only ({len(herbal)} pages) ==")
for k in ('ey','al','ol','dy'):
    print("  ",k,perm_p(herbal,k))
print("\n== herbal, by hand ==")
byHh=defaultdict(list)
for r in herbal: byHh[r['H']].append(r)
for H in sorted(byHh,key=lambda x:-len(byHh[x])):
    sub=byHh[H]; w=sum(r['n'] for r in sub)
    print(f"  hand {H}: {len(sub):3d} صفحات ey={sum(r['ey']*r['n'] for r in sub)/w*100:4.1f}%  pos-rho(ey)={perm_p(sub,'ey')}")
json.dump(rec,open('/downloads/work/verify22.json','w'),ensure_ascii=False,indent=1)
