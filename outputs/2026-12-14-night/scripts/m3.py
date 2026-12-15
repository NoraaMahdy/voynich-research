import numpy as np, json, collections, time, re, hashlib, sys
sys.path.insert(0,'/downloads/z')
from solver import build_aff, gram_idx, A, G

MODE=sys.argv[1] if len(sys.argv)>1 else 'A'      # 'A' = 4-gram objective ; 'B' = entropy distance
ZL='/downloads/z/ZL3b-n.txt'; MANZONI='/downloads/z/manzoni_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
MAXPER=3; SURJ=True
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
print("mode",MODE,"loci",len(loci),"units",N,flush=True)

mw=[l.split() for l in open(MANZONI,encoding='utf-8').read().split('\n') if l.strip()]
Sm=np.array([LI[ch] for line in mw for w in line for ch in w],dtype=np.int16)
mfreq=np.bincount(Sm,minlength=A); letters_by_model=[int(i) for i in np.argsort(-mfreq)]
def Hcnt(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
MZ_H0=Hcnt(collections.Counter(ch for line in mw for w in line for ch in w))
MZ_H1C=Hcnt(collections.Counter(zip(Sm[:-1],Sm[1:]))) - Hcnt(collections.Counter(Sm[:-1]))
print("manzoni H0",round(MZ_H0,6),"H1c(flat)",round(MZ_H1C,6),flush=True)

if MODE=='A':
    def interp_logP(Sx, lam=(0.60,0.25,0.10,0.05)):
        c4=np.bincount(Sx[:-3].astype(np.int64)*(A**3)+Sx[1:-2]*(A**2)+Sx[2:-1]*A+Sx[3:],minlength=G).astype(np.float64)
        c3=np.bincount(Sx[:-2].astype(np.int64)*(A**2)+Sx[1:-1]*A+Sx[2:],minlength=A**3).astype(np.float64)
        c2=np.bincount(Sx[:-1].astype(np.int64)*A+Sx[1:],minlength=A**2).astype(np.float64)
        c1=np.bincount(Sx,minlength=A).astype(np.float64)
        idx=np.arange(G,dtype=np.int64); a=idx//(A**3); b=(idx//(A**2))%A; c=(idx//A)%A; d=idx%A
        p4=(c4+0.05)/(c3[a*(A**2)+b*A+c]+0.05*A); p3=(c3[b*(A**2)+c*A+d]+0.05)/(c2[b*A+c]+0.05*A)
        p2=(c2[c*A+d]+0.05)/(c1[c]+0.05*A); p1=(c1[d]+0.05)/(c1.sum()+0.05*A)
        return np.log(lam[0]*p4+lam[1]*p3+lam[2]*p2+lam[3]*p1)
    logP=interp_logP(Sm)

def allowed_mask(lc,old):
    ok=(lc<MAXPER)
    if SURJ: ok = ok & (lc>1)
    ok[old]=True                      # keeping the current letter is always allowed
    return ok

def ascent_A(Sx,aff,m0,max_pass=200):
    n=len(Sx); m=m0.copy(); s=m[Sx]; g=gram_idx(s); lc=np.bincount(m,minlength=A); npass=0
    for p in range(max_pass):
        changed=False; imp=0.0
        for i in range(31):
            W,C=aff[i]
            if len(W)==0: continue
            old=int(m[i]); d=np.arange(A,dtype=np.int64)-old
            idx=g[W][None,:]+d[:,None]*C[None,:]
            new=logP[idx].sum(axis=1)
            if SURJ and lc[old]<=1:
                ok=np.zeros(A,dtype=bool); ok[old]=True
            else:
                ok=allowed_mask(lc,old)
            new=np.where(ok,new,-np.inf)
            best=int(np.argmax(new)); gain=float(new[best]-logP[g[W]].sum())
            if best!=old and gain>0:
                g[W]=idx[best]; lc[old]-=1; lc[best]+=1; m[i]=best; s[Sx==i]=best
                changed=True; imp+=gain
        npass=p+1
        if not changed or imp/n<1e-6: break
    return m,float(logP[gram_idx(s)].sum())/n,npass

def symbol_stats(Sx):
    cnt=np.bincount(Sx,minlength=31).astype(np.float64)
    pc=np.bincount(Sx[:-1].astype(np.int64)*31+Sx[1:],minlength=961).astype(np.float64).reshape(31,31)
    return cnt,pc
def entropies(m,cnt,pc):
    M=np.zeros((31,A)); M[np.arange(31),m]=1.0
    L=M.T@cnt; J=M.T@pc@M
    def H(v):
        t=v.sum(); v=v[v>0]/t; return float(-(v*np.log2(v)).sum())
    H0=H(L); return H0, H(J.reshape(-1))-H0
def objective(m,cnt,pc):
    H0,H1c=entropies(m,cnt,pc)
    return -(abs(H1c-MZ_H1C)+abs(H0-MZ_H0)),H0,H1c
def ascent_B(Sx,m0,max_pass=200):
    cnt,pc=symbol_stats(Sx); m=m0.copy(); lc=np.bincount(m,minlength=A)
    cur,_,_=objective(m,cnt,pc); npass=0
    for p in range(max_pass):
        changed=False
        for i in range(31):
            old=int(m[i]); best=old; bestval=cur
            for a in range(A):
                if a==old: continue
                if lc[a]>=MAXPER: continue
                if SURJ and lc[old]<=1: continue
                m[i]=a; val,_,_=objective(m,cnt,pc)
                if val>bestval+1e-12: bestval=val; best=a
            m[i]=best
            if best!=old: lc[old]-=1; lc[best]+=1; cur=bestval; changed=True
        npass=p+1
        if not changed: break
    val,H0,H1c=objective(m,cnt,pc)
    return m,float(val),npass,H0,H1c

def start_map(seed,counts):
    r=np.random.default_rng(seed)
    order=list(range(31)); r.shuffle(order); order.sort(key=lambda i:-counts[i])
    m=np.zeros(31,dtype=np.int16); lc=np.zeros(A,dtype=int)
    for i,s in enumerate(order):
        L=letters_by_model[i%21]
        if lc[L]>=MAXPER: L=[x for x in letters_by_model if lc[x]<MAXPER][0]
        m[s]=L; lc[L]+=1
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False):
            old=int(m[s]); ok=[x for x in range(A) if lc[x]<MAXPER and (lc[old]>1)]
            if not ok: continue
            lc[old]-=1; L=int(r.choice(ok)); m[s]=L; lc[L]+=1
    return m

