# -*- coding: utf-8 -*-
"""Unified limited-lexicon segmentation attack: manuscript key vs four languages.
DP identical to seg3.py (LAM=0.5, min 4, max 12, coverage = covered letters / letters).
"""
import re, json, math, time, random, collections, unicodedata, sys

LAM=0.5; MINL,MAXL=4,12
def norm(txt):
    t=unicodedata.normalize('NFKD',txt.lower())
    t=''.join(c for c in t if not unicodedata.combining(c))
    return re.findall(r'[^\W\d_]+',t,flags=re.UNICODE)
def clean(t):
    m=re.search(r'\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG.*?\*\*\*',t,re.S)
    if m: t=t[m.end():]
    m=re.search(r'\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG',t)
    if m: t=t[:m.start()]
    return t
CORP={'latin':'/downloads/corpus_latin-7b411e2f.txt','italian':'/downloads/corpus_italian-74c8343b.txt',
      'greek':'/downloads/corpus_greek_ancient-693f4f3d.txt','german':'/downloads/corpus_german-b35734d1.txt'}
def is_greek(t): return all(0x370<=ord(c)<=0x3ff or 0x1f00<=ord(c)<=0x1fff for c in t)
def lang_words(path):
    w=norm(clean(open(path,encoding='utf-8',errors='replace').read()))
    if 'greek' in path: w=[t for t in w if is_greek(t)]
    return w
def build_lex(words):
    cut=int(len(words)*0.8)
    train,held=words[:cut],words[cut:]
    cnt=collections.Counter(t for t in train if MINL<=len(t)<=MAXL)
    lex={t for t,c in cnt.items() if c>=2}
    by=collections.defaultdict(set)
    for t in lex: by[len(t)].add(t)
    return lex,dict(by),sorted(by),held
def dp(s,BY,LENS):
    n=len(s); best=[0.0]*(n+1); back=[0]*(n+1)
    for i in range(n-1,-1,-1):
        b=best[i+1]; bl=0
        for L in LENS:
            j=i+L
            if j>n: break
            if s[i:j] in BY[L]:
                v=L-LAM+best[j]
                if v>b: b=v; bl=L
        best[i]=b; back[i]=bl
    return best[0]
def cov(s,BY,LENS):
    n=len(s); best=[0.0]*(n+1); back=[0]*(n+1)
    for i in range(n-1,-1,-1):
        b=best[i+1]; bl=0
        for L in LENS:
            j=i+L
            if j>n: break
            if s[i:j] in BY[L]:
                v=L-LAM+best[j]
                if v>b: b=v; bl=L
        best[i]=b; back[i]=bl
    i=0; covd=0; w=0
    while i<n:
        L=back[i]
        if L: covd+=L; w+=1
        i+=(L or 1)
    return covd/n, w, best[0]
def zl_tokens():
    src=open('/downloads/gen/heaps.py').read().split("corpora=")[0]
    ns={}; exec(src,ns); return ns['raw']
if __name__=='__main__':
    BUD=float(sys.argv[1]) if len(sys.argv)>1 else 12
    zl=zl_tokens()
    SYM=sorted({c for t in zl for c in t})
    freq=collections.Counter(c for t in zl for c in t)
    SYMSORT=[c for c,_ in freq.most_common()]
    print('manuscript symbols %d: %s'%(len(SYM),''.join(SYMSORT)),flush=True)
    out={}
    for name,path in CORP.items():
        words=lang_words(path)
        lex,BY,LENS,held=build_lex(words)
        alpha=collections.Counter(c for t in words for c in t)
        ASORT=[c for c,_ in alpha.most_common()]
        if name=='greek': ASORT=[c for c in ASORT if is_greek(c)]
        print('\n=== %s: words %d, alphabet %d, lexicon %d (4-12, >=2)'%(name,len(words),len(ASORT),len(lex)),flush=True)
        # key: manuscript symbol rank -> language letter rank (wrap for duplicates)
        key={s:ASORT[i%len(ASORT)] for i,s in enumerate(SYMSORT)}
        stream_all=''.join(''.join(key[c] for c in t) for t in zl)
        samp=''.join(''.join(key[c] for c in t) for t in zl[:600])
        t0=time.time(); v=dp(samp,BY,LENS); dt=time.time()-t0
        print('   dp on 600-token sample %.2fs (%d chars); full stream %d chars'%(dt,len(samp),len(stream_all)),flush=True)
        freq_cov=cov(stream_all,BY,LENS)
        print('   frequency-seed key: coverage %.4f  words %d'%(freq_cov[0],freq_cov[1]),flush=True)
        # hill climbing, 4 seeds, swaps of images
        rnd=random.Random(2026); best_keys=[]
        for sd in range(4):
            k=dict(key) if sd==0 else {s:ASORT[rnd.randrange(len(ASORT))] for s in SYMSORT}
            # ensure surjective: assign each letter at least once
            if sd>0:
                for i,a in enumerate(ASORT): k[SYMSORT[i%len(SYMSORT)]]=a
            def sc(kk): return dp(''.join(''.join(kk[c] for c in t) for t in zl[:600]),BY,LENS)
            cur=sc(k); best=cur; t1=time.time(); it=0; T=0.6
            while time.time()-t1<BUD and it<30000:
                a,b=rnd.sample(SYMSORT,2)
                if k[a]==k[b]: it+=1; continue
                k[a],k[b]=k[b],k[a]
                v2=sc(k)
                if v2>=cur or rnd.random()<math.exp((v2-cur)/max(T,1e-9)):
                    cur=v2
                    if v2>best: best=v2
                else: k[a],k[b]=k[b],k[a]
                T*=0.99993; it+=1
            s2=''.join(''.join(k[c] for c in t) for t in zl)
            fc=cov(s2,BY,LENS)
            print('   seed %d: %d moves in %.0fs | sample dp %.1f | full coverage %.4f words %d'%(sd,it,time.time()-t1,best,fc[0],fc[1]),flush=True)
            best_keys.append({'seed':sd,'moves':it,'sample':round(best,1),'coverage':round(fc[0],4),'words':fc[1]})
        # scrambled control: shuffle letters inside each token (same length)
        r2=random.Random(5)
        scr=[]
        for t in zl:
            L=list(t); r2.shuffle(L); scr.append(''.join(L))
        scr_s=''.join(''.join(key[c] for c in t) for t in scr)
        sc_cov=cov(scr_s,BY,LENS)
        print('   scrambled-letters control: coverage %.4f words %d'%(sc_cov[0],sc_cov[1]),flush=True)
        # 99 random keys on a 10000-char prefix
        pre_src=[]; tot=0
        for t in zl:
            pre_src.append(t); tot+=len(t)
            if tot>=10000: break
        vals=[]
        for _ in range(99):
            k={s:ASORT[rnd.randrange(len(ASORT))] for s in SYMSORT}
            for i,a in enumerate(ASORT): k[SYMSORT[i%len(SYMSORT)]]=a
            vals.append(cov(''.join(''.join(k[c] for c in t) for t in pre_src),BY,LENS)[0])
        vals.sort()
        print('   random keys (n=99, 10k chars): median %.4f  p95 %.4f  max %.4f'%(vals[49],vals[94],vals[-1]),flush=True)
        out[name]={'lexicon':len(lex),'alphabet':len(ASORT),'freq_seed':round(freq_cov[0],4),
                   'seeds':best_keys,'scrambled':round(sc_cov[0],4),
                   'random_median':round(vals[49],4),'random_max':round(vals[-1],4)}
        json.dump(out,open('/downloads/gen/wordtest.json','w'),indent=1)
    print('\nDONE')
