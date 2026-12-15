#!/usr/bin/env python3
"""Control: does a natural text show the same block-specific frequent vocabulary?"""
import sys, re, json, random
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
def zl_lines(path):
    out=[]
    for line in open(path,encoding='utf-8',errors='replace').read().splitlines():
        m=re.match(r"^<([^>]+)>\s*(.*)$",line)
        if not m: continue
        tag,body=m.groups()
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
        b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
        b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
        b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
        b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
        w=" ".join(b.split()).split()
        if len(w)>=4: out.append(w)
    return out
def gen_lines(path):
    return [l.split() for l in open(path,encoding='utf-8',errors='replace').read().splitlines() if len(l.split())>=4]
def chunk(words,per=6):
    return [words[i:i+per] for i in range(0,len(words)-per+1,per)]
def layer(lines,bs=40,minc=5):
    blocks=[lines[i:i+bs] for i in range(0,len(lines)-bs+1,bs)]
    bc=[Counter(w for L in b for w in L) for b in blocks]
    tot=0; spec=0
    for c in bc:
        for w,n in c.items():
            if n<minc: continue
            tot+=n
            if sum(1 for d in bc if d.get(w,0)>=minc)==1: spec+=n
    return round(100*spec/max(tot,1),2), tot
def nullv(lines,trials=10,seed=11):
    rng=random.Random(seed); v=[]
    for _ in range(trials):
        l=list(lines); rng.shuffle(l); v.append(layer(l)[0])
    return round(sum(v)/len(v),2)
N=32396
mz=[w for w in re.findall(r"[a-zàèéìòù']+",open('/downloads/manzoni_1840_clean_A-72b9cfd3.txt',encoding='utf-8',errors='replace').read().lower())][:N]
dt=[w for w in re.findall(r"[a-zàèéìòù']+",open('/downloads/dante_petrocchi_commedia_clean_A-e198a8da.txt',encoding='utf-8',errors='replace').read().lower())][:N]
res={}
for lab,lines in (('ZL3b',zl_lines('/downloads/ZL3b-n-7b351ee4.txt')),
                  ('gen61',gen_lines('/downloads/gen_s61_trunc32396-041fda22.txt')),
                  ('Manzoni',chunk(mz)),('Dante',chunk(dt))):
    v,tot=layer(lines); n=nullv(lines)
    res[lab]=dict(val=v,null=n,tokens=tot,blocks=len(lines)//40)
    print(f"{lab:9s} blocks={len(lines)//40:4d} eligible_tokens={tot:6d} specific={v:5.2f}%  null={n:5.2f}%  ratio={v/max(n,0.01):.2f}")
json.dump(res,open('/downloads/work/verify35.json','w'),indent=1)
