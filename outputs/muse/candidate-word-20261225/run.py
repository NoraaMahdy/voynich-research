# Candidate word test, locked before final run 2026-12-25.
# Candidate: chol (from prior f2r reading work 2026-12-22, where it had no visual counterpart).
# Hypothesis: chol is a plant-material content word (leaf/plant/herb class), not a general function word.
# Prediction: share of chol tokens in herbal(H)+pharmaceutical(P) sections exceeds
#   (a) 95th percentile of matched controls (types length 4, freq 100-500 (widened: 200-500 pool had only 3 types), excluding chol), and
#   (b) permutation null shuffling section labels over tokens (10000 shuffles, seed 20261225), p<0.01.
# Corpus: inputs/ZL3b-n.txt, paragraph lines @P0/+P0/*P0 only, markup stripped, split on [.,;=], tokens with ? dropped.
import re, collections, random, json, hashlib, pathlib
base=pathlib.Path(__file__).parent
path=base/"inputs"/"ZL3b-n.txt"
sha=hashlib.sha256(path.read_bytes()).hexdigest()
sec=None; page=None; lang=None; toks=[]
for line in path.read_text(encoding='utf-8',errors='replace').splitlines():
    m=re.match(r'<(f[\w]+)>\s+<!([^>]*)>',line)
    if m:
        page=m.group(1); mm=re.search(r'\$I=(\w)',m.group(2)); sec=mm.group(1) if mm else '?'; ml=re.search(r'\$L=(\w)',m.group(2)); lang=ml.group(1) if ml else '?'; continue
    m=re.match(r'<([\w.]+),([@+*]P0)>',line)
    if not m: continue
    rest=line[m.end():]
    rest=re.sub(r'<!.*?>','',rest); rest=re.sub(r'<[^>]*>','',rest)
    rest=re.sub(r'\[[^\]]*\]','',rest); rest=re.sub(r'\{[^}]*\}','',rest)
    words=[w for w in re.split(r'[.,;=]',rest.strip()) if w and '?' not in w]
    for i,w in enumerate(words): toks.append((w,sec,page,i,len(words),lang))
c=collections.Counter(t[0] for t in toks)
sub=[t for t in toks if t[0]=='chol']
hp=sum(1 for t in sub if t[1] in 'HP'); share=hp/len(sub)
corpus_hp=sum(1 for t in toks if t[1] in 'HP')/len(toks)
controls=[]
for w,n in c.items():
    if w!='chol' and len(w)==4 and 100<=n<=500:
        s=[t for t in toks if t[0]==w]; controls.append((w,n,sum(1 for t in s if t[1] in 'HP')/n))
controls.sort(key=lambda x:-x[2])
shares=sorted(x[2] for x in controls)
p95=shares[int(0.95*(len(shares)-1))]
rng=random.Random(20261225); secs=[t[1] for t in toks]; idx=[i for i,t in enumerate(toks) if t[0]=='chol']
ge=0
hp_idx=[i for i,s in enumerate(secs) if s in 'HP']
for _ in range(10000):
    draw=rng.sample(range(len(secs)),len(idx))
    if sum(1 for i in draw if secs[i] in 'HP')>=hp: ge+=1
prev=collections.Counter(); nxt=collections.Counter()
for i,t in enumerate(toks):
    if t[0]=='chol':
        if t[3]>0: prev[toks[i-1][0]]+=1
        if t[3]<t[4]-1: nxt[toks[i+1][0]]+=1
out={"corpus":"ZL3b-n.txt","sha256":sha,"tokens":len(toks),"types":len(c),
 "section_tokens":dict(collections.Counter(t[1] for t in toks)),
 "chol_count":len(sub),"chol_sections":dict(collections.Counter(t[1] for t in sub)),
 "chol_pages":len(set(t[2] for t in sub)),"chol_hp":hp,"chol_hp_share":share,
 "corpus_hp_share":corpus_hp,"chol_first":sum(1 for t in sub if t[3]==0),
 "chol_last":sum(1 for t in sub if t[3]==t[4]-1),
 "controls_n":len(controls),"controls_p95_hp_share":p95,
 "controls_top":controls[:5],"perm_ge":ge,"perm_p":(ge+1)/10001,
 "prev_top":prev.most_common(8),"next_top":nxt.most_common(8),
 "prev_types":len(prev),"next_types":len(nxt),
 "chol_lang":dict(collections.Counter(t[5] for t in sub)),
 "corpus_lang":dict(collections.Counter(t[5] for t in toks))}
(base/"summary.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=1))
