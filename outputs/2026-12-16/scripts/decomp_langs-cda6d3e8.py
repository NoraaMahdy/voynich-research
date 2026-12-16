import re,json,collections,random,statistics
src=open('/downloads/gen/synth.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
def decomp_all(T):
    f=collections.Counter(T); out={}
    for L in (4,5,6):
        sub=[t for t in T if len(t)==L]; d=0
        for t in sub:
            for i in range(1,L):
                if f.get(t[:i],0)>=5 and f.get(t[i:],0)>=5: d+=1; break
        out[L]=round(100.0*d/max(1,len(sub)),1)
    return out,len(sub)
N=20000
CORP2={'german':'/downloads/corpus_german-b35734d1.txt','latin':'/downloads/corpus_latin-7b411e2f.txt',
 'italian':'/downloads/corpus_italian-74c8343b.txt','greek':'/downloads/corpus_greek_ancient-693f4f3d.txt',
 'hebrew':'/downloads/corpus_hebrew-66681f3b.txt','arabic':'/downloads/corpus_arabic-0bf1cf2a.txt'}
def is_greek(t): return all(0x370<=ord(c)<=0x3ff or 0x1f00<=ord(c)<=0x1fff for c in t)
res={}
ms=ns['ms_tokens'][:N]
r,_=decomp_all(ms); res['manuscript']=r
print('%-11s L4=%.1f L5=%.1f L6=%.1f'%('manuscript',r[4],r[5],r[6]),flush=True)
base={}
for k,p in CORP2.items():
    w=ns['lang_words'](p)
    if k=='greek': w=[t for t in w if is_greek(t)]
    w=w[:N]; base[k]=w
    r,_=decomp_all(w); res[k]=r
    print('%-11s L4=%.1f L5=%.1f L6=%.1f'%(k,r[4],r[5],r[6]),flush=True)
# German: examples + resegmentation control
de=base['german']; f=collections.Counter(de)
ex=[]
for t in de:
    if len(t)<7: continue
    for i in range(2,len(t)-1):
        if f.get(t[:i],0)>=5 and f.get(t[i:],0)>=5:
            ex.append((t,t[:i],t[i:],f[t[:i]],f[t[i:]])); break
random.Random(3).shuffle(ex)
print('\nGerman decomposed long tokens (sample):',flush=True)
for e in ex[:15]: print('   %-18s = %-10s + %-10s  (%d, %d)'%e,flush=True)
s=''.join(de); lens=[len(t) for t in de]; out=[]; i=0; rnd=random.Random(9)
while i<len(s):
    L=lens[rnd.randrange(len(lens))]; out.append(s[i:i+L]); i+=L
r,_=decomp_all(out); print('\ngerman resegmented (spaces removed, random cuts): L4=%.1f L5=%.1f L6=%.1f'%(r[4],r[5],r[6]),flush=True)
res['german_reseg']=r
json.dump(res,open('/downloads/gen/decomp_langs.json','w'),indent=1)
