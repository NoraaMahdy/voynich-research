import numpy as np, json, collections, time, re, hashlib

ZL='/downloads/z/ZL3b-n.txt'; MANZONI='/downloads/z/manzoni_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
A=21; MAXPER=3; T_H1C=2.4855; T_H0=4.0
t0=time.time()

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
words=[[UI[u] for u in w] for ws in loci for w in ws]
lens=[len(w) for w in words]
S=np.array([x for w in words for x in w],dtype=np.int16); N=len(S)
print("manuscript loci",len(loci),"units",N,flush=True)

mw=[l.split() for l in open(MANZONI,encoding='utf-8').read().split('\n') if l.strip()]
Sm=np.array([LI[ch] for line in mw for w in line for ch in w],dtype=np.int16)
mfreq=np.bincount(Sm,minlength=A); letters_by_model=[int(i) for i in np.argsort(-mfreq)]

def symbol_stats(Sx):
    cnt=np.bincount(Sx,minlength=31).astype(np.float64)
    pc=np.bincount(Sx[:-1].astype(np.int64)*31+Sx[1:],minlength=31*31).astype(np.float64).reshape(31,31)
    return cnt,pc

def entropies(m,cnt,pc):
    M=np.zeros((31,A))
    M[np.arange(31),m]=1.0
    L=M.T@cnt
    J=M.T@pc@M
    def H(v):
        t=v.sum()
        v=v[v>0]/t
        return float(-(v*np.log2(v)).sum())
    H0=H(L); Hpairs=H(J.reshape(-1))
    return H0,Hpairs-H0

def objective(m,cnt,pc):
    H0,H1c=entropies(m,cnt,pc)
    return -(abs(H1c-T_H1C)+abs(H0-T_H0)),H0,H1c

def ascent_e(Sx,m0,max_pass=200,maxper=MAXPER):
    cnt,pc=symbol_stats(Sx)
    m=m0.copy(); lc=np.bincount(m,minlength=A)
    cur,_,_=objective(m,cnt,pc)
    npass=0
    for p in range(max_pass):
        changed=False; imp=0.0
        for i in range(31):
            old=int(m[i]); best=old; bestval=cur
            for a in range(A):
                if a==old: continue
                if lc[a]>=maxper: continue
                m[i]=a
                val,_,_=objective(m,cnt,pc)
                if val>bestval+1e-12: bestval=val; best=a
            m[i]=best
            if best!=old:
                lc[old]-=1; lc[best]+=1; cur=bestval; changed=True; imp+=bestval
        npass=p+1
        if not changed: break
    val,H0,H1c=objective(m,cnt,pc)
    return m,float(val),npass,H0,H1c

def start_map(seed,counts,maxper=MAXPER):
    r=np.random.default_rng(seed)
    order=list(range(31)); r.shuffle(order); order.sort(key=lambda i:-counts[i])
    m=np.zeros(31,dtype=np.int16); lc=np.zeros(A,dtype=int)
    for i,s in enumerate(order):
        L=letters_by_model[i%21]
        if lc[L]>=maxper: L=[x for x in letters_by_model if lc[x]<maxper][0]
        m[s]=L; lc[L]+=1
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False):
            old=int(m[s]); lc[old]-=1
            ok=[x for x in range(A) if lc[x]<maxper]
            L=int(r.choice(ok)); m[s]=L; lc[L]+=1
    return m

def run(Sx,seed):
    counts=np.bincount(Sx,minlength=31)
    m,val,ps,H0,H1c=ascent_e(Sx,start_map(seed,counts))
    return dict(seed=seed,map=m.tolist(),score=val,passes=ps,H0=H0,H1c=H1c)

counts=np.bincount(S,minlength=31)
res=[run(S,s) for s in range(1,21)]
best=max(res,key=lambda r:r['score'])
print("seeds done",round(time.time()-t0,1),"best",round(best['score'],6),"seed",best['seed'],flush=True)
for r in res: print(f"  seed {r['seed']:2d} score={r['score']:.6f} H0={r['H0']:.4f} H1c={r['H1c']:.4f} passes={r['passes']}",flush=True)

def scrambled(Sx,c):
    seed=int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16)
    r=np.random.default_rng(seed); out=Sx.copy()
    for i in range(len(out)-1,0,-1):
        j=int(r.integers(0,i+1)); out[i],out[j]=out[j],out[i]
    return out
