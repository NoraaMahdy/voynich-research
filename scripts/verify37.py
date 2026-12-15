#!/usr/bin/env python3
"""Are the block-confined frequent words the same words that mark a section?"""
import sys, re, json
from collections import Counter, defaultdict
sys.path.insert(0,'/downloads/scripts')
from invariants import su
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'I':g('I'),'Q':g('Q'),'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
lines=[L for p in pages for L in p['lines']]
bs=40; blocks=[lines[i:i+bs] for i in range(0,len(lines)-bs+1,bs)]
bc=[Counter(w for L in b for w in L) for b in blocks]
spec=[]
for c in bc:
    for w,n in c.items():
        if n<5: continue
        if sum(1 for d in bc if d.get(w,0)>=5)==1: spec.append(w)
spec=Counter(spec)
print("block-specific frequent types:",len(spec),"tokens:",sum(spec.values()))
# section-specific (from verify27 logic): word present in >=3 in only one of H/B/S/P
sec=defaultdict(Counter)
for p in pages: sec[p['I']].update(w for L in p['lines'] for w in L)
def sectypes(w):
    return [d for d in ('H','B','S','P') if sec[d].get(w,0)>=3]
sec_spec={w for w in sec['H'] if len(sectypes(w))==1}
for d in ('B','S','P'):
    sec_spec |= {w for w in sec[d] if len(sectypes(w))==1}
inter=set(spec)&sec_spec
print(f"section-specific types (any section): {len(sec_spec)}")
print(f"overlap with block-specific: {len(inter)} = {100*len(inter)/len(spec):.1f}% of block-specific types")
print("top block-specific words:",[w for w,_ in spec.most_common(25)])
# which section do they belong to
cnt=Counter()
for w in inter:
    for d in ('H','B','S','P'):
        if sec[d].get(w,0)>=3: cnt[d]+=1
print("overlap by section:",dict(cnt))
json.dump(dict(block_types=len(spec),block_tokens=sum(spec.values()),sec_types=len(sec_spec),
               overlap=len(inter),overlap_pct=round(100*len(inter)/len(spec),1),
               by_section=dict(cnt),top=[w for w,_ in spec.most_common(25)]),
          open('/downloads/work/verify37.json','w'),ensure_ascii=False,indent=1)
