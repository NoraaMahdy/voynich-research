import numpy as np, json, collections
DANTE='/downloads/z/dante_clean_v1.txt'; MANZONI='/downloads/z/manzoni_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
def words(p): return [l.split() for l in open(p,encoding='utf-8').read().split('\n') if l.strip()]
def stream(ws): return np.array([LI[ch] for line in ws for w in line for ch in w],dtype=np.int16)
A=21; G=A**4
dw=words(DANTE); mw=words(MANZONI)
Sd=stream(dw); Sm=stream(mw)
def model(S,alpha=0.01):
    g=S[:-3].astype(np.int64)*(A**3)+S[1:-2]*(A**2)+S[2:-1]*A+S[3:]
    c=np.bincount(g,minlength=G).astype(np.float64)
    return np.log((c+alpha)/(c.sum()+alpha*G))
def gi(s): return s[:-3].astype(np.int64)*(A**3)+s[1:-2]*(A**2)+s[2:-1]*A+s[3:]
def sc(logP,s): return float(logP[gi(s)].sum())/len(s)

zl=json.load(open('/downloads/z/zl3b_stats.json')); units=list(zl['alpha'].keys())
uc=np.array([zl['alpha'][u] for u in units],float)
lf=collections.Counter(ch for line in dw for w in line for ch in w)
lbf=[c for c,_ in lf.most_common()]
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
true_map=np.array([LI[tul[units[i]]] for i in range(31)],dtype=np.int16)

res=json.load(open('/downloads/z/k1_result.json'))
rec=np.array([LI[res['recovered_map'][u]] for u in units],dtype=np.int16)

for name,logP in (('manzoni-4gram-alpha0.01',model(Sm,0.01)),('dante-4gram-alpha0.01',model(Sd,0.01)),('manzoni-4gram-alpha0.1',model(Sm,0.1))):
    st=sc(logP,true_map[Se]); sr=sc(logP,rec[Se])
    print(f"{name}: score(true)={st:.6f} score(recovered)={sr:.6f} true_better={st>sr}")

# how good is the true map's accuracy? (sanity)
print("accuracy of true map:",float((true_map[Se]==Sd).mean()))
# per-seed accuracy spread
accs=[r['acc'] for r in res['per_seed']]
print("seeds accuracy: min %.4f max %.4f mean %.4f ; >=0.9: %d/20"%(min(accs),max(accs),sum(accs)/len(accs),sum(1 for a in accs if a>=0.9)))
# oracle: best accuracy among the 20 seeds
print("best accuracy among seeds:",max(accs),"seed",res['per_seed'][accs.index(max(accs))]['seed'])
# which letters are wrong in the recovered map (by char mass)
wrong=[(units[i],tul[units[i]],LETTERS[rec[i]],int((Se==i).sum())) for i in range(31) if LETTERS[rec[i]]!=tul[units[i]]]
wrong.sort(key=lambda x:-x[3])
print("wrong symbols (unit, true, got, chars):",wrong)
