# -*- coding: utf-8 -*-
import re, math, json, unicodedata, collections, random
FILES={'latin':'/downloads/corpus_latin-7b411e2f.txt','german':'/downloads/corpus_german-2ef089b7.txt',
 'italian':'/downloads/corpus_italian-74c8343b.txt','spanish':'/downloads/corpus_spanish-77124293.txt',
 'french':'/downloads/corpus_french-d32c5c4a.txt','greek':'/downloads/corpus_greek-1e5f971e.txt',
 'english':'/downloads/corpus_english-a4cf17c4.txt','hebrew':'/downloads/corpus_hebrew-66681f3b.txt',
 'arabic':'/downloads/corpus_arabic-0bf1cf2a.txt'}
def clean(t):
    m=re.search(r'\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG.*?\*\*\*',t,re.S)
    if m: t=t[m.end():]
    m=re.search(r'\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG',t)
    if m: t=t[:m.start()]
    return t
def toks(t):
    t=unicodedata.normalize('NFKD',t.lower())
    t=''.join(c for c in t if not unicodedata.combining(c))
    return re.findall(r'[^\W\d_]+',t,flags=re.UNICODE)
def script_share(toks_,lo,hi):
    n=sum(len(t) for t in toks_); k=sum(1 for t in toks_ for c in t if lo<=ord(c)<=hi)
    return k/max(1,n)
def measures(T,full_beta=True,toks_full=None):
    N=len(T); c=collections.Counter(T); V=len(c)
    meanlen=sum(len(t) for t in T)/N
    share46=sum(1 for t in T if 4<=len(t)<=6)/N
    fr=sorted(c.values(),reverse=True)[:1000]
    xs=[math.log(i+1) for i in range(len(fr))]; ys=[math.log(v) for v in fr]
    mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
    zipf=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    bg=[(T[i],T[i+1]) for i in range(len(T)-1)]; bc=collections.Counter(bg)
    brep=sum(v-1 for v in bc.values() if v>1)/len(bg)
    H=-sum((v/N)*math.log2(v/N) for v in c.values())
    def beta(seq,hi):
        seen=set(); X=[];Y=[]
        for i,t in enumerate(seq,1):
            seen.add(t)
            if i%200==0 and i<=hi: X.append(math.log(i)); Y.append(math.log(len(seen)))
        m1=sum(X)/len(X); m2=sum(Y)/len(Y)
        return sum((x-m1)*(y-m2) for x,y in zip(X,Y))/sum((x-m1)**2 for x in X)
    b10=beta(T,10000)
    bfull=beta(toks_full,min(20000,(len(toks_full)//200)*200)) if toks_full else None
    return {'ttr':V/N,'mean_len':meanlen,'share46':share46,'zipf':zipf,'brep':brep,'H':H,
            'Hnorm':H/math.log2(V),'beta':b10,'beta_full':bfull,'V':V,'N':N,
            'alphabet':len({ch for t in T for ch in t})}
def recode26(toks_):
    ch=collections.Counter(c for t in toks_ for c in t)
    order=[c for c,_ in ch.most_common()]
    sym=[chr(ord('a')+i) for i in range(26)]
    mp={}
    for i,c in enumerate(order): mp[c]=sym[i] if i<26 else sym[i%26]
    return [''.join(mp[c] for c in t) for t in toks_]
if __name__=='__main__':
    ms_src=open('/downloads/gen/heaps.py').read().split("corpora=")[0]
    ns={}; exec(ms_src,ns)
    corpora={'manuscript':ns['norm'],'markov1':ns['mk']}
    report={}
    for k,p in FILES.items():
        raw=open(p,encoding='utf-8',errors='replace').read()
        tk=toks(clean(raw))
        corpora[k]=tk
        report[k]={'tokens_clean':len(tk),'types':len(set(tk)),
                   'top':collections.Counter(tk).most_common(5),
                   'script_latin':round(script_share(tk[:10000],0x41,0x7a),3),
                   'script_greek':round(script_share(tk[:10000],0x370,0x3ff),3),
                   'script_hebrew':round(script_share(tk[:10000],0x590,0x5ff),3),
                   'script_arabic':round(script_share(tk[:10000],0x600,0x6ff),3)}
    for k,v in report.items():
        print('%-9s tokens=%-7d types=%-6d latin=%.2f greek=%.2f hebr=%.2f arab=%.2f | %s'%
              (k,v['tokens_clean'],v['types'],v['script_latin'],v['script_greek'],v['script_hebrew'],v['script_arabic'],
               ' '.join('%s:%d'%(w,n) for w,n in v['top'])),flush=True)
    print()
    CUT=10000
    rows={}
    for k,tk in corpora.items():
        T=tk[:CUT]; rows[k]=measures(T,toks_full=tk)
    keys=['ttr','mean_len','share46','zipf','brep','H','beta']
    print('%-11s %6s %6s %7s %7s %7s %7s %7s %6s'%('corpus','V@10k','TTR','len','4-6','zipf','brep','H','beta'))
    for k,r in rows.items():
        print('%-11s %6d %6.3f %7.2f %7.3f %7.3f %7.4f %7.3f %6.3f'%(k,r['V'],r['ttr'],r['mean_len'],r['share46'],r['zipf'],r['brep'],r['H'],r['beta']))
    # alphabet control
    print('\nalphabet control: recode every corpus onto 26 symbols (top-26 kept, rest folded)')
    ctrl={}
    for k,tk in corpora.items():
        T=recode26(tk[:CUT]); ctrl[k]=measures(T)
        d={kk:ctrl[k][kk]-rows[k][kk] for kk in keys}
        print('%-11s alpha %2d->%2d  dTTR %+.3f dlen %+.2f d4-6 %+.3f dzipf %+.3f dbrep %+.4f dH %+.3f dbeta %+.3f'%
              (k,rows[k]['alphabet'],ctrl[k]['alphabet'],d['ttr'],d['mean_len'],d['share46'],d['zipf'],d['brep'],d['H'],d['beta']))
    json.dump({'rows':rows,'ctrl':ctrl,'report':report},open('/downloads/gen/langs.json','w'),indent=1,default=str)
