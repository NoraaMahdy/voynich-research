import os, re, unicodedata
# strip Latin letters from final texts; keep digits and native marks
def clean(p):
    d=open(p,encoding='utf-8').read()
    kept=[]; removed=0
    for ch in d:
        if ('A'<=ch<='Z') or ('a'<=ch<='z'):
            removed+=1; kept.append(' ')
        else:
            kept.append(ch)
    t=''.join(kept)
    t=re.sub(r'[ \t]{2,}',' ',t)
    t=re.sub(r'\n{2,}','\n',t)
    open(p,'w',encoding='utf-8').write(t)
    return removed
for f in sorted(os.listdir('plain')):
    r=clean('plain/'+f)
    print(f,'removed_latin_letters',r)
# linear-b: drop latin ids at line starts
p='plain/linear-b.txt'
lines=[l for l in open(p,encoding='utf-8').read().split('\n')]
lines=[l.split(':',1)[1].strip() if ':' in l else l for l in lines]
open(p,'w',encoding='utf-8').write('\n'.join(lines))
print(open(p,encoding='utf-8').read()[:200])
