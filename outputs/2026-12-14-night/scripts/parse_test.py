import re, collections, itertools, json
p='/downloads/z/ZL3b-n.txt'
raw=open(p,encoding='utf-8',errors='replace').read()
lines=raw.split('\n')
locus=re.compile(r'^<([^>]+)>\s*(.*)$')
recs=[(m.group(1),m.group(2)) for m in (locus.match(l) for l in lines) if m]
LETTERS=set('abcdefghijklmnopqrstuvwxyz')
COMPOUNDS=['cth','cph','cfh','ckh','ch','sh']
UNITS=LETTERS|set(COMPOUNDS)
TARGET_ALPHA={'a':12187,'b':14,'c':4,'cfh':59,'ch':9501,'ckh':797,'cph':174,'cth':801,'d':11170,'e':17272,'f':326,'g':106,'h':3,'i':10349,'j':10,'k':8707,'l':9025,'m':875,'n':5486,'o':21174,'p':1242,'q':5121,'r':6224,'s':2085,'sh':4038,'t':4768,'u':7,'v':1,'x':22,'y':15190,'z':3}
print("target alpha sum", sum(TARGET_ALPHA.values()))

def tokenize(w):
    out=[];i=0
    while i<len(w):
        for c in COMPOUNDS:
            if w.startswith(c,i): out.append(c); i+=len(c); break
        else:
            ch=w[i]
            if ch in LETTERS: out.append(ch)
            i+=1
    return out

def clean(x,brackets,braces):
    x=re.sub(r'<%>|<\$>','',x)
    x=re.sub(r'<![^>]*>','',x)
    if brackets=='first': x=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',x)
    elif brackets=='drop': x=re.sub(r'\[[^\]]*\]','',x)
    if braces=='drop': x=re.sub(r'\{[^}]*\}','',x)
    elif braces=='keep': x=re.sub(r'\{([^}]*)\}',r'\1',x)
    return x

def run(brackets,braces,subtypes,minw):
    L=W=C=0; alpha=collections.Counter()
    for t,x in recs:
        if '.' not in t: continue
        tag,rest=t.split(',',1)
        st=rest.split(',')[0] if rest else ''
        st=re.sub(r'\d+$','',st) if False else st
        if subtypes and st not in subtypes: continue
        c=clean(x,brackets,braces)
        ws=[]
        for w in re.split(r'[.,]',c):
            u=tokenize(w)
            if u: ws.append(u)
        if len(ws)<minw: continue
        L+=1; W+=len(ws); C+=sum(len(u) for u in ws)
        for u in ws: alpha.update(u)
    return L,W,C,alpha

target=(3690,32396,146741)
subs={'@P0','+P0'}
for br in ['first','drop','keep']:
  for brac in ['drop','keep']:
    for minw in [1,2,3,4,5]:
      L,W,C,a=run(br,brac,subs,minw)
      hit = (L,W,C)==target and dict(a)==TARGET_ALPHA
      print(f"{br:5s} braces={brac:4s} minw={minw} -> L={L} W={W} C={C} |A|={len(a)} alpha_match={dict(a)==TARGET_ALPHA} {'*** MATCH' if hit else ''}")
