#!/usr/bin/env python3
import json
"""Voynich invariants — four substitution-invariant tests.
Inputs: ZL3b-n transcription + reference corpora (Latin-script).
Every number reported here is computed by this script.
"""
import re, glob, os, math, random, unicodedata, hashlib
from collections import Counter, defaultdict

LIG = ("cth","ckh","cph","cfh","ch","sh")
def su(w):
    out=[]; i=0
    while i < len(w):
        for g in LIG:
            if w.startswith(g,i): out.append(g); i+=len(g); break
        else: out.append(w[i]); i+=1
    return out
def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
def itoks(t):
    t=strip_acc(t.lower()); t=re.sub(r"[^a-z\s]"," ",t); return t.split()
def gut(path):
    t=open(path,encoding='utf-8',errors='replace').read()
    m=re.search(r"\*\*\* ?START OF[^\n]*\n(.*?)\*\*\* ?END OF",t,re.S)
    if m: t=m.group(1)
    return itoks(t)

def load_zl(path):
    src=open(path,encoding='utf-8',errors='replace').read(); words=[]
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
        if len(w)>=4: words.extend(w)
    return words

def wordlen_stats(words):
    u=[len(su(w)) for w in words]; n=len(u); c=Counter(u)
    return dict(n=n, mean=round(sum(L*k for L,k in c.items())/n,3),
                p_le3=round(100*sum(k for L,k in c.items() if L<=3)/n,1),
                p_ge5=round(100*sum(k for L,k in c.items() if L>=5)/n,1),
                dist={L:k/n for L,k in c.items()})

def vocab_stats(words, n_target=32396):
    w=words[:min(len(words),n_target)]; n=len(w); c=Counter(w)
    return dict(n=n, types=len(c), hapax=round(sum(1 for v in c.values() if v==1)/n,4),
                top1=round(c.most_common(1)[0][1]/n,4),
                top10=round(sum(v for _,v in c.most_common(10))/n,4))

def edge_stats(words,k=2):
    p=[''.join(su(w)[:k]) for w in words if len(su(w))>=k]
    s=[''.join(su(w)[-k:]) for w in words if len(su(w))>=k]
    def cov(lst):
        c=Counter(lst); n=len(lst)
        run=0; m=0
        for _,v in c.most_common():
            run+=v; m+=1
            if run/n>=0.5: break
        H=-sum((v/n)*math.log2(v/n) for v in c.values())
        return dict(top10=round(100*sum(v for _,v in c.most_common(10))/n,1),
                    n_to50=m, H=round(H,2), types=len(c))
    return cov(p), cov(s)

def entropy(seq,k):
    if k==0:
        c=Counter(seq); n=len(seq)
        return -sum((v/n)*math.log2(v/n) for v in c.values())
    ctx=defaultdict(Counter)
    for i in range(len(seq)-k): ctx[tuple(seq[i:i+k])][seq[i+k]]+=1
    tot=sum(sum(c.values()) for c in ctx.values()); H=0.0
    for c in ctx.values():
        s=sum(c.values()); H+=(s/tot)*(-sum((v/s)*math.log2(v/s) for v in c.values()))
    return H

def main():
    ZL='ZL3b-n-7b351ee4.txt'
    zw=load_zl(ZL)
    out={}
    out['zl_words']=len(zw); out['zl_units']=sum(len(su(w)) for w in zw)
    out['wordlen']=wordlen_stats(zw)
    out['vocab']=vocab_stats(zw)
    p,s=edge_stats(zw)
    out['prefix'],out['suffix']=p,s
    stream=[u for w in zw for u in su(w)]
    H0,H1,H2=entropy(stream,0),entropy(stream,1),entropy(stream,2)
    out['entropy']=dict(H0=round(H0,3),H1=round(H1,3),H2=round(H2,3),ratio=round(H1/H0,3))
    # random-break null
    rng=random.Random(20261215)
    N=len(stream); W=len(zw); pbreak=W/N
    geo_le3=1-(1-pbreak)**3; geo_ge5=(1-pbreak)**4
    out['random_break_null']=dict(p=round(pbreak,5),
        exp_le3=round(100*geo_le3,1), exp_ge5=round(100*100*geo_ge5,1)/100)
    # generator nulls
    uni=Counter(stream); big=defaultdict(Counter)
    for a,b in zip(stream,stream[1:]): big[a][b]+=1
    ulen=[len(su(w)) for w in zw]
    def gen_unigram():
        ks=list(uni); ws=[uni[k] for k in ks]
        return [''.join(rng.choices(ks,weights=ws,k=L)) for L in ulen]
    def gen_bigram():
        ks=list(uni); ws=[uni[k] for k in ks]; out=[]; cur=rng.choice(ks)
        for L in ulen:
            w=[cur]
            for _ in range(L-1):
                o=big.get(w[-1])
                if not o: w.append(rng.choices(ks,weights=ws)[0]); continue
                k2=list(o); w2=[o[k] for k in k2]
                w.append(rng.choices(k2,weights=w2)[0])
            cur=w[-1]; out.append(''.join(w))
        return out
    out['null_unigram']=vocab_stats(gen_unigram())
    out['null_bigram']=vocab_stats(gen_bigram())
    # reference corpora
    refs={}
    refs['Manzoni']=itoks(open('manzoni_1840_clean_D-76233f8f.txt',encoding='utf-8',errors='replace').read())
    refs['Dante']=itoks(open('dante_petrocchi_commedia_clean_D-aa74330e.txt',encoding='utf-8',errors='replace').read())
    for pth,lab in [('corpora/es_quijote.txt','Spanish'),('corpora/fr_candide.txt','French'),
                    ('corpora/de_faust.txt','German'),('corpora/pt_1.txt','Portuguese'),
                    ('corpora/fi_kalevala.txt','Finnish'),('corpora/cs_1.txt','Czech1'),
                    ('corpora/cs_2.txt','Czech2'),('corpora/nl_1.txt','Dutch'),
                    ('corpora/hu_1.txt','Hungarian'),('corpora/cy_1.txt','Welsh')]:
        if os.path.exists(pth): refs[lab]=gut(pth)
    lat=''.join(re.sub(r'<[^>]+>',' ',open(f,encoding='latin-1',errors='replace').read())
                for f in sorted(glob.glob('corpora/lat*.html')))
    refs['Latin-Caesar']=itoks(re.sub(r'&[a-z]+;',' ',lat))
    vb=[]
    for f in sorted(glob.glob('corpora/lat_vulgate_*.txt')): vb+=gut(f)
    if vb: refs['Latin-Vulgate']=vb
    table={}
    for lab,ws in refs.items():
        wl=wordlen_stats(ws); vo=vocab_stats(ws); pp,ss=edge_stats(ws)
        chars=[c for c in re.sub(r'[^a-z]','',strip_acc(' '.join(ws)))]
        h0,h1=entropy(chars,0),entropy(chars,1)
        tv=0.5*sum(abs(out['wordlen']['dist'].get(L,0)-wl['dist'].get(L,0)) for L in range(1,26))
        table[lab]=dict(n=len(ws),mean=wl['mean'],p_le3=wl['p_le3'],p_ge5=wl['p_ge5'],
                        TV_len=round(tv,4),types=vo['types'],top1=vo['top1'],top10=vo['top10'],
                        pref_top10=pp['top10'],pref_to50=pp['n_to50'],suf_top10=ss['top10'],
                        suf_to50=ss['n_to50'],suf_H=ss['H'],H1H0=round(h1/h0,3))
    out['references']=table
    print(json.dumps(out,ensure_ascii=False,indent=1))
if __name__=='__main__':

    main()
