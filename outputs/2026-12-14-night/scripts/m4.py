import numpy as np, json, collections, time, re, hashlib, os

t0=time.time()
ZL='/downloads/z/ZL3b-n.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
A=21; MAXPER=3; SURJ=True; BASE=22; MAXLEN=12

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
WLIST=[[UI[u] for u in w] for ws in loci for w in ws]
NW=len(WLIST); N=sum(len(w) for w in WLIST)
word_len=np.array([len(w) for w in WLIST],dtype=np.int64)
print("loci",len(loci),"words",NW,"units",N,flush=True)

vocab_words=set()
for line in open('/downloads/z/it_50k.txt',encoding='utf-8'):
    w=line.split()[0].lower()
    if w and all(ch in LI for ch in w) and len(w)<=MAXLEN: vocab_words.add(w)
def code_of(letters):
    c=1
    for ch in letters: c=c*BASE+(LI[ch]+1)
    return c
vocab_codes=np.array(sorted(code_of(w) for w in vocab_words),dtype=np.int64)
print("vocab",len(vocab_words),flush=True)

def weights_for(k): return np.array([BASE**(k-1-i) for i in range(k)],dtype=np.int64)
word_w=[weights_for(k) for k in range(MAXLEN+1)]

def rebuild(wordlists):
    aw=[[] for _ in range(31)]; awt=[[] for _ in range(31)]
    for wi,w in enumerate(wordlists):
        if len(w)>MAXLEN: continue
        ws=word_w[len(w)]; acc=collections.defaultdict(int)
        for j,s in enumerate(w): acc[s]+=int(ws[j])
        for s,val in acc.items(): aw[s].append(wi); awt[s].append(val)
    return [np.array(x,dtype=np.int64) for x in aw],[np.array(x,dtype=np.int64) for x in awt]

AFF_WORDS,AFF_W=rebuild(WLIST)
CUR={'wlist':WLIST,'aff_words':AFF_WORDS,'aff_w':AFF_W}

def codes_for(m,wl):
    codes=np.zeros(len(wl),dtype=np.int64)
    for wi,w in enumerate(wl):
        if len(w)>MAXLEN: codes[wi]=-1; continue
        c=1
        for s in w: c=c*BASE+(int(m[s])+1)
        codes[wi]=c
    return codes
def in_vocab(codes):
    idx=np.clip(np.searchsorted(vocab_codes,codes),0,len(vocab_codes)-1)
    return vocab_codes[idx]==codes

lf=collections.Counter(ch for w in vocab_words for ch in w)
LETTERS_BY_FREQ=[LI[c] for c,_ in lf.most_common()]

def start_map(seed,counts):
    r=np.random.default_rng(seed)
    order=list(range(31)); r.shuffle(order); order.sort(key=lambda i:-counts[i])
    m=np.zeros(31,dtype=np.int16); lc=np.zeros(A,dtype=int)
    for i,s in enumerate(order):
        L=LETTERS_BY_FREQ[i%21]
        if lc[L]>=MAXPER: L=[x for x in LETTERS_BY_FREQ if lc[x]<MAXPER][0]
        m[s]=L; lc[L]+=1
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False):
            old=int(m[s]); ok=[x for x in range(A) if lc[x]<MAXPER and lc[old]>1]
            if not ok: continue
            lc[old]-=1; L=int(r.choice(ok)); m[s]=L; lc[L]+=1
    return m

def ascent_words(m0,max_pass=60):
    wl=CUR['wlist']; af=CUR['aff_words']; awt=CUR['aff_w']
    m=m0.copy(); lc=np.bincount(m,minlength=A)
    codes=codes_for(m,wl); inv=in_vocab(codes); cur=int(inv.sum()); npass=0
    for p in range(max_pass):
        changed=False
        for s in range(31):
            W=af[s]
            if len(W)==0: continue
            old=int(m[s])
            if SURJ and lc[old]<=1: continue
            base=codes[W]; oldhits=int(inv[W].sum())
            best=old; bestgain=0
            for a in range(A):
                if a==old or lc[a]>=MAXPER: continue
                nc=base+(a-old)*awt[s]
                gain=int(in_vocab(nc).sum())-oldhits
                if gain>bestgain: bestgain=gain; best=a
            if best!=old:
                nc=base+(best-old)*awt[s]
                codes[W]=nc; inv[W]=in_vocab(nc); cur=int(inv.sum())
                lc[old]-=1; lc[best]+=1; m[s]=best; changed=True
        npass=p+1
        if not changed: break
    return m, cur/len(wl), npass

FLAT=np.array([s for w in WLIST for s in w],dtype=np.int16)
counts=np.bincount(FLAT,minlength=31)
CK='/downloads/z/m4_ck.json'

def scrambled_words(c):
    rng=np.random.default_rng(int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16))
    flat=FLAT.copy(); rng.shuffle(flat)
    out=[]; pos=0
    for k in word_len:
        out.append(flat[pos:pos+k].tolist()); pos+=k
    return out

def save_ck(res,scr,bar_q,sigma,cal,delta):
    json.dump(dict(res=res,scr=scr,bar_q=bar_q,sigma=sigma,cal=cal,delta=delta),open(CK,'w'))

