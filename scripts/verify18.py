#!/usr/bin/env python3
"""Is the ey/al rise just page layout (sparse pages, labels), or a real text change?"""
import sys, json, re
import numpy as np
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su
d=json.load(open('/downloads/work/verify14.json')); P=d['pages']
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
# recompute per-page: n words, n lines, mean words/line
pages=[]; cur=None
for raw in src.splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        cur={'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
keep=[p for p in pages if p['lines']]
# align: verify14 kept pages in the same order (pos = index into pages-with-lines? it used enumerate(pages) before filtering)
# rebuild index of pages-with-lines
idx=[i for i,p in enumerate(pages) if p['lines']]
pos2page={}
for i in idx: pos2page[i]=pages[i]
CATS=['dy','ol','ey','al','ar']; ix={k:i for i,k in enumerate(CATS)}
rows=[]
for p in P:
    pg=pos2page.get(p['pos'])
    if pg is None: continue
    nl=len(pg['lines']); nw=sum(len(l) for l in pg['lines'])
    rows.append(dict(pos=p['pos'],L=p['L'],words=nw,lines=nl,wpl=nw/max(nl,1),
                     ey=p['vec'][ix['ey']],al=p['vec'][ix['al']],ol=p['vec'][ix['ol']],dy=p['vec'][ix['dy']]))
print("pages:",len(rows))
def sp(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    if len(a)<8 or a.std()==0 or b.std()==0: return float('nan')
    return float(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1])
for k in ('ey','al'):
    print(f"{k}: rho(pos)={sp([r['pos'] for r in rows],[r[k] for r in rows]):+.3f}"
          f"  rho(words)={sp([r['words'] for r in rows],[r[k] for r in rows]):+.3f}"
          f"  rho(lines)={sp([r['lines'] for r in rows],[r[k] for r in rows]):+.3f}"
          f"  rho(words/line)={sp([r['wpl'] for r in rows],[r[k] for r in rows]):+.3f}")
print(f"pos vs words {sp([r['pos'] for r in rows],[r['words'] for r in rows]):+.3f} | pos vs words/line {sp([r['pos'] for r in rows],[r['wpl'] for r in rows]):+.3f}")
# partial: residual of ey after regressing on words/line, then correlate with pos
def resid(y,x):
    y=np.asarray(y,float); x=np.asarray(x,float)
    b=np.polyfit(x,y,1); return y-np.polyval(b,x)
for k in ('ey','al'):
    r=resid([r_[k] for r_ in rows],[r_['wpl'] for r_ in rows])
    print(f"{k} after removing words/line effect: rho(pos)={sp([r_['pos'] for r_ in rows],r):+.3f}")
# same within language
for lang in ('A','B'):
    sub=[r for r in rows if r['L']==lang]
    for k in ('ey','al'):
        r=resid([r_[k] for r_ in sub],[r_['wpl'] for r_ in sub])
        print(f"  [{lang}] {k} after words/line: rho(pos)={sp([r_['pos'] for r_ in sub],r):+.3f} (n={len(sub)})")
json.dump(rows,open('/downloads/work/verify18.json','w'),ensure_ascii=False,indent=1)
