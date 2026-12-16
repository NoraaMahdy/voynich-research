# -*- coding: utf-8 -*-
import re, math, collections, json, random, sys
def toks_of(text):
    return re.findall(r'[^\W\d_]+', text, flags=re.UNICODE)
def load_ms():
    src=open('/downloads/gen/heaps.py').read().split("corpora=")[0]
    ns={}; exec(src,ns); return ns['norm'], ns['mk']
def measures(toks, n=10000, label=''):
    T=toks[:n]
    c=collections.Counter(T); V=len(c); N=len(T)
    lens=collections.Counter(len(t) for t in T)
    meanlen=sum(len(t) for t in T)/N
    share46=sum(1 for t in T if 4<=len(t)<=6)/N
    # zipf slope ranks 1..1000
    fr=sorted(c.values(),reverse=True)[:1000]
    xs=[math.log(i+1) for i in range(len(fr))]; ys=[math.log(v) for v in fr]
    mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    # adjacent bigram repeat rate
    bg=[(T[i],T[i+1]) for i in range(len(T)-1)]
    bc=collections.Counter(bg); reps=sum(v-1 for v in bc.values() if v>1)
    bigram_rep=reps/len(bg)
    # entropy of token distribution
    H=-sum((v/N)*math.log2(v/N) for v in c.values())
    # heaps beta over 200..min(20000,len)
    seen=set(); xs2=[]; ys2=[]
    hi=min(20000,(len(toks)//200)*200)
    for i,t in enumerate(toks,1):
        seen.add(t)
        if i%200==0 and 200<=i<=hi:
            xs2.append(math.log(i)); ys2.append(math.log(len(seen)))
    m2=sum(xs2)/len(xs2); n2=sum(ys2)/len(ys2)
    beta=sum((x-m2)*(y-n2) for x,y in zip(xs2,ys2))/sum((x-m2)**2 for x in xs2)
    return {'label':label,'N':N,'V':V,'ttr':round(V/N,4),'mean_len':round(meanlen,2),
            'share_4_6':round(share46,3),'zipf':round(slope,3),'bigram_rep':round(bigram_rep,4),
            'entropy':round(H,3),'entropy_norm':round(H/math.log2(V),4),'beta':round(beta,3),
            'alphabet':len({ch for t in T for ch in t})}
def from_file(path):
    txt=open(path,encoding='utf-8',errors='replace').read()
    # strip Project Gutenberg header/footer if present
    m=re.search(r'\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG.*?\*\*\*',txt,re.S)
    if m: txt=txt[m.end():]
    m=re.search(r'\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG',txt)
    if m: txt=txt[:m.start()]
    return toks_of(txt.lower())

if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        rows=[]
        for p in sys.argv[1:]:
            t=from_file(p); rows.append(measures(t,10000,p.split('/')[-1]))
        for r in rows: print(r)
        json.dump(rows,open('/downloads/gen/profile_files.json','w'),indent=1)
        raise SystemExit
    ms,mk=load_ms()
    pl=open('/downloads/pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
    pl=pl.replace('w','uu').replace('j','i').replace('k','c'); pl=re.sub(r"[^a-z ]"," ",pl)
    out=[measures(ms,10000,'manuscript'),measures(mk,10000,'markov1'),measures(pl.split(),9992,'pliny(9992)')]
    for r in out: print(r)
    json.dump(out,open('/downloads/gen/profile.json','w'),indent=1)
