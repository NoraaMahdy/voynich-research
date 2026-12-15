import numpy as np, json, collections, time, re, hashlib

ZL='/downloads/z/ZL3b-n.txt'; MANZONI='/downloads/z/manzoni_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
A=21; G=A**4
t0=time.time()

# ---------- ZL3b parse (gate rule, same as analyze.py) ----------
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
    x=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',x); x=re.sub(r'\{[^}]*\}','',x)
    return x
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
cnt=collections.Counter(u for ws in loci for w in ws for u in w)
UNITS=[u for u,_ in cnt.most_common()]; assert len(UNITS)==31
UI={u:i for i,u in enumerate(UNITS)}
words=[[UI[u] for u in w] for ws in loci for w in ws]
lens=[len(w) for w in words]
S=np.array([x for w in words for x in w],dtype=np.int16)
N=len(S)
print("manuscript: loci",len(loci),"words",len(words),"units",N,"|A|",len(UNITS),flush=True)

# ---------- interpolated Italian model from Manzoni ----------
mw=[l.split() for l in open(MANZONI,encoding='utf-8').read().split('\n') if l.strip()]
Sm=np.array([LI[ch] for line in mw for w in line for ch in w],dtype=np.int16)
def interp_logP(Sx, lam=(0.60,0.25,0.10,0.05)):
    c4=np.bincount(Sx[:-3].astype(np.int64)*(A**3)+Sx[1:-2]*(A**2)+Sx[2:-1]*A+Sx[3:],minlength=G).astype(np.float64)
    c3=np.bincount(Sx[:-2].astype(np.int64)*(A**2)+Sx[1:-1]*A+Sx[2:],minlength=A**3).astype(np.float64)
    c2=np.bincount(Sx[:-1].astype(np.int64)*A+Sx[1:],minlength=A**2).astype(np.float64)
    c1=np.bincount(Sx,minlength=A).astype(np.float64)
    idx=np.arange(G,dtype=np.int64)
    a=idx//(A**3); b=(idx//(A**2))%A; c=(idx//A)%A; d=idx%A
    p4=(c4+0.05)/(c3[a*(A**2)+b*A+c]+0.05*A)
    p3=(c3[b*(A**2)+c*A+d]+0.05)/(c2[b*A+c]+0.05*A)
    p2=(c2[c*A+d]+0.05)/(c1[c]+0.05*A)
    p1=(c1[d]+0.05)/(c1.sum()+0.05*A)
    return np.log(lam[0]*p4+lam[1]*p3+lam[2]*p2+lam[3]*p1)
logP=interp_logP(Sm)
mfreq=np.bincount(Sm,minlength=21); letters_by_model=[int(i) for i in np.argsort(-mfreq)]
print("model built",round(time.time()-t0,1),"s",flush=True)

def gi(s): return s[:-3].astype(np.int64)*(A**3)+s[1:-2]*(A**2)+s[2:-1]*A+s[3:]
def aff_of(Sx,nsym=31):
    aff=[]
    for i in range(nsym):
        p=np.where(Sx==i)[0]; ws=[];pw=[]
        for k in range(4):
            w=p-k; ok=(w>=0)&(w<=len(Sx)-4); ws.append(w[ok]); pw.append(np.full(int(ok.sum()),3-k))
        W=np.concatenate(ws); K=np.concatenate(pw)
        _,ix=np.unique(W,return_index=True); aff.append((W[ix],K[ix].astype(np.int64)))
    return aff

def run_seed(Sx, aff, seed, counts, max_pass=200):
    r=np.random.default_rng(seed)
    order=list(range(31)); r.shuffle(order); order.sort(key=lambda i:-counts[i])
    m=np.zeros(31,dtype=np.int16)
    for i,s in enumerate(order): m[s]=letters_by_model[i%21]
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False): m[s]=int(r.integers(0,21))
    g=gi(m[Sx]); npass=0
    for p in range(max_pass):
        changed=False; imp=0.0
        for i in range(31):
            W,K=aff[i]
            if len(W)==0: continue
            old=int(m[i]); d=np.arange(21,dtype=np.int64)-old
            idx=g[W][None,:]+d[:,None]*(21**K)[None,:]
            new=logP[idx].sum(axis=1); best=int(np.argmax(new))
            gain=float(new[best]-logP[g[W]].sum())
            if best!=old and gain>0: g[W]=idx[best]; m[i]=best; changed=True; imp+=gain
        npass=p+1
        if not changed or imp/len(Sx)<1e-6: break
    return dict(seed=seed,map=m.tolist(),score=float(logP[g].sum())/len(Sx),passes=npass)

counts=np.bincount(S,minlength=31)
aff=aff_of(S)
res=[run_seed(S,aff,s,counts) for s in range(1,21)]
best=max(res,key=lambda r:r['score'])
print("manuscript seeds done",round(time.time()-t0,1),"s best score",round(best['score'],6),"seed",best['seed'],flush=True)
for r in res: print(f"  seed {r['seed']:2d} score={r['score']:.6f} passes={r['passes']}",flush=True)

