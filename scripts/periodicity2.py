#!/usr/bin/env python3
"""Periodicity scan (numpy): coincidence rate IC(k) on the unit stream.
A text written into a table row-wise and read column-wise shows IC(k) at
k = number of rows jumping to the plaintext lag-1 level. Positive and
negative controls are built here from a real language.
Every number printed is computed by this script.
"""
import sys, json, numpy as np
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut

def units_zl(path):
    words=load_zl(path); seq=[]
    for w in words: seq.extend(su(w))
    return np.array([hash(x)&0xffff for x in seq], dtype=np.int32), len(seq)

def units_txt(path):
    words=gut(path); seq=[]
    for w in words: seq.extend(su(w))
    return np.array([hash(x)&0xffff for x in seq], dtype=np.int32), len(seq)

def ic(a,k):
    return float(np.mean(a[:-k]==a[k:]))

def scan(a,K):
    return np.array([ic(a,k) for k in range(1,K+1)])

def block_transpose(a,R,C):
    B=R*C; nb=len(a)//B
    blk=a[:nb*B].reshape(nb,R,C)          # row-wise write
    return blk.transpose(0,2,1).reshape(-1)  # column-wise read

def bumps(v,K,top=6):
    res=[]
    for idx in range(K):
        lo=max(0,idx-6); hi=min(K,idx+7)
        win=[v[j] for j in range(lo,hi) if j!=idx]
        med=float(np.median(win))
        res.append((v[idx]-med, idx+1, v[idx], med))
    res.sort(reverse=True)
    return res[:top]

K=200
az,nz=units_zl('/downloads/ZL3b-n-7b351ee4.txt')
am,nm=units_txt('/downloads/manzoni_1840_clean_D-76233f8f.txt')
ad,nd=units_txt('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
print(f"units: ZL3b {nz} | Manzoni {nm} | Dante {nd}")
print(f"alphabet sizes: ZL3b {len(set(az.tolist()))} Manzoni {len(set(am.tolist()))} Dante {len(set(ad.tolist()))}")
print()
print("k    ZL3b      Manzoni   Dante")
vz=scan(az,K); vm=scan(am,K); vd=scan(ad,K)
for i in range(10):
    print(f"{i+1:<4} {vz[i]:.5f}  {vm[i]:.5f}  {vd[i]:.5f}")
print()
print("ZL3b IC(k) k=11..200 every 9:", " ".join(f"{i+11}:{vz[i+10]:.4f}" for i in range(0,K-10,9)))
print()
print("=== top local bumps (delta over +-6 local median) ===")
for name,v in (("ZL3b",vz),("Manzoni",vm),("Dante",vd)):
    print(f"-- {name} --")
    for d,k,val,med in bumps(v,K,4):
        print(f"   k={k:<4} IC={val:.5f} med={med:.5f} delta={d:+.5f}")
print()
print("=== POSITIVE CONTROL Manzoni 5 rows x 20 cols ===")
bt=block_transpose(am,5,20); v=scan(bt,K)
print("k1..10:", " ".join(f"{i+1}:{v[i]:.4f}" for i in range(10)))
for d,k,val,med in bumps(v,K,3): print(f"   k={k:<4} IC={val:.5f} med={med:.5f} delta={d:+.5f}")
print()
print("=== POSITIVE CONTROL Manzoni 7 rows x 15 cols ===")
bt2=block_transpose(am,7,15); v2=scan(bt2,K)
print("k1..10:", " ".join(f"{i+1}:{v2[i]:.4f}" for i in range(10)))
for d,k,val,med in bumps(v2,K,3): print(f"   k={k:<4} IC={val:.5f} med={med:.5f} delta={d:+.5f}")
print()
print("=== SELF-CONTROL ZL3b 5 rows x 20 cols (must peak at k=5) ===")
bz=block_transpose(az,5,20); v3=scan(bz,K)
print("k1..10:", " ".join(f"{i+1}:{v3[i]:.4f}" for i in range(10)))
for d,k,val,med in bumps(v3,K,3): print(f"   k={k:<4} IC={val:.5f} med={med:.5f} delta={d:+.5f}")
json.dump({"n_units":{"zl":nz,"mz":nm,"da":nd},
  "ic":{"zl":vz.tolist(),"mz":vm.tolist(),"da":vd.tolist(),
        "pos5x20":v.tolist(),"pos7x15":v2.tolist(),"zl5x20":v3.tolist()}},
  open('/downloads/work/periodicity.json','w'))
print("\nsaved /downloads/work/periodicity.json")
