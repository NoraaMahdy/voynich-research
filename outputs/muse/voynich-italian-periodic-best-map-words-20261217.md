# نتيجة فحص كلمات أفضل خريطة مخطوط — 2026-12-17

الحكم لا وبند القتل اشتغل، لأن نسبة المخطوط 2013 على 8273 أصغر من نسبة ضابط المعايرة 2667 على 8273 وإن كانت أكبر من نسبة ضابط البار 1086 على 8273. [استنتاجي]

## الأرقام

- فك أفضل خريطة مخطوط، الصعود 55 عند طول 5 وδ تساوي 0.01، ادى كلمات حقيقية 2013 على 8273 يعني 0.24332164873685483 في مجموعة الاختيار بقائمة top-20k المسجلة. [من الشات]
- فك أفضل ضابط بار متماثل، الضابط 65 بصعوده 1305 ودرجته ‎-107155.99835334354 بت على مقام 37,597، ادى 1086 على 8273 يعني 0.13127039767919738 بنفس القائمة والمجموعة. [من الشات]
- فك ضابط المعايرة صاحب أعلى max، الضابط 1 بصعوده 2016 ودرجته ‎-109863.61392740103 بت على مقام 37,597، ادى 2667 على 8273 يعني 0.3223739876707361 بنفس القائمة والمجموعة. [من الشات]
- درجة خريطة المخطوط نفسها ‎-110101.71162734479 بت على مقام 37,597 وهي أوطى من درجتي الضابطين. [من الشات]

## حساسية حجم القائمة

- عند أول 10000 من نفس القائمة النسب هي مخطوط 1345 على 8273 وبار 809 على 8273 ومعايرة 1741 على 8273 فالحكم لا زي ما هو. [من الشات]
- عند أول 5000 من نفس القائمة النسب هي مخطوط 843 على 8273 وبار 809 على 8273 ومعايرة 760 على 8273 فالحكم بيقلب لأيوه. [من الشات]
- عشان الحكم بيقلب بتغيير حجم القائمة وحده فالنتيجة مش محسومة كقاعدة عامة ومش خيط إيجابي. [استنتاجي]

## تقييم الخطوة

- الثابت المقاس إن فك خريطة المخطوط بيطلع كلمات من القائمة بنسبة 2013 على 8273 أعلى من أقوى ضابط بار متماثل 1086 على 8273 لكن أوطى من ضابط معايرة واحد 2667 على 8273، فالنسبة لوحدها مش إشارة قراءة. [استنتاجي]
- مفيش خيط إيجابي محسوم من الخطوة دي ومفيش ادعاء قراءة ولا ترجمة. [استنتاجي]
- الخطوة الجاية تبدأ فورًا وهي رتبة نسبة المخطوط جوه توزيع نسب أفضل خرائط ضوابط البار الخمسة والتسعين وضوابط المعايرة الخمسة كلهم من الملفات المسجلة قبل أي تشغيل جديد. [استنتاجي]

## قائمة أخيرة واحدة

- خريطة المخطوط الصعود 55 لأنها manuscript_max، وضابط البار صاحب أعلى أفضل عشرين لأنه أقوى مقارنة متماثلة، وضابط المعايرة صاحب أعلى max لأنه أقوى معايرة، وكل خريطة تفك بياناتها هي لأن الضوابط وحدات مخلوطة بنفس المواضع، والطور موضع عام modulo 5 لأنه طور المحرك المسجل، والقائمة top-20k بهاشها المسجل لأنها قائمة Y، والحساسية أول 5000 وأول 10000 لأن حجم القائمة هو المعامل الواحد الممكن. [استنتاجي]

## الناتج الخام

