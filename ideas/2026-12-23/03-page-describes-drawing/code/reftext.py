import re, json
lines=open('cml4.txt',encoding='utf-8',errors='replace').read().split('\n')
pat=re.compile(r'^[^A-Za-z]*([IVXLC]+)\s*[.,]?\s+HERBA\s+([A-Z][A-Z\s]+?)\s*(\d+)?\s*$')
opens=[];seen=set()
for i,l in enumerate(lines):
    m=pat.match(l)
    if m and not m.group(3):
        k=m.group(2).strip()
        if k in seen: continue
        seen.add(k); opens.append((i,m.group(1),k))
APP=re.compile(r'(Diosc\.|Plin\.|Gargil\.|Marc\.|cf\.|om\.|add\.|corr\.|coni\.|del\.|edd\.|Vind\.|cod\.|fort\.|malim)',re.I)
def running(seg):
    keep=[];drop=0
    for l in seg:
        t=l.strip()
        if len(t)<30: drop+=1; continue
        if APP.search(t): drop+=1; continue
        d=sum(ch.isdigit() for ch in t)
        if d/max(len(t),1)>0.20: drop+=1; continue
        keep.append(t)
    return keep,drop
chs={}
for k,(i,num,name) in enumerate(opens):
    end=opens[k+1][0] if k+1<len(opens) else len(lines)
    keep,drop=running(lines[i+1:end])
    chs[name]=dict(no=num,line=i+1,raw=len(lines[i+1:end]),kept=len(keep),dropped=drop,text=' '.join(keep))
json.dump(chs,open('cml4_running.json','w'),indent=1,ensure_ascii=False)
print('chapters',len(chs))

COL={
 'red':r'\brube(us|a|um|o|i|ae|is)\b|\bruber\b|\brubr(a|um|o|ae|is|i)\b|\bpunice(us|a|um|o|ae|i)\b|\bsanguine(us|a|um|o|ae|i)\b',
 'green':r'\buirid(is|e|em|es|ia|ibus)\b|\bvirid(is|e|em|es|ia|ibus)\b',
 'purple':r'\bpurpur(eus|ea|eum|eo|ei|eae)\b|\brose(us|a|um|o|ae|i)\b',
 'yellow':r'\blute(us|a|um|o|ae|i)\b|\bcroce(us|a|um|o|ae|i)\b|\bflau(us|a|um|o|ae|i)\b|\bflav(us|a|um|o|ae|i)\b|\baure(us|a|um|o|ae|i)\b',
}
MAP={ # my name -> edition chapter
 'Acorum':'VENERIA','Buglossos':None,'Argemonia':'ARGIMONIA','Gladiolus':'GLADIOLVM',
 'Marrubium':'MARRVBIVM','CapilliVeneris':'CALLITRICVM','Trumallum':None,'Narcissus':'NARCISSVS',
 'Peterion':None,'Anetum':'ANETVM','Organium':'ORIGANVS','Rubus':'RVBVS','Absinthium':'ABSINTIVM',
 'Ruta':'RVTA SILVATICA','Pastinaca':'PASTINACA SILVATICA','Asparagus':'SPARAGVS AGRESTIS',
 'Orchis':'PRIAPISCVS','Carduus':'CARDVS SILVATICVS','Apollinaris':'APOLLINARIS','Camomilla':'CAMEMELON',
 'Peonia':'PEONIA','Hedera':None,
}
rows=[]
for mine,ed in MAP.items():
    if not ed: continue
    c=chs.get(ed)
    if not c: print('MISSING CHAPTER',ed); continue
    r=dict(mine=mine,edition=ed,no=c['no'],kept=c['kept'],dropped=c['dropped'])
    for col,rx in COL.items():
        r[col]=bool(re.search(rx,c['text'],re.I))
    rows.append(r)
json.dump(rows,open('armA_text.json','w'),indent=1,ensure_ascii=False)
print(f"{'drawing':16}{'chapter':22}{'no':6}{'kept':5}"+''.join(f'{k:8}' for k in COL))
for r in rows:
    print(f"{r['mine']:16}{r['edition']:22}{r['no']:6}{r['kept']:<5}"+''.join(f"{('Y' if r[k] else '.'):8}" for k in COL))
for col in COL:
    y=sum(1 for r in rows if r[col]); print(col,'with',y,'without',len(rows)-y)
