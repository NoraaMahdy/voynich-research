# -*- coding: utf-8 -*-
import collections,math,random,json,statistics
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
N=20000; MAXM=150
def bpe(tokens, maxm=MAXM):
    seqs=[[c for c in t] for t in tokens]
    merges=[]
    for it in range(maxm):
        pc=collections.Counter()
        for s in seqs:
            for i in range(len(s)-1): pc[(s[i],s[i+1])]+=1
        best=None; bg=0
        for (a,b),cnt in pc.items():
            L=len(a)+len(b)
            gain=cnt*(L-1)-L
            if gain>bg: bg=gain; best=(a,b,cnt)
        if not best: break
        a,b,cnt=best; new=a+b; merges.append((new,cnt))
        for s in seqs:
            i=0
            while i<len(s)-1:
                if s[i]==a and s[i+1]==b: s[i:i+2]=[new]
                else: i+=1
    return seqs,merges
def stats(seqs,tokens):
    inv=collections.Counter()
    for s in seqs:
        for c in s: inv[c]+=1
    single=sum(v for c,v in inv.items() if len(c)==1); tot=sum(inv.values())
    # chunk sequence over corpus (concatenate tokens)
    seq=[]
    for s in seqs: seq+=s
    def cond_ent(seq):
        bi=collections.Counter(); uni=collections.Counter()
        for a,b in zip(seq,seq[1:]): bi[(a,b)]+=1; uni[a]+=1
        n=sum(bi.values()); H=0.0
        for (a,b),c in bi.items():
            p=c/n; H-=p*math.log2(c/uni[a])
        return H
    H=cond_ent(seq)
    rnd=random.Random(5); sh=seq[:]; rnd.shuffle(sh)
    Hs=cond_ent(sh)
    ml=sum(len(c)*v for c,v in inv.items())/tot
    return {'inv':len(inv),'mean_len':round(ml,2),'chunks_per_token':round(tot/len(tokens),2),'chunks':tot,'symbol_rate':round(100.0*single/tot,1),
            'H_cond':round(H,3),'H_cond_shuffled':round(Hs,3)}
ms=ns['ms_tokens'][:N]
CORP={'manuscript':ms,'italian':ns['IT'],'german':ns['lang_words']('/downloads/corpus_german-b35734d1.txt')[:N]}
rnd=random.Random(3); scr=[]
for t in ms:
    L=list(t); rnd.shuffle(L); scr.append(''.join(L))
CORP['manuscript_scrambled']=scr
out={}
for k,toks in CORP.items():
    seqs,merges=bpe(toks)
    st=stats(seqs,toks)
    top=collections.Counter(c for s in seqs for c in s).most_common(12)
    print('%-22s inventory=%-5d mean_len=%.2f chunks=%-6d single-symbol %5.1f%% | H(next|cur)=%.3f vs shuffled %.3f | top=%s'
          %(k,st['inv'],st['mean_len'],st['chunks'],st['symbol_rate'],st['H_cond'],st['H_cond_shuffled'],
            ' '.join('%s:%d'%(c,n) for c,n in top[:8])),flush=True)
    out[k]=st
json.dump(out,open('/downloads/gen/mdl.json','w'),indent=1)
