import numpy as np, json, collections, time, re, hashlib, os, sys

MODE=sys.argv[1] if len(sys.argv)>1 else 'E'
LAMBDA=1.0 if MODE=='E' else 0.0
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
print("mode",MODE,"loci",len(loci),"words",NW,"units",N,flush=True)

vocab_words=set()
for line in open('/downloads/z/it_50k.txt',encoding='utf-8'):
    w=line.split()[0].lower()
    if w and all(ch in LI for ch in w) and len(w)<=MAXLEN: vocab_words.add(w)
def code_of(letters):
    c=1
    for ch in letters: c=c*BASE+(LI[ch]+1)
    return c
vocab_codes=np.array(sorted(code_of(w) for w in vocab_words),dtype=np.int64)
def weights_for(k): return np.array([BASE**(k-1-i) for i in range(k)],dtype=np.int64)
word_w=[weights_for(k) for k in range(MAXLEN+1)]
NS=93
def slot_of(i,k): return 0 if i==0 else (2 if i==k-1 else 1)

def rebuild(wordlists):
    acc=[collections.defaultdict(int) for _ in range(NS)]
    for wi,w in enumerate(wordlists):
        k=len(w)
        if k>MAXLEN: continue
        ws=word_w[k]
        for i,u in enumerate(w): acc[u*3+slot_of(i,k)][wi]+=int(ws[i])
    af=[np.array(sorted(d.keys()),dtype=np.int64) for d in acc]
    aw=[np.array([d[j] for j in sorted(d.keys())],dtype=np.int64) for d in acc]
    return af,aw

AFF,AWT=rebuild(WLIST)
CUR={'wlist':WLIST,'aff':AFF,'awt':AWT}

def codes_for(M,wl):
    codes=np.zeros(len(wl),dtype=np.int64)
    for wi,w in enumerate(wl):
        if len(w)>MAXLEN: codes[wi]=-1; continue
        c=1; k=len(w)
        for i,u in enumerate(w): c=c*BASE+(int(M[u*3+slot_of(i,k)])+1)
        codes[wi]=c
    return codes
def in_vocab(codes):
    idx=np.clip(np.searchsorted(vocab_codes,codes),0,len(vocab_codes)-1)
    return vocab_codes[idx]==codes

lf=collections.Counter(ch for w in vocab_words for ch in w)
LBF=[LI[c] for c,_ in lf.most_common()]

