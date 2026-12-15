import numpy as np, json, collections, time, re, hashlib, os, sys

t0=time.time()
LAT='/downloads/z/latin'
AL=sorted([c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jw'])   # 25 letters
LA={c:i for i,c in enumerate(AL)}; A=len(AL); G=A**4

def html_text(p):
    h=open(p,encoding='utf-8',errors='replace').read()
    h=re.sub(r'<script.*?</script>','',h,flags=re.S)
    h=re.sub(r'<style.*?</style>','',h,flags=re.S)
    h=re.sub(r'<[^>]+>',' ',h)
    import html as H
    h=H.unescape(h)
    h=h.lower()
    h=re.sub(r'[^a-z]+',' ',h)
    return h.split()

caesar=[]
for i in range(1,9): caesar += html_text(f'{LAT}/gall{i}.html')
verg=html_text(f'{LAT}/vergil_aen1.html')
print("caesar words",len(caesar),"vergil words",len(verg),flush=True)
def to_stream(ws):
    return np.array([LA[c] for w in ws for c in w if c in LA],dtype=np.int16)
Sca=to_stream(caesar); Sve=to_stream(verg)
print("caesar chars",len(Sca),"vergil chars",len(Sve),flush=True)

def logP_from(S,alpha=0.01):
    g=np.bincount(S[:-3].astype(np.int64)*(A**3)+S[1:-2]*(A**2)+S[2:-1]*A+S[3:],minlength=G).astype(np.float64)
    return np.log((g+alpha)/(g.sum()+alpha*G))
logP=logP_from(Sca)

def score(s):
    if len(s)<4: return -1e9
    return float(logP[s[:-3].astype(np.int64)*(A**3)+s[1:-2]*(A**2)+s[2:-1]*A+s[3:]].sum())/len(s)

# ZL3b units
ZL='/downloads/z/ZL3b-n.txt'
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
UNITS=[u for u,_ in cnt.most_common()]; UI={u:i for i,u in enumerate(UNITS)}
WLIST=[[UI[u] for u in w] for ws in loci for w in ws]
lens=np.array([len(w) for w in WLIST],dtype=np.int64)
S=np.array([x for w in WLIST for x in w],dtype=np.int16); N=len(S)
print("manuscript units",N,flush=True)
# map 31 units -> 25 Latin letters by rank; extra units share the top letters
IT=[i for i in range(A)]
lf=np.bincount(Sca,minlength=A); LORDER=list(np.argsort(-lf))
UMAP=np.array([LORDER[i] if i<A else LORDER[i-A] for i in range(len(UNITS))],dtype=np.int16)
SM=UMAP[S]

def vig_dec(s,key):
    L=len(key); k=np.array([key[i%L] for i in range(len(s))],dtype=np.int16)
    return (s-k)%A
def vig_enc(p,key):
    L=len(key); k=np.array([key[i%L] for i in range(len(p))],dtype=np.int16)
    return (p+k)%A

def ascent(s,L,seed,max_pass=30):
    rng=np.random.default_rng(seed)
    key=[int(rng.integers(0,A)) for _ in range(L)]
    cur=score(vig_dec(s,key))
    for p in range(max_pass):
        changed=False
        for c in range(L):
            best=key[c]; bestsc=cur
            for sh in range(A):
                if sh==key[c]: continue
                old=key[c]; key[c]=sh
                v=score(vig_dec(s,key))
                if v>bestsc+1e-12: bestsc=v; best=sh
                key[c]=old
            if best!=key[c]:
                key[c]=best; cur=bestsc; changed=True
        if not changed: break
    return key,cur

# ---- K1: Vigenere on Caesar with key ROMA ----
KEY=[LA[c] for c in 'roma']
ct=vig_enc(Sca,KEY)
k1,_=ascent(ct,4,1)
rec=float((vig_dec(ct,k1)==Sca).mean())
print("K1 key found",[AL[x] for x in k1],"recovered",round(rec,4),flush=True)

# ---- manuscript ----
CK='/downloads/z/m10_ck.json'
D={'scr':None,'bar_q':None,'sigma':None,'cal':None,'delta':None,'per':None,'bestL':None,'fb':None}
if os.path.exists(CK): D.update(json.load(open(CK))); print("ck loaded",flush=True)
def save():
    tmp=CK+'.tmp'; json.dump(D,open(tmp,'w')); os.replace(tmp,CK)
if D['per'] is None:
  per={}
  best=(-1e9,None,None)
  for L in range(1,13):
    bs=(-1e9,None)
    for seed in (1,2,3):
        k,sc_=ascent(SM,L,seed)
        if sc_>bs[0]: bs=(sc_,k)
    per[L]=bs[0]
    if bs[0]>best[0]: best=(bs[0],L,bs[1])
    print("period",L,"score",round(bs[0],6),"t",round(time.time()-t0,1),flush=True)
  D['per']=per; D['bestL']=best[1]; save()
per=D['per']; Lb=D['bestL']
if D['fb'] is None:
    final=[ascent(SM,Lb,seed) for seed in range(1,21)]
    fb=max(final,key=lambda x:x[1]); D['fb']=[list(fb[0]),fb[1]]; save()
fb=(D['fb'][0],D['fb'][1])
print("best period",Lb,"score",round(fb[1],6),"key",[AL[x] for x in fb[0]],flush=True)

def scrambled(c):
    rng=np.random.default_rng(int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16))
    out=SM.copy()
    for i in range(len(out)-1,0,-1):
        j=int(rng.integers(0,i+1)); out[i],out[j]=out[j],out[i]
    return out
if D['scr'] is None: D['scr']=[]
if len(D['scr'])<95:
    for c in range(len(D['scr']),95):
        sc_=ascent(scrambled(c),Lb,1)[1]
        D['scr'].append(dict(c=c,score=sc_))
        if (c+1)%5==0: save(); print("scr",c+1,round(time.time()-t0,1),flush=True)
    save()
scr=D['scr']; scores=sorted([x['score'] for x in scr],reverse=True)
if D['bar_q'] is None:
    D['bar_q']=scores[4]; D['sigma']=float(np.std(scores)); save()
bar_q=D['bar_q']; sigma=D['sigma']
print("Bar_q",round(bar_q,6),"max",round(scores[0],6),"sigma",round(sigma,6),flush=True)
if D['cal'] is None:
    cal=[]
    for c in range(95,100):
        st=scrambled(c)
        rs=[ascent(st,Lb,s)[1] for s in range(1,21)]
        cal.append(dict(c=c,max20=max(rs),median20=float(np.median(rs))))
    D['cal']=cal; D['delta']=float(np.mean([x['max20']-x['median20'] for x in cal])); save()
cal=D['cal']; delta=D['delta']
print("DELTA",round(delta,6),flush=True)

dec=vig_dec(SM,Lb) if False else vig_dec(SM,fb[0])
letters=''.join(AL[x] for x in dec)
def Hc(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0=Hc(collections.Counter(letters)); H1w=None
byctx=collections.defaultdict(collections.Counter); pos=0
for k in lens:
    w=letters[pos:pos+k]; pos+=k
    for i in range(1,len(w)): byctx[w[i-1]][w[i]]+=1
tot=sum(sum(c.values()) for c in byctx.values())
H1w=sum((sum(c.values())/tot)*Hc(c) for c in byctx.values())
vocab=set(w for w in verg if 1<len(w)<=12)
pos=0; words=[]
for k in lens:
    words.append(letters[pos:pos+k]); pos+=k
inv=[w in vocab for w in words]
rate=sum(inv)/len(words)
lg=[(w,ok) for w,ok in zip(words,inv) if len(w)>=5]
rate_long=sum(1 for w,ok in lg if ok)/max(1,len(lg))
cov_long=sum(len(w) for w,ok in lg if ok)/max(1,sum(len(w) for w,ok in lg))
br=0;bs=0;i=0;n=len(words)
while i<n:
    if not inv[i]: i+=1; continue
    seen=set(); j=i
    while j<n and inv[j] and words[j] not in seen: seen.add(words[j]); j+=1
    if j-i>br: br=j-i; bs=i
    i=max(i+1,j-1)
print("decoded H0",round(H0,6),"H1w",round(H1w,6),"rate",round(rate,4),"rate_long",round(rate_long,4),"chain",br,flush=True)
out=dict(spec='claude-polyalphabetic-latin-v1',alphabet=''.join(AL),K1=dict(key=[AL[x] for x in k1],recovered=rec),
 periods=per,best_period=Lb,best_score=fb[1],best_key=[AL[x] for x in fb[0]],
 bar_q=bar_q,sigma=sigma,scrambled_max=scores[0],scrambled_median=float(np.median(scores)),scrambled=scr,calibration=cal,delta=delta,
 K2=dict(manuscript_score=fb[1],bar_q=bar_q,passes=bool(fb[1]>bar_q)),
 K3=dict(H0=H0,H1w=H1w,fires=bool(abs(H0-3.8642)<=0.02 or abs(H1w-2.2014)<=0.02)),
 A3=dict(rate=float(rate),rate_long=float(rate_long),cov_long=float(cov_long),chain=int(br)),
 first200=letters[:200],first40words=' '.join(words[:40]),elapsed_s=time.time()-t0,
 gaps=['المواصفة بتسمح بأبجدية 25 أو 23 حرف: استخدمت 25 (a-z بدون j,w)',
       'قايمة كلمات لاتينية (Whitaker) مش متاحة: استخدمت مفردات فيرجيل (Aeneid 1) كقايمة، والتدريب على قيصر',
       'المعنى المقصود بـ«many-to-one periodic» مش محدد: نفذت إزاحة قيصرية لكل عمود (Vigenère) وهي أبسط قراءة لـ«Vigenère-type»'])
json.dump(out,open('/downloads/z/m10_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1))
