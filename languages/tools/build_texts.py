import json, re, os, hashlib, unicodedata, collections, datetime
from aksharamukha import transliterate

ACCESS_DATE = "2026-12-26"
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
def nchars(p): return len(open(p,encoding='utf-8').read())

def norm(s):
    s=unicodedata.normalize('NFD',s)
    return ''.join(ch for ch in s if unicodedata.category(ch)!='Mn')

def native_share(p, lo, hi):
    d=open(p,encoding='utf-8').read()
    tot=sum(1 for ch in d if not ch.isspace())
    n=sum(1 for ch in d if lo<=ord(ch)<=hi)
    return round(100.0*n/max(tot,1),2)

# ---------- re-join word-per-line wiki extracts into running text
for f in ['phoenician','glagolitic','avestan']:
    p=f'plain/{f}.txt'
    d=open(p,encoding='utf-8').read()
    lines=[l.strip() for l in d.split('\n') if l.strip()]
    if f=='avestan':
        # keep alphabet rows separate, join long runs
        open(p,'w',encoding='utf-8').write('\n'.join(lines))
    else:
        open(p,'w',encoding='utf-8').write(' '.join(lines))

# ---------- Cypriot improved
def load_signs(path):
    m={}
    for s in json.load(open(path,encoding='utf-8')):
        if s.get('signClass')!='syllabogram': continue
        ph=norm(s['phonetic']).lower().strip()
        if ph and s.get('glyph'): m.setdefault(ph,s['glyph'])
    return m
cs=load_signs('src/cypriot_signs.json')
ins=json.load(open('src/cypriot_ig.json',encoding='utf-8'))
out=[]; tot=0; ok=0; miss=collections.Counter()
for it in ins:
    lines=[]
    for line in it.get('lines',[]):
        for ln in line:
            buf=[]
            for t in norm(ln).lower().split('-'):
                t=t.strip().strip('[]()<>').rstrip('.')
                if not t or set(t)<=set('.…?‒↓'): buf.append('…'); continue
                tot+=1
                g=cs.get(t)
                if g: buf.append(g); ok+=1
                else: miss[t]+=1; buf.append('…')
            lines.append(''.join(buf))
    out.append('\n'.join(lines))
open('plain/cypriot-syllabary.txt','w',encoding='utf-8').write('\n'.join(out))
print('cypriot', tot, ok, round(100*ok/tot,1), 'chars', nchars('plain/cypriot-syllabary.txt'), miss.most_common(5))

# ---------- Linear B improved
ls=load_signs('src/linearb_signs.json')
for a,b in [('qe','kwe'),('qo','kwo'),('qi','kwi')]:
    if b in ls: ls[a]=ls[b]
sample=json.load(open('src/linearb_sample.json',encoding='utf-8'))
out=[]; tot=0; ok=0; miss=collections.Counter()
for it in sample:
    buf2=[]
    for w in it.get('words',[]):
        buf=[]
        for t in norm(w).lower().split('-'):
            t=t.strip()
            if not t or not re.match(r'^[a-z]+$',t): buf.append('…'); continue
            tot+=1
            g=ls.get(t)
            if g: buf.append(g); ok+=1
            else: miss[t]+=1; buf.append('…')
        buf2.append(''.join(buf))
    out.append(it['id']+' : '+' '.join(buf2))
open('plain/linear-b.txt','w',encoding='utf-8').write('\n'.join(out))
print('linearb', tot, ok, round(100*ok/tot,1), 'chars', nchars('plain/linear-b.txt'), miss.most_common(5))

# ---------- Brahmi / Kharosthi from Ashokan Prakrit edition
sents=[]
for line in open('texts/prakrit.conllu',encoding='utf-8'):
    if line.startswith('# text = '):
        sents.append(line[9:].strip())
print('prakrit sentences', len(sents))
for tgt,fname in [('Brahmi','brahmi'),('Kharoshthi','kharosthi')]:
    good=[]; bad=0
    for s in sents:
        try:
            out_=transliterate.process('IAST',tgt,s)
            back=transliterate.process(tgt,'IAST',out_)
        except Exception:
            bad+=1; continue
        if norm(back).lower().replace(' ','')==norm(s).lower().replace(' ',''):
            good.append(out_)
        else: bad+=1
    open(f'plain/{fname}.txt','w',encoding='utf-8').write('\n'.join(good))
    print(fname,'kept',len(good),'rejected',bad,'chars',nchars(f'plain/{fname}.txt'))

# ---------- report sizes
for f in sorted(os.listdir('plain')):
    print(' ', f, nchars('plain/'+f))
