# -*- coding: utf-8 -*-
"""Independent re-run + shuffle null for the adjacent-repetition result (repo input only)."""
import re, collections, random, statistics, json, hashlib
RAW='/tmp/m2/inputs/ZL3b-n.txt'
def clean_line(t):
    t=re.sub(r'<!.*?>',' ',t); t=re.sub(r'<\$>',' ',t); t=re.sub(r'<%>',' ',t)
    t=re.sub(r'@\d+;',' ',t); t=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',t)
    t=re.sub(r'\{[^}]*\}','',t); t=re.sub(r'<[^>]*>',' ',t); t=re.sub(r'[\d]',' ',t)
    return t.replace(',','.').replace('-','.').replace('?','.').replace('!','.').replace('=',' ')
lines=[]; langs=[]; cur=None
for ln in open(RAW,encoding='utf-8'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'): continue
    m=re.match(r'^<([^>]+)>\s*(.*)$',ln)
    if not m: continue
    tag,body=m.group(1),m.group(2)
    mm=re.search(r'\$L=([AB])',body)
    if mm: cur=mm.group(1)
    if re.match(r'^f\d+[rv]\d*$',tag): continue
    w=[x for x in re.split(r'[.\s]+',clean_line(body)) if re.fullmatch(r"[A-Za-z']+",x)]
    if w: lines.append(w); langs.append(cur)
allw=[w for ln in lines for w in ln]; N=len(allw); freq=collections.Counter(allw)
def count(ls):
    npair=0; runs=collections.Counter(); pairs=collections.Counter(); pos={'start':0,'mid':0,'end':0}; lw=0
    for ln in ls:
        hit=False; i=0
        while i<len(ln):
            j=i
            while j+1<len(ln) and ln[j+1]==ln[i]: j+=1
            rl=j-i+1
            if rl>=2:
                npair+=1; pairs[ln[i]]+=1; runs[rl]+=1; hit=True
                pos['start' if i==0 else ('end' if j==len(ln)-1 else 'mid')]+=1
            i=j+1
        if hit: lw+=1
    return npair,runs,pairs,pos,lw
npair,runs,pairs,pos,lw=count(lines)
exp=sum((c/N)**2 for c in freq.values())*(N-len(lines))
out={'input':RAW,'input_sha256':hashlib.sha256(open(RAW,'rb').read()).hexdigest(),
     'lines':len(lines),'tokens':N,'types':len(freq),'pairs':npair,'runs':dict(sorted(runs.items())),
     'expected_unigram':round(exp,1),'ratio':round(npair/exp,3),'positions':pos,
     'lines_with_repeat':lw,'top_words':pairs.most_common(10)}
for L in ('A','B'):
    sub=[l for l,lg in zip(lines,langs) if lg==L]
    n2=sum(len(l) for l in sub); f2=collections.Counter(w for l in sub for w in l)
    p2,_,_,_,_=count(sub); e2=sum((c/n2)**2 for c in f2.values())*(n2-len(sub))
    out[f'lang_{L}']={'tokens':n2,'pairs':p2,'expected':round(e2,1),'ratio':round(p2/e2,2)}
random.seed(12345); null=[]
for _ in range(1000):
    pool=allw[:]; random.shuffle(pool); idx=0; c=0
    for ln in lines:
        seg=pool[idx:idx+len(ln)]; idx+=len(ln)
        for k in range(len(seg)-1):
            if seg[k]==seg[k+1]: c+=1
    null.append(c)
mu=statistics.mean(null); sd=statistics.pstdev(null)
out['shuffle_null']={'draws':1000,'mean':round(mu,1),'sd':round(sd,1),'min':min(null),'max':max(null),
                     'z_observed':round((npair-mu)/sd,2)}
json.dump(out,open('/tmp/m2/outputs/2026-12-22-adjacent-repetition/results.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False,indent=1))
