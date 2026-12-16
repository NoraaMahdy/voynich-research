import collections,random,math,json,statistics,re
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
N=20000
def bpe(tokens,maxm=150):
    seqs=[[c for c in t] for t in tokens]
    for it in range(maxm):
        pc=collections.Counter()
        for s in seqs:
            for i in range(len(s)-1): pc[(s[i],s[i+1])]+=1
        best=None; bg=0
        for (a,b),cnt in pc.items():
            L=len(a)+len(b); g=cnt*(L-1)-L
            if g>bg: bg=g; best=(a,b)
        if not best: break
        a,b=best
        for s in seqs:
            i=0
            while i<len(s)-1:
                if s[i]==a and s[i+1]==b: s[i:i+2]=[a+b]
                else: i+=1
    return seqs
def prep(tokens):
    seqs=bpe(tokens)
    ch=collections.Counter(c for s in seqs for c in s)
    wc=collections.Counter(tokens)
    lines=[]
    return seqs,list(ch),[ch[c] for c in ch],wc,[len(t) for t in tokens]
def gen(tokens,V,q,p,k,rnd):
    seqs,CH,CHP,WC,lens=prep(tokens)
    words=[w for w,_ in WC.most_common(V)]; wp=[WC[w] for w in words]
    out=[]; line=[]
    nlines=0; i=0
    LINES=[len(r) for r in []]
    import re as _re
    while len(out)<N:
        line=[]
        for _ in range(20):
            if len(line)>=k and rnd.random()<p: w=line[-k]
            elif rnd.random()<q: w=rnd.choices(words,weights=wp,k=1)[0]
            else:
                L=lens[rnd.randrange(len(lens))]; s=''
                while len(s)<L: s+=rnd.choices(CH,weights=CHP,k=1)[0]
                w=s[:L]
            line.append(w); out.append(w)
            if len(out)>=N: break
    return out[:N]
def tune_stats(T):
    S=T[:10000]; c=collections.Counter(S); n=len(S)
    H=-sum((v/n)*math.log2(v/n) for v in c.values())
    return len(c)/n,H
ms=ns['ms_tokens'][:N]
TTR0,H0=0.321,9.856
best=None
print('grid (V,q,p) -> TTR/H  target 0.321/9.856',flush=True)
for V in (500,1500,3000):
    for q in (0.5,0.7,0.85,0.95):
        for p in (0.0,0.1,0.25):
            T=gen(ms,V,q,p,2,random.Random(5))
            t,h=tune_stats(T); sc=abs(t-TTR0)/0.05+abs(h-H0)/0.5
            if best is None or sc<best[0]: best=(sc,V,q,p,t,h)
print('best: V=%d q=%.2f p=%.2f -> TTR %.3f H %.3f'%(best[1],best[2],best[3],best[4],best[5]),flush=True)
V,q,p=best[1],best[2],best[3]
T=gen(ms,V,q,p,2,random.Random(77))
fr=ns['fp'](ms); fg=ns['fp'](T)
fg['d5']=ns['decomp'](T,5)[0]; fg['d6']=ns['decomp'](T,6)[0]
fr['d5']=ns['decomp'](ms,5)[0]; fr['d6']=ns['decomp'](ms,6)[0]
print('\n%-6s %8s %8s'%('','real','gen'),flush=True)
for x in ('len','s46','ttr','zipf','H','brep','beta','d5','d6'): print('%-6s %8.3f %8.3f'%(x,fr[x],fg[x]),flush=True)
it=ns['IT']
T2=gen(it,V,q,p,2,random.Random(77))
fi=ns['fp'](it); fg2=ns['fp'](T2)
fi['d5']=ns['decomp'](it,5)[0]; fi['d6']=ns['decomp'](it,6)[0]
fg2['d5']=ns['decomp'](T2,5)[0]; fg2['d6']=ns['decomp'](T2,6)[0]
print('\nITALIAN with same settings:',flush=True)
for x in ('len','s46','ttr','zipf','H','brep','beta','d5','d6'): print('%-6s %8.3f %8.3f'%(x,fi[x],fg2[x]),flush=True)
json.dump({'V':V,'q':q,'p':p,'real':fr,'gen':fg,'it_real':fi,'it_gen':fg2},open('/downloads/gen/wordgen.json','w'),indent=1)
