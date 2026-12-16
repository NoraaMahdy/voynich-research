# -*- coding: utf-8 -*-
import re, math, random, collections, json
src=open('/downloads/gen/hands.py').read().split("if __name__")[0]
ns={}; exec(src,ns)
rows=ns['parse']()
# full token stream with hand
stream=[]
for r in rows:
    for t in r['tokens']:
        stream.append((t,r['hand']))
print('manuscript tokens',len(stream),'types',len({t for t,_ in stream}))
MAP={'edy':'edy','eey':'edy','y':'y','dy':'dy','hey':'hey'}
def fam_end(tok):
    for k in range(min(4,len(tok)-2),0,-1):
        if tok[-k:] in ns['FAM']: return tok[-k:]
    return None
norm=[]; changed=0
for t,h in stream:
    if h=='1':
        e=fam_end(t)
        if e and e in MAP and MAP[e]!=e:
            norm.append(t[:-len(e)]+MAP[e]); changed+=1; continue
    norm.append(t)
print('normalisation A->B applied to hand 1 only; tokens changed',changed)
pl=open('/downloads/pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
pl=pl.replace('w','uu').replace('j','i').replace('k','c'); pl=re.sub(r"[^a-z ]"," ",pl)
pliny=pl.split()
alpha=sorted({c for t in pliny for c in t})
rnd=random.Random(11); perm=alpha[:]; rnd.shuffle(perm)
enc=dict(zip(alpha,perm))
cipher=[''.join(enc[c] for c in t) for t in pliny]
print('pliny tokens',len(pliny),'types',len(set(pliny)),'| cipher types',len(set(cipher)),'alphabet',len(alpha))
# order-1 markov from manuscript
raw=[t for t,_ in stream]
CH=collections.Counter(''.join(raw)); CHARS=list(CH); CW=[CH[c] for c in CHARS]
TR=collections.defaultdict(collections.Counter)
for t in raw:
    for a,b in zip(t,t[1:]): TR[a][b]+=1
TRN={a:(list(c),list(c.values())) for a,c in TR.items()}
LENS=[len(t) for t in raw]
def gen_markov(n):
    out=[]
    for _ in range(n):
        L=LENS[rnd.randrange(len(LENS))]
        s=[rnd.choices(CHARS,weights=CW,k=1)[0]]
        for _ in range(L-1):
            c=TRN.get(s[-1])
            s.append(rnd.choices(c[0],weights=c[1],k=1)[0] if c else rnd.choices(CHARS,weights=CW,k=1)[0])
        out.append(''.join(s))
    return out
mk=gen_markov(20000)
sh=raw[:]; rnd.shuffle(sh)
corpora={'manuscript_norm':norm,'manuscript_raw':raw,'pliny':pliny,'pliny_cipher':cipher,'markov1':mk,'manuscript_shuffled':sh}
CP=[1000,2000,5000,10000,20000]
def curve(toks):
    seen=set(); out={}
    for i,t in enumerate(toks,1):
        seen.add(t)
        if i in CP: out[i]=len(seen)
    return out
def fit(toks,lo=200,hi=20000,step=200):
    seen=set(); xs=[]; ys=[]
    for i,t in enumerate(toks,1):
        seen.add(t)
        if i%step==0 and lo<=i<=hi:
            xs.append(math.log(i)); ys.append(math.log(len(seen)))
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys)); sxx=sum((x-mx)**2 for x in xs)
    b=sxy/sxx; a=my-b*mx
    ss=sum((y-(a+b*x))**2 for x,y in zip(xs,ys)); st=sum((y-my)**2 for y in ys)
    return b, math.exp(a), 1-ss/st
print('\n%-20s %6s %6s %6s %6s %6s %6s %8s %6s %s'%('corpus','tokens','T1k','T2k','T5k','T10k','T20k','beta','K','R2'))
res={}
for name,toks in corpora.items():
    c=curve(toks); hi=min(20000,(len(toks)//200)*200)
    b,K,r2=fit(toks,200,hi,200)
    row=[c.get(k,'-') for k in CP]
    print('%-20s %6d %6s %6s %6s %6s %6s %8.3f %6.2f %.4f'%(name,len(toks),row[0],row[1],row[2],row[3],row[4],b,K,r2))
    res[name]={'tokens':len(toks),'curve':c,'beta':round(b,3),'K':round(K,2),'r2':round(r2,4),
               'types_total':len(set(toks)),'ttr_at_max':round(len(set(toks))/len(toks),4)}
# local slope 10k->20k
def slope(toks,a,b):
    seen=set(); A=B=None
    for i,t in enumerate(toks,1):
        seen.add(t)
        if i==a: A=len(seen)
        if i==b: B=len(seen)
        if A and B: break
    return round(math.log(B/A)/math.log(b/a),3) if A and B else None
print('\nlocal slope 10k->20k:',{k:slope(v,10000,20000) for k,v in corpora.items() if len(v)>=20000})
print('local slope 2k->10k:',{k:slope(v,2000,10000) for k,v in corpora.items() if len(v)>=10000})
json.dump(res,open('/downloads/gen/heaps.json','w'),indent=1)
