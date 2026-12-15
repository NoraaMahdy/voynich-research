أرشيف ليلة ١٤ ديسمبر

import json,re,collections
LETTERS=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'jkwxy']
L=set('abcdefghijklmnopqrstuvwxyz'); C=['cth','cph','cfh','ckh','ch','sh']
def tok(w):
    o=[];i=0
    while i<len(w):
        for c in C:
            if w.startswith(c,i): o.append(c); i+=len(c); break
        else:
            if w[i] in L: o.append(w[i])
            i+=1
    return o
def cl(x):
    x=re.sub(r'<%>|<\$>','',x); x=re.sub(r'<![^>]*>','',x)
    x=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',x); x=re.sub(r'\{[^}]*\}','',x); return x
loci=[]
for line in open('/downloads/z/ZL3b-n.txt',encoding='utf-8',errors='replace').read().split('\n'):
    m=re.match(r'^<([^>]+)>\s*(.*)$',line)
    if not m: continue
    tag,x=m.group(1),m.group(2)
    if '.' not in tag: continue
    st=tag.split(',',1)[1].split(',')[0]
    if st not in ('@P0','+P0'): continue
    ws=[tok(w) for w in re.split(r'[.,]',cl(x))]; ws=[w for w in ws if w]
    if len(ws)<4: continue
    loci.append(ws)
cnt=collections.Counter(u for ws in loci for w in ws for u in w)
UNITS=[u for u,_ in cnt.most_common()]; UI={u:i for i,u in enumerate(UNITS)}
WORDS=[[UI[u] for u in w] for ws in loci for w in ws]
vocab=set()
for line in open('/downloads/z/it_50k.txt',encoding='utf-8'):
    w=line.split()[0].lower()
    if w and all(ch in LETTERS for ch in w) and len(w)<=12: vocab.add(w)
def metrics(dec):
    inv=[w in vocab for w in dec]
    lg=[(w,ok) for w,ok in zip(dec,inv) if len(w)>=5]
    return dict(rate=sum(inv)/len(dec),rate_long=sum(1 for w,ok in lg if ok)/max(1,len(lg)),
                cov_long=sum(len(w) for w,ok in lg if ok)/max(1,sum(len(w) for w,ok in lg)))
def single(mp):
    return [''.join(mp[UNITS[u]] for u in w) for w in WORDS]
def positional(mp):
    out=[]
    for w in WORDS:
        k=len(w); s=''
        for i,u in enumerate(w):
            p='start' if i==0 else ('end' if i==k-1 else 'middle')
            s+=mp[UNITS[u]][p]
        out.append(s)
    return out
res={}
m=json.load(open('/downloads/z/m1_result.json')); res['M1']=metrics(single(m['manuscript_best']['map']))
a=json.load(open('/downloads/z/m3A_result.json')); res['A-2']=metrics(single(a['best']['map']))
b=json.load(open('/downloads/z/m3B_result.json')); res['B']=metrics(single(b['best']['map']))
c=json.load(open('/downloads/z/m4_result.json')); res['C']=metrics(single(c['best']['map']))
d=json.load(open('/downloads/z/m5_result.json')); res['D']=metrics(positional(d['best']['map']))
e=json.load(open('/downloads/z/m6E_result.json')); res['E']=metrics(positional(e['best']['map']))
w=json.load(open('/downloads/z/m6W_result.json')); res['W']=metrics(positional(w['best']['map']))
z=json.load(open('/downloads/z/m7_result.json')); res['Z']=dict(rate=z['A3']['real_word_rate'],rate_long=0.01464361326746648,cov_long=0.01188542112013681)
h=json.load(open('/downloads/z/m8_result.json')); res['H']=dict(rate=0.6564699345598222,rate_long=h['best']['rate'],cov_long=h['best']['cov'])
json.dump(res,open('/downloads/z/strict_all.json','w'),indent=1)
for k,v in res.items(): print(k, {kk:round(vv,4) for kk,vv in v.items()})
