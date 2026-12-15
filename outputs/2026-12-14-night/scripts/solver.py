import numpy as np

A=21; G=A**4

def gram_idx(s):
    return s[:-3].astype(np.int64)*(A**3)+s[1:-2]*(A**2)+s[2:-1]*A+s[3:]

def build_aff(S, nsym):
    """For each symbol: unique affected window starts and the summed coefficient
    (sum of 21^(3-k) over every occurrence of the symbol inside that window)."""
    n=len(S); aff=[]
    for i in range(nsym):
        p=np.where(S==i)[0]
        if len(p)==0:
            aff.append((np.zeros(0,dtype=np.int64),np.zeros(0,dtype=np.int64))); continue
        ws=[];co=[]
        for k in range(4):
            w=p-k; ok=(w>=0)&(w<=n-4)
            ws.append(w[ok]); co.append(np.full(int(ok.sum()),21**(3-k)))
        W=np.concatenate(ws); C=np.concatenate(co).astype(np.int64)
        uw,inv=np.unique(W,return_inverse=True)
        cs=np.zeros(len(uw),dtype=np.int64)
        np.add.at(cs,inv,C)
        aff.append((uw,cs))
    return aff

def ascent(S, aff, logP, start_map, max_pass=200):
    """Correct coordinate ascent. start_map: int16 array len nsym."""
    nsym=len(start_map); n=len(S)
    m=start_map.copy()
    s=m[S]
    g=gram_idx(s)
    cur=float(logP[g].sum())
    npass=0; imp_total=0.0
    for p in range(max_pass):
        changed=False; imp=0.0
        for i in range(nsym):
            W,C=aff[i]
            if len(W)==0: continue
            old=int(m[i])
            d=np.arange(A,dtype=np.int64)-old
            idx=g[W][None,:]+d[:,None]*C[None,:]
            new=logP[idx].sum(axis=1)
            best=int(np.argmax(new))
            gain=float(new[best]-logP[g[W]].sum())
            if best!=old and gain>0:
                g[W]=idx[best]
                m[i]=best
                s[S==i]=best
                changed=True; imp+=gain
        npass=p+1
        if not changed or imp/n<1e-6: break
    final=float(logP[gram_idx(s)].sum())/n     # recomputed from scratch, not incremental
    return m, final, npass
