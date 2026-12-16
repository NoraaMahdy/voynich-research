# -*- coding: utf-8 -*-
import json,math,random,collections,statistics,re
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
fp=ns['fp']; ms=ns['ms_tokens']
def build_model(tokens):
    from_start=collections.defaultdict(collections.Counter); from_end=collections.defaultdict(collections.Counter)
    lens=[]
    for t in tokens:
        L=len(t); lens.append(L)
        for i,c in enumerate(t,1):
            from_start[(i,L)][c]+=1
            from_end[(L-i+1,L)][c]+=1
    def prep(d):
        return {k:(list(v),list(v.values())) for k,v in d.items()}
    return prep(from_start),prep(from_end),lens
def gen(model,n,rnd):
    fs,fe,lens=model; out=[]
    for _ in range(n):
        L=lens[rnd.randrange(len(lens))]
        s=[]
        for i in range(1,L+1):
            if i<=L/2:
                key=(i,L); d=fs.get(key)
            else:
                key=(L-i+1,L); d=fe.get(key)
            if not d: s.append(rnd.choice(list(fs[(1,L)][0]))); continue
            s.append(rnd.choices(d[0],weights=d[1],k=1)[0])
        out.append(''.join(s))
    return out
def commit(T):
    end=collections.Counter(); tot=collections.Counter()
    for t in T:
        L=len(t)
        for k in range(1,min(4,L-1)+1): end[t[-k:]]+=1
        for i in range(L):
            for k in range(1,min(4,L-i)+1): tot[t[i:i+k]]+=1
    SUF={s for s in end if end[s]>=5 and end[s]/tot[s]>=0.95}
    cells=collections.defaultdict(set)
    for t in T:
        if len(t) not in (5,6): continue
        for k in range(min(4,len(t)-2),0,-1):
            if t[-k:] in SUF: cells[t[:-k]].add(t[-k:]); break
    per=[len(v) for v in cells.values()]
    if not per: return 0.0,0.0,0
    return 100.0*sum(1 for x in per if x==1)/len(per), round(sum(per)/len(per),2), len(per)
TGT=fp(ms); c=commit(ms)
print('TARGET      d5=%.1f d6=%.1f single=%.1f%% mean_suf=%.2f stems=%d'%(TGT['d5'],TGT['d6'],c[0],c[1],c[2]),flush=True)
pl=open('/downloads/pliny_norm-983994dd.txt',encoding='utf-8',errors='replace').read().lower()
pl=pl.replace('w','uu').replace('j','i').replace('k','c'); pl=re.sub(r"[^a-z ]"," ",pl)
BASES={'manuscript':ms,'latin':pl.split()[:20000],'italian':ns['IT']}
out={}
for name,toks in BASES.items():
    m=build_model(toks)
    reps=[]
    for r in range(3):
        T=gen(m,20000,random.Random(100+r))
        f=fp(T); cc=commit(T)
        reps.append((f,cc))
    f={k:statistics.mean(x[0][k] for x in reps) for k in reps[0][0]}
    cc=(statistics.mean(x[1][0] for x in reps),statistics.mean(x[1][1] for x in reps),statistics.mean(x[1][2] for x in reps))
    print('%-11s d5=%.1f d6=%.1f single=%.1f%% mean_suf=%.2f stems=%.0f | len=%.2f s46=%.3f ttr=%.3f zipf=%.3f H=%.3f brep=%.4f beta=%.3f'
          %(name,f['d5'],f['d6'],cc[0],cc[1],cc[2],f['len'],f['s46'],f['ttr'],f['zipf'],f['H'],f['brep'],f['beta']),flush=True)
    out[name]={'fp':f,'commit':cc}
out['target']={'fp':TGT,'commit':c}
json.dump(out,open('/downloads/gen/posgen.json','w'),indent=1)
