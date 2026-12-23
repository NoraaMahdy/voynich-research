#!/usr/bin/env python3
import re,random,json,hashlib,collections,csv,pathlib
HERE=pathlib.Path(__file__).parent; IN=HERE/'inputs'
ZL=IN/'ZL3b-n.txt'
CAP=IN/'cappelli_djvu.txt'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
units=[];posclass={}
with open(IN/'52units.csv',newline='',encoding='utf-8') as f:
 for r in csv.DictReader(f):
  units.append(r['unit']); d=r['m2_detail'] or ''
  posclass[r['unit']]='prefix' if 'prefix' in d else 'final' if 'final' in d else 'root' if 'root' in d else 'medial'
assert len(units)==52, len(units)
units_sorted=sorted(units,key=lambda u:-len(u))
def seg(w):
 out=[];i=0
 while i<len(w):
  for u in units_sorted:
   if w.startswith(u,i): out.append(u);i+=len(u);break
  else: return None
 return out
pages={};cur=None
for line in ZL.read_text(errors='ignore').splitlines():
 if '$L=' in line and '<!' in line:
  mm=re.search(r'\$L=([AB])',line); cur=mm.group(1) if mm else 'unknown'; continue
 if not re.match(r'<f[^>]*\.[^>]*>',line): continue
 txt=re.sub(r'<[^>]*>',' ',line.split('>',1)[1]);txt=re.sub(r'[\[\]{}!]','',txt)
 for w in re.split(r'[.,;=\s]+',txt):
  w=w.strip().lower()
  if len(w)>=2 and w.isalpha(): pages.setdefault(cur or 'unknown',[]).append(w)
allw=[w for v in pages.values() for w in v]
segs={k:[seg(w) for w in v] for k,v in pages.items()}
allseg=[s for v in segs.values() for s in v]
allcur=[k for k,v in pages.items() for _ in v]
vocab=set()
for p in sorted(IN.glob('lat_vulgate_*.txt')):
 vocab|=set(re.findall(r'[a-z]{3,}',p.read_text(errors='ignore').lower()))
def legal(s): return len(s)>=3 and s in vocab
CAND={'prefix':['con','com','per','pro','prae','sub','super','in','ex','de','ad','a','e'],
 'root':['c','d','f','l','p','q','r','s','t','ch','cl','cr','st','sp','tr','pr','gr','a','e','i','o','u','er','ar','or','ur','en','in','on','an'],
 'medial':['a','e','i','o','u','m','n','r','s','t','c','l','p','er','ar','or','ur','en','in','on','an','um','em'],
 'final':['us','um','ur','tur','nt','m','n','r','s','t','am','em','is','es','as','os','ae','ia','ium','ius','ibus','orum','arum','a','e','i','o']}
rng=random.Random(20261223)
idx=list(range(len(allseg)));rng.shuffle(idx);cut=int(.7*len(idx));tune_idx=idx[:cut];test_idx=idx[cut:]
tune=[allseg[i] for i in tune_idx];test=[allseg[i] for i in test_idx]
sample=tune[::3]
# pattern compression for sample objective
from collections import Counter
pat_counts=Counter(tuple(s) for s in sample if s)
pats=list(pat_counts.keys());pcounts=[pat_counts[p] for p in pats];sample_n=len(sample)
unit_pats={u:[] for u in units}
for pi,p in enumerate(pats):
 for u in set(p): unit_pats[u].append(pi)
def legal_pat(mp,p): return legal(''.join(mp[u] for u in p))
def optimize(pools,rng):
 mp={u:rng.choice(pools[u]) for u in units}
 pat_legal=[legal_pat(mp,p) for p in pats]
 score=sum(c for c,l in zip(pcounts,pat_legal) if l)
 best=score
 for it in range(6000):
  u=rng.choice(units);old=mp[u];new=rng.choice(pools[u])
  if new==old: continue
  mp[u]=new;delta=0;changed=[]
  for pi in unit_pats[u]:
   nl=legal_pat(mp,pats[pi])
   if nl!=pat_legal[pi]:
    delta+=pcounts[pi] if nl else -pcounts[pi];changed.append((pi,nl))
  if score+delta>=best:
   score+=delta;best=score
   for pi,nl in changed: pat_legal[pi]=nl
  else: mp[u]=old
 return mp,best/sample_n
def rate(m,ts): return sum(1 for t in ts if t and legal(''.join(m[u] for u in t)))/len(ts) if ts else 0
pools={u:CAND[posclass[u]] for u in units}
mp,best=optimize(pools,rng)
full=rate(mp,test);tune_rate=rate(mp,tune)
# A/B on test split only
by_currier_test={}
for k in sorted(set(allcur)):
 ts=[allseg[i] for i in test_idx if allcur[i]==k]
 by_currier_test[k]={'test_words':len(ts),'legal_rate_test':rate(mp,ts)}
# re-optimization control: shuffle candidate pools among units, re-optimize from scratch each time
ctrl=[]
for k in range(200):
 pool_list=[pools[u] for u in units];rng.shuffle(pool_list)
 shuffled=dict(zip(units,pool_list))
 cmp_,_=optimize(shuffled,rng)
 ctrl.append(rate(cmp_,test))
ctrl_sorted=sorted(ctrl);p95=ctrl_sorted[int(.95*len(ctrl))]
verdict='SUCCESS' if full>=0.30 and full>=p95+0.05 else 'FAIL'
out={'run':'decisive-reopt-control','tune_words':len(tune),'test_words':len(test),'legal_rate_tune':tune_rate,'legal_rate_test':full,
 'by_currier_test':by_currier_test,'reopt_shuffles':len(ctrl),'reopt_p95':p95,'reopt_max':ctrl_sorted[-1],'reopt_mean':sum(ctrl)/len(ctrl),
 'verdict':verdict,'seed':20261223,'rerun':'python3 run-reopt.py',
 'inputs':{'52units.csv':sha(IN/'52units.csv'),'README-idea01.md':sha(IN/'README-idea01.md'),'ZL3b-n.txt':sha(ZL),'cappelli_djvu.txt':sha(CAP),
  **{p.name:sha(p) for p in sorted(IN.glob('lat_vulgate_*.txt'))},'lock-reopt.md':sha(HERE/'lock-reopt.md')}}
(HERE/'summary-reopt.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
print(json.dumps(out,indent=1,ensure_ascii=False))
