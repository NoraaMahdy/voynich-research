#!/usr/bin/env python3
"""Line-initial cells by Currier language ($L) and quire ($Q), with a permutation control."""
import sys, json, random, re
from collections import Counter, defaultdict
sys.path.insert(0,'/downloads/scripts')
from invariants import su

src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
pages=[]; cur=None
for raw in src.splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups()
    if re.match(r"^f\d+[rv]\d*$", tag.strip()):
        cur={'page':tag.split(',')[0],'L':None,'Q':None,'lines':[]}
        pages.append(cur)
        mm=re.search(r"\$L=([AB])",body); qq=re.search(r"\$Q=([A-Z])",body)
        if mm: cur['L']=mm.group(1)
        if qq: cur['Q']=qq.group(1)
        continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)

pages=[p for p in pages if p['lines']]
alllines=[(p['L'],p['Q'],L) for p in pages for L in p['lines']]
print("pages with text",len(pages),"lines",len(alllines))
print("A pages",sum(1 for p in pages if p['L']=='A'),"B pages",sum(1 for p in pages if p['L']=='B'),
      "unmarked",sum(1 for p in pages if p['L'] is None))
# cell grid from first half of lines
half=len(alllines)//2
cp=Counter(); cs=Counter()
for L,Q,ws in alllines[:half]:
    for w in ws:
        u=su(w)
        if len(u)>=4: cp[''.join(u[:2])]+=1; cs[''.join(u[-2:])]+=1
allowed={(p,s) for p in [x for x,_ in cp.most_common(20)] for s in [x for x,_ in cs.most_common(20)]}
def code(w):
    u=su(w)
    if len(u)<4: return 'OUT'
    p,s=''.join(u[:2]),''.join(u[-2:])
    return p+'|'+s if (p,s) in allowed else 'OUT'
test=[(L,Q,[code(w) for w in ws]) for L,Q,ws in alllines[half:]]
def dist(seqs): 
    c=Counter(s[0] for s in seqs); n=len(seqs); return {k:v/n for k,v in c.items()}, n
def tv(a,b):
    keys=set(a)|set(b); return 0.5*sum(abs(a.get(k,0)-b.get(k,0)) for k in keys)
A=[s for L,Q,s in test if L=='A']; B=[s for L,Q,s in test if L=='B']
da,_=dist(A); db,_=dist(B)
print(f"test lines A={len(A)} B={len(B)}  TV(A,B)={tv(da,db):.4f}")
rng=random.Random(21); labels=[L for L,Q,s in test]; sims=[]
for _ in range(200):
    lab=labels[:]; rng.shuffle(lab)
    a=[s for l,(L,Q,s) in zip(lab,test) if l=='A']; b=[s for l,(L,Q,s) in zip(lab,test) if l=='B']
    if not a or not b: continue
    sims.append(tv(dist(a)[0],dist(b)[0]))
sims.sort()
print(f"permutation: mean={sum(sims)/len(sims):.4f} max={sims[-1]:.4f} p95={sims[int(.95*len(sims))]:.4f} n={len(sims)}")
print(f"real above all permutations: {tv(da,db)>sims[-1]}")
# sa|in and da|in
def stats(cell):
    tot=Counter(); byL=Counter(); byQ=Counter(); pages_with=set()
    for L,Q,ws in alllines:
        for w in ws:
            if code(w)==cell: tot[cell]+=1
    # line-initial only
    li=0; liL=Counter(); liQ=Counter(); pset=set()
    for (L,Q,ws),(L2,Q2,codes) in zip(alllines, [ (L,Q,[code(w) for w in ws]) for L,Q,ws in alllines]):
        if codes and codes[0]==cell:
            li+=1; liL[L]+=1; liQ[Q]+=1
    return li, liL, liQ
for cell in ('sa|in','da|in'):
    li,liL,liQ=stats(cell)
    print(f"{cell}: line-initial total={li}  by L={dict(liL)}  top quires={liQ.most_common(5)}")
out=dict(pages=len(pages), lines=len(alllines),
         A=sum(1 for p in pages if p['L']=='A'), B=sum(1 for p in pages if p['L']=='B'),
         tv_AB=tv(da,db), perm_mean=sum(sims)/len(sims), perm_max=sims[-1], perm_p95=sims[int(.95*len(sims))],
         topA=[[k,round(v,4)] for k,v in sorted(da.items(),key=lambda x:-x[1])[:5]],
         topB=[[k,round(v,4)] for k,v in sorted(db.items(),key=lambda x:-x[1])[:5]])
json.dump(out,open('/downloads/work/verify8.json','w'),ensure_ascii=False,indent=1)
