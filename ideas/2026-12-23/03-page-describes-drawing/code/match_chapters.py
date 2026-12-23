import json, re, math, collections

def norm(t):
    t=t.lower().replace('j','i').replace('v','u')
    return re.sub(r'[^a-z]','',t)

ch=json.load(open('cml4_running.json'))
docs={k:collections.Counter(norm(w) for w in re.findall(r"[A-Za-z]+", v['text'])) for k,v in ch.items()}
docs={k:{w:c for w,c in d.items() if len(w)>2} for k,d in docs.items()}
N=len(docs)
df=collections.Counter()
for d in docs.values():
    for w in d: df[w]+=1
idf={w:math.log((N+1)/(c+1))+1 for w,c in df.items()}
def vec(counter):
    v={w:(1+math.log(c))*idf[w] for w,c in counter.items() if w in idf}
    n=math.sqrt(sum(x*x for x in v.values())) or 1.0
    return {w:x/n for w,x in v.items()}
D={k:vec(c) for k,c in docs.items()}
def page_vec(path):
    txt=open(path,encoding='utf-8',errors='replace').read()
    toks=[norm(w) for w in re.findall(r"[A-Za-z]+",txt)]
    return vec(collections.Counter(t for t in toks if len(t)>2))
def best(pagefile, topn=3):
    pv=page_vec(pagefile); scores=[]
    for k,d in D.items():
        s=sum(dv*pv[w] for w,dv in d.items() if w in pv)
        scores.append((s,k))
    scores.sort(reverse=True); return scores[:topn]
if __name__=='__main__':
    ANCH={0:['PEONIA'],7:['MARRVBIVM'],10:['CALLITRICVM'],14:['NARCISSVS'],22:['GLADIOLVM'],
          23:['PASTINACA SILVATICA'],25:['SPARAGVS AGRESTIS'],26:['RVBVS'],28:['RVTA SILVATICA'],
          30:['ABSINTIVM'],36:['VENERIA'],37:['PRIAPISCVS'],42:['ARGIMONIA'],
          46:['CARDVS SILVATICVS'],39:['APOLLINARIS','CAMEMELON'],48:['ANETVM','ORIGANVS']}
    hit=0
    for c,want in sorted(ANCH.items()):
        b=best(f'bodl/ocr2/{c:03d}.txt'); top=b[0][1]; ok=top in want; hit+=ok
        print(f"{c:3d} want={want} got={top} ({b[0][0]:.3f}) {'OK' if ok else 'X'} next={[(k,round(s,3)) for s,k in b[1:3]]}")
    print(f"anchors {hit}/{len(ANCH)}")
