# -*- coding: utf-8 -*-
import re,math,json,random,collections,statistics,unicodedata,itertools
exec(open('/downloads/gen/wordtest.py').read().split("if __name__")[0])
N=20000
MS=open('/downloads/gen/heaps.py').read().split("corpora=")[0]
ns={}; exec(MS,ns)
ms_tokens=ns['norm'][:N]
SYM=sorted({c for t in ns['raw'] for c in t})
# ---- fingerprint ----
def zipf(T):
    c=collections.Counter(T); fr=sorted(c.values(),reverse=True)[:1000]
    X=[math.log(i+1) for i in range(len(fr))]; Y=[math.log(v) for v in fr]
    mx=sum(X)/len(X); my=sum(Y)/len(Y)
    return sum((x-mx)*(y-my) for x,y in zip(X,Y))/sum((x-mx)**2 for x in X)
def brep(T):
    bg=[(T[i],T[i+1]) for i in range(len(T)-1)]; bc=collections.Counter(bg)
    return sum(v-1 for v in bc.values() if v>1)/len(bg)
def ent(T):
    c=collections.Counter(T); n=len(T)
    return -sum((v/n)*math.log2(v/n) for v in c.values())
def beta(T):
    seen=set(); X=[];Y=[]
    for i,t in enumerate(T,1):
        seen.add(t)
        if i%200==0: X.append(math.log(i)); Y.append(math.log(len(seen)))
    mx=sum(X)/len(X); my=sum(Y)/len(Y)
    return sum((x-mx)*(y-my) for x,y in zip(X,Y))/sum((x-mx)**2 for x in X)
def decomp(T,L):
    f=collections.Counter(T); sub=[t for t in T if len(t)==L]
    d=0; parts=set()
    for t in sub:
        for i in range(1,L):
            if f.get(t[:i],0)>=5 and f.get(t[i:],0)>=5:
                d+=1; parts.add(t[:i]); parts.add(t[i:]); break
    return 100.0*d/max(1,len(sub)),parts
def sufshare(T):
    SUF=set()
    end=collections.Counter(); tot=collections.Counter()
    for t in T:
        L=len(t)
        for k in range(1,min(4,L-1)+1): end[t[-k:]]+=1
        for i in range(L):
            for k in range(1,min(4,L-i)+1): tot[t[i:i+k]]+=1
    SUF={s for s in end if end[s]>=5 and end[s]/tot[s]>=0.95}
    cells=collections.defaultdict(set)
    for t in T:
        if len(t) not in (5,6): continue
        for k in range(min(4,len(t)-2),0,-1):
            if t[-k:] in SUF: cells[t[:-k]].add(t[-k:]); break
    SU=set()
    for v in cells.values(): SU|=v
    # suffix-only share among stems' suffixes
    pos=collections.defaultdict(set)
    for t in T:
        if len(t) not in (5,6): continue
        for s in SU:
            st=0
            while True:
                j=t.find(s,st)
                if j<0: break
                pos[s].add('F' if j+len(s)==len(t) else ('I' if j==0 else 'M')); st=j+1
    only=[s for s in SU if pos[s]=={'F'}]
    return 100.0*len(only)/max(1,len(SU))
def fp(T):
    L=[len(t) for t in T]
    return {'len':sum(L)/len(T),'s46':sum(1 for x in L if 4<=x<=6)/len(T),'ttr':len(set(T[:10000]))/10000,
            'zipf':zipf(T[:10000]),'H':ent(T[:10000]),'brep':brep(T[:10000]),'beta':beta(T),
            'd5':decomp(T,5)[0],'d6':decomp(T,6)[0],'suf':sufshare(T)}
# ---- language bases ----
def base(path,limit):
    w=lang_words(path)
    if 'greek' in path: w=[t for t in w if is_greek(t)]
    return w[:limit]
IT=base(CORP['italian'],N); GR=base(CORP['greek'],N)
# ---- transforms ----
def mk_alpha(tokens):
    return sorted({c for t in tokens for c in t})
def t_sub(tokens,rnd,alpha):
    perm=SYM[:]; rnd.shuffle(perm); mp=dict(zip(alpha,perm))
    return [''.join(mp.get(c,c) for c in t) for t in tokens]
def t_hom(tokens,rnd,alpha,k,skew):
    mp={}
    for c in alpha:
        pool=rnd.sample(SYM,k)
        mp[c]=pool
    out=[]
    for t in tokens:
        s=''
        for c in t:
            p=mp.get(c)
            if not p: s+=c; continue
            if skew=='u': s+=rnd.choice(p)
            else: s+=p[0] if rnd.random()<0.6 else rnd.choice(p)
        out.append(s)
    return out
