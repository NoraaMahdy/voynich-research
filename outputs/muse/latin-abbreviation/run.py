#!/usr/bin/env python3
import re, random, json, hashlib, collections, csv, pathlib
HERE=pathlib.Path(__file__).parent
ZL=pathlib.Path.home()/'workspace/voynich/test13/ZL3b-n.txt'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
words=[]
for line in ZL.read_text(errors='ignore').splitlines():
    if not line.startswith('<f'): continue
    m=re.search(r'>\s*(.*)',line)
    if not m: continue
    txt=re.sub(r'<[^>]*>',' ',m.group(1)); txt=re.sub(r'[\[\]{}!]','',txt)
    for w in re.split(r'[.,;=\s]+',txt):
        w=w.strip().lower()
        if len(w)>=2 and w.isalpha(): words.append(w)
UNITS=['cth','ckh','cph','cfh','ch','sh']
def tok(w):
    out=[];i=0
    while i<len(w):
        for u in UNITS:
            if w.startswith(u,i): out.append(u);i+=len(u);break
        else: out.append(w[i]);i+=1
    return out
toks=[tok(w) for w in words]
inv=collections.Counter(u for t in toks for u in t)
pos={}
for t in toks:
    for j,u in enumerate(t):
        p='initial' if j==0 else 'final' if j==len(t)-1 else 'medial'
        pos.setdefault(u,collections.Counter())[p]+=1
# Cappelli expansion vocab: latin-like words from djvu text
cap=(HERE/'cappelli_djvu.txt').read_text(errors='ignore').lower()
vocab=set(re.findall(r'[a-z]{3,}',cap))
ENDINGS=('ibus','orum','arum','ium','ius','ia','um','us','am','as','ae','em','es','is','os','a','e','i','o','unt','tur','nt','sti','re','ri')
def legal(s):
    return len(s)>=3 and any(c in 'aeiou' for c in s) and (s in vocab or s.endswith(ENDINGS))
CAND={
 'initial':['con','com','per','pro','prae','sub','super','a','e','i','o','c','d','f','l','p','q','r','s','t','in','ex','de','ad'],
 'medial':['a','e','i','o','u','m','n','r','s','t','c','l','p','er','ar','or','ur','en','in','on'],
 'final':['us','um','ur','tur','nt','m','n','r','s','t','a','e','i','o','am','em','is','es','as','os','ae']}
def dompos(u): return pos[u].most_common(1)[0][0]
units=sorted(inv,key=lambda u:-inv[u])
rng=random.Random(20261223)
# hill climb map unit->expansion from candidates of dominant position
mp={u:rng.choice(CAND[dompos(u)]) for u in units}
sample=toks[::3]
def score(m,ts=sample):
    return sum(legal(''.join(m[u] for u in t)) for t in ts)/len(ts)
best=score(mp)
for it in range(3000):
    u=rng.choice(units); old=mp[u]; mp[u]=rng.choice(CAND[dompos(u)])
    s=score(mp)
    if s>=best: best=s
    else: mp[u]=old
full=sum(legal(''.join(mp[u] for u in t)) for t in toks)/len(toks)
vals=list(mp.values()); ctrl=[]
for k in range(1000):
    rng.shuffle(vals); m2=dict(zip(units,vals)); ctrl.append(score(m2))
ctrl.sort(); p95=ctrl[int(.95*1000)]
verdict='SUCCESS' if full>=0.30 and full>p95+0.05 else 'FAIL'
out={'words':len(words),'inventory':len(units),'legal_rate_full':full,'legal_rate_sample':best,'shuffle_p95':p95,'shuffle_max':ctrl[-1],'verdict':verdict,
 'inputs':{'ZL3b-n.txt':sha(ZL),'cappelli_djvu.txt':sha(HERE/'cappelli_djvu.txt')},'rerun':'python3 run.py'}
(HERE/'summary.json').write_text(json.dumps(out,indent=1))
with open(HERE/'map.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['unit','count','dominant_position','expansion'])
    for u in units: w.writerow([u,inv[u],dompos(u),mp[u]])
print(json.dumps(out,indent=1))
