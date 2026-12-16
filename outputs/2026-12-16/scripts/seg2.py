import csv,collections,re,random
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
AL=set('abcdefghijklmnopqrstuvwxyz')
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
words=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
letters=[]
for w in words:
    tok=''.join(su(w)); c=[(tok[:i],tok[i:]) for i in range(1,len(tok)) if tok[:i] in P and tok[i:] in S]
    if len(c)==1:
        p,s=c[0]; letters.append(P[p][1]+S[s][1])
    else: letters.append(' ')
stream=''.join(letters)
stream=''.join(ch for ch in stream if ch in AL)
# lexicon as in seg1
txt=open('/downloads/pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
txt=txt.replace('w','uu').replace('j','i').replace('k','c'); txt=''.join(c for c in txt if c in AL or c==' ')
cut=int(len(txt)*0.8); lex=collections.Counter(w for w in txt[:cut].split() if len(w)>=2)
LAM=0.5; maxlen=12
bylen=collections.defaultdict(set)
for w in lex:
    if len(w)<=maxlen: bylen[len(w)].add(w)
def cov(s):
    n=len(s); best=[0.0]*(n+1)
    for i in range(1,n+1):
        b=best[i-1]
        for L in range(2,min(maxlen,i)+1):
            if s[i-L:i] in bylen[L]:
                sc=best[i-L]+L-LAM
                if sc>b: b=sc
        best[i]=b
    return best[n]/n
print("ZL3b decoded letter stream:",len(stream),"letters")
print(f"coverage with Latin lexicon: {cov(stream)*100:.1f}%")
rng=random.Random(5); sh=list(stream); rng.shuffle(sh)
print(f"shuffled control: {cov(''.join(sh))*100:.1f}%")
print("reference: real held-out Latin 64.6% | shuffled 22.3% | random 11.3%")
