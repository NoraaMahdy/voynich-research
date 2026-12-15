#!/usr/bin/env python3
"""One JSON with everything for the repetition section."""
import re, json
from collections import Counter, defaultdict
def parse_voy():
    src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
    pages=[]; cur=None
    for raw in src:
        m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
        if not m: continue
        tag,body=m.groups(); t=tag.strip()
        if re.match(r"^f\d+[rv]\d*$",t):
            g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
            cur={'tag':t,'Q':g('Q'),'I':g('I'),'lines':[]}; pages.append(cur); continue
        if cur is None: continue
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
        b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
        b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
        b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
        b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
        w=" ".join(b.split()).split()
        if len(w)>=4: cur['lines'].append(w)
    return [p for p in pages if p['lines']]
pages=parse_voy()
wl=[w for p in pages for L in p['lines'] for w in L]
def rates(seqs):
    c=Counter(seqs); tot=len(seqs); rep=sum(v for v in c.values() if v>1)
    return dict(tot=tot,types=len(c),rep_pct=round(100*rep/max(tot,1),1),max_rep=max(c.values()) if c else 0)
R={'voy':{}}
for n in (2,3,4):
    seqs=[tuple(L[i:i+n]) for p in pages for L in p['lines'] for i in range(len(L)-n+1)]
    R['voy'][n]=rates(seqs)
def ctrl(path):
    t=open(path,encoding='utf-8',errors='replace').read().lower()
    w=[x for x in re.findall(r"[a-zàèéìòù']+",t)][:len(wl)]
    out={}
    for n in (2,3,4):
        out[n]=rates([tuple(w[i:i+n]) for i in range(len(w)-n+1)])
    return out
R['Manzoni']=ctrl('/downloads/manzoni_1840_clean_A-72b9cfd3.txt')
R['Dante']=ctrl('/downloads/dante_petrocchi_commedia_clean_A-e198a8da.txt')
# section concentration
tok=Counter(); tot=0
for p in pages:
    n=sum(len(L) for L in p['lines']); tok[p['I']]+=n; tot+=n
base={k:v/tot for k,v in tok.items()}
occ=defaultdict(list)
for p in pages:
    for L in p['lines']:
        for i in range(len(L)-1): occ[(L[i],L[i+1])].append(p['I'])
rows=[]
for g,lst in occ.items():
    if len(lst)<8: continue
    c=Counter(lst); dom,dn=c.most_common(1)[0]
    rows.append(dict(g=' '.join(g),n=len(lst),dom=dom,share=round(dn/len(lst),3),base=round(base.get(dom,0),3)))
rows.sort(key=lambda r:-r['n'])
top50=rows[:50]
conc=[r for r in top50 if r['n']>=10 and r['base']>0 and r['share']>=2*r['base']]
spread=[r for r in top50 if r['base']>0 and r['share']<1.5*r['base']]
# same-quire control
byq=defaultdict(set)
for p in pages: byq[p['Q']].add(p['I'])
mixed={q for q,s in byq.items() if len(s)>1}
def counts(sub):
    c=Counter(); n=0
    for p in sub:
        for L in p['lines']:
            n+=len(L)
            for i in range(len(L)-1): c[(L[i],L[i+1])]+=1
    return c,n
ctl=[]
for g in ['ol shedy','shedy qokedy','ol chedy','chedy qokain','qol chedy']:
    key=tuple(g.split()); dom='B'
    sub=[p for p in pages if p['Q'] in mixed and p['I']==dom]
    rest=[p for p in pages if p['Q'] in mixed and p['I']!=dom]
    c1,n1=counts(sub); c2,n2=counts(rest)
    ctl.append(dict(g=g,dom=dom,in_n=c1[key],in_words=n1,in_rate=round(1000*c1[key]/n1,2),
                    out_n=c2[key],out_words=n2,out_rate=round(1000*c2[key]/n2,2),
                    ratio=round((c1[key]/n1)/(c2[key]/n2),1) if c2[key] else None))
out=dict(rates=R,words=len(wl),top=rows[:20],conc=len(conc),spread=len(spread),top50=len(top50),
         base={k:round(v,3) for k,v in base.items()},control=ctl,mixed=sorted(mixed),quires=len(byq))
json.dump(out,open('/downloads/work/verify26.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:out[k] for k in ('conc','spread','top50','control')},ensure_ascii=False,indent=1))
print("rates voy 2/3/4:",[R['voy'][n]['rep_pct'] for n in (2,3,4)])
print("rates mz 2/3/4:",[R['Manzoni'][n]['rep_pct'] for n in (2,3,4)])
print("rates da 2/3/4:",[R['Dante'][n]['rep_pct'] for n in (2,3,4)])
