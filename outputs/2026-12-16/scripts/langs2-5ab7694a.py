# -*- coding: utf-8 -*-
import re, math, json, unicodedata, collections, statistics
exec(open('/downloads/gen/langs.py').read().split("if __name__")[0])
FILES2={'german':'/downloads/corpus_german-b35734d1.txt','greek_ancient':'/downloads/corpus_greek_ancient-693f4f3d.txt'}
def is_greek(t): return all(0x370<=ord(c)<=0x3ff or 0x1f00<=ord(c)<=0x1fff for c in t)
def is_latin_letters(t): return all(('a'<=c<='z') for c in t)
corpora={}
for k,p in FILES.items():
    if k=='german': continue
    corpora[k]=toks(clean(open(p,encoding='utf-8',errors='replace').read()))
for k,p in FILES2.items():
    tk=toks(clean(open(p,encoding='utf-8',errors='replace').read()))
    if k=='greek_ancient':
        before=len(tk); tk=[t for t in tk if is_greek(t)]; print('greek: dropped %d non-Greek tokens of %d'%(before-len(tk),before))
    corpora[k]=tk
ms_src=open('/downloads/gen/heaps.py').read().split("corpora=")[0]
ns={}; exec(ms_src,ns)
corpora['manuscript']=ns['norm']; corpora['markov1']=ns['mk']
LANGS=['latin','german','italian','spanish','french','greek_ancient','english','hebrew','arabic']
for k in LANGS+['manuscript','markov1']:
    tk=corpora[k]
    print('%-14s tokens=%-7d types=%-6d top=%s'%(k,len(tk),len(set(tk)),' '.join('%s:%d'%(w,n) for w,n in collections.Counter(tk).most_common(5))),flush=True)
CUT=10000
rows={k:measures(tk[:CUT],toks_full=tk) for k,tk in corpora.items()}
keys=['ttr','zipf','brep','H','beta']
print('\n%-14s %6s %6s %6s %6s %6s %6s %6s %6s %6s'%('corpus','Nfull','V@10k','TTR','len','4-6','zipf','brep','H','beta'))
for k in LANGS+['manuscript','markov1']:
    r=rows[k]
    print('%-14s %6d %6d %6.3f %6.2f %6.3f %6.3f %6.4f %6.3f %6.3f'%(k,r['N'],r['V'],r['ttr'],r['mean_len'],r['share46'],r['zipf'],r['brep'],r['H'],r['beta']))
def rank(keys,label):
    mu={k:(statistics.mean([rows[l][k] for l in LANGS]),statistics.pstdev([rows[l][k] for l in LANGS])) for k in keys}
    zv=lambda name,k:(rows[name][k]-mu[k][0])/mu[k][1]
    dist=lambda name: math.sqrt(sum(zv(name,k)**2 for k in keys)/len(keys))
    ds={l:dist(l) for l in LANGS}; order=sorted(LANGS,key=lambda l:ds[l])
    print('\n== %s'%label)
    for l in order: print('   %-14s d=%.2f  %s'%(l,ds[l],' '.join('%s%+.1f'%(k[:4],zv(l,k)) for k in keys)))
    print('   manuscript: centre distance %.2f | z: %s'%(dist('manuscript'),' '.join('%s%+.1f'%(k[:4],zv('manuscript',k)) for k in keys)))
    print('   markov1: d=%.2f  rank %d of %d'%(dist('markov1'),sorted(LANGS+['markov1'],key=lambda l:dist(l)).index('markov1')+1,len(LANGS)+1))
    print('   closest 3:',[(l,round(ds[l],2)) for l in order[:3]])
    print('   farthest 3:',[(l,round(ds[l],2)) for l in order[-3:]])
    return {'order':[(l,round(ds[l],2)) for l in order],'manuscript':round(dist('manuscript'),2),'markov':round(dist('markov1'),2)}
out={'rows':rows,'rank7':rank(keys+['mean_len','share46'],'7-dim (with length)'),'rank5':rank(keys,'5-dim (no length)')}
json.dump(out,open('/downloads/gen/langs2.json','w'),indent=1,default=str)