def t_null(tokens,rnd,alpha,p,mode):
    out=[]
    for t in tokens:
        s=''
        for c in t:
            s+=c
            if rnd.random()<p: s+=rnd.choice(SYM)
        if mode=='tok' and rnd.random()<p: out.append(rnd.choice(SYM))
        out.append(s)
    return out
def t_reseg(tokens,rnd,alpha):
    s=''.join(tokens); out=[]; i=0
    lens=[len(t) for t in tokens]
    while i<len(s):
        L=lens[rnd.randrange(len(lens))]
        out.append(s[i:i+L]); i+=L
    return out
def t_merge(tokens,rnd,alpha):
    out=[]; i=0
    while i<len(tokens):
        if i+1<len(tokens) and rnd.random()<0.5: out.append(tokens[i]+tokens[i+1]); i+=2
        else: out.append(tokens[i]); i+=1
    return out
def t_split(tokens,rnd,alpha):
    out=[]
    for t in tokens:
        if len(t)>=4 and rnd.random()<0.5:
            j=rnd.randrange(1,len(t)); out+= [t[:j],t[j:]]
        else: out.append(t)
    return out
def t_trans(tokens,rnd,alpha,s):
    out=[]
    for t in tokens:
        L=list(t); i=0
        while i+s<len(L):
            if rnd.random()<0.1: L[i],L[i+s]=L[i+s],L[i]
            i+=1
        out.append(''.join(L))
    return out
def compose(*fs):
    def f(tokens,rnd,alpha):
        for g in fs: tokens=g(tokens,rnd,alpha)
        return tokens
    return f

if __name__=='__main__':
    import sys
    TGT=fp(ms_tokens)
    print('MANUSCRIPT@20k target:',json.dumps({k:round(v,4) for k,v in TGT.items()}),flush=True)
    rows=json.load(open('/downloads/gen/langs2.json'))['rows']
    LANGS=['latin','german','italian','spanish','french','greek_ancient','english','hebrew','arabic']
    SD={}
    for k in ('ttr','zipf','H','brep','beta'):
        SD[k]=statistics.pstdev([rows[l][k] for l in LANGS])
    SD['len']=statistics.pstdev([rows[l]['mean_len'] for l in LANGS])
    SD['s46']=statistics.pstdev([rows[l]['share46'] for l in LANGS])
    for k in ('d5','d6'): SD[k]=0.10*abs(TGT[k])
    def dist(f):
        zs=[]
        for k,sd in SD.items():
            v=f[k]; t=TGT[k]; zs.append(((v-t)/max(sd,1e-9))**2)
        return math.sqrt(sum(zs)/len(zs))
    def run(name,fn,tokens,reps=3,seed=0):
        ds=[]
        for r in range(reps):
            rnd=random.Random(seed*1000+r)
            alpha=mk_alpha(tokens)
            T=fn(tokens,rnd,alpha)
            f=fp(T); ds.append(dist(f))
        print('%-22s d=%.2f  [%s]'%(name,statistics.mean(ds),', '.join('%.2f'%d for d in ds)),flush=True)
        return statistics.mean(ds)
    VAR=[('plain',lambda t,r,a:t),('sub',t_sub),
         ('hom2',lambda t,r,a:t_hom(t,r,a,2,'u')),('hom3',lambda t,r,a:t_hom(t,r,a,3,'u')),
         ('hom4',lambda t,r,a:t_hom(t,r,a,4,'u')),('hom3skew',lambda t,r,a:t_hom(t,r,a,3,'s')),
         ('null05',lambda t,r,a:t_null(t,r,a,0.05,'let')),('null15',lambda t,r,a:t_null(t,r,a,0.15,'let')),
         ('null25',lambda t,r,a:t_null(t,r,a,0.25,'let')),
         ('reseg',t_reseg),('merge',t_merge),('split',t_split),
         ('trans2',lambda t,r,a:t_trans(t,r,a,2)),('trans3',lambda t,r,a:t_trans(t,r,a,3)),
         ('sub+null15',compose(t_sub,lambda t,r,a:t_null(t,r,a,0.15,'let'))),
         ('sub+reseg',compose(t_sub,t_reseg)),
         ('hom3+null10',compose(lambda t,r,a:t_hom(t,r,a,3,'u'),lambda t,r,a:t_null(t,r,a,0.10,'let')))]
    res={}
    print('\n--- ITALIAN (20k tokens, 3 reps) ---',flush=True)
    for n,f in VAR: res[n]=run(n,f,IT)
    best=sorted(res.items(),key=lambda kv:kv[1])[:3]
    print('\n--- GREEK for best 3 ---',flush=True)
    gres={}
    for n,_ in best:
        fn=dict(VAR)[n]; gres[n]=run(n,fn,GR)
    json.dump({'target':TGT,'italian':res,'greek':gres},open('/downloads/gen/synth.json','w'),indent=1)
    print('\nDONE')
