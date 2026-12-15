import numpy as np, json, collections, time, re, hashlib

t0=time.time()
ZL='/downloads/z/ZL3b-n.txt'; DANTE='/downloads/z/dante_clean_v1.txt'
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']; LI={c:i for i,c in enumerate(LETTERS)}
A=21; G=A**4

# ---- ZL3b (gate rule) ----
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
cnt=collections.Counter(u for ws in loci for w in ws for u in w)
UNITS=[u for u,_ in cnt.most_common()]
UI={u:i for i,u in enumerate(UNITS)}
WLIST=[[UI[u] for u in w] for ws in loci for w in ws]
lens=np.array([len(w) for w in WLIST],dtype=np.int64)
S=np.array([x for w in WLIST for x in w],dtype=np.int16); N=len(S)
print("units",N,"words",len(WLIST),"|A|",len(UNITS),flush=True)

# ---- Italian 4-gram from Dante ----
dw=[l.split() for l in open(DANTE,encoding='utf-8').read().split('\n') if l.strip()]
Sd=np.array([LI[ch] for line in dw for w in line for ch in w],dtype=np.int16)
g=np.bincount(Sd[:-3].astype(np.int64)*(A**3)+Sd[1:-2]*(A**2)+Sd[2:-1]*A+Sd[3:],minlength=G).astype(np.float64)
logP=np.log((g+0.01)/(g.sum()+0.01*G))
# letter frequencies of Italian (from Dante)
lf=collections.Counter(ch for line in dw for w in line for ch in w)
IT_ORDER=[LI[c] for c,_ in lf.most_common()]
# unit -> letter map: rank based; units 21..30 share the top-10 letters
UMAP=np.array([IT_ORDER[i] if i<21 else IT_ORDER[i-21] for i in range(len(UNITS))],dtype=np.int16)
print("unit->letter map:",{UNITS[i]:LETTERS[UMAP[i]] for i in range(len(UNITS))},flush=True)

def sc(s):
    if len(s)<4: return -1e9
    return float(logP[s[:-3].astype(np.int64)*(A**3)+s[1:-2]*(A**2)+s[2:-1]*A+s[3:]].sum())/len(s)

def scytale_dec(c,W,R):
    L=len(c); nr=(L+W-1)//W
    cc=np.zeros(nr*W,dtype=c.dtype); cc[:L]=c
    k=np.arange(nr*W)
    j=k//nr; i=k%nr; r=(i+R)%nr
    grid=np.zeros(nr*W,dtype=c.dtype)
    grid[r*W+j]=cc[k]
    return grid[:L]
def scytale_enc(p,W,R):
    L=len(p); nr=(L+W-1)//W
    pp=np.zeros(nr*W,dtype=p.dtype); pp[:L]=p
    grid=pp.reshape(nr,W)
    k=np.arange(nr*W)
    j=k//nr; i=k%nr; r=(i+R)%nr
    return grid[r,j][:L]

# ---- K1: known transposition on Dante ----
W0,R0=10,3
ct=scytale_enc(Sd,W0,R0)
best=(-1e9,None)
for W in range(2,51):
    for R in range(W):
        d=scytale_dec(ct,W,R)
        s=sc(d)
        if s>best[0]: best=(s,(W,R))
d=scytale_dec(ct,*best[1])
rec=float((d==Sd).mean())
print("K1: true",(W0,R0),"found",best[1],"recovered chars",round(rec,4),flush=True)

# ---- manuscript scan ----
def scan(stream):
    bb=(-1e9,None)
    for W in range(2,51):
        for R in range(W):
            d=scytale_dec(stream,W,R)
            s=sc(UMAP[d])
            if s>bb[0]: bb=(s,(W,R))
    return bb
t1=time.time()
mres=scan(S)
print("manuscript best",round(mres[0],6),"at",mres[1],"time",round(time.time()-t1,1),flush=True)

def scrambled(c):
    rng=np.random.default_rng(int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16))
    out=S.copy()
    for i in range(len(out)-1,0,-1):
        j=int(rng.integers(0,i+1)); out[i],out[j]=out[j],out[i]
    return out
import os
CK='/downloads/z/m9_ck.json'
D={'scr':None,'bar_q':None,'sigma':None,'cal':None,'delta':None}
if os.path.exists(CK):
    D.update(json.load(open(CK))); print("ck loaded",flush=True)
def save():
    tmp=CK+'.tmp'; json.dump(D,open(tmp,'w')); os.replace(tmp,CK)
