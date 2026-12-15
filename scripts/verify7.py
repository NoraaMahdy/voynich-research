#!/usr/bin/env python3
"""Control for the line-position effect: same text, chunked into pseudo-lines with the
real line-length distribution. If the effect is genuine line structure it must vanish."""
import sys, json, random
from collections import Counter
sys.path.insert(0,'/downloads/work'); sys.path.insert(0,'/downloads/scripts')
from verify6 import load_lines, cell, tv, norm
lines=load_lines('/downloads/ZL3b-n-7b351ee4.txt')
half=len(lines)//2; train,test=lines[:half],lines[half:]
cp=Counter(); cs=Counter()
from invariants import su
for L in train:
    for w in L:
        u=su(w)
        if len(u)>=4: cp[''.join(u[:2])]+=1; cs[''.join(u[-2:])]+=1
allowed={(p,s) for p in [x for x,_ in cp.most_common(20)] for s in [x for x,_ in cs.most_common(20)]}
def code(w):
    u=su(w)
    if len(u)<4: return 'OUT'
    p,s=''.join(u[:2]),''.join(u[-2:])
    return p+'|'+s if (p,s) in allowed else 'OUT'
real=[[code(w) for w in L] for L in test]
lens=[len(s) for s in real]
flat=[c for s in real for c in s]
def measure(seqs,seed=3):
    cf=Counter(s[0] for s in seqs); cl=Counter(s[-1] for s in seqs)
    base=norm(Counter(c for s in seqs for c in s))
    f=norm(cf); l=norm(cl)
    rng=random.Random(seed); tf=[];tl=[]
    for _ in range(4):
        sh=[]
        for s in seqs:
            t=s[:]; rng.shuffle(t); sh.append(t)
        b=norm(Counter(c for s in sh for c in s))
        tf.append(tv(norm(Counter(s[0] for s in sh)),b)); tl.append(tv(norm(Counter(s[-1] for s in sh)),b))
    return dict(tv_first=tv(f,base),tv_last=tv(l,base),tvf_sh=sum(tf)/4,tvl_sh=sum(tl)/4,
                gain_first=tv(f,base)-sum(tf)/4,gain_last=tv(l,base)-sum(tl)/4,
                out_first=cf['OUT']/len(seqs),out_last=cl['OUT']/len(seqs),out_base=base['OUT'])
print("REAL lines:", json.dumps(measure(real),ensure_ascii=False))
rng=random.Random(99)
for trial in range(3):
    pos=0; chunks=[]
    order=lens[:]; rng.shuffle(order)
    while pos < len(flat):
        n=order[len(chunks)%len(order)]
        chunks.append(flat[pos:pos+n]); pos+=n
    chunks=[c for c in chunks if c]
    print(f"PSEUDO chunking {trial}:", json.dumps(measure(chunks,seed=trial),ensure_ascii=False))