if os.path.exists(CK):
    d=json.load(open(CK))
    res=d['res']; scr=d['scr']; bar_q=d['bar_q']; sigma=d['sigma']; cal=d['cal']; delta=d['delta']
    print("checkpoint loaded: best",round(max(r['score'] for r in res),4),flush=True)
else:
    res=[]
    for seed in range(1,21):
        m,sc,ps=ascent_words(start_map(seed,counts))
        res.append(dict(seed=seed,map=m.tolist(),score=sc,passes=ps))
        print(f"seed {seed:2d} rate={sc:.4f} passes={ps}",flush=True)
    scr=[]
    for c in range(95):
        wl=scrambled_words(c)
        CUR['wlist']=wl; CUR['aff_words'],CUR['aff_w']=rebuild(wl)
        m,sc,ps=ascent_words(start_map(1,counts))
        scr.append(dict(c=c,score=sc))
        if (c+1)%25==0: print("scr",c+1,round(time.time()-t0,1),flush=True)
    scores=sorted([x['score'] for x in scr],reverse=True)
    bar_q=scores[4]; sigma=float(np.std(scores))
    cal=None; delta=None
    save_ck(res,scr,bar_q,sigma,cal,delta)
    print("Bar_q",round(bar_q,6),"sigma",round(sigma,6),flush=True)

best=max(res,key=lambda r:r['score'])
scores=sorted([x['score'] for x in scr],reverse=True)
if cal is None:
    cal=[]
    for c in range(95,100):
        wl=scrambled_words(c)
        CUR['wlist']=wl; CUR['aff_words'],CUR['aff_w']=rebuild(wl)
        rs=[ascent_words(start_map(s,counts))[1] for s in range(1,21)]
        cal.append(dict(c=c,max20=max(rs),median20=float(np.median(rs))))
    delta=float(np.mean([x['max20']-x['median20'] for x in cal]))
    save_ck(res,scr,bar_q,sigma,cal,delta)
    print("DELTA",round(delta,6),flush=True)
else:
    print("calibration from checkpoint, DELTA",round(delta,6),flush=True)
CUR['wlist']=WLIST; CUR['aff_words'],CUR['aff_w']=rebuild(WLIST)

m=np.array(best['map'],dtype=np.int16)
dec=[LETTERS[x] for x in m[FLAT]]
def H(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0=H(collections.Counter(dec))
H1c=H(collections.Counter(zip(dec[:-1],dec[1:]))) - H(collections.Counter(dec[:-1]))
byctx=collections.defaultdict(collections.Counter); pos=0
for k in word_len:
    w=dec[pos:pos+k]; pos+=k
    for i in range(1,len(w)): byctx[w[i-1]][w[i]]+=1
tot=sum(sum(c.values()) for c in byctx.values())
H1w=sum((sum(c.values())/tot)*H(c) for c in byctx.values())
pos=0; dw=[]
for k in word_len:
    dw.append(''.join(dec[pos:pos+k])); pos+=k
smp=dw[:int(len(dw)*0.15)]
inl=[w in vocab_words for w in smp]
rate=sum(inl)/len(smp); chars=sum(len(w) for w in smp)
cov=sum(len(w) for w,ok in zip(smp,inl) if ok)/chars
br=0;cur=0;bs=0
for i,ok in enumerate(inl):
    if ok:
        cur+=1
        if cur>br: br=cur; bs=i-cur+1
    else: cur=0
seg=' '.join(smp[bs:bs+br])
print("decoded H0",round(H0,6),"H1c",round(H1c,6),"H1w",round(H1w,6),flush=True)
print("A3",round(rate,4),round(cov,4),br,"|",seg,flush=True)

out=dict(branch='C: objective = share of decoded words found in it_50k',
 constraints='each Italian letter <= 3 units; surjective on all 21 letters',
 vocabulary=f'{len(vocab_words)} Italian words (it_50k filtered to the 21-letter alphabet)',
 best=dict(seed=best['seed'],score=best['score'],passes=best['passes'],letters_used=len(set(best['map'])),
           map={UNITS[i]:LETTERS[int(m[i])] for i in range(31)}),
 seeds=[{k:v for k,v in r.items() if k!='map'} for r in res],
 bar_q=bar_q,sigma=sigma,scrambled_max=scores[0],scrambled_median=float(np.median(scores)),
 scrambled=scr,calibration=cal,delta=delta,
 K2=dict(manuscript_score=best['score'],bar_q=bar_q,passes=bool(best['score']>bar_q)),
 K3=dict(H0=H0,H1c=H1c,H1w=H1w,within=[bool(abs(H0-3.8642)<=0.02),bool(abs(H1w-2.2014)<=0.02)],
         fires=bool(abs(H0-3.8642)<=0.02 or abs(H1w-2.2014)<=0.02)),
 A3=dict(sample_words=len(smp),real_word_rate=float(rate),coverage=float(cov),longest_chain=int(br),segment=seg),
 decoded_first200=''.join(dec[:200]),elapsed_s=time.time()-t0)
json.dump(out,open('/downloads/z/m4_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1))
