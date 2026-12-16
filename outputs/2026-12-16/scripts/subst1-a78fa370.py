import csv,collections,sys,random,math,re
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl
TAB={'unigram':{},'prefix':{},'suffix':{}}
for r in csv.DictReader(open('naibbe_tables_greshko2025-f3504ab9.csv',encoding='utf-8-sig')):
    st,tb,le=r['code'].split('_'); TAB[st].setdefault(tb,{})[le]=r['glyphs']
pre={};suf={};uni={}
for tb,d in TAB['prefix'].items():
    for le,g in d.items(): pre.setdefault(g,set()).add(le)
for tb,d in TAB['suffix'].items():
    for le,g in d.items(): suf.setdefault(g,set()).add(le)
for tb,d in TAB['unigram'].items():
    for le,g in d.items(): uni.setdefault(g,set()).add(le)
def cands(tok):
    c=set()
    if tok in uni: c|=uni[tok]
    for i in range(1,len(tok)):
        L,R=tok[:i],tok[i:]
        if L in pre and R in suf:
            for a in pre[L]:
                for b in suf[R]: c.add(a+b)
    return c
# Pliny unit model
pl=open('pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
pl=pl.replace('w','uu').replace('j','i').replace('k','c')
AL=set(TAB['unigram']['alpha']); pl=''.join(c for c in pl if c in AL)
rng=random.Random(61); pu=[]; i=0
while i<len(pl):
    if i==len(pl)-1 or rng.random()<17/36: pu.append(pl[i]); i+=1
    else: pu.append(pl[i:i+2]); i+=2
bc=collections.Counter(zip(pu,pu[1:])); uc=collections.Counter(pu)
V=sorted(uc); 
def lp(a,b):  # log P(b|a)
    return math.log((bc[(a,b)]+0.1)/(uc[a]+0.1*len(V)))
# cipher stream: lines of unambiguous units
lines=[]
for line in open('ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace'):
    m=re.match(r"^<([^>]+)>\s*(.*)$",line)
    if not m: continue
    tag,body=m.groups()
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body); b=re.sub(r"\{[^}]*\}","",b)
    b=re.sub(r"<[^>]*>","",b); b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b)
    b=re.sub(r"[.,\-]"," ",b); b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    seq=[]
    for w in b.split():
        c=cands(''.join(su(w)))
        if len(c)==1: seq.append(next(iter(c)))
    if seq: lines.append(seq)
csym=collections.Counter(x for l in lines for x in l)
print("cipher symbols",len(csym),"tokens",sum(csym.values()),"lines",len(lines))
S=list(csym); idx={s:i for i,s in enumerate(S)}
# bigram counts in cipher
cb=collections.Counter()
for l in lines:
    for a,b in zip(l,l[1:]): cb[(a,b)]+=1
# hill climb mapping cipher->pliny unit
pool=V[:]  
rng2=random.Random(5)
mp={s:pool[i%len(pool)] for i,s in enumerate(S)}
rng2.shuffle(S)
mp={s:pool[i%len(pool)] for i,s in enumerate(S)}
def score():
    t=0.0
    for (a,b),n in cb.items(): t+=n*lp(mp[a],mp[b])
    return t
cur=score(); best=cur; bestmp=dict(mp)
T=0.6
for it in range(60000):
    a,b=rng2.sample(S,2)
    if mp[a]==mp[b]: continue
    old=0.0; new=0.0
    for (x,y),n in cb.items():
        if x in (a,b) or y in (a,b):
            old+=n*lp(mp[x],mp[y])
    mp[a],mp[b]=mp[b],mp[a]
    for (x,y),n in cb.items():
        if x in (a,b) or y in (a,b):
            new+=n*lp(mp[x],mp[y])
    d=new-old
    if d>=0 or rng2.random()<math.exp(d/max(T,1e-9)):
        cur=cur+d
        if cur>best: best=cur; bestmp=dict(mp)
    else:
        mp[a],mp[b]=mp[b],mp[a]
    T*=0.99995
att=sum(n for (a,b),n in cb.items() if bc.get((bestmp[a],bestmp[b]),0)>0)/sum(cb.values())
print(f"attested bigrams after substitution solve: {att*100:.1f}%  (identity 25.5% | latin ceiling 66.6% | chance ~7.3%)")
seq=[bestmp[x] for x in lines[0][:80]]
print(' '.join(seq))