```text
bar controls 95 cal controls 5
best_bar control 65 ascent 1305 bits -107155.99835334354 role bar dataset control65
best_cal control 1 ascent 2016 bits -109863.61392740103 role calib dataset control1
ms ascent 55 bits -110101.71162734479 role ms_final
manuscript55 top 20000 2013 / 8273 = 0.24332164873685483
manuscript55 top 10000 1345 / 8273 = 0.16257705789919014
manuscript55 top 5000 843 / 8273 = 0.10189773963495709
bar65 top 20000 1086 / 8273 = 0.13127039767919738
bar65 top 10000 809 / 8273 = 0.09778798501148314
bar65 top 5000 809 / 8273 = 0.09778798501148314
cal1 top 20000 2667 / 8273 = 0.3223739876707361
cal1 top 10000 1741 / 8273 = 0.21044361174906323
cal1 top 5000 760 / 8273 = 0.09186510334824127
```

## سكربت القياس حرفيًا

```python
import collections, csv, hashlib, json, re, unicodedata
from pathlib import Path
HOME=Path.home(); RN=HOME/"workspace/research_notes"
ITALIAN="abcdefghilmnopqrstuvz"; COMPOUNDS=("cth","ckh","cph","cfh","ch","sh")
def sha_text(t): return hashlib.sha256(t.encode()).hexdigest()
def clean_words(text):
    text=re.sub(r"<[^>]*>","",text); text=re.sub(r"\{[^}]*\}","",text)
    text=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",text); text=re.sub(r"@\d+;?","",text)
    text=re.sub(r"[.,\-]"," ",text); text=re.sub(r"[^A-Za-z ]","",text)
    return [w for w in text.split() if w]
def units_of(word):
    out,i=[],0
    while i<len(word):
        for c in COMPOUNDS:
            if word.startswith(c,i): out.append(c); i+=len(c); break
        else: out.append(word[i]); i+=1
    return out
zl=HOME/"workspace/voynich/test13/ZL3b-n.txt"; rows=[]
for line in zl.read_text(encoding="utf-8").splitlines():
    m=re.match(r"<([^,>]+),([^>]+)>\s*(.*)",line)
    if m:
        locus,typ,raw=m.groups(); words=clean_words(raw)
        if typ in ("@P0","+P0") and len(words)>=4:
            rows.append(dict(locus=locus,words=words,word_units=[units_of(w) for w in words],page=locus.split(".")[0]))
unit_counts=collections.Counter(u for r in rows for w in r["word_units"] for u in w)
UNIT_LIST=sorted(unit_counts); UIDX={u:i for i,u in enumerate(UNIT_LIST)}
assert len(rows)==3690 and sum(len(r["words"]) for r in rows)==32396 and sum(unit_counts.values())==146741 and len(UNIT_LIST)==31
page_section={}
with (HOME/"workspace/user/files/section-map-pages-ab568f6e.csv").open(newline="",encoding="utf-8") as f:
    for rec in csv.DictReader(f): page_section[rec["page"]]=rec["section"]
for r in rows: r["section"]=page_section[r["page"]]
by_section=collections.defaultdict(list)
for idx,r in enumerate(rows): by_section[r["section"]].append(idx)
split_of={}
for section,idxs in by_section.items():
    ordered=sorted(idxs,key=lambda i:(sha_text(rows[i]["locus"]+"42"),rows[i]["locus"]))
    sec_words=sum(len(rows[i]["words"]) for i in idxs)
    n_res=0 if sec_words<200 else (3*len(idxs)+10)//20
    rest=ordered[n_res:]; n_learn=(7*len(rest)+5)//10
    for i in ordered[:n_res]: split_of[i]=2
    for i in rest[:n_learn]: split_of[i]=0
    for i in rest[n_learn:]: split_of[i]=1
positions=[]; word_global=0; word_split=[]
for li,r in enumerate(rows):
    for wu in r["word_units"]:
        for pi,u in enumerate(wu):
            positions.append(dict(unit=UIDX[u],global_=len(positions),pos=pi,line=li,word=word_global,split=split_of[li]))
        word_split.append(split_of[li]); word_global+=1
word_unit_ids=[[UIDX[u] for u in wu] for r in rows for wu in r["word_units"]]
# word start global index
starts=[]; g=0
for wu in word_unit_ids: starts.append(g); g+=len(wu)
def scrambled_units(c):
    new=[]
    for i,ids in enumerate(word_unit_ids):
        arr=list(ids)
        if len(arr)>=2:
            orig=list(arr)
            for k in range(len(arr)-1,0,-1):
                h=hashlib.sha256(f"42|control|{c}|word|{i}|{k}".encode()).digest()
                r=int.from_bytes(h[:8],"big")%(k+1); arr[k],arr[r]=arr[r],arr[k]
            if arr==orig and len(set(arr))>1: arr=arr[1:]+arr[:1]
        new.extend(arr)
    return new
def normalize_word(w):
    w=unicodedata.normalize("NFD",w.lower())
    return "".join(c for c in w if unicodedata.category(c)!="Mn")
freq=HOME/"workspace/goals/voynich-language-solution-nightly-reading-work/hidden_files/v24-run/inputs/it_full.txt"
real_words=[]; seen=set()
for line in freq.read_text(encoding="utf-8",errors="replace").splitlines():
    parts=line.split()
    if not parts: continue
    w=normalize_word(parts[0])
    if w and all(c in ITALIAN for c in w) and w not in seen:
        seen.add(w); real_words.append(w)
        if len(real_words)>=20000: break
assert len(real_words)==20000 and real_words[-1]=="sorrida"
assert sha_text("\n".join(real_words)+"\n")=="7d46cd6b35a095750ce85b82ecafb2bab1beb028d841d46e5643538c671ca9e7"
DATA=RN/"voynich-italian-periodic-symmetric-run-20261217-data"
asc={}
for p in DATA.glob("ascent_*.json"):
    d=json.loads(p.read_text()); asc[d["id"]]=d
# bar controls 6..100 best-of-20; calibration 1..5
bar_best={}
cal_best={}
for d in asc.values():
    if d.get("control") is None: continue
    c=d["control"]
    tgt = cal_best if c<=5 else bar_best
    if c not in tgt or d["selection_bits"]>tgt[c]["selection_bits"]: tgt[c]=d
print("bar controls",len(bar_best),"cal controls",len(cal_best))
best_bar=max(bar_best.items(),key=lambda kv:kv[1]["selection_bits"])
best_cal=max(cal_best.items(),key=lambda kv:kv[1]["selection_bits"])
print("best_bar control",best_bar[0],"ascent",best_bar[1]["id"],"bits",best_bar[1]["selection_bits"],"role",best_bar[1]["role"],"dataset",best_bar[1]["dataset"])
print("best_cal control",best_cal[0],"ascent",best_cal[1]["id"],"bits",best_cal[1]["selection_bits"],"role",best_cal[1]["role"],"dataset",best_cal[1]["dataset"])
ms=asc[55]; print("ms ascent",ms["id"],"bits",ms["selection_bits"],"role",ms["role"])
def decode_rate(d, units_flat, wordset):
    mp=d["map"]; L=d["length"]; assert L==5
    num=den=0; examples=[]
    for wi,wu in enumerate(word_unit_ids):
        if word_split[wi]!=1: continue
        s=starts[wi]
        dec="".join(ITALIAN[mp[((s+pi)%L)*31+units_flat[s+pi]]] for pi in range(len(wu)))
        den+=1
        if dec in wordset:
            num+=1
            if len(examples)<10: examples.append(dec)
    return num,den,examples
ms_units=[p["unit"] for p in positions]
for name,d,units in [("manuscript55",ms,ms_units),
                     (f"bar{best_bar[0]}",best_bar[1],scrambled_units(best_bar[0])),
                     (f"cal{best_cal[0]}",best_cal[1],scrambled_units(best_cal[0]))]:
    for k in (20000,10000,5000):
        num,den,ex=decode_rate(d,units,set(real_words[:k]))
        print(name,"top",k,num,"/",den,"=",num/den,ex[:5])
```
