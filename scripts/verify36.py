#!/usr/bin/env python3
"""Calibrate the block-specific-vocabulary measure: z-score against a shuffle null, across corpora."""
import sys, re, json, random
from collections import Counter
import statistics as st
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
def txt_lines(path,N=32396,per=6):
    t=open(path,encoding='utf-8',errors='replace').read().lower()
    w=re.findall(r"[a-zàèéìòù']+",t)[:N]
    return [w[i:i+per] for i in range(0,len(w)-per+1,per)]
def layer(lines,bs=40,minc=5):
    blocks=[lines[i:i+bs] for i in range(0,len(lines)-bs+1,bs)]
    bc=[Counter(w for L in b for w in L) for b in blocks]
    tot=0; spec=0
    for c in bc:
        for w,n in c.items():
            if n<minc: continue
            tot+=n
            if sum(1 for d in bc if d.get(w,0)>=minc)==1: spec+=n
    return 100*spec/max(tot,1)
def test(lines,trials=200,seed=13):
    obs=layer(lines); rng=random.Random(seed); vals=[]
    for _ in range(trials):
        l=list(lines); rng.shuffle(l); vals.append(layer(l))
    m=st.mean(vals); sd=st.pstdev(vals) or 1e-9
    p=sum(1 for v in vals if v>=obs)/trials
    return dict(obs=round(obs,2),null_mean=round(m,2),null_sd=round(sd,3),z=round((obs-m)/sd,2),p=round(p,3))
C={'ZL3b':zl_lines('/downloads/ZL3b-n-7b351ee4.txt'),
   'gen_s61':gen_lines('/downloads/gen_s61_trunc32396-041fda22.txt'),
   'gen_s61_full':gen_lines('/downloads/workshop_k2_s61-0b395979.txt'),
   'Manzoni':txt_lines('/downloads/manzoni_1840_clean_A-72b9cfd3.txt'),
   'Dante':txt_lines('/downloads/dante_petrocchi_commedia_clean_A-e198a8da.txt'),
   'Inferno':txt_lines('/downloads/dante_petrocchi_inferno-e3099558.txt'),
   'Purgatorio':txt_lines('/downloads/dante_petrocchi_purgatorio-05f8d6cd.txt'),
   'Paradiso':txt_lines('/downloads/dante_petrocchi_paradiso-609812df.txt')}
out={}
print(f"{'corpus':14s} {'blocks':>6s} {'obs%':>6s} {'null%':>6s} {'sd':>6s} {'z':>6s} {'p':>6s}")
for k,lines in C.items():
    r=test(lines); r['blocks']=len(lines)//40; out[k]=r
    print(f"{k:14s} {r['blocks']:6d} {r['obs']:6.2f} {r['null_mean']:6.2f} {r['null_sd']:6.3f} {r['z']:6.2f} {r['p']:6.3f}")
json.dump(out,open('/downloads/work/verify36.json','w'),indent=1)
