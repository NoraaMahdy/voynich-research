import re, collections, math, json, hashlib, sys

PATH='/downloads/z/ZL3b-n.txt'
raw=open(PATH,encoding='utf-8',errors='replace').read()
lines=raw.split('\n')
locus=re.compile(r'^<([^>]+)>\s*(.*)$')
recs=[(m.group(1),m.group(2)) for m in (locus.match(l) for l in lines) if m]
LETTERS=set('abcdefghijklmnopqrstuvwxyz')
COMPOUNDS=['cth','cph','cfh','ckh','ch','sh']
def tokenize(w):
    out=[];i=0
    while i<len(w):
        for c in COMPOUNDS:
            if w.startswith(c,i): out.append(c); i+=len(c); break
        else:
            ch=w[i]
            if ch in LETTERS: out.append(ch)
            i+=1
    return out
def clean(x):
    x=re.sub(r'<%>|<\$>','',x)
    x=re.sub(r'<![^>]*>','',x)
    x=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',x)
    x=re.sub(r'\{[^}]*\}','',x)
    return x

loci=[]
for t,x in recs:
    if '.' not in t: continue
    tag,rest=t.split(',',1)
    st=rest.split(',')[0]
    if st not in ('@P0','+P0'): continue
    c=clean(x)
    ws=[tokenize(w) for w in re.split(r'[.,]',c)]
    ws=[w for w in ws if w]
    if len(ws)<4: continue
    loci.append((tag,ws))
print("loci kept",len(loci))
units=[u for tag,ws in loci for w in ws for u in w]
words=[[u for w in ws for u in w] for tag,ws in loci]  # not used
wlist=[w for tag,ws in loci for w in ws]
N=len(units); W=len(wlist)
pairs=sum(len(w)-1 for w in wlist)
alpha=collections.Counter(units)
print("N units",N,"W words",W,"pairs",pairs,"|A|",len(alpha))

def H(counter):
    tot=sum(counter.values()); return -sum((v/tot)*math.log2(v/tot) for v in counter.values())
H0=H(alpha)

# conditional entropies over unit stream: treat each word separately (reset at boundaries) or concatenated per line
def cond_entropy(order, reset_at_word=True, per_line=True):
    joint=collections.Counter(); ctx=collections.Counter()
    for tag,ws in loci:
        seqs = ws if reset_at_word else [[u for w in ws for u in w]]
        for s in seqs:
            for i in range(order,len(s)):
                c=tuple(s[i-order:i]); joint[(c,s[i])]+=1; ctx[c]+=1
    tot=sum(joint.values())
    # H(X_t | ctx) = sum_c p(c) H(X|ctx=c)
    h=0.0
    byctx=collections.defaultdict(collections.Counter)
    for (c,x),v in joint.items(): byctx[c][x]=v
    for c,cnt in ctx.items():
        h += (cnt/tot)*H(byctx[c])
    return h
H1c_word = cond_entropy(1,True,True)
H2c_word = cond_entropy(2,True,True)
H1c_line = cond_entropy(1,False,True)
H2c_line = cond_entropy(2,False,True)

# word level
wt=collections.Counter(tuple(w) for w in wlist)
Hw0=H(wt)
# conditional word entropy
ctx=collections.Counter(); byctx=collections.defaultdict(collections.Counter); tot=0
for tag,ws in loci:
    for i in range(1,len(ws)):
        a=tuple(ws[i-1]); b=tuple(ws[i]); byctx[a][b]+=1; ctx[a]+=1; tot+=1
H1w=sum((cnt/tot)*H(byctx[a]) for a,cnt in ctx.items())

# bigrams within words
bi=collections.Counter()
for w in wlist:
    for i in range(len(w)-1): bi[(w[i],w[i+1])]+=1
MI1=0.0
totbi=sum(bi.values())
for (a,b),v in bi.items():
    pab=v/totbi; pa=alpha[a]/N; pb=alpha[b]/N
    MI1 += pab*math.log2(pab/(pa*pb))

types=len(wt); hapax=sum(1 for v in wt.values() if v==1)

# Index of coincidence
def ic_period(k, mode='streams'):
    # streams: split unit stream (per line, words concatenated) into k interleaved streams
    streams=[[] for _ in range(k)]
    for tag,ws in loci:
        seq=[u for w in ws for u in w]
        for i,u in enumerate(seq): streams[i%k].append(u)
    ics=[]
    for s in streams:
        c=collections.Counter(s); n=len(s)
        if n<2: continue
        ics.append(sum(v*(v-1) for v in c.values())/(n*(n-1)))
    return sum(ics)/len(ics)
def ic_shift(k):
    # pairs of units k apart within the same word
    num=den=0
    for w in wlist:
        for i in range(len(w)-k):
            num += 1 if w[i]==w[i+k] else 0
            den += 1
    return num/den if den else float('nan')

out={'file':PATH,'sha256':hashlib.sha256(raw.encode()).hexdigest(),'bytes':len(raw.encode()),
 'loci':len(loci),'units':N,'words':W,'pairs':pairs,'alphabet_size':len(alpha),
 'H0':H0,'H1c_word':H1c_word,'H2c_word':H2c_word,'H1c_line':H1c_line,'H2c_line':H2c_line,
 'Hw0':Hw0,'H1w':H1w,'MI1':MI1,'types':types,'hapax':hapax,
 'alpha':dict(alpha.most_common()),
 'top20_pairs':[[a,b,v] for (a,b),v in bi.most_common(20)],
 'ic_streams':{k:ic_period(k) for k in range(1,13)},
 'ic_shift':{k:ic_shift(k) for k in range(1,13)}}
print(json.dumps({k:v for k,v in out.items() if k not in ('alpha','top20_pairs','ic_streams','ic_shift')},indent=1))
print("alpha:",dict(alpha.most_common()))
print("top20:",bi.most_common(20))
print("IC streams:",{k:round(v,5) for k,v in out['ic_streams'].items()})
print("IC shift:",{k:round(v,5) for k,v in out['ic_shift'].items()})
json.dump(out,open('/downloads/z/zl3b_stats.json','w'),ensure_ascii=False,indent=1)
