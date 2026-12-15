#!/usr/bin/env python3
"""Follow-up: (1) dip scan for a transposition lag, (2) cross-word coincidence,
(3) word-template repetition across adjacent words. All numbers computed here."""
import sys, json, numpy as np
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut

def build_zl(path):
    words=load_zl(path); units=[]; wid=[]
    for i,w in enumerate(words):
        u=su(w); units.extend(u); wid.extend([i]*len(u))
    return np.array([hash(x)&0xffff for x in units],dtype=np.int32), np.array(wid,dtype=np.int32), words

def build_txt(path):
    words=gut(path); units=[]; wid=[]
    for i,w in enumerate(words):
        u=su(w); units.extend(u); wid.extend([i]*len(u))
    return np.array([hash(x)&0xffff for x in units],dtype=np.int32), np.array(wid,dtype=np.int32), words

def ic_all(a,k): return float(np.mean(a[:-k]==a[k:]))
def ic_cross(a,w,k):
    m = w[:-k]!=w[k:]
    if m.sum()==0: return float('nan')
    return float(np.mean(a[:-k][m]==a[k:][m]))

def scan(f,a,K): return np.array([f(a,k) for k in range(1,K+1)])
def scan_cross(a,w,K): return np.array([ic_cross(a,w,k) for k in range(1,K+1)])

def deviations(v,K,top=5):
    res=[]
    for idx in range(K):
        lo=max(0,idx-6); hi=min(K,idx+7)
        med=float(np.median([v[j] for j in range(lo,hi) if j!=idx]))
        res.append((abs(v[idx]-med), v[idx]-med, idx+1, v[idx], med))
    res.sort(reverse=True)
    return res[:top]

K=200
az,wz,wl_zl=build_zl('/downloads/ZL3b-n-7b351ee4.txt')
am,wm,_=build_txt('/downloads/manzoni_1840_clean_D-76233f8f.txt')
ad,wd,_=build_txt('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
print(f"units ZL3b {len(az)} words {len(wl_zl)} | Manzoni {len(am)} | Dante {len(ad)}")
print(f"ZL3b lag-1 IC = {ic_all(az,1):.5f}   (a pure columnar read would show this value at k=rows)")
print()
vz=scan(ic_all,az,K); vm=scan(ic_all,am,K); vd=scan(ic_all,ad,K)
print("=== |deviation| from +-6 local median, k=1..200 (dips matter for transposition) ===")
for name,v in (("ZL3b",vz),("Manzoni",vm),("Dante",vd)):
    print(f"-- {name} --")
    for a,d,k,val,med in deviations(v,K,4):
        print(f"   k={k:<4} IC={val:.5f} med={med:.5f} dev={d:+.5f}")
print()
print("=== cross-word coincidence IC(k) (pairs in different words only) ===")
cz=scan_cross(az,wz,K); cm=scan_cross(am,wm,K)
print("k    ZL3b     Manzoni")
for i in range(12): print(f"{i+1:<4} {cz[i]:.5f}  {cm[i]:.5f}")
print("ZL3b k=13..40:", " ".join(f"{i+13}:{cz[i+12]:.4f}" for i in range(0,28,3)))
print()
print("=== word-level: P(identical word at token distance d) ===")
def widrep(words,d):
    n=len(words)-d
    return float(np.mean([words[i]==words[i+d] for i in range(n)]))
for d in (1,2,3,4,5):
    print(f"d={d}: ZL3b {widrep(wl_zl,d):.5f}")
mzw=build_txt('/downloads/manzoni_1840_clean_D-76233f8f.txt')[2]
for d in (1,2,3):
    print(f"d={d}: Manzoni {widrep(mzw,d):.5f}")
print()
print("=== suffix sharing between adjacent words (last 2 units) ===")
def sfx(words,k=2): return [''.join(su(w)[-k:]) if len(su(w))>=k else '' for w in words]
for name,words in (("ZL3b",wl_zl),("Manzoni",mzw)):
    s=sfx(words)
    adj=sum(1 for i in range(len(s)-1) if s[i]==s[i+1] and s[i]!='')
    rnd=np.random.default_rng(7); perm=rnd.permutation(len(s))
    rndc=sum(1 for i in range(len(s)-1) if s[perm[i]]==s[perm[i+1]] and s[perm[i]]!='')
    print(f"{name}: adjacent equal-suffix {adj/(len(s)-1):.5f}  shuffled {rndc/(len(s)-1):.5f}")
json.dump({"ic_zl":vz.tolist(),"ic_mz":vm.tolist(),"ic_da":vd.tolist(),
           "ic_cross_zl":cz.tolist(),"ic_cross_mz":cm.tolist()},
          open('/downloads/work/periodicity3.json','w'))
print("\nsaved")
