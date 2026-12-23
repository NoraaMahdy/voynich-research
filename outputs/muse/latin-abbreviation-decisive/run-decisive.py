#!/usr/bin/env python3
import re,random,json,hashlib,collections,csv,pathlib
HERE=pathlib.Path(__file__).parent; IN=pathlib.Path.home()/'workspace/research_notes/latin-abbreviation-run2-20261223/inputs'
ZL=pathlib.Path.home()/'workspace/voynich/test13/ZL3b-n.txt'
CAP=pathlib.Path.home()/'workspace/research_notes/latin-abbreviation-20261223/cappelli_djvu.txt'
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
vocab=set()
for p in sorted(IN.glob('lat_vulgate_*.txt')):
 vocab|=set(re.findall(r'[a-z]{3,}',p.read_text(errors='ignore').lower()))
def legal(s): return len(s)>=3 and s in vocab
CAND={'prefix':['con','com','per','pro','prae','sub','super','in','ex','de','ad','a','e'],
 'root':['c','d','f','l','p','q','r','s','t','ch','cl','cr','st','sp','tr','pr','gr','a','e','i','o','u','er','ar','or','ur','en','in','on','an'],
 'medial':['a','e','i','o','u','m','n','r','s','t','c','l','p','er','ar','or','ur','en','in','on','an','um','em'],
 'final':['us','um','ur','tur','nt','m','n','r','s','t','am','em','is','es','as','os','ae','ia','ium','ius','ibus','orum','arum','a','e','i','o']}
rng=random.Random(20261223)
idx=list(range(len(allseg)));rng.shuffle(idx);cut=int(.7*len(idx));tune=[allseg[i] for i in idx[:cut]];test=[allseg[i] for i in idx[cut:]]
mp={u:rng.choice(CAND[posclass[u]]) for u in units}
sample=tune[::3];test_sample=test[::3]
def rate(m,ts): return sum(1 for t in ts if t and legal(''.join(m[u] for u in t)))/len(ts) if ts else 0
best=rate(mp,sample)
for it in range(6000):
 u=rng.choice(units);old=mp[u];mp[u]=rng.choice(CAND[posclass[u]]);s=rate(mp,sample)
 if s>=best: best=s
 else: mp[u]=old
full=rate(mp,test);tune_rate=rate(mp,tune)
vals=list(mp.values());ctrl=[]
for k in range(1000):
 rng.shuffle(vals);ctrl.append(rate(dict(zip(units,vals)),test_sample))
ctrl.sort();p95=ctrl[int(.95*1000)]
design_fail=p95>0.90
verdict='DESIGN-FAIL' if design_fail else ('SUCCESS' if full>=0.30 and full>=p95+0.05 else 'FAIL')
out={'run':'decisive','final':True,'tune_words':len(tune),'test_words':len(test),'legal_rate_tune':tune_rate,'legal_rate_test':full,'words':len(allw),'segmentable':sum(1 for s in allseg if s),'coverage_segmentable':sum(1 for s in allseg if s)/len(allseg),
 'vocab_size':len(vocab),'legal_rate_full':full,'legal_rate_sample':best,'shuffle_p95':p95,'shuffle_max':ctrl[-1],'shuffle_mean':sum(ctrl)/len(ctrl),
 'design_saturated':design_fail,'verdict':verdict,
 'by_currier':{k:{'words':len(v),'legal_rate':rate(mp,segs[k]),'coverage':sum(1 for s in segs[k] if s)/len(v)} for k,v in pages.items()},
 'inputs':{'52units.csv':sha(IN/'52units.csv'),'README-idea01.md':sha(IN/'README-idea01.md'),'ZL3b-n.txt':sha(ZL),'cappelli_djvu.txt':sha(CAP),
  **{p.name:sha(p) for p in sorted(IN.glob('lat_vulgate_*.txt'))},'lock-decisive.md':sha(HERE/'lock-decisive.md')},
 'main_commit':'924b2d1147ca3b79d946ae985058c2cfa456ba5b','seed':20261223,'rerun':'python3 run-decisive.py'}
(HERE/'summary.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
with open(HERE/'map.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['unit','position_class','expansion'])
 for u in units: w.writerow([u,posclass[u],mp[u]])
print(json.dumps(out,indent=1,ensure_ascii=False))