scr=[]
for c in range(95):
    scr.append(dict(c=c,score=run(scrambled(S,c),1)['score']))
    if (c+1)%25==0: print("scr",c+1,round(time.time()-t0,1),flush=True)
scores=sorted([x['score'] for x in scr],reverse=True)
bar_q=scores[4]; sigma=float(np.std(scores))
print("Bar_q",round(bar_q,6),"max",round(scores[0],6),"sigma",round(sigma,6),flush=True)
cal=[]
for c in range(95,100):
    Sc=scrambled(S,c)
    rs=[run(Sc,s)['score'] for s in range(1,21)]
    cal.append(dict(c=c,max20=max(rs),median20=float(np.median(rs))))
delta=float(np.mean([x['max20']-x['median20'] for x in cal]))
print("DELTA",round(delta,6),flush=True)

m=np.array(best['map'],dtype=np.int16)
dec=[LETTERS[x] for x in m[S]]
def H(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0=H(collections.Counter(dec))
H1c=H(collections.Counter(zip(dec[:-1],dec[1:]))) - H(collections.Counter(dec[:-1]))
byctx=collections.defaultdict(collections.Counter); pos=0
for Ln in lens:
    w=dec[pos:pos+Ln]; pos+=Ln
    for i in range(1,len(w)): byctx[w[i-1]][w[i]]+=1
tot=sum(sum(c.values()) for c in byctx.values())
H1w=sum((sum(c.values())/tot)*H(c) for c in byctx.values())
k3=bool(abs(H0-3.8642)<=0.02 or abs(H1w-2.2014)<=0.02)
print("decoded H0",round(H0,6),"H1c",round(H1c,6),"H1w",round(H1w,6),"K3",k3,flush=True)

vocab=set(l.split()[0] for l in open('/downloads/z/it_50k.txt',encoding='utf-8') if l.strip())
pos=0; dw=[]
for Ln in lens:
    dw.append(''.join(dec[pos:pos+Ln])); pos+=Ln
smp=dw[:int(len(dw)*0.15)]
inl=[w in vocab for w in smp]
rate=sum(inl)/len(smp); chars=sum(len(w) for w in smp)
cov=sum(len(w) for w,ok in zip(smp,inl) if ok)/chars
br=0;cur=0;bs=0
for i,ok in enumerate(inl):
    if ok:
        cur+=1
        if cur>br: br=cur; bs=i-cur+1
    else: cur=0
seg=' '.join(smp[bs:bs+br])
print("A3",round(rate,4),round(cov,4),br,"|",seg,flush=True)

out=dict(branch='B: entropy-distance objective -(|H1c-2.4855|+|H0-4.0|) + max 3 units per letter',
 constraint='each Italian letter <= 3 units, enforced during ascent',
 manuscript=dict(loci=len(loci),words=len(words),units=N,alphabet=UNITS),
 objective='minimize |H1c(decoded)-2.4855| + |H0(decoded)-4.0| ; H1c = flat conditional (no word boundaries), H0 = unigram letter entropy',
 best=dict(seed=best['seed'],score=best['score'],passes=best['passes'],
           map={UNITS[i]:LETTERS[int(m[i])] for i in range(31)}),
 seeds=[{k:v for k,v in r.items() if k!='map'} for r in res],
 bar_q=bar_q,sigma=sigma,scrambled_max=scores[0],scrambled_median=float(np.median(scores)),
 scrambled=scr,calibration=cal,delta=delta,
 K2=dict(manuscript_score=best['score'],bar_q=bar_q,passes=bool(best['score']>bar_q)),
 K3=dict(H0=H0,H1c=H1c,H1w=H1w,within=[bool(abs(H0-3.8642)<=0.02),bool(abs(H1w-2.2014)<=0.02)],fires=k3),
 A3=dict(sample_words=len(smp),real_word_rate=float(rate),coverage=float(cov),longest_chain=int(br),segment=seg,
         vocab='it_50k (hermitdave FrequencyWords 2018), 50,000 entries'),
 decoded_first200=''.join(dec[:200]),elapsed_s=time.time()-t0)
json.dump(out,open('/downloads/z/m2b_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1))