# ---------- scrambled controls ----------
def scrambled(Sx,c):
    seed=int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16)
    r=np.random.default_rng(seed)
    out=Sx.copy()
    for i in range(len(out)-1,0,-1):      # descending Fisher-Yates
        j=int(r.integers(0,i+1)); out[i],out[j]=out[j],out[i]
    return out
scr=[]
for c in range(95):
    Sc=scrambled(S,c)
    affc=aff_of(Sc)
    r=run_seed(Sc,affc,1,np.bincount(Sc,minlength=31))
    scr.append(dict(c=c,score=r['score']))
    if (c+1)%20==0: print("scrambled",c+1,round(time.time()-t0,1),"s",flush=True)
scores=sorted([x['score'] for x in scr],reverse=True)
bar_q=scores[4]           # 5th highest of 95
sigma=float(np.std(scores))
print("Bar_q(5th of 95)=",round(bar_q,6),"max=",round(scores[0],6),"sigma=",round(sigma,6),flush=True)

# ---------- calibration: 5 controls x 20 seeds ----------
cal=[]
for c in range(95,100):
    Sc=scrambled(S,c); affc=aff_of(Sc); cc=np.bincount(Sc,minlength=31)
    rs=[run_seed(Sc,affc,s,cc)['score'] for s in range(1,21)]
    cal.append(dict(c=c,max20=max(rs),median20=float(np.median(rs))))
    print("calibration",c,"max",round(max(rs),6),"median",round(float(np.median(rs)),6),flush=True)
delta=float(np.mean([x['max20']-x['median20'] for x in cal]))
print("DELTA=",round(delta,6),flush=True)

# ---------- decode manuscript ----------
m=np.array(best['map'],dtype=np.int16)
dec=[LETTERS[x] for x in m[S]]
def H(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0=H(collections.Counter(dec))
# H1w: letter given previous letter, within words
joint=collections.Counter(); byctx=collections.defaultdict(collections.Counter); tot=0
pos=0
for L in lens:
    w=dec[pos:pos+L]; pos+=L
    for i in range(1,len(w)):
        byctx[w[i-1]][w[i]]+=1; tot+=1
H1w=sum((sum(c.values())/tot)*H(c) for c in byctx.values())
k3_h0=bool(abs(H0-3.8642)<=0.02); k3_h1=bool(abs(H1w-2.2014)<=0.02)
print("decoded H0=",round(H0,6),"H1w=",round(H1w,6),"K3:",k3_h0,k3_h1,flush=True)

# ---------- A3 ----------
vocab=set(l.split()[0] for l in open('/downloads/z/it_50k.txt',encoding='utf-8') if l.strip())
pos=0; dwords=[]
for L in lens:
    dwords.append(''.join(dec[pos:pos+L])); pos+=L
n15=int(len(dwords)*0.15)
sample=dwords[:n15]
inlist=[w in vocab for w in sample]
rate=sum(inlist)/len(sample)
chars=sum(len(w) for w in sample); cov=sum(len(w) for w,ok in zip(sample,inlist) if ok)/chars
best_run=0; cur=0; best_start=0
for i,ok in enumerate(inlist):
    if ok:
        cur+=1
        if cur>best_run: best_run=cur; best_start=i-cur+1
    else: cur=0
segment=' '.join(sample[best_start:best_start+best_run])

out=dict(
 manuscript=dict(loci=len(loci),words=len(words),units=N,alphabet=UNITS),
 model='interpolated 4/3/2/1-gram from Manzoni clean_v1, lambdas 0.60/0.25/0.10/0.05, add-0.05 floor',
 manuscript_best=dict(seed=best['seed'],score=best['score'],passes=best['passes'],
                      map={UNITS[i]:LETTERS[int(m[i])] for i in range(31)}),
 manuscript_seeds=[{k:v for k,v in r.items() if k!='map'} for r in res],
 scrambled=scr, bar_q=bar_q, sigma=sigma, scrambled_max=scores[0], scrambled_median=float(np.median(scores)),
 calibration=cal, delta=delta,
 K2=dict(manuscript_score=best['score'],bar_q=bar_q,passes=bool(best['score']>bar_q)),
 K3=dict(H0=H0,H1w=H1w,thresholds=[3.8642,2.2014],within_0_02=[k3_h0,k3_h1],fires=bool(k3_h0 or k3_h1)),
 A3=dict(sample_words=len(sample),real_word_rate=float(rate),coverage=float(cov),longest_chain=int(best_run),segment=segment,
         vocab='it_50k (hermitdave FrequencyWords 2018 it_50k, 50,000 entries)'),
 decoded_first200=''.join(dec[:200]),
 elapsed_s=time.time()-t0)
json.dump(out,open('/downloads/z/m1_result.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in out.items() if k not in ('manuscript_seeds','scrambled','calibration','manuscript')},ensure_ascii=False,indent=1))
