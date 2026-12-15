import re, collections, math, json, hashlib, sys
path=sys.argv[1]
raw=open(path,encoding='utf-8').read()
lines=[l for l in raw.split('\n') if l.strip()]
wlist=[w for l in lines for w in l.split()]
units=[c for w in wlist for c in w]
N=len(units); W=len(wlist)
alpha=collections.Counter(units)
def H(c):
    t=sum(c.values()); return -sum((v/t)*math.log2(v/t) for v in c.values())
H0=H(alpha)
def cond(order):
    joint=collections.Counter(); ctx=collections.Counter(); byctx=collections.defaultdict(collections.Counter)
    for w in wlist:
        for i in range(order,len(w)):
            c=tuple(w[i-order:i]); joint[(c,w[i])]+=1; ctx[c]+=1; byctx[c][w[i]]+=1
    tot=sum(joint.values())
    return sum((cnt/tot)*H(byctx[c]) for c,cnt in ctx.items())
H1c=cond(1); H2c=cond(2)
wt=collections.Counter(wlist); Hw0=H(wt)
ctx=collections.Counter(); byctx=collections.defaultdict(collections.Counter); tot=0
for l in lines:
    ws=l.split()
    for i in range(1,len(ws)):
        byctx[ws[i-1]][ws[i]]+=1; ctx[ws[i-1]]+=1; tot+=1
H1w=sum((cnt/tot)*H(byctx[a]) for a,cnt in ctx.items())
bi=collections.Counter()
for w in wlist:
    for i in range(len(w)-1): bi[(w[i],w[i+1])]+=1
tb=sum(bi.values())
MI1=sum((v/tb)*math.log2((v/tb)/((alpha[a]/N)*(alpha[b]/N))) for (a,b),v in bi.items())
def ic_streams(k):
    streams=[[] for _ in range(k)]
    for l in lines:
        seq=[c for w in l.split() for c in w]
        for i,c in enumerate(seq): streams[i%k].append(c)
    ics=[]
    for s in streams:
        c=collections.Counter(s); n=len(s)
        if n<2: continue
        ics.append(sum(v*(v-1) for v in c.values())/(n*(n-1)))
    return sum(ics)/len(ics)
def ic_shift(k):
    num=den=0
    for w in wlist:
        for i in range(len(w)-k):
            num += w[i]==w[i+k]; den+=1
    return num/den if den else float('nan')
out={'file':path,'sha256':hashlib.sha256(raw.encode()).hexdigest(),'bytes':len(raw.encode()),
 'lines':len(lines),'words':W,'units':N,'pairs':N-W,'alphabet_size':len(alpha),
 'H0':H0,'H1c':H1c,'H2c':H2c,'Hw0':Hw0,'H1w':H1w,'MI1':MI1,
 'types':len(wt),'hapax':sum(1 for v in wt.values() if v==1),
 'alpha':dict(alpha.most_common()),'top20_pairs':[[a,b,v] for (a,b),v in bi.most_common(20)],
 'ic_streams':{k:ic_streams(k) for k in range(1,13)},'ic_shift':{k:ic_shift(k) for k in range(1,13)}}
print(json.dumps(out,indent=1,ensure_ascii=False))
json.dump(out,open(path+'.stats.json','w'),ensure_ascii=False,indent=1)
