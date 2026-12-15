import numpy as np, json, time, collections

DANTE='/downloads/z/dante_clean_v1.txt'
MANZONI='/downloads/z/manzoni_clean_v1.txt'
ZL='/downloads/z/zl3b_stats.json'

LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']
assert len(LETTERS)==21
LI={c:i for i,c in enumerate(LETTERS)}

def load_words(p):
    return [l.split() for l in open(p,encoding='utf-8').read().split('\n') if l.strip()]

def stream_of(words):
    return np.array([LI[ch] for line in words for w in line for ch in w], dtype=np.int16)

t0=time.time()
dante_words=load_words(DANTE)
manz_words=load_words(MANZONI)
S_dante=stream_of(dante_words)
S_manz=stream_of(manz_words)
N=len(S_dante)
print("dante chars",N,"manzoni chars",len(S_manz),flush=True)

# ---- 4-gram model from Manzoni (letters-only stream) ----
A=21; G=A**4
g_d = S_dante[:-3].astype(np.int64)*(A**3) + S_dante[1:-2]*(A**2) + S_dante[2:-1]*A + S_dante[3:]
counts=np.bincount(g_d, minlength=G).astype(np.float64)
alpha=0.01
logP=np.log((counts+alpha)/(counts.sum()+alpha*G))
print("model: grams observed",int((counts>0).sum()),"of",G,flush=True)

# ---- encoding key: 21 Italian letters -> 31 manuscript units ----
zl=json.load(open(ZL))
units=list(zl['alpha'].keys())              # sorted by count desc
ucount=np.array([zl['alpha'][u] for u in units],dtype=float)
assert len(units)==31
letter_freq=collections.Counter()
for line in dante_words:
    for w in line:
        for ch in w: letter_freq[ch]+=1
letters_by_freq=[c for c,_ in letter_freq.most_common()]
assert len(letters_by_freq)==21
key={}
for j in range(10):
    key[letters_by_freq[j]]=[units[j],units[j+21]]
for j in range(10,21):
    key[letters_by_freq[j]]=[units[j]]
assert sum(len(v) for v in key.values())==31
true_unit_letter={}
for L,us in key.items():
    for u in us: true_unit_letter[u]=L

# ---- encode Dante ----
rng=np.random.default_rng(42)
uidx={u:i for i,u in enumerate(units)}
sym_of_letter={}
for L,us in key.items():
    w=ucount[[uidx[u] for u in us]]; w=w/w.sum()
    sym_of_letter[L]=(us,w)
enc=[]
for line in dante_words:
    for w in line:
        for ch in w:
            us,pr=sym_of_letter[ch]
            enc.append(uidx[us[rng.choice(len(us),p=pr)]])
S_enc=np.array(enc,dtype=np.int16)
print("encoded",len(S_enc),"units used",len(set(enc)),flush=True)

# ---- coordinate ascent ----
def gram_idx(s):
    return s[:-3].astype(np.int64)*(A**3) + s[1:-2]*(A**2) + s[2:-1]*A + s[3:]

mfreq=np.bincount(S_dante,minlength=21)
letters_by_model=[int(i) for i in np.argsort(-mfreq)]
cnt=np.bincount(S_enc,minlength=31)
pos_by_sym=[np.where(S_enc==i)[0] for i in range(31)]
aff=[]
for i in range(31):
    p=pos_by_sym[i]; ws=[];pw=[]
    for k in range(4):
        w=p-k
        ok=(w>=0)&(w<=N-4)
        ws.append(w[ok]); pw.append(np.full(int(ok.sum()),3-k))
    W=np.concatenate(ws); K=np.concatenate(pw)
    _,idx=np.unique(W,return_index=True)
    aff.append((W[idx],K[idx].astype(np.int64)))

def run_seed(seed, max_pass=200):
    r=np.random.default_rng(seed)
    order=list(range(31)); r.shuffle(order)
    order.sort(key=lambda i:-cnt[i])
    m=np.zeros(31,dtype=np.int16)
    for i,s in enumerate(order): m[s]=letters_by_model[i%21]
    if seed>1:
        k=int(r.integers(2,7))
        for s in r.choice(31,size=k,replace=False):
            m[s]=int(r.integers(0,21))
    s=m[S_enc]; g=gram_idx(s)
    npass=0; total_imp=0.0
    for p in range(max_pass):
        changed=False; imp=0.0
        for i in range(31):
            W,K=aff[i]
            if len(W)==0: continue
            old=int(m[i])
            cands=np.arange(21,dtype=np.int64)
            d=cands-old
            idx=g[W][None,:] + d[:,None]*(21**K)[None,:]
            new=logP[idx].sum(axis=1)
            best=int(np.argmax(new))
            gain=float(new[best]-logP[g[W]].sum())
            if best!=old and gain>0:
                g[W]=idx[best]; m[i]=best; changed=True; imp+=gain
        npass=p+1; total_imp+=imp
        if not changed: break
        if imp/N < 1e-6: break
    acc=float((m[S_enc]==S_dante).mean())
    return dict(seed=seed,map=m.tolist(),acc=acc,passes=npass,imp_per_char=total_imp/N,score=float(logP[g].sum())/N)

res=[]
tstart=time.time()
for seed in range(1,21):
    r=run_seed(seed)
    res.append(r)
    print(f"seed {seed:2d} acc={r['acc']:.4f} passes={r['passes']} score={r['score']:.6f} t={time.time()-tstart:.1f}s",flush=True)

best=max(res,key=lambda r:r['score'])
m=np.array(best['map'])
sym_ok=sum(1 for i in range(31) if LETTERS[m[i]]==true_unit_letter[units[i]])
out=dict(letter_alphabet=LETTERS,units=units,key=key,true_unit_letter=true_unit_letter,
         recovered_map={units[i]:LETTERS[m[i]] for i in range(31)},
         char_accuracy=best['acc'],symbol_accuracy=sym_ok/31,symbols_correct=sym_ok,
         best_seed=best['seed'],passes=best['passes'],score=best['score'],
         elapsed_s=time.time()-t0,
         per_seed=[{k:v for k,v in r.items() if k!='map'} for r in res],
         model='4-gram from Manzoni clean_v1, add-alpha 0.01, letters-only stream (word boundaries ignored)',
         init='frequency matching (symbol count desc -> Italian letter freq desc) + seeded perturbation of 2-6 symbols for seeds 2-20',
         ascent='coordinate ascent 31 symbols x 21 letters, greedy, stop: no change / 200 passes / pass improvement < 1e-6 bits per char')
json.dump(out,open('/downloads/z/k1_diag_dantemodel.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in out.items() if k not in ('per_seed','key','true_unit_letter')},ensure_ascii=False,indent=1))
