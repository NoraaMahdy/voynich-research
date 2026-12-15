أرشيف ليلة ١٤ ديسمبر

# تقييم صارم: كلمات ≥5 حروف + تغطية على الطويلة + أطول سلسلة بدون تكرار
import json,collections,re,sys
path=sys.argv[1] if len(sys.argv)>1 else '/downloads/z/m7_ck.json'
ck=json.load(open(path)); best=max(ck['res'],key=lambda r:r['score'])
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
M=best['map']; seg=best['seg']
dec=[''.join(LETTERS[M[t]] for t in toks) for toks in seg]
vocab=set()
for line in open('/downloads/z/it_50k.txt',encoding='utf-8'):
    w=line.split()[0].lower()
    if w and all(ch in LETTERS for ch in w) and len(w)<=12: vocab.add(w)
inv=[w in vocab for w in dec]
lg=[(w,ok) for w,ok in zip(dec,inv) if len(w)>=5]
rate_long=sum(1 for w,ok in lg if ok)/len(lg)
cov_long=sum(len(w) for w,ok in lg if ok)/sum(len(w) for w,ok in lg)
br=0;bs=0;n=len(dec);i=0
while i<n:
    if not inv[i]: i+=1; continue
    seen=set(); j=i
    while j<n and inv[j] and dec[j] not in seen: seen.add(dec[j]); j+=1
    if j-i>br: br=j-i; bs=i
    i=max(i+1,j-1)
print(dict(all=len(dec),rate=sum(inv)/len(dec),long=len(lg),rate_long=rate_long,cov_long=cov_long,
           chain_no_repeat=br,segment=' '.join(dec[bs:bs+br]),
           hits_short=sum(1 for w,ok in zip(dec,inv) if ok and len(w)<5),
           hits_long=sum(1 for w,ok in zip(dec,inv) if ok and len(w)>=5)))
