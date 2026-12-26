import re, subprocess, unicodedata, os, json

def get(url, out):
    subprocess.run(['curl','-sSL','--max-time','60','-o',out,url], check=False)
    return out

def runs(text, lo, hi, minlen=2):
    out=[]; cur=[]
    for ch in text:
        if lo<=ord(ch)<=hi:
            cur.append(ch)
        else:
            if len(cur)>=minlen: out.append(''.join(cur))
            cur=[]
    if len(cur)>=minlen: out.append(''.join(cur))
    return out

os.makedirs('src', exist_ok=True); os.makedirs('plain', exist_ok=True)

# --- Wikipedia based texts
wiki = {
 'phoenician':'Sarcophagus_of_Eshmunazar_II',
 'glagolitic':'Ba%C5%A1ka_tablet',
 'avestan':'Avestan_alphabet',
 'runic_rok':'R%C3%B6k_runestone',
 'runic_jelling':'Jelling_stones',
}
for k,t in wiki.items():
    p=f'src/wiki_{k}.txt'
    get(f'https://en.wikipedia.org/w/index.php?title={t}&action=raw', p)

def write_wiki(k, lo, hi, out, minlen=2):
    d=open(f'src/wiki_{k}.txt',encoding='utf-8',errors='replace').read()
    r=runs(d,lo,hi,minlen)
    txt='\n'.join(r)
    open(out,'w',encoding='utf-8').write(txt)
    print(out, 'runs',len(r),'chars',len(txt))

write_wiki('phoenician',0x10900,0x1091F,'plain/phoenician.txt')
write_wiki('glagolitic',0x2C00,0x2C5F,'plain/glagolitic.txt')
write_wiki('avestan',0x10B00,0x10B3F,'plain/avestan.txt',minlen=1)
write_wiki('runic_rok',0x16A0,0x16FF,'src/runic_rok.txt',minlen=3)
write_wiki('runic_jelling',0x16A0,0x16FF,'src/runic_jelling.txt',minlen=3)

# --- Syriac: several books
books=['Genesis','Exodus','Matthew','Psalms']
buf=[]
for b in books:
    p=f'src/peshitta_{b}.txt'
    get(f'https://raw.githubusercontent.com/ETCBC/peshitta/master/plain/0.2/{b}.txt', p)
    buf.append(open(p,encoding='utf-8',errors='replace').read())
open('plain/syriac.txt','w',encoding='utf-8').write('\n'.join(buf))
print('syriac', sum(len(x) for x in buf))

# --- Egyptian: hierojax texts
eg=['BritishMuseumEA101','BritishMuseumEA162','BritishMuseumEA562','TutankhamunCoffin','TutankhamunGoldMask',
    'CT160s2p','CT404b5c','LouvreE25550','LouvreN3026','OBerlin12398','OCairo25338','OGardiner4','ODM118','Kah10']
egbuf=[]
for e in eg:
    p=f'src/hiero_{e}.html'
    get(f'https://nederhof.github.io/hierojax/texts/{e}.html', p)
    d=open(p,encoding='utf-8',errors='replace').read()
    egbuf += runs(d,0x13000,0x1342F,1)
open('plain/egyptian-hieroglyphs.txt','w',encoding='utf-8').write('\n'.join(egbuf))
print('egyptian runs',len(egbuf),'chars',sum(len(x) for x in egbuf))

# --- Runic: cltk corpus + wiki
rb=[]
for f in ['src/runes_denmark.py','src/runes_norway.py','src/runes_sweden.py']:
    d=open(f,encoding='utf-8',errors='replace').read()
    rb += runs(d,0x16A0,0x16FF,3)
rb += [open('src/runic_rok.txt',encoding='utf-8').read(), open('src/runic_jelling.txt',encoding='utf-8').read()]
open('plain/runic.txt','w',encoding='utf-8').write('\n'.join(rb))
print('runic runs',len(rb),'chars',sum(len(x) for x in rb))
