#!/usr/bin/env python3
"""Proper topicality test: per-word dispersion across blocks vs a multinomial null (frequency-controlled)."""
import sys, re, json
from collections import Counter
import statistics as st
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
def dispersion(lines,bs=40,minn=5):
    blocks=[lines[i:i+bs] for i in range(0,len(lines)-bs+1,bs)]
    sizes=[sum(len(L) for L in b) for b in blocks]; S=sum(sizes)
    cs=[Counter(w for L in b for w in L) for b in blocks]
    tot=Counter()
    for c in cs: tot.update(c)
    vals=[]; heavy=0
    for w,n in tot.items():
        if n<minn: continue
        chi=0.0; df=0
        for c,s in zip(cs,sizes):
            e=n*s/S
            if e<=0: continue
            chi+=(c.get(w,0)-e)**2/e; df+=1
        if df<2: continue
        vals.append(chi/df)
        if chi/df>3: heavy+=1
    return dict(words=len(vals),mean_disp=round(st.mean(vals),2),median_disp=round(st.median(vals),2),
                heavy_pct=round(100*heavy/max(len(vals),1),1),blocks=len(blocks))
C={'ZL3b':zl_lines('/downloads/ZL3b-n-7b351ee4.txt'),
   'gen_s61':gen_lines('/downloads/gen_s61_trunc32396-041fda22.txt'),
   'gen_s61_full':gen_lines('/downloads/workshop_k2_s61-0b395979.txt'),
   'Manzoni':txt_lines('/downloads/manzoni_1840_clean_A-72b9cfd3.txt'),
   'Dante':txt_lines('/downloads/dante_petrocchi_commedia_clean_A-e198a8da.txt')}
out={}
print(f"{'corpus':14s} {'blocks':>6s} {'words':>6s} {'mean χ²/df':>10s} {'median':>7s} {'%χ²/df>3':>9s}")
for k,lines in C.items():
    r=dispersion(lines); out[k]=r
    print(f"{k:14s} {r['blocks']:6d} {r['words']:6d} {r['mean_disp']:10.2f} {r['median_disp']:7.2f} {r['heavy_pct']:8.1f}%")
json.dump(out,open('/downloads/work/verify39.json','w'),indent=1)
