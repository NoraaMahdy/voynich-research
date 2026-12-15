import numpy as np, json, collections, sys, time
sys.path.insert(0,'/downloads/z')
from solver import ascent, build_aff, gram_idx, A, G
DANTE='/downloads/z/dante_clean_v1.txt'; MANZONI='/downloads/z/manzoni_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
def words(p): return [l.split() for l in open(p,encoding='utf-8').read().split('\n') if l.strip()]
def stream(ws): return np.array([LI[ch] for line in ws for w in line for ch in w],dtype=np.int16)
dw=words(DANTE); mw=words(MANZONI); Sd=stream(dw); Sm=stream(mw); N=len(Sd)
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
mfreq=np.bincount(Sm,minlength=21); letters_by_model=[int(i) for i in np.argsort(-mfreq)]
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
aff=build_aff(Se,31); counts=np.bincount(Se,minlength=31)
res=[]
for seed in range(1,21):
    r=np.random.default_rng(seed); order=list(range(31)); r.shuffle(order); order.sort(key=lambda i:-counts[i])
    m0=np.zeros(31,dtype=np.int16)
    for i,s in enumerate(order): m0[s]=letters_by_model[i%21]
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False): m0[s]=int(r.integers(0,21))
    m,sc,ps=ascent(Se,aff,logP,m0)
    acc=float((m[Se]==Sd).mean()); sym=sum(1 for i in range(31) if LETTERS[int(m[i])]==tul[units[i]])
    res.append(dict(seed=seed,acc=acc,score=sc,passes=ps,symbols=sym))
    print(f"seed {seed:2d} acc={acc:.4f} symbols={sym}/31 score={sc:.6f}",flush=True)
best=max(res,key=lambda r:r['score'])
print("BEST-by-score seed",best['seed'],"acc",round(best['acc'],4),"symbols",best['symbols'])
print("min acc",round(min(r['acc'] for r in res),4),"mean",round(sum(r['acc'] for r in res)/20,4))
json.dump(dict(model='interpolated 4/3/2/1 Manzoni',solver='fixed (coefficient-sum windows)',per_seed=res,
  best_seed=best['seed'],best_acc=best['acc'],best_symbols=best['symbols']),open('/downloads/z/k1_fixed.json','w'),indent=1)
