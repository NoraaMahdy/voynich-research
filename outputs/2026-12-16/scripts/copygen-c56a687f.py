import collections,random,math,json,statistics
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
exec(open('/downloads/gen/mdl.py').read().split("ms=ns['ms_tokens']")[0].split("N=20000")[1].replace('MAXM=150','') if False else '')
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
def gaps_stats(T):
    pos=collections.defaultdict(list)
    for i,t in enumerate(T): pos[t].append(i)
    g=[b-a for ps in pos.values() for a,b in zip(ps,ps[1:])]
    return {'median':statistics.median(g),'le3':round(100.0*sum(1 for x in g if x<=3)/len(g),2),
            'g1':round(100.0*sum(1 for x in g if x==1)/len(g),2),'n':len(g)}
def gen(inv,invp,lens,lines,p,k,rnd):
    out=[]
    for nt in lines:
        hist=[]
        for _ in range(nt):
            L=lens[rnd.randrange(len(lens))]; s=''
            while len(s)<L:
                if hist and len(hist)>=k and rnd.random()<p: c=hist[-k]
                else: c=rnd.choices(inv,weights=invp,k=1)[0]
                hist.append(c); s+=c
            out.append(s[:L])
    return out
ms=ns['ms_tokens'][:N]
seqs=bpe(ms)
inv=collections.Counter(c for s in seqs for c in s)
INV=list(inv); INVP=[inv[c] for c in INV]
lens=[len(t) for t in ms]
# line lengths from ZL
import re as _re
lines=[]
for _ln in open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace'):
    _m=_re.match(r"^<([^>]+)>\s*(.*)$",_ln)
    if not _m: continue
    _b=_re.sub(r"\[[^:\]]*:[^\]]*\]","",_m.group(2)); _b=_re.sub(r"<[^>]*>","",_b)
    _t=[w for w in _re.split(r"[.,\-\s]+",_b) if w and not _w_ok(_b) ] if False else None
    _w=[x for x in _re.split(r"[.,\-\s]+",_b) if x and not x.startswith('@')]
    if _w: lines.append(len(_w))
def make_lines(total):
    L=[];t=0
    while t<total:
        x=lines[len(L)%len(lines)]; L.append(x); t+=x
    return L
print('inventory %d chunks'%len(INV),flush=True)
best=None
for k in (1,2,3):
    for p in (0.02,0.05,0.08,0.12,0.18,0.25):
        T=gen(INV,INVP,lens,make_lines(N),p,k,random.Random(11))
        g=gaps_stats(T)
        print('  p=%.2f k=%d -> g1=%.2f le3=%.2f median=%.0f'%(p,k,g['g1'],g['le3'],g['median']),flush=True)
        sc=abs(g['g1']-1.16)+abs(g['le3']-3.66)
        if best is None or sc<best[0]: best=(sc,p,k,g)
print('best p,k:',best[1],best[2],best[3],flush=True)
p,k=best[1],best[2]
T=gen(INV,INVP,lens,make_lines(N),p,k,random.Random(99))
fr=ns['fp'](ms); fg=ns['fp'](T)
fg['d5']=ns['decomp'](T,5)[0]; fg['d6']=ns['decomp'](T,6)[0]
fr['d5']=ns['decomp'](ms,5)[0]; fr['d6']=ns['decomp'](ms,6)[0]
print('\n%-6s %8s %8s'%('','real','gen'),flush=True)
for x in ('len','s46','ttr','zipf','H','brep','beta','d5','d6'):
    print('%-6s %8.3f %8.3f'%(x,fr[x],fg[x]),flush=True)
# Italian control
it=ns['IT']; sq=bpe(it); iv=collections.Counter(c for s in sq for c in s)
IV=list(iv); IVP=[iv[c] for c in IV]; ln=[len(t) for t in it]
b2=None
for kk in (1,2,3):
    for pp in (0.02,0.05,0.08,0.12,0.18,0.25):
        TT=gen(IV,IVP,ln,make_lines(N),pp,kk,random.Random(11)); g=gaps_stats(TT)
        sc=abs(g['g1']-0.06)+abs(g['le3']-2.39)
        if b2 is None or sc<b2[0]: b2=(sc,pp,kk)
TT=gen(IV,IVP,ln,make_lines(N),b2[1],b2[2],random.Random(99))
fi=ns['fp'](it); fg2=ns['fp'](TT)
fg2['d5']=ns['decomp'](TT,5)[0]; fg2['d6']=ns['decomp'](TT,6)[0]
fi['d5']=ns['decomp'](it,5)[0]; fi['d6']=ns['decomp'](it,6)[0]
print('\nITALIAN control p=%.2f k=%d'%(b2[1],b2[2]),flush=True)
for x in ('len','s46','ttr','zipf','H','brep','beta','d5','d6'):
    print('%-6s %8.3f %8.3f'%(x,fi[x],fg2[x]),flush=True)
json.dump({'p':p,'k':k,'real':fr,'gen':fg,'it_real':fi,'it_gen':fg2},open('/downloads/gen/copygen.json','w'),indent=1)
