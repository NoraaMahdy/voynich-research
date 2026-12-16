import re,collections,random,sys
AL=set('abcdefghijklmnopqrstuvwxyz')
def norm(t):
    t=t.lower().replace('w','uu').replace('j','i').replace('k','c')
    return ''.join(c for c in t if c in AL or c==' ')
txt=open('/downloads/pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
txt=txt.replace('w','uu').replace('j','i').replace('k','c')
txt=''.join(c for c in txt if c in AL or c==' ')
cut=int(len(txt)*0.8)
train,test=txt[:cut],txt[cut:]
lex=collections.Counter(w for w in train.split() if len(w)>=2)
print("lexicon size",len(lex),"test chars",len(''.join(test.split())))
LAM=0.5
def segment(s,lex,maxlen=12):
    n=len(s); best=[0.0]*(n+1); 
    bylen=collections.defaultdict(set)
    for w in lex:
        if len(w)<=maxlen: bylen[len(w)].add(w)
    for i in range(1,n+1):
        b=best[i-1]  # skip char
        for L in range(2,min(maxlen,i)+1):
            w=s[i-L:i]
            if w in bylen[L]:
                sc=best[i-L]+L-LAM
                if sc>b: b=sc
        best[i]=b
    return best[n]
def coverage(s,lex):
    tot=len(s); return segment(s,lex)/tot if tot else 0
testc=''.join(test.split())
print(f"held-out Latin (same source): coverage {coverage(testc,lex)*100:.1f}%")
# shuffled control
rng=random.Random(3); sh=list(testc); rng.shuffle(sh)
print(f"shuffled letters control: {coverage(''.join(sh),lex)*100:.1f}%")
# random-letter control
print(f"random letters control: {coverage(''.join(rng.choice('abcdefghilmnopqrstu') for _ in range(20000)),lex)*100:.1f}%")
