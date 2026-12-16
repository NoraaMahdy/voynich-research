# -*- coding: utf-8 -*-
import collections,math,random,json,statistics
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
N=20000; MAXM=150
def bpe(tokens,maxm=MAXM):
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
def cond_ent(seqs,k):
    ctx=collections.defaultdict(collections.Counter)
    for s in seqs:
        pad=['<s>']*k+s+['</s>']
        for i in range(k,len(pad)-1):
            ctx[tuple(pad[i-k:i])][pad[i]]+=1
    n=0; H=0.0
    for c,cnt in ctx.items():
        tot=sum(cnt.values())
        for v in cnt.values(): H-= (v/tot)*math.log2(v/tot)*(tot)
        n+=tot
    return H/max(1,n)
def build_gen(seqs,k,lens):
    ctx=collections.defaultdict(collections.Counter)
    for s in seqs:
        pad=['<s>']*k+s+['</s>']
        for i in range(k,len(pad)-1):
            ctx[tuple(pad[i-k:i])][pad[i]]+=1
    def gen(n,rnd):
        out=[]
        for _ in range(n):
            L=lens[rnd.randrange(len(lens))]
            hist=['<s>']*k; s=''
            while len(s)<L:
                c=ctx.get(tuple(hist))
                if not c:
                    c=ctx.get(tuple(['<s>']*k)) or collections.Counter({'o':1})
                ch=rnd.choices(list(c),weights=list(c.values()),k=1)[0]
                if ch=='</s>': break
                s+=ch; hist=(hist+[ch])[k:]
            out.append(s[:L])
        return out
    return gen
def fp_full(T):
    f=ns['fp'](T)
    f['d5']=ns['decomp'](T,5)[0]; f['d6']=ns['decomp'](T,6)[0]
    return f
ms=ns['ms_tokens'][:N]; it=ns['IT']
print('%-14s %6s %6s %6s'%('','H1','H2','H3'),flush=True)
res={}
for name,toks in (('manuscript',ms),('italian',it)):
    seqs=bpe(toks)
    lens=[len(t) for t in toks]
    hs={k:cond_ent(seqs,k) for k in (1,2,3)}
    rnd=random.Random(4); sh=[]
    for sq in seqs:
        c=sq[:]; rnd.shuffle(c); sh.append(c)
    hss={k:cond_ent(sh,k) for k in (1,2,3)}
    print('%-14s %6.3f %6.3f %6.3f | shuffled %6.3f %6.3f %6.3f'%(name,hs[1],hs[2],hs[3],hss[1],hss[2],hss[3]),flush=True)
    best=min((hs[k]-hss[k],k) for k in (1,2,3))[1]
    gen=build_gen(seqs,best,lens)
    G=[]
    for r in range(3): G+=gen(N//3,random.Random(50+r))
    fr=fp_full(toks); fg=fp_full(G)
    print('   best order %d | real vs generated:'%best,flush=True)
    for k in ('len','s46','ttr','zipf','H','brep','beta','d5','d6'):
        print('      %-5s real %8.3f   gen %8.3f'%(k,fr[k],fg[k]),flush=True)
    res[name]={'H':hs,'Hsh':hss,'order':best,'real':fr,'gen':fg}
json.dump(res,open('/downloads/gen/gen_model.json','w'),indent=1)
