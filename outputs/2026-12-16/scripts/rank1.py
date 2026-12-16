import csv,collections,re,random,statistics
LIG=("cth","ckh","cph","cfh","ch","sh")
def su(w):
    out=[];i=0
    while i<len(w):
        for g in LIG:
            if w.startswith(g,i): out.append(g);i+=len(g);break
        else: out.append(w[i]);i+=1
    return out
TAB={'unigram':{},'prefix':{},'suffix':{}}
for r in csv.DictReader(open('/downloads/naibbe_tables_greshko2025-f3504ab9.csv',encoding='utf-8-sig')):
    st,tb,le=r['code'].split('_'); TAB[st].setdefault(tb,{})[le]=r['glyphs']
P={g:(tb,le) for tb,d in TAB['prefix'].items() for le,g in d.items()}
S={g:(tb,le) for tb,d in TAB['suffix'].items() for le,g in d.items()}
AL=set(TAB['unigram']['alpha'])
def load_zl(path):
    words=[]
    for line in open(path,encoding='utf-8',errors='replace'):
        m=re.match(r"^<([^>]+)>\s*(.*)$",line)
        if not m: continue
        tag,body=m.groups()
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
        b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body); b=re.sub(r"\{[^}]*\}","",b)
        b=re.sub(r"<[^>]*>","",b); b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b)
        b=re.sub(r"[.,\-]"," ",b); b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
        words+=b.split()
    return words
pl=open('/downloads/pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
pl=pl.replace('w','uu').replace('j','i').replace('k','c'); pl=''.join(c for c in pl if c in AL)
rng=random.Random(61); units=[]; i=0
while i<len(pl):
    if i==len(pl)-1 or rng.random()<17/36: units.append(pl[i]); i+=1
    else: units.append(pl[i:i+2]); i+=2
f1=collections.Counter(u[0] for u in units); f2=collections.Counter(u[-1] for u in units)
L1=[c for c,_ in f1.most_common()]; L2=[c for c,_ in f2.most_common()]
pairs=set(zip(units,units[1:]))
words=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
splits=[]
for w in words:
    tok=''.join(su(w)); c=[(tok[:i],tok[i:]) for i in range(1,len(tok)) if tok[:i] in P and tok[i:] in S]
    splits.append(c)
pc=collections.Counter(); sc=collections.Counter()
for c in splits:
    if c: pc[c[0][0]]+=1; sc[c[0][1]]+=1
def rank_assign(cnt, letters, src, shuf=False):
    by=collections.defaultdict(list)
    for g,n in cnt.items(): by[src[g][0]].append((n,g))
    m={}
    for tb,lst in by.items():
        lst.sort(reverse=True); ls=letters[:len(lst)]
        if shuf: ls=ls[:]; random.shuffle(ls)
        for (n,g),le in zip(lst,ls): m[g]=le
    return m
def decode(mp,ms):
    seq=[]
    for c in splits:
        if len(c)!=1: seq.append(None); continue
        p,s=c[0]
        seq.append(mp[p]+ms[s] if (p in mp and s in ms) else None)
    return seq
def attested(seq):
    n=h=0
    for a,b in zip(seq,seq[1:]):
        if a and b: n+=1; h+=(a,b) in pairs
    return h/max(1,n), n
mp=rank_assign(pc,L1,P); ms=rank_assign(sc,L2,S)
r,n=attested(decode(mp,ms))
print(f"frequency-rank mapping: attested {r*100:.1f}% over {n} pairs")
vals=[attested(decode(rank_assign(pc,L1,P,True),rank_assign(sc,L2,S,True)))[0] for _ in range(10)]
print(f"shuffled controls: mean {statistics.mean(vals)*100:.1f}% max {max(vals)*100:.1f}%")
