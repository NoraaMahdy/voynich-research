import numpy as np, json, collections, time, re, hashlib, os, sys, itertools

t0=time.time()
ZL='/downloads/z/ZL3b-n.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
A=21; MAXPER=3; BASE=22; MAXLEN=12; MAXPASS=3
NDIG=100          # number of digraph token types allowed

LETTERSET=set('abcdefghijklmnopqrstuvwxyz'); COMPOUNDS=['cth','cph','cfh','ckh','ch','sh']
def tokenize(w):
    out=[];i=0
    while i<len(w):
        for c in COMPOUNDS:
            if w.startswith(c,i): out.append(c); i+=len(c); break
        else:
            if w[i] in LETTERSET: out.append(w[i])
            i+=1
    return out
def clean(x):
    x=re.sub(r'<%>|<\$>','',x); x=re.sub(r'<![^>]*>','',x)
    x=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',x); x=re.sub(r'\{[^}]*\}','',x); return x
recs=[]
for line in open(ZL,encoding='utf-8',errors='replace').read().split('\n'):
    m=re.match(r'^<([^>]+)>\s*(.*)$',line)
    if m: recs.append((m.group(1),m.group(2)))
loci=[]
for tag,x in recs:
    if '.' not in tag: continue
    st=tag.split(',',1)[1].split(',')[0]
    if st not in ('@P0','+P0'): continue
    ws=[tokenize(w) for w in re.split(r'[.,]',clean(x))]
    ws=[w for w in ws if w]
    if len(ws)<4: continue
    loci.append(ws)
cntd=collections.Counter(u for ws in loci for w in ws for u in w)
UNITS=[u for u,_ in cntd.most_common()]; UI={u:i for i,u in enumerate(UNITS)}
WORDS=[[UI[u] for u in w] for ws in loci for w in ws]
NW=len(WORDS)
print("mode Z: words",NW,flush=True)

# digraph vocabulary: top NDIG adjacent pairs
pc=collections.Counter()
for w in WORDS:
    for i in range(len(w)-1): pc[(w[i],w[i+1])]+=1
DIG=[p for p,_ in pc.most_common(NDIG)]
TOKENS=[(u,) for u in range(31)]+DIG
TI={t:i for i,t in enumerate(TOKENS)}
print("tokens",len(TOKENS),flush=True)

vocab_words=set()
for line in open('/downloads/z/it_50k.txt',encoding='utf-8'):
    w=line.split()[0].lower()
    if w and all(ch in LI for ch in w) and len(w)<=MAXLEN: vocab_words.add(w)
def code_of(s):
    c=1
    for ch in s: c=c*BASE+(LI[ch]+1)
    return c
vocab_codes=np.array(sorted(code_of(w) for w in vocab_words),dtype=np.int64)
def in_vocab(codes):
    idx=np.clip(np.searchsorted(vocab_codes,codes),0,len(vocab_codes)-1)
    return vocab_codes[idx]==codes
lf=collections.Counter(ch for w in vocab_words for ch in w)
LBF=[LI[c] for c,_ in lf.most_common()]

# segmentation: list of token-index lists per word (start: all singletons)
def seg_singletons():
    return [[TI[(u,)] for u in w] for w in WORDS]
SEG=seg_singletons()

def seg_choices(w):
    """all segmentations of a unit sequence into singles and allowed digraphs"""
    k=len(w); out=[]
    for mask in range(1<<(k-1)):
        toks=[]; i=0; ok=True
        while i<k:
            if i<k-1 and (mask>>i)&1:
                t=(w[i],w[i+1])
                if t not in TI: ok=False; break
                toks.append(TI[t]); i+=2
            else:
                toks.append(TI[(w[i],)]); i+=1
        if ok: out.append(toks)
    return out

def build_slots(seg):
    aff=collections.defaultdict(lambda: collections.defaultdict(int))
    for wi,toks in enumerate(seg):
        k=len(toks)
        if k>MAXLEN: continue
        for j,t in enumerate(toks):
            pos=0 if j==0 else (2 if j==k-1 else 1)
            aff[t*3+pos][wi]+=BASE**(k-1-j)
    return aff
def slot_arrays(aff):
    keys=sorted(aff)
    W=[np.array(sorted(aff[k]),dtype=np.int64) for k in keys]
    WT=[np.array([aff[k][w] for w in sorted(aff[k])],dtype=np.int64) for k in keys]
    return keys,W,WT

def decode_codes(M,seg):
    codes=np.zeros(len(seg),dtype=np.int64); lens=np.zeros(len(seg),dtype=np.int64)
    for wi,toks in enumerate(seg):
        if len(toks)>MAXLEN: codes[wi]=-1; lens[wi]=len(toks); continue
        c=1
        for t in toks: c=c*BASE+(int(M[t])+1)
        codes[wi]=c; lens[wi]=len(toks)
    return codes,lens

