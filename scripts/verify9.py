#!/usr/bin/env python3
"""Lines starting with a given cell in quires T and M: length, OUT share, and how different
the REST of the line is, against a matched-size random-line null."""
import sys, json, random, re
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su

src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
pages=[]; cur=None
for raw in src.splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        cur={'page':t,'Q':None,'lines':[]}
        qq=re.search(r"\$Q=([A-Z])",body)
        cur['Q']=qq.group(1) if qq else None
        pages.append(cur); continue
    if cur is None: continue
    is_para = '@P0' in tag
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append({'w':w,'para':is_para})
pages=[p for p in pages if p['lines']]
allL=[(p['Q'],i,L) for p in pages for i,L in enumerate(p['lines'])]
half=len(allL)//2
cp=Counter(); cs=Counter()
for Q,i,L in allL[:half]:
    for w in L['w']:
        u=su(w)
        if len(u)>=4: cp[''.join(u[:2])]+=1; cs[''.join(u[-2:])]+=1
allowed={(p,s) for p in [x for x,_ in cp.most_common(20)] for s in [x for x,_ in cs.most_common(20)]}
def code(w):
    u=su(w)
    if len(u)<4: return 'OUT'
    p,s=''.join(u[:2]),''.join(u[-2:])
    return p+'|'+s if (p,s) in allowed else 'OUT'
test=[(Q,i,[code(w) for w in L['w']],L['para']) for Q,i,L in allL[half:]]
TM=[t for t in test if t[0] in ('T','M')]
print("test lines",len(test),"T+M lines",len(TM))
allcells=Counter(c for Q,i,codes,pa in TM for c in codes); n=sum(allcells.values())
base={k:v/n for k,v in allcells.items()}
def tv(p,q):
    keys=set(p)|set(q); return 0.5*sum(abs(p.get(k,0)-q.get(k,0)) for k in keys)
def restdist(codes):
    c=Counter(codes[1:]); m=sum(c.values())
    return {k:v/m for k,v in c.items()} if m else {}
def report(cell):
    grp=[t for t in TM if t[2][0]==cell]
    if not grp: return None
    d={}
    d['n']=len(grp)
    d['mean_words']=round(sum(len(t[2]) for t in grp)/len(grp),2)
    d['para_start']=round(100*sum(1 for t in grp if t[3])/len(grp),2)
    d['first_of_page']=round(100*sum(1 for t in grp if t[1]==0)/len(grp),2)
    d['out_share']=round(100*sum(1 for t in grp for c in t[2] if c=='OUT')/sum(len(t[2]) for t in grp),2)
    agg=Counter()
    for t in grp:
        for c in t[2][1:]: agg[c]+=1
    m=sum(agg.values()); d['tv_rest']=round(tv({k:v/m for k,v in agg.items()},base),4)
    return d
res={}
for cell in ('sa|in','da|in','qo|dy'):
    res[cell]=report(cell); print(cell,res[cell])
# matched-size null for TV of rest-of-line
rng=random.Random(31)
def null_tv(k,trials=400):
    vals=[]
    for _ in range(trials):
        samp=rng.sample(TM,k)
        agg=Counter()
        for t in samp:
            for c in t[2][1:]: agg[c]+=1
        m=sum(agg.values())
        if m: vals.append(tv({k2:v/m for k2,v in agg.items()},base))
    vals.sort(); return dict(mean=round(sum(vals)/len(vals),4),p95=round(vals[int(.95*len(vals))],4),max=round(vals[-1],4))
for cell in ('sa|in','da|in','qo|dy'):
    k=res[cell]['n']; res[cell]['null']=null_tv(k); print('null for',cell,k,res[cell]['null'])
# qo|dy distribution across quires
for cell in ('sa|in','qo|dy'):
    c=Counter()
    for Q,i,codes,pa in test:
        if codes and codes[0]==cell: c[Q]+=1
    print(cell,'by quire:',c.most_common(6),'total',sum(c.values()),'quires',len(c))
json.dump(res,open('/downloads/work/verify9.json','w'),ensure_ascii=False,indent=1)