def start_map(seed,counts):
    r=np.random.default_rng(seed); M=np.zeros(NS,dtype=np.int16)
    for p in range(3):
        idxs=[u*3+p for u in range(31)]
        order=list(idxs); r.shuffle(order); order.sort(key=lambda j:-counts[j//3])
        lc=np.zeros(A,dtype=int)
        for j,s in enumerate(order):
            L=LBF[j%21]
            if lc[L]>=MAXPER: L=[x for x in LBF if lc[x]<MAXPER][0]
            M[s]=L; lc[L]+=1
        if seed>1:
            kk=int(r.integers(2,6))
            for s in r.choice(idxs,size=kk,replace=False):
                old=int(M[s]); ok=[x for x in range(A) if lc[x]<MAXPER and lc[old]>1]
                if not ok: continue
                lc[old]-=1; L=int(r.choice(ok)); M[s]=L; lc[L]+=1
    return M

def components(codes,inv):
    rate=inv.mean()
    cov=(word_len*inv).sum()/word_len.sum()
    eq=(codes[:-1]==codes[1:]).mean()
    return float(rate),float(cov),float(eq)

def ascent(M0,max_pass=40):
    wl=CUR['wlist']; af=CUR['aff']; awt=CUR['awt']
    M=M0.copy(); LC=np.zeros((3,A),dtype=int)
    for u in range(31):
        for p in range(3): LC[p][M[u*3+p]]+=1
    codes=codes_for(M,wl); inv=in_vocab(codes)
    rate,cov,eq=components(codes,inv)
    cur=rate+cov-LAMBDA*eq
    npass=0
    for p in range(max_pass):
        changed=False
        for s in range(NS):
            W=af[s]
            if len(W)==0: continue
            pos=s%3; old=int(M[s])
            if SURJ and LC[pos][old]<=1: continue
            base=codes[W]; wts=awt[s]; Lw=word_len[W]
            oldhits=int(inv[W].sum()); oldchars=int((Lw*inv[W]).sum())
            if LAMBDA:
                inW_prev=np.zeros(len(W),dtype=bool); inW_next=np.zeros(len(W),dtype=bool)
                if len(W)>1:
                    j=np.searchsorted(W,W-1); inW_prev=(j<len(W))&(W[np.clip(j,0,len(W)-1)]==W-1)
                    j2=np.searchsorted(W,W+1); inW_next=(j2<len(W))&(W[np.clip(j2,0,len(W)-1)]==W+1)
                m_prev=(~inW_prev)&(W>0)
                m_next=(~inW_next)&(W<len(wl)-1)
                Fp=codes[W[m_prev]-1] if m_prev.any() else np.zeros(0,dtype=np.int64)
                Cp=codes[W[m_prev]] if m_prev.any() else np.zeros(0,dtype=np.int64)
                Fn=codes[W[m_next]+1] if m_next.any() else np.zeros(0,dtype=np.int64)
                Cn=codes[W[m_next]] if m_next.any() else np.zeros(0,dtype=np.int64)
                pin_a=W[inW_next]; pin_b=pin_a+1
                pos_a=np.where(inW_next)[0]; pos_b=np.searchsorted(W,pin_b)
                pin_old=int((codes[pin_a]==codes[pin_b]).sum())
                old_out=int((Fp==Cp).sum()+(Fn==Cn).sum())
            best=old; bestgain=0.0
            for a in range(A):
                if a==old or LC[pos][a]>=MAXPER: continue
                nc=base+(a-old)*wts
                hit=in_vocab(nc)
                drate=float(hit.sum()-oldhits)/len(wl)
                dcov=float((Lw*hit).sum()-oldchars)/word_len.sum()
                deq=0.0
                if LAMBDA:
                    pin_new=int((nc[pos_a]==nc[pos_b]).sum())
                    new_out=int((Fp==nc[m_prev]).sum()+(Fn==nc[m_next]).sum())
                    deq=float((pin_new-pin_old)+(new_out-old_out))/max(1,(len(wl)-1))
                gain=drate+dcov-LAMBDA*deq
                if gain>bestgain+1e-12: bestgain=gain; best=a
            if best!=old:
                nc=base+(best-old)*wts
                codes[W]=nc; inv[W]=in_vocab(nc)
                LC[pos][old]-=1; LC[pos][best]+=1; M[s]=best; changed=True
        rate,cov,eq=components(codes,inv); cur=rate+cov-LAMBDA*eq
        npass=p+1
        if not changed: break
    return M,float(cur),npass,rate,cov,eq

FLAT=np.array([s for w in WLIST for s in w],dtype=np.int16)
counts=np.bincount(FLAT,minlength=31)
CK=f'/downloads/z/m6{MODE}_ck.json'
def scrambled_words(c):
    rng=np.random.default_rng(int(hashlib.sha256(f"42:{c}".encode()).hexdigest()[:8],16))
    flat=FLAT.copy(); rng.shuffle(flat)
    out=[]; pos=0
    for k in word_len:
        out.append(flat[pos:pos+k].tolist()); pos+=k
    return out
def save_ck(d): json.dump(d,open(CK,'w'))
D={'res':None,'scr':None,'bar_q':None,'sigma':None,'cal':None,'delta':None}
if os.path.exists(CK):
    D.update(json.load(open(CK))); print("checkpoint loaded",flush=True)

if D['res'] is None:
    res=[]
    for seed in range(1,21):
        M,sc,ps,r,c,e=ascent(start_map(seed,counts))
        res.append(dict(seed=seed,map=M.tolist(),score=sc,passes=ps,rate=r,cov=c,eq=e))
        print(f"seed {seed:2d} obj={sc:.4f} rate={r:.4f} cov={c:.4f} rep={e:.4f} passes={ps}",flush=True)
    D['res']=res; save_ck(D)
res=D['res']
if D['scr'] is None: D['scr']=[]
scr=D['scr']
if len(scr)<95:
    for c in range(len(scr),95):
        wl=scrambled_words(c); CUR['wlist']=wl; CUR['aff'],CUR['awt']=rebuild(wl)
        M,sc,ps,r,cv,e=ascent(start_map(1,counts))
        scr.append(dict(c=c,score=sc))
        if (c+1)%10==0: D['scr']=scr; save_ck(D); print("scr",c+1,round(time.time()-t0,1),flush=True)
    D['scr']=scr; save_ck(D)
scores=sorted([x['score'] for x in scr],reverse=True)
if D['bar_q'] is None:
    D['bar_q']=scores[4]; D['sigma']=float(np.std(scores)); save_ck(D)
bar_q=D['bar_q']; sigma=D['sigma']
print("Bar_q",round(bar_q,6),"sigma",round(sigma,6),flush=True)
best=max(res,key=lambda r:r['score'])
if D['cal'] is None: D['cal']=[]
if len(D['cal'])<5:
    for c in range(95+len(D['cal']),100):
        wl=scrambled_words(c); CUR['wlist']=wl; CUR['aff'],CUR['awt']=rebuild(wl)
        rs=[ascent(start_map(s,counts))[1] for s in range(1,21)]
        D['cal'].append(dict(c=c,max20=max(rs),median20=float(np.median(rs)))); save_ck(D)
    D['delta']=float(np.mean([x['max20']-x['median20'] for x in D['cal']])); save_ck(D)
delta=D['delta']; cal=D['cal']
print("DELTA",round(delta,6),flush=True)

CUR['wlist']=WLIST; CUR['aff'],CUR['awt']=rebuild(WLIST)
M=np.array(best['map'],dtype=np.int16)
dec=[]; pos=0
for k in word_len:
    w=FLAT[pos:pos+k]; pos+=k
    dec.append(''.join(LETTERS[int(M[int(u)*3+slot_of(i,int(k))])] for i,u in enumerate(w)))
decstr=''.join(dec)
def H(c):
    t=sum(c.values()); return -sum((v/t)*np.log2(v/t) for v in c.values())
H0=H(collections.Counter(decstr))
H1c=H(collections.Counter(zip(decstr[:-1],decstr[1:]))) - H(collections.Counter(decstr[:-1]))
byctx=collections.defaultdict(collections.Counter)
for w in dec:
    for i in range(1,len(w)): byctx[w[i-1]][w[i]]+=1
tot=sum(sum(c.values()) for c in byctx.values())
H1w=sum((sum(c.values())/tot)*H(c) for c in byctx.values())
smp=dec[:int(len(dec)*0.15)]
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
out=dict(mode=MODE,lam=LAMBDA,
 objective='rate + coverage' + (' - 1.0 * adjacent-equal-word share' if LAMBDA else ''),
 best=dict(seed=best['seed'],score=best['score'],passes=best['passes'],rate=best['rate'],cov=best['cov'],rep=best['eq'],
   map={UNITS[u]:{'start':LETTERS[int(M[u*3])],'middle':LETTERS[int(M[u*3+1])],'end':LETTERS[int(M[u*3+2])]} for u in range(31)}),
 seeds=[{k:v for k,v in r.items() if k!='map'} for r in res],
 bar_q=bar_q,sigma=sigma,scrambled_max=scores[0],scrambled_median=float(np.median(scores)),
 scrambled=scr,calibration=cal,delta=delta,
 K2=dict(manuscript_score=best['score'],bar_q=bar_q,passes=bool(best['score']>bar_q)),
 K3=dict(H0=H0,H1c=H1c,H1w=H1w,fires=bool(abs(H0-3.8642)<=0.02 or abs(H1w-2.2014)<=0.02)),
 A3=dict(sample_words=len(smp),real_word_rate=float(rate),coverage=float(cov),longest_chain=int(br),segment=seg),
 decoded_first200=decstr[:200],decoded_first50words=' '.join(dec[:50]),elapsed_s=time.time()-t0)
json.dump(out,open(f'/downloads/z/m6{MODE}_result.json','w'),ensure_ascii=False,indent=1)
print("saved",round(out['elapsed_s'],1))
