import json,re,unicodedata,glob
from html.parser import HTMLParser

SKIP_CLASSES={'metadata','centertext','numeropagina','numeropaginaFile','linkModifica','references','ws-noexport','toc','quality-ns0','quality-msg','imgCaption','newFreedImg','mySpan1','mySpan2'}
SKIP_TAGS={'style','script','figure','table','sup','ol','ul','h1','h2','h3','h4','h5','h6'}
BLOCK={'p','div','br','li','blockquote','tr','section'}

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out=[]; self.skip=0; self.drop=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); cls=(a.get('class') or '').split(); idv=a.get('id') or ''
        if self.skip: self.skip+=1; return
        if tag in SKIP_TAGS or any(c in SKIP_CLASSES for c in cls) or idv in ('ws-data','dati','textquality'):
            self.skip=1; return
        if tag=='div' and 'dropinitial' in cls: self.drop+=1; return
        if tag in BLOCK: self.out.append('\n')
    def handle_endtag(self,tag):
        if self.skip: self.skip-=1; return
        if tag=='div' and self.drop: self.drop-=1; return
        if tag in BLOCK: self.out.append('\n')
    def handle_data(self,data):
        if self.skip: return
        self.out.append(data)

def extract(h):
    p=P(); p.feed(h); return ''.join(p.out)

def corpus_clean(line):
    s=unicodedata.normalize('NFC',line).lower()
    for ap in ["'","\u2019","\u2018","\u02bc","\u00b4","`","\u2032","\u201b"]:
        s=s.replace(ap,' ')
    s=unicodedata.normalize('NFD',s)
    s=''.join(ch for ch in s if not unicodedata.combining(ch))
    s=re.sub(r'[^a-z]',' ',s)
    s=re.sub(r'[jkwxy]','',s)
    s=re.sub(r' +',' ',s).strip()
    return s

lines=[]; per=[]
for f in sorted(glob.glob('/downloads/z/manzoni/*.json')):
    d=json.load(open(f,encoding='utf-8'))
    txt=extract(d['parse']['text'])
    ch=[c for c in (corpus_clean(r) for r in txt.split('\n')) if c]
    per.append((f.split('/')[-1],len(ch),sum(len(l.split()) for l in ch)))
    lines.extend(ch)
print("lines",len(lines),"words",sum(len(l.split()) for l in lines))
print("types",len(set(w for l in lines for w in l.split())))
print("first:",lines[0][:100])
print("last:",lines[-1][:100])
open('/downloads/z/manzoni_clean_recon.txt','w',encoding='utf-8').write('\n'.join(lines)+'\n')
