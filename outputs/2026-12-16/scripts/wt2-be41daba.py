# -*- coding: utf-8 -*-
import re,json,math,time,random,collections,sys
exec(open('/downloads/gen/wordtest.py').read().split("if __name__")[0])
BUD=float(sys.argv[1]) if len(sys.argv)>1 else 4
zl=zl_tokens()
SYM=sorted({c for t in zl for c in t})
freq=collections.Counter(c for t in zl for c in t)
SYMSORT=[c for c,_ in freq.most_common()]
def search(zlt, ASORT, BY, LENS, rnd, bud, seeds=4):
    samp=''.join(''.join(''.join(k for k in t) for t in zlt[:600]))
    best_out=[]
    for sd in range(seeds):
        k={s:ASORT[i%len(ASORT)] for i,s in enumerate(SYMSORT)} if sd==0 else \
          {s:ASORT[rnd.randrange(len(ASORT))] for s in SYMSORT}
        if sd>0:
            for i,a in enumerate(ASORT): k[SYMSORT[i%len(SYMSORT)]]=a
        def sc(kk): return dp(''.join(''.join(kk[c] for c in t) for t in zlt[:600]),BY,LENS)
        cur=sc(k); best=cur; t1=time.time(); it=0; T=0.6
        while time.time()-t1<bud and it<30000:
            a,b=rnd.sample(SYMSORT,2)
            if k[a]==k[b]: it+=1; continue
            k[a],k[b]=k[b],k[a]; v2=sc(k)
            if v2>=cur or rnd.random()<math.exp((v2-cur)/max(T,1e-9)):
                cur=v2
                if v2>best: best=v2
            else: k[a],k[b]=k[b],k[a]
            T*=0.99993; it+=1
        fc=cov(''.join(''.join(k[c] for c in t) for t in zlt),BY,LENS)
        best_out.append({'seed':sd,'moves':it,'sample':round(best,1),'coverage':round(fc[0],4),'words':fc[1]})
    return best_out
rnd=random.Random(2026)
out={}
for name,path in CORP.items():
    words=lang_words(path); lex,BY,LENS,held=build_lex(words)
    alpha=collections.Counter(c for t in words for c in t)
    ASORT=[c for c,_ in alpha.most_common()]
    if name=='greek': ASORT=[c for c in ASORT if is_greek(c)]
    # capped lexicon: top 2000 words by training frequency
    tr=words[:int(len(words)*0.8)]
    cnt=collections.Counter(t for t in tr if MINL<=len(t)<=MAXL)
    top=[w for w,c in cnt.most_common(2000)]
    BY2=collections.defaultdict(set); [BY2[len(w)].add(w) for w in top]; LENS2=sorted(BY2)
    print('\n=== %s | words %d, alphabet %d, lexicon full %d, capped 2000'%(name,len(words),len(ASORT),len(lex)),flush=True)
    r=search(zl,ASORT,BY,LENS,rnd,BUD)
    print('   FULL lexicon: freq-seed %.4f | best search %.4f (seeds %s)'%(r[0]['coverage'],max(x['coverage'] for x in r),[x['coverage'] for x in r]),flush=True)
    r2=search(zl,ASORT,BY2,LENS2,rnd,BUD)
    print('   CAPPED 2000: freq-seed %.4f | best search %.4f (seeds %s)'%(r2[0]['coverage'],max(x['coverage'] for x in r2),[x['coverage'] for x in r2]),flush=True)
    scr=[]
    for t in zl:
        L=list(t); rnd.shuffle(L); scr.append(''.join(L))
    r3=search(scr,ASORT,BY2,LENS2,rnd,BUD,seeds=2)
    print('   SCRAMBLED text, capped lexicon: best search %.4f (2 seeds %s)'%(max(x['coverage'] for x in r3),[x['coverage'] for x in r3]),flush=True)
    out[name]={'lex_full':len(lex),'full':r,'capped':r2,'scrambled':r3}
    json.dump(out,open('/downloads/gen/wt2.json','w'),indent=1)
print('DONE')
