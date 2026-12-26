import json, re, unicodedata, collections

def norm(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return s

def load_signs(path):
    d = json.load(open(path, encoding='utf-8'))
    m = {}
    for s in d:
        if s.get('signClass') != 'syllabogram':
            continue
        ph = norm(s['phonetic']).lower().strip()
        if ph and s.get('glyph'):
            m.setdefault(ph, s['glyph'])
    return m

cs = load_signs('src/cypriot_signs.json')
ins = json.load(open('src/cypriot_ig.json',encoding='utf-8'))
out=[]; tot=0; ok=0; miss=collections.Counter()
for it in ins:
    lines=[]
    for line in it.get('lines',[]):
        for ln in line:
            toks = norm(ln).lower().split('-')
            buf=[]
            for t in toks:
                t=t.strip().strip('[]()<>')
                if not t or set(t)<=set('.…?'):
                    buf.append('…'); continue
                tot+=1
                g=cs.get(t)
                if g: buf.append(g); ok+=1
                else: miss[t]+=1; buf.append('…')
            lines.append(''.join(buf))
    out.append('\n'.join(lines))
txt='\n'.join(out)
open('plain/cypriot-syllabary.txt','w',encoding='utf-8').write(txt)
print('cypriot tokens',tot,'mapped',ok,'%.1f%%'%(100*ok/max(tot,1)),'chars',len(txt))
print('  top missing:',miss.most_common(10))

ls = load_signs('src/linearb_signs.json')
sample = json.load(open('src/linearb_sample.json',encoding='utf-8'))
out=[]; tot=0; ok=0; miss=collections.Counter()
for it in sample:
    lines=[]
    for w in it.get('words',[]):
        toks = norm(w).lower().split('-')
        buf=[]
        for t in toks:
            t=t.strip()
            if not t or not re.match(r'^[a-z0-9]+$', t):
                buf.append('…'); continue
            tot+=1
            g=ls.get(t)
            if g: buf.append(g); ok+=1
            else: miss[t]+=1; buf.append('…')
        lines.append(''.join(buf))
    out.append(it['id']+': '+' '.join(lines))
txt='\n'.join(out)
open('plain/linear-b.txt','w',encoding='utf-8').write(txt)
print('linearb tokens',tot,'mapped',ok,'chars',len(txt),'missing',miss.most_common(8))