def score_all(M,seg):
    codes,lens=decode_codes(M,seg); inv=in_vocab(codes)
    rate=inv.mean(); cov=(lens*inv).sum()/lens.sum()
    return float(rate),float(cov),codes,inv,lens

def init_map(seed,nslots,keys):
    r=np.random.default_rng(seed); M=np.zeros(len(TOKENS),dtype=np.int16)
    for p in range(3):
        lc=np.zeros(A,dtype=int)
        ks=[k for k in keys if k%3==p]
        r.shuffle(ks)
        for j,k in enumerate(ks):
            L=LBF[j%21]
            if lc[L]>=MAXPER: L=[x for x in LBF if lc[x]<MAXPER][0]
            M[k//3]=L; lc[L]+=1
        # leftover letters for tokens not in keys at this position
    for t in range(len(TOKENS)):
        if M[t]==0 and r.random()<1: pass
    return M

def ensure_all_tokens(M,rng):
    for t in range(len(TOKENS)):
        if M[t] is None: M[t]=int(rng.integers(0,A))
    return M

def resegment(M,seg):
    new=[]
    for wi,w in enumerate(WORDS):
        best=seg[wi]; bestscore=(-1,-1)
        cands = seg_choices(w) if len(w)<=8 else [seg[wi]]
        for toks in cands:
            c=1
            for t in toks: c=c*BASE+(int(M[t])+1)
            ok=bool(in_vocab(np.array([c]))[0])
            sc=(1 if (ok and len(toks)>=5) else 0, len(toks) if ok else 0)
            if sc>bestscore: bestscore=sc; best=toks
        new.append(best)
    return new

def ascent(M,seg,max_pass=MAXPASS):
    aff=build_slots(seg); keys,W,WT=slot_arrays(aff)
    codes,lens=decode_codes(M,seg); inv=in_vocab(codes)
    islong=(lens>=5)
    LONGT=float((lens*islong).sum())
    LC=np.zeros((3,A),dtype=int)
    for t in range(len(TOKENS)):
        for p in range(3): LC[p][M[t]]+=1
    npass=0
    for p in range(max_pass):
        changed=False
        for si,k in enumerate(keys):
            t=k//3; pos=k%3
            Wk=W[si]; WTk=WT[si]
            if len(Wk)==0: continue
            lm=islong[Wk]
            if not lm.any(): continue
            Wk=Wk[lm]; WTk=WTk[lm]
            old=int(M[t])
            if LC[pos][old]<=1: continue
            base=codes[Wk]; Lw=lens[Wk]
            oldhits=int(inv[Wk].sum()); oldchars=int((Lw*inv[Wk]).sum())
            best=old; bestgain=0.0
            for a in range(A):
                if a==old or LC[pos][a]>=MAXPER: continue
                nc=base+(a-old)*WTk
                hit=in_vocab(nc)
                g=float(hit.sum()-oldhits)/max(1,islong.sum())+float((Lw*hit).sum()-oldchars)/LONGT
                if g>bestgain+1e-12: bestgain=g; best=a
            if best!=old:
                codes[Wk]=base+(best-old)*WTk; inv[Wk]=in_vocab(codes[Wk])
                LC[pos][old]-=1; LC[pos][best]+=1; M[t]=best; changed=True
        seg=resegment(M,seg)
        codes,lens=decode_codes(M,seg); inv=in_vocab(codes); islong=(lens>=5)
        LONGT=float((lens*islong).sum())
        npass=p+1
        if not changed: break
    m2=islong
    rate=float((inv&m2).sum()/max(1,m2.sum())); cov=float((lens*inv*m2).sum()/max(1,LONGT))
    return M,seg,rate+cov,npass,rate,cov

def run(seed):
    rng=np.random.default_rng(seed)
    seg=seg_singletons()
    aff=build_slots(seg); keys,_,_=slot_arrays(aff)
    M=np.array([int(rng.integers(0,A)) for _ in range(len(TOKENS))],dtype=np.int16)
    # frequency-ish init for singletons
    for p in range(3):
        lc=np.zeros(A,dtype=int)
        ks=[k for k in keys if k%3==p]
        for j,k in enumerate(ks):
            L=LBF[j%21]
            if lc[L]>=MAXPER: L=[x for x in LBF if lc[x]<MAXPER][0]
            M[k//3]=L; lc[L]+=1
    M,seg,sc,ps,rate,cov=ascent(M,seg)
    return dict(seed=seed,score=sc,passes=ps,rate=rate,cov=cov,
                map=[int(x) for x in M],seg=seg)

CK='/downloads/z/m8_ck.json'
D={'res':None,'scr':None,'bar_q':None,'sigma':None,'cal':None,'delta':None}
if os.path.exists(CK):
    D.update(json.load(open(CK))); print("ck loaded",flush=True)
def save():
    tmp=CK+'.tmp'
    json.dump(D,open(tmp,'w'))
    os.replace(tmp,CK)

if D['res'] is None: D['res']=[]
res=D['res']
if len(res)<20:
    for seed in range(len(res)+1,21):
        r=run(seed); res.append(r)
        print(f"seed {seed:2d} obj={r['score']:.4f} rate={r['rate']:.4f} cov={r['cov']:.4f} passes={r['passes']} t={time.time()-t0:.0f}",flush=True)
        D['res']=res; save()
best=max(res,key=lambda r:r['score'])
print("best obj",round(best['score'],4),"seed",best['seed'],flush=True)

FLAT=np.array([u for w in WORDS for u in w],dtype=np.int16)
word_len=np.array([len(w) for w in WORDS],dtype=np.int64)
def scrambled_words(c):
    rng=np.random.default_rng(int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16))
    flat=FLAT.copy(); rng.shuffle(flat)
    out=[]; pos=0
    for k in word_len:
        out.append(flat[pos:pos+k].tolist()); pos+=k
    return out

BASE_WORDS=WORDS
if D['scr'] is None: D['scr']=[]
if len(D['scr'])<95:
    for c in range(len(D['scr']),95):
        WORDS=scrambled_words(c)
        r=run(1)
        D['scr'].append(dict(c=c,score=r['score'])); save()
        if (c+1)%5==0: print("scr",c+1,round(time.time()-t0),flush=True)
scores=sorted([x['score'] for x in D['scr']],reverse=True)
if D['bar_q'] is None:
    D['bar_q']=scores[4]; D['sigma']=float(np.std(scores)); save()
    print("Bar_q",round(D['bar_q'],4),"sigma",round(D['sigma'],6),flush=True)
WORDS=BASE_WORDS
if D['cal'] is None: D['cal']=[]
if len(D['cal'])<5:
    for c in range(95+len(D['cal']),100):
        WORDS=scrambled_words(c)
        rs=[run(s)['score'] for s in range(1,21)]
        D['cal'].append(dict(c=c,max20=max(rs),median20=float(np.median(rs)))); save()
        print("cal",c,round(time.time()-t0),flush=True)
    D['delta']=float(np.mean([x['max20']-x['median20'] for x in D['cal']])); save()
WORDS=BASE_WORDS
print("DELTA",round(D['delta'],6),flush=True)

# ---------- final decode ----------
M=np.array(best['map'],dtype=np.int16)
seg=best['seg']
dec=[]
for wi,toks in enumerate(seg):
    dec.append(''.join(LETTERS[int(M[t])] for t in toks))
decstr=''.join(dec)
def H(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0=H(collections.Counter(decstr))
H1c=H(collections.Counter(zip(decstr[:-1],decstr[1:]))) - H(collections.Counter(decstr[:-1]))
byctx=collections.defaultdict(collections.Counter)
for w in dec:
    for i in range(1,len(w)): byctx[w[i-1]][w[i]]+=1
tot=sum(sum(c.values()) for c in byctx.values())
H1w=sum((sum(c.values())/tot)*H(c) for c in byctx.values())
smp=dec[:int(len(dec)*0.15)]
inl=[w in vocab_words for w in smp]
rate=sum(inl)/len(smp); chars=sum(len(w) for w in smp)
cov=sum(len(w) for w,ok in zip(smp,inl) if ok)/chars
br=0;cur=0;bs=0
for i,ok in enumerate(inl):
    if ok:
        cur+=1
        if cur>br: br=cur; bs=i-cur+1
    else: cur=0
segm=' '.join(smp[bs:bs+br])
print("decoded H0",round(H0,6),"H1c",round(H1c,6),"H1w",round(H1w,6),flush=True)
print("A3",round(rate,4),round(cov,4),br,"|",segm,flush=True)
out=dict(branch='Z: digraph-allowed positional map (unit or unit+unit -> letter), objective rate+coverage',
 ndig=NDIG,ntokens=len(TOKENS),
 best=dict(seed=best['seed'],score=best['score'],passes=best['passes'],rate=best['rate'],cov=best['cov']),
 seeds=[{k:v for k,v in r.items() if k not in ('map','seg')} for r in res],
 bar_q=D['bar_q'],sigma=D['sigma'],scrambled=D['scr'],calibration=D['cal'],delta=D['delta'],
 scrambled_max=max(x['score'] for x in D['scr']),scrambled_median=float(np.median([x['score'] for x in D['scr']])),
 K2=dict(manuscript_score=best['score'],bar_q=D['bar_q'],passes=bool(best['score']>D['bar_q'])),
 K3=dict(H0=H0,H1c=H1c,H1w=H1w,fires=bool(abs(H0-3.8642)<=0.02 or abs(H1w-2.2014)<=0.02)),
 A3=dict(sample_words=len(smp),real_word_rate=float(rate),coverage=float(cov),longest_chain=int(br),segment=segm),
 decoded_first200=decstr[:200],decoded_first100words=' '.join(dec[:100]),elapsed_s=time.time()-t0)
json.dump(out,open('/downloads/z/m8_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1),flush=True)