counts=np.bincount(S,minlength=31)
affS=build_aff(S,31) if MODE=='A' else None
def run(Sx,seed,aff=None):
    c=np.bincount(Sx,minlength=31); m0=start_map(seed,c)
    if MODE=='A':
        if aff is None: aff=build_aff(Sx,31)
        m,sc,ps=ascent_A(Sx,aff,m0); return dict(seed=seed,map=m.tolist(),score=sc,passes=ps)
    m,sc,ps,H0,H1c=ascent_B(Sx,m0); return dict(seed=seed,map=m.tolist(),score=sc,passes=ps,H0=H0,H1c=H1c)

res=[run(S,s,affS) for s in range(1,21)]
best=max(res,key=lambda r:r['score'])
print("seeds done",round(time.time()-t0,1),"best",round(best['score'],6),"seed",best['seed'],flush=True)
for r in res: print(f"  seed {r['seed']:2d} {r['score']:.6f} passes={r['passes']}",flush=True)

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
print("decoded H0",round(H0,6),"H1c",round(H1c,6),"H1w",round(H1w,6),"letters used",len(set(best['map'])),"K3",k3,flush=True)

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

out=dict(mode=MODE,
 constraints='each Italian letter <= 3 units; every one of the 21 letters gets at least one unit (surjective)',
 objective=('interpolated 4/3/2/1-gram from Manzoni (0.60/0.25/0.10/0.05)' if MODE=='A'
            else f'minimize |H1c-{MZ_H1C:.6f}| + |H0-{MZ_H0:.6f}| (Manzoni flat H1c and H0)'),
 manzoni=dict(H0=MZ_H0,H1c_flat=MZ_H1C),
 manuscript=dict(loci=len(loci),words=len(words),units=N,alphabet=UNITS),
 best=dict(seed=best['seed'],score=best['score'],passes=best['passes'],
           map={UNITS[i]:LETTERS[int(m[i])] for i in range(31)},
           letters_used=len(set(best['map']))),
 seeds=[{k:v for k,v in r.items() if k!='map'} for r in res],
 bar_q=bar_q,sigma=sigma,scrambled_max=scores[0],scrambled_median=float(np.median(scores)),
 scrambled=scr,calibration=cal,delta=delta,
 K2=dict(manuscript_score=best['score'],bar_q=bar_q,passes=bool(best['score']>bar_q)),
 K3=dict(H0=H0,H1c=H1c,H1w=H1w,within=[bool(abs(H0-3.8642)<=0.02),bool(abs(H1w-2.2014)<=0.02)],fires=k3),
 A3=dict(sample_words=len(smp),real_word_rate=float(rate),coverage=float(cov),longest_chain=int(br),segment=seg,
         vocab='it_50k (hermitdave FrequencyWords 2018), 50,000 entries'),
 decoded_first200=''.join(dec[:200]),elapsed_s=time.time()-t0)
json.dump(out,open(f'/downloads/z/m3{MODE}_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1))