if D['scr'] is None: D['scr']=[]
if len(D['scr'])<95:
    for c in range(len(D['scr']),95):
        D['scr'].append(dict(c=c,score=scan(scrambled(c))[0]))
        if (c+1)%5==0: save(); print("scr",c+1,round(time.time()-t0,1),flush=True)
    save()
scr=D['scr']
scores=sorted([x['score'] for x in scr],reverse=True)
if D['bar_q'] is None:
    D['bar_q']=scores[4]; D['sigma']=float(np.std(scores)); save()
bar_q=D['bar_q']; sigma=D['sigma']
print("Bar_q",round(bar_q,6),"max",round(scores[0],6),"sigma",round(sigma,6),flush=True)
if D['cal'] is None:
    cal=[]
    for c in range(95,100):
        v=scan(scrambled(c))[0]
        cal.append(dict(c=c,max20=v,median20=v,note='deterministic scan: 20 repeats identical'))
    D['cal']=cal; D['delta']=0.0; save()
cal=D['cal']; delta=D['delta']
print("DELTA",round(delta,6),"(deterministic scan)",flush=True)

# ---- decode with best params ----
d=scytale_dec(S,mres[1][0],mres[1][1])
dec_units=d
dec_letters=''.join(LETTERS[x] for x in UMAP[d])
def Hc(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0_units=Hc(collections.Counter(dec_units.tolist()))
H0_ms=Hc(collections.Counter(S.tolist()))
H0_letters=Hc(collections.Counter(dec_letters))
k3=bool(abs(H0_units-H0_ms)>1e-12)
print("H0 units(dec)",round(H0_units,6),"H0 units(ms)",round(H0_ms,6),"K3 fires",k3,flush=True)
# words: use manuscript word lengths as segmentation (assumption, recorded)
pos=0; words=[]
for k in lens:
    words.append(dec_letters[pos:pos+k]); pos+=k
vocab=set()
for line in open('/downloads/z/it_50k.txt',encoding='utf-8'):
    w=line.split()[0].lower()
    if w and all(ch in LETTERS for ch in w) and len(w)<=12: vocab.add(w)
inv=[w in vocab for w in words]
rate=sum(inv)/len(words); lg=[(w,ok) for w,ok in zip(words,inv) if len(w)>=5]
rate_long=sum(1 for w,ok in lg if ok)/max(1,len(lg))
cov_long=sum(len(w) for w,ok in lg if ok)/max(1,sum(len(w) for w,ok in lg))
br=0;bs=0;i=0;n=len(words)
while i<n:
    if not inv[i]: i+=1; continue
    seen=set(); j=i
    while j<n and inv[j] and words[j] not in seen: seen.add(words[j]); j+=1
    if j-i>br: br=j-i; bs=i
    i=max(i+1,j-1)
print("A3 rate",round(rate,4),"rate_long",round(rate_long,4),"cov_long",round(cov_long,4),"chain",br,flush=True)
print("first200 letters:",dec_letters[:200],flush=True)
print("first 40 words:",' '.join(words[:40]),flush=True)

out=dict(spec='gpt-transposition-v1', W0=W0,R0=R0,K1=dict(found=list(best[1]),recovered=rec),
 best=dict(score=mres[0],W=mres[1][0],R=mres[1][1]),
 bar_q=bar_q,sigma=sigma,scrambled_max=scores[0],scrambled_median=float(np.median(scores)),
 scrambled=scr,calibration=cal,delta=delta,
 K2=dict(manuscript_score=mres[0],bar_q=bar_q,passes=bool(mres[0]>bar_q)),
 K3=dict(H0_dec=H0_units,H0_ms=H0_ms,fires=k3),
 A3=dict(rate=float(rate),rate_long=float(rate_long),cov_long=float(cov_long),chain=int(br)),
 unit_map={UNITS[i]:LETTERS[UMAP[i]] for i in range(len(UNITS))},
 first200=dec_letters[:200],first40words=' '.join(words[:40]),elapsed_s=time.time()-t0,
 gaps=['المواصفة مش بتقول الخريطة بين 31 وحدة و21 حرف (استخدمت مطابقة الرتب)',
       'المواصفة مش بتقول إزاي حدود الكلمات بتترجع بعد الفك (استخدمت أطوال كلمات المخطوط نفسها)',
       'المعايرة 5×20 مش منطبقة على مسح حتمي: الـ20 تكرار بيدّوا نفس النتيجة، فـDELTA = 0 بالبناء'])
json.dump(out,open('/downloads/z/m9_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1))
