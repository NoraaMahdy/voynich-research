#!/usr/bin/env python3
"""Line-position structure in the cell sequence.
Cells: (prefix2|suffix2) from a table built on the first half of lines; OUT otherwise.
Measure: TV distance of line-initial / line-final cell distribution from the overall
distribution, against a within-line shuffle control that keeps line lengths."""
import sys, json, random
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su

def load_lines(path, minw=4):
    import re
    src=open(path,encoding='utf-8',errors='replace').read(); lines=[]
    for line in src.splitlines():
        m=re.match(r"^<([^>]+)>\s*(.*)$",line)
        if not m: continue
        tag,body=m.groups()
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
        b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
        b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
        b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b)
        b=re.sub(r"[.,\-]"," ",b)
        b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
        w=" ".join(b.split()).split()
        if len(w)>=minw: lines.append(w)
    return lines

def cell(words):
    return [''.join(u[:2])+'|'+''.join(u[-2:]) if len(u)>=4 else 'OUT' for u in (su(w) for w in words)]

def tv(p,q):
    keys=set(p)|set(q); return 0.5*sum(abs(p.get(k,0)-q.get(k,0)) for k in keys)

def norm(c):
    n=sum(c.values()); return {k:v/n for k,v in c.items()}

lines=load_lines('/downloads/ZL3b-n-7b351ee4.txt')
half=len(lines)//2
train,test=lines[:half],lines[half:]
cp=Counter(); cs=Counter()
for L in train:
    for w in L:
        u=su(w)
        if len(u)>=4: cp[''.join(u[:2])]+=1; cs[''.join(u[-2:])]+=1
topP=[p for p,_ in cp.most_common(20)]; topS=[s for s,_ in cs.most_common(20)]
allowed={(p,s) for p in topP for s in topS}
def code(w):
    u=su(w)
    if len(u)<4: return 'OUT'
    p,s=''.join(u[:2]),''.join(u[-2:])
    return p+'|'+s if (p,s) in allowed else 'OUT'
seqs=[[code(w) for w in L] for L in test]
allc=Counter(c for s in seqs for c in s); base=norm(allc)
cf=Counter(s[0] for s in seqs); cl=Counter(s[-1] for s in seqs)
first=norm(cf); last=norm(cl)
print(f"lines test={len(seqs)} mean_len={sum(len(s) for s in seqs)/len(seqs):.2f} cells={len(allc)} OUT_share={base.get('OUT',0):.4f}")
print(f"TV(first,base)={tv(first,base):.4f}  TV(last,base)={tv(last,base):.4f}")
rng=random.Random(5)
tf=[];tl=[]
for _ in range(5):
    sh=[]
    for s in seqs:
        t=s[:]; rng.shuffle(t); sh.append(t)
    shb=norm(Counter(c for s in sh for c in s))
    tf.append(tv(norm(Counter(s[0] for s in sh)),shb)); tl.append(tv(norm(Counter(s[-1] for s in sh)),shb))
print(f"shuffled: TV(first)={sum(tf)/5:.4f}  TV(last)={sum(tl)/5:.4f}")
print(f"gain first={tv(first,base)-sum(tf)/5:.4f}  gain last={tv(last,base)-sum(tl)/5:.4f}")
print("\ntop line-initial cells (rate at start vs base, lift):")
for c,v in cf.most_common(8):
    print(f"  {c:8s} start={v*100:5.2f}%  base={base.get(c,0)*100:5.2f}%  lift={v/base.get(c,1e-9):.2f}")
print("\ntop line-final cells:")
for c,v in cl.most_common(8):
    print(f"  {c:8s} end={v*100:5.2f}%  base={base.get(c,0)*100:5.2f}%  lift={v/base.get(c,1e-9):.2f}")
out=dict(n_lines=len(seqs), mean_len=sum(len(s) for s in seqs)/len(seqs),
         tv_first=tv(first,base), tv_last=tv(last,base),
         tv_first_shuf=sum(tf)/5, tv_last_shuf=sum(tl)/5,
         gain_first=tv(first,base)-sum(tf)/5, gain_last=tv(last,base)-sum(tl)/5,
         out_share=base.get('OUT',0),
         top_first=[[c,round(v/len(seqs),4),round(base.get(c,0),4)] for c,v in cf.most_common(10)],
         top_last=[[c,round(v/len(seqs),4),round(base.get(c,0),4)] for c,v in cl.most_common(10)])
json.dump(out,open('/downloads/work/verify6.json','w'),ensure_ascii=False,indent=1)
