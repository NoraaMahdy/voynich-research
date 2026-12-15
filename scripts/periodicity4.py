#!/usr/bin/env python3
"""Control: does the cross-word coincidence peak at k=6 survive word-order shuffling?
Shuffling word order keeps every word intact (same lengths, same suffixes) and
destroys only adjacency. If the peak survives, it is a length/slot artifact."""
import sys, json, numpy as np
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut

def build_zl(path):
    words=load_zl(path); return words
def build_txt(path): return gut(path)

def seq_of(words):
    units=[]; wid=[]
    for i,w in enumerate(words):
        u=su(w); units.extend(u); wid.extend([i]*len(u))
    return np.array([hash(x)&0xffff for x in units],dtype=np.int32), np.array(wid,dtype=np.int32)

def ic_cross(a,w,k):
    m=w[:-k]!=w[k:]
    return float(np.mean(a[:-k][m]==a[k:][m])) if m.sum() else float('nan')
def scan_cross(a,w,K): return np.array([ic_cross(a,w,k) for k in range(1,K+1)])

K=30
rng=np.random.default_rng(11)
for name,words in (("ZL3b",build_zl('/downloads/ZL3b-n-7b351ee4.txt')),
                   ("Manzoni",build_txt('/downloads/manzoni_1840_clean_D-76233f8f.txt'))):
    a,w=seq_of(words)
    real=scan_cross(a,w,K)
    shuf=words.copy(); rng.shuffle(shuf)
    a2,w2=seq_of(shuf)
    sh=scan_cross(a2,w2,K)
    print(f"=== {name}: cross-word IC(k), real order vs word-shuffled (mean of 3 shuffles) ===")
    acc=np.zeros(K)
    for _ in range(3):
        s2=words.copy(); rng.shuffle(s2); aa,ww=seq_of(s2); acc+=scan_cross(aa,ww,K)
    acc/=3
    print("k    real     shuffled")
    for i in range(K):
        print(f"{i+1:<4} {real[i]:.5f}  {acc[i]:.5f}")
    peak_real=int(np.argmax(real))+1; peak_sh=int(np.argmax(acc))+1
    print(f"peak real k={peak_real} ({real[peak_real-1]:.5f}) | peak shuffled k={peak_sh} ({acc[peak_sh-1]:.5f})")
    print(f"plateau k=20..30 real {real[19:].mean():.5f} shuffled {acc[19:].mean():.5f}")
    print()
    json.dump({"real":real.tolist(),"shuffled":acc.tolist()},open(f'/downloads/work/period4_{name}.json','w'))
