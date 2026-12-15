import numpy as np, json, time, collections
DANTE='/downloads/z/dante_clean_v1.txt'; MANZONI='/downloads/z/manzoni_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
def words(p): return [l.split() for l in open(p,encoding='utf-8').read().split('\n') if l.strip()]
def stream(ws): return np.array([LI[ch] for line in ws for w in line for ch in w],dtype=np.int16)
A=21; G=A**4
t0=time.time()
dw=words(DANTE); mw=words(MANZONI)
Sd=stream(dw); Sm=stream(mw); N=len(Sd)

def interp_logP(S, lam=(0.60,0.25,0.10,0.05)):
    c4=np.bincount(S[:-3].astype(np.int64)*(A**3)+S[1:-2]*(A**2)+S[2:-1]*A+S[3:],minlength=G).astype(np.float64)
    c3=np.bincount(S[:-2].astype(np.int64)*(A**2)+S[1:-1]*A+S[2:],minlength=A**3).astype(np.float64)
    c2=np.bincount(S[:-1].astype(np.int64)*A+S[1:],minlength=A**2).astype(np.float64)
    c1=np.bincount(S,minlength=A).astype(np.float64)
    idx=np.arange(G,dtype=np.int64)
    a=idx//(A**3); b=(idx//(A**2))%A; c=(idx//A)%A; d=idx%A
    p4=(c4+0.05)/(c3[a*(A**2)+b*A+c]+0.05*A)
    p3=(c3[b*(A**2)+c*A+d]+0.05)/(c2[b*A+c]+0.05*A)
    p2=(c2[c*A+d]+0.05)/(c1[c]+0.05*A)
    p1=(c1[d]+0.05)/(c1.sum()+0.05*A)
    return np.log(lam[0]*p4+lam[1]*p3+lam[2]*p2+lam[3]*p1)

zl=json.load(open('/downloads/z/zl3b_stats.json')); units=list(zl['alpha'].keys())
uc=np.array([zl['alpha'][u] for u in units],float)
lf=collections.Counter(ch for line in dw for w in line for ch in w); lbf=[c for c,_ in lf.most_common()]
key={}
for j in range(10): key[lbf[j]]=[units[j],units[j+21]]
for j in range(10,21): key[lbf[j]]=[units[j]]
tul={u:L for L,us in key.items() for u in us}
rng=np.random.default_rng(42); uidx={u:i for i,u in enumerate(units)}
enc=[]
for line in dw:
    for w in line:
        for ch in w:
            us=key[ch]; pr=uc[[uidx[u] for u in us]]; pr=pr/pr.sum()
            enc.append(uidx[us[rng.choice(len(us),p=pr)]])
Se=np.array(enc,dtype=np.int16)

logP=interp_logP(Sm)
def gi(s): return s[:-3].astype(np.int64)*(A**3)+s[1:-2]*(A**2)+s[2:-1]*A+s[3:]
true_map=np.array([LI[tul[units[i]]] for i in range(31)],dtype=np.int16)
def sc(m): return float(logP[gi(m[Se])].sum())/N
print("score(true)=",round(sc(true_map),6),flush=True)

mfreq=np.bincount(Sm,minlength=21); letters_by_model=[int(i) for i in np.argsort(-mfreq)]
cnt=np.bincount(Se,minlength=31)
aff=[]
for i in range(31):
    p=np.where(Se==i)[0]; ws=[];pw=[]
    for k in range(4):
        w=p-k; ok=(w>=0)&(w<=N-4); ws.append(w[ok]); pw.append(np.full(int(ok.sum()),3-k))
    W=np.concatenate(ws); K=np.concatenate(pw)
    _,ix=np.unique(W,return_index=True); aff.append((W[ix],K[ix].astype(np.int64)))
def run_seed(seed,max_pass=200):
    r=np.random.default_rng(seed)
    order=list(range(31)); r.shuffle(order); order.sort(key=lambda i:-cnt[i])
    m=np.zeros(31,dtype=np.int16)
    for i,s in enumerate(order): m[s]=letters_by_model[i%21]
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False): m[s]=int(r.integers(0,21))
    g=gi(m[Se]); npass=0; tot=0.0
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
        npass=p+1; tot+=imp
        if not changed or imp/N<1e-6: break
    acc=float((m[Se]==Sd).mean())
    return dict(seed=seed,acc=acc,passes=npass,score=float(logP[g].sum())/N,map=m.tolist())
res=[run_seed(s) for s in range(1,21)]
for r in res: print(f"seed {r['seed']:2d} acc={r['acc']:.4f} passes={r['passes']} score={r['score']:.6f}",flush=True)
best=max(res,key=lambda r:r['score']); m=np.array(best['map'])
ok=sum(1 for i in range(31) if LETTERS[m[i]]==tul[units[i]])
print("BEST-by-score seed",best['seed'],"acc",round(best['acc'],4),"symbols",ok,"/31","elapsed",round(time.time()-t0,1))
json.dump(dict(model='interpolated 4/3/2/1-gram, Manzoni, lambdas 0.60/0.25/0.10/0.05',
  best_seed=best['seed'],char_accuracy=best['acc'],symbols_correct=ok,
  recovered_map={units[i]:LETTERS[m[i]] for i in range(31)},
  true_unit_letter=tul,per_seed=[{k:v for k,v in r.items() if k!='map'} for r in res]),
  open('/downloads/z/k1_interp.json','w'),ensure_ascii=False,indent=1)
