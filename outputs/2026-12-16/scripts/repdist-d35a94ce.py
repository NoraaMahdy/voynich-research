import collections,random,statistics,json
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
N=20000
def gaps(T):
    pos=collections.defaultdict(list)
    for i,t in enumerate(T): pos[t].append(i)
    g=[]
    for ps in pos.values():
        for a,b in zip(ps,ps[1:]): g.append(b-a)
    return g
def summ(T):
    g=gaps(T)
    if not g: return None
    return {'reps':len(g),'median':statistics.median(g),'le3':round(100.0*sum(1 for x in g if x<=3)/len(g),2),
            'le10':round(100.0*sum(1 for x in g if x<=10)/len(g),2),'g1':round(100.0*sum(1 for x in g if x==1)/len(g),2),
            'g2':round(100.0*sum(1 for x in g if x==2)/len(g),2)}
def expected(T,reps=20):
    r=random.Random(8); acc=[]
    for _ in range(reps):
        S=T[:]; r.shuffle(S); acc.append(summ(S))
    return {k:statistics.mean(x[k] for x in acc) for k in acc[0]}
ms=ns['ms_tokens'][:N]
def is_greek(t): return all(0x370<=ord(c)<=0x3ff or 0x1f00<=ord(c)<=0x1fff for c in t)
L={'manuscript':ms,
   'italian':ns['IT'],
   'latin':[w for w in ns['lang_words']('/downloads/corpus_latin-7b411e2f.txt')],
   'german':ns['lang_words']('/downloads/corpus_german-b35734d1.txt')[:N],
   'hebrew':ns['lang_words']('/downloads/corpus_hebrew-66681f3b.txt')[:N]}
r2=random.Random(3); scr=[]
for t in ms:
    L2=list(t); r2.shuffle(L2); scr.append(''.join(L2))
L['ms_scrambled']=scr
print('%-14s %6s %7s %7s %6s %6s %6s | expected(perm): %s'%('corpus','reps','median','<=3%','<=10%','g1%','g2%','median/<=3/g1'),flush=True)
out={}
for k,T in L.items():
    s=summ(T); e=expected(T)
    print('%-14s %6d %7.1f %7.2f %7.2f %6.2f %6.2f | %.1f / %.2f / %.2f'%(k,s['reps'],s['median'],s['le3'],s['le10'],s['g1'],s['g2'],e['median'],e['le3'],e['g1']),flush=True)
    out[k]={'obs':s,'exp':{kk:round(v,3) for kk,v in e.items()}}
json.dump(out,open('/downloads/gen/repdist.json','w'),indent=1)
