# فحص الصعود المقيد بالتعددية على مشفّرات جديدة تمامًا عند λ=10 — الدوري الإيطالي — 2026-12-17 [من الشات]

الحكم أيوه على معيار القفل في المشفّرات الأربعة وبند القتل ما اشتغلش، لأن X بسطه يساوي مقامه في كل مشفّر يعني 100 في المية فوق معيار 90 في المية. [استنتاجي]
اتفتح GitHub NoraaMahdy/voynich-research قبل أي ملف محلي واتقرا README والتقسيم وdecisions وregister وآخر commits وoutputs ذات الصلة، والتقسيم ميوز دورية إيطالي وآخر commit ظاهر 83e770c606418e812e73b875d687388dae4a295b لقراري اسم حكم K3 واتفاقيتَي المساواة. [من الشات]
قرارا نورا محسومان ومسجلان قبل التشغيل وهما INVALID-K3 مع مراجعة بشرية لما K3 يضرب قبل A3، واتفاقيتا المساواة قاعدة صريحة فجوة 0.04 بالضبط عتبتها 0.01 وفرق يساوي العتبة بالضبط ضرب K3. [من الشات]
القفل اتكتب قبل القياس في voynich-italian-periodic-k1-constrained-validation-lock-20261217.md والمشفّرات والإزاحات والبذور ومعيار X ببسط ومقام لكل مشفّر وبند القتل اتحددوا فيه قبل القياس. [من الشات]
λ ثابتة تساوي 10 وقيم الصعود كلها قيم قفل m4 حرفيًا والحركة الوحيدة تبديل خليتين جوه موضع واحد من خريطة التكرار، فتعددية حروف كل موضع محفوظة في كل لحظة. [من الشات]

## القياسات ببسط ومقام [من الشات]
| المشفّر | X بسط | X مقام | X | خلايا صحيحة | بدايات الحقيقة | حفظ التعددية | X البداية الخام بسط على مقام |
|---|---:|---:|---:|---:|---:|---:|---|
| مانزوني m1 إزاحات [1, 9, 22, 30, 5] | 1,017,617 | 1,017,617 | 100 في المية | 155 على 155 | 40 على 100 | 100 على 100 | 109,730 على 1,017,617 |
| مانزوني m2 إزاحات [11, 27, 3, 19, 24] | 1,017,617 | 1,017,617 | 100 في المية | 155 على 155 | 29 على 100 | 100 على 100 | 75,184 على 1,017,617 |
| دانتي d1 إزاحات [14, 29, 8, 21, 2] | 402,795 | 402,795 | 100 في المية | 155 على 155 | 100 على 100 | 100 على 100 | 402,795 على 402,795 |
| دانتي d2 إزاحات [26, 12, 17, 0, 23] | 402,795 | 402,795 | 100 في المية | 155 على 155 | 100 على 100 | 100 على 100 | 402,795 على 402,795 |

أفضل خريطة في كل مشفّر مطابقة للحقيقة خلية بخلية 155 على 155 وحروفها المختلفة 21 على 21 وأكبر نصيب حرف فيها 10 على 155. [من الشات]
أفضل J في m1 هو ‎-510,514.203854 من البداية 3 بإزعاج 8 تبديلات، وفي m2 هو ‎-511,299.895984 من البداية 5 بإزعاج 16 تبديلًا، وفي d1 هو ‎-202,269.200048 من البداية 1 الخام، وفي d2 هو ‎-203,222.789468 من البداية 1 الخام، وكلها J الخريطة الحقيقية نفسه. [من الشات]
توزيع بدايات الحقيقة على مقادير الإزعاج 0 و4 و8 و16 و24 هو في m1 صفر و5 و11 و10 و14 على 20 لكل مقدار، وفي m2 صفر و3 و6 و8 و12 على 20، وفي d1 عشرون على 20 عند كل مقدار، وفي d2 عشرون على 20 عند كل مقدار. [من الشات]
البداية الخام من خريطة التكرار من غير إزعاج وصلت للحقيقة كاملة في مشفّري دانتي، ووقفت بعيد في مشفّري مانزوني عند 21 خلية صحيحة على 155 في m1 و17 على 155 في m2. [من الشات]
مفيش تشغيل مخطوط ومفيش تغيير في v22 أو v24 ومفيش كتابة على GitHub أو register. [من الشات]

## تقييم الخطوة والخطوة الجاية [من الشات]
تقييم الخطوة إن الصعود المقيد بقيم قفل m4 استرجع الحقيقة كاملة في أربعة مشفّرات جديدة تمامًا، اتنين مانزوني واتنين دانتي، بعد ما كان الاسترجاع الكامل ثابتًا على m4 وحده. [استنتاجي]
النتيجة مش محسومة كقاعدة إصلاح عامة ومش خيط إيجابي، لأن الحكم بيقلب بتغيير معامل واحد وهو إزعاج البدايات فعند صفر تبديل بدايات الحقيقة في مانزوني صفر على 20 في المشفّرين، ولأن الوصول في مانزوني من 29 إلى 40 بداية على 100 بس. [استنتاجي]
مفيش خيط إيجابي محسوم من الخطوة دي، والثابت المقاس إن أفضل خريطة من 100 بداية مقيدة وصلت للحقيقة 155 على 155 في المشفّرات الأربعة كلها عند λ تساوي 10 وإن التعددية اتحفظت 400 على 400 بداية. [استنتاجي]
الخطوة الجاية تبدأ فورًا داخل الدوري الإيطالي بس وهي إدخال الصعود المقيد ده في مواصفة التشغيل الجاي وسكربته بقيم القفل دي وفحص التوصيلة قبل أي تشغيل مخطوط. [من الشات]

## القائمة الأخيرة الواحدة — تعريفات تنفيذية جديدة اخترتها بقيمة واحدة وسبب [من الشات]
1. أربعة مشفّرات جديدة اتنين مانزوني واتنين دانتي بترتيبات إزاحة لم تستعمل، لأن مشفّرًا واحدًا لكل متن ما بيفصلش أثر الإزاحة والبذرة عن أثر المتن. [استنتاجي]
2. لاحقات البذور k1conval-m1 وk1conval-m2 وk1conval-d1 وk1conval-d2 للبناء والتقسيم وبذور البدايات، لأنها لم تستعمل فمفيش عضوية ولا مسار معاد. [استنتاجي]
3. نموذج دانتي لمشفّري مانزوني ونموذج مانزوني لمشفّري دانتي، لأن النموذج من متن المشفّر نفسه كان هيبقى تسريبًا. [استنتاجي]
4. قيم الصعود كلها قيم قفل m4 حرفيًا من غير أي ضبط جديد، لأن تغيير أي قيمة كان هيخلط أثر المشفّر الجديد بأثر ضبط جديد. [استنتاجي]

## سكربت القياس حرفيًا [من الشات]
نواة C هي نواة قفل m4 نفسها حرفيًا وهاشها f8cacfe2595f03dc9af114efe2203df0606a108344f150bf16f20722073961ea ونصها الكامل مضمّن في voynich-italian-periodic-k1-m4-constrained-20261216.md، وسكربت تجهيز المدخلات هاشه 825d746eb5b69503f1a560c194d66490b9dfd95ea5022bd6fbd482ea76e087e1 وسكربت التقييم هاشه b800b916da7d297b0cb4fa8c6fedba9057a679d9b1da2ccdccf8ba044f42abd2. [من الشات]
هاشات النواتج الخام هي m1 تساوي f5036123107d0cd4f9cd62abff7badcad5626b74e5c47b3886ac2771f4809e77 وm2 تساوي 7149ff15f903589e971b2b69ede498c545abded835444c3aec15fc47db37ec6b وd1 تساوي ee6746abe58739bcc476d2d6492a80b94a4a4ce061439a9ef3a0ad64a4f5f33f وd2 تساوي a5a055dbbf2a66b80df27be7852a054fe5ec8c008a121e8c86ba478247053ca3 وكل ناتج 103 سطر. [من الشات]
الناتج الخام الأساسي هو MULTCHECK 100 على 100 في المشفّرات الأربعة وX الأفضل بسطه يساوي مقامه في كل مشفّر وبدايات حقيقة 40 و29 و100 و100 على 100. [من الشات]

### سكربت تجهيز المدخلات حرفيًا [من الشات]
```python
import hashlib, struct, collections, unicodedata, json, math, sys
HOME='/home/hatch'; ITALIAN="abcdefghilmnopqrstuvz"; IT={c:i for i,c in enumerate(ITALIAN)}
CONTROL_UNITS=["a_A","a_B","b","c_A","c_B","d","e_A","e_B","f","g","h","i_A","i_B","l_A","l_B","m","n_A","n_B","o_A","o_B","p","q","r_A","r_B","s_A","s_B","t_A","t_B","u","v","z"]
DUPLICATED=set("aeionrtslc")
CIPHERS={
 'm1':dict(text='manzoni',model='dante',shifts=[1,9,22,30,5],suffix='k1conval-m1'),
 'm2':dict(text='manzoni',model='dante',shifts=[11,27,3,19,24],suffix='k1conval-m2'),
 'd1':dict(text='dante',model='manzoni',shifts=[14,29,8,21,2],suffix='k1conval-d1'),
 'd2':dict(text='dante',model='manzoni',shifts=[26,12,17,0,23],suffix='k1conval-d2'),
}
def sha(b): return hashlib.sha256(b).hexdigest()
def load(name):
    if name=='manzoni':
        raw=open(f'{HOME}/workspace/user/files/manzoni_1840_clean_D-76233f8f.txt','rb').read()
        assert sha(raw)=="cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678"
    else:
        raw=open(f'{HOME}/workspace/user/files/dante_petrocchi_commedia_clean_D-aa74330e.txt','rb').read()
        assert sha(raw)=="a14cf6079a71b2c97c6819ee7c4978de2b11415fda34675503e20294f7a26cd1"
    return [l.split() for l in raw.decode().splitlines()]
TEXTS={n:load(n) for n in ('manzoni','dante')}
def ctx_code(prev):
    if not prev: return 0
    if len(prev)==1: return 1+prev[0]
    if len(prev)==2: return 22+prev[0]*21+prev[1]
    return 463+prev[0]*441+prev[1]*21+prev[2]
def model_bytes(lines):
    counts=collections.Counter(); totals=collections.Counter()
    for line in lines:
        for w in line:
            ids=[IT[c] for c in w]
            for i,c in enumerate(ids):
                cd=ctx_code(ids[max(0,i-3):i]); counts[(cd,c)]+=1; totals[cd]+=1
    logp=[0.0]*(9724*21)
    for cd in range(9724):
        den=totals.get(cd,0)+2.1
        for c in range(21): logp[cd*21+c]=math.log2((counts.get((cd,c),0)+0.1)/den)
    return struct.pack("<%dd"%len(logp),*logp),logp
MODELS={}
for n in ('manzoni','dante'):
    mb,logp=model_bytes(TEXTS[n]); MODELS[n]=(mb,logp)
    open(f'/tmp/k1conval_model_{n}.bin','wb').write(mb)
assert sha(MODELS['dante'][0])=="844af4ee73d6f8ef25ebe47660bb44b7a90ec1799266c9925e8c09a8c2d13f3d"
def normalize_word(w):
    w=unicodedata.normalize("NFD",w.lower())
    return "".join(c for c in w if unicodedata.category(c)!="Mn")
freq=f"{HOME}/workspace/goals/voynich-language-solution-nightly-reading-work/hidden_files/v24-run/inputs/it_full.txt"
real=[]; seen=set()
for line in open(freq,encoding="utf-8",errors="replace"):
    p=line.split()
    if not p: continue
    w=normalize_word(p[0])
    if w and all(c in IT for c in w) and w not in seen:
        seen.add(w); real.append(w)
        if len(real)>=20000: break
assert len(real)==20000 and sha(("\n".join(real)+"\n").encode())=="7d46cd6b35a095750ce85b82ecafb2bab1beb028d841d46e5643538c671ca9e7"
open('/tmp/k1conval_words.txt','w').write("\n".join(real)+"\n")
cidx={u:i for i,u in enumerate(CONTROL_UNITS)}
meta={}
for cid,cfg in CIPHERS.items():
    lines=TEXTS[cfg['text']]; SHIFTS=cfg['shifts']; SUFFIX=cfg['suffix']
    words=[]; gl=0
    for li,line in enumerate(lines):
        for w in line:
            cells=[]
            for ch in w:
                if ch in DUPLICATED:
                    variant=hashlib.sha256((str(gl)+SUFFIX).encode()).digest()[-1]%2
                    name=f"{ch}_{'B' if variant else 'A'}"
                else: name=ch
                unit=(cidx[name]+SHIFTS[gl%5])%31
                cells.append((gl%5)*31+unit); gl+=1
            words.append((li,tuple(cells),w))
    N=len(lines); n_res=(3*N+10)//20; n_learn_c=(7*(N-n_res)+5)//10
    ordered=sorted(range(N),key=lambda i:(sha((str(i)+SUFFIX).encode()),i))
    split={}
    for i in ordered[:n_res]: split[i]=2
    for i in ordered[n_res:n_res+n_learn_c]: split[i]=0
    for i in ordered[n_res+n_learn_c:]: split[i]=1
    types=collections.Counter(cells for li,cells,w in words if split[li]==0)
    with open(f'/tmp/k1conval_types_{cid}.bin','wb') as f:
        f.write(struct.pack('<i',len(types)))
        for cells,cnt in types.items():
            f.write(struct.pack('<ii',cnt,len(cells))); f.write(struct.pack('<%dB'%len(cells),*cells))
    learn_words=sum(types.values()); n_learn=sum(cnt*len(cells) for cells,cnt in types.items())
    cellcnt=[0]*155
    for cells,cnt in types.items():
        for c in cells: cellcnt[c]+=cnt
    logp=MODELS[cfg['model']][1]
    multiset=[]
    for ch in ITALIAN: multiset += [IT[ch]]*(2 if ch in DUPLICATED else 1)
    ranked=sorted(multiset,key=lambda L:(-logp[L],L))
    base=[0]*155
    for p in range(5):
        cells_sorted=sorted(range(p*31,(p+1)*31),key=lambda c:(-cellcnt[c],c))
        for c,L in zip(cells_sorted,ranked): base[c]=L
    open(f'/tmp/k1conval_base_{cid}.bin','wb').write(bytes(base))
    seeds=[int.from_bytes(hashlib.sha256(f"42|k1conval|{cid}|freq|{r}".encode()).digest()[:8],'big') for r in range(1,101)]
    open(f'/tmp/k1conval_seeds_{cid}.bin','wb').write(struct.pack('<100Q',*seeds))
    with open(f'/tmp/k1conval_eval_{cid}.bin','wb') as f:
        f.write(struct.pack('<i',len(words)))
        for li,cells,w in words:
            f.write(struct.pack('<i',len(cells))); f.write(struct.pack('<%dB'%len(cells),*cells))
            f.write(struct.pack('<%dB'%len(w),*[IT[ch] for ch in w]))
    true=[IT[CONTROL_UNITS[(u-SHIFTS[p])%31].split('_')[0]] for p in range(5) for u in range(31)]
    # true J on learn types
    realset=set(real); Jt=0.0; hits=0
    for cells,cnt in types.items():
        dec=''.join(ITALIAN[true[c]] for c in cells)
        ids=[IT[ch] for ch in dec]
        s=sum(logp[ctx_code(ids[max(0,i-3):i])*21+ids[i]] for i in range(len(ids)))
        h=1 if dec in realset else 0
        Jt+=cnt*(s+10*h); hits+=cnt*h
    meta[cid]=dict(types=len(types),learn_words=learn_words,n_learn=n_learn,den=gl,
        base_hash=sha(bytes(base)),base_ok=sum(1 for a,b in zip(base,true) if a==b),
        model=cfg['model'],model_hash=sha(MODELS[cfg['model']][0]),trueJ=Jt,true_hits=hits)
print(json.dumps(meta,ensure_ascii=False,indent=1))
open('/tmp/k1conval_meta.json','w').write(json.dumps(meta))
```

### سكربت التقييم حرفيًا [من الشات]
```python
import struct, collections, hashlib, json
ITALIAN="abcdefghilmnopqrstuvz"
UNITS=["a_A","a_B","b","c_A","c_B","d","e_A","e_B","f","g","h","i_A","i_B","l_A","l_B","m","n_A","n_B","o_A","o_B","p","q","r_A","r_B","s_A","s_B","t_A","t_B","u","v","z"]
CIPHERS={'m1':[1,9,22,30,5],'m2':[11,27,3,19,24],'d1':[14,29,8,21,2],'d2':[26,12,17,0,23]}
meta=json.load(open('/tmp/k1conval_meta.json'))
out={}
for cid,shifts in CIPHERS.items():
    true=[ITALIAN.index(UNITS[(u-shifts[p])%31].split('_')[0]) for p in range(5) for u in range(31)]
    lines=open(f'/tmp/k1conval_out_{cid}.txt').read().splitlines()
    rows=[]
    for l in lines:
        if l.startswith('start '):
            q=l.split(); rows.append(dict(src=int(q[1]),jitter=int(q[3]),J=float(q[7]),hits=int(q[11]),sweeps=int(q[13]),moves=int(q[15])))
    tj=meta[cid]['trueJ']
    truth=[r for r in rows if abs(r['J']-tj)<1e-3]
    byjit={}
    for r in rows:
        a=byjit.setdefault(r['jitter'],[0,0]); a[1]+=1
        if abs(r['J']-tj)<1e-3: a[0]+=1
    best=[l for l in lines if l.startswith('BEST')][0]
    bmap=[int(x) for x in best.split(' map ')[1].split(',')]
    raw=[l for l in lines if l.startswith('RAWBASE')][0]
    rmap=[int(x) for x in raw.split(' map ')[1].split(',')]
    data=open(f'/tmp/k1conval_eval_{cid}.bin','rb').read(); off=0
    nw=struct.unpack_from('<i',data,off)[0]; off+=4; words=[]
    for _ in range(nw):
        ln=struct.unpack_from('<i',data,off)[0]; off+=4
        cells=list(data[off:off+ln]); off+=ln
        tids=list(data[off:off+ln]); off+=ln
        words.append((cells,tids))
    def ev(mp):
        x=sum(1 for cells,tids in words for c,t in zip(cells,tids) if mp[c]==t)
        den=sum(len(c) for c,t in words); cnt=collections.Counter(mp)
        return dict(x_num=x,x_den=den,x_pct=100*x/den,cells_ok=sum(1 for a,b in zip(mp,true) if a==b),
            distinct=len(cnt),maxshare=max(cnt.values()),map_eq_true=mp==true)
    out[cid]=dict(meta=meta[cid],n_starts=len(rows),truth_starts=len(truth),
        truth_srcs=[r['src'] for r in truth],by_jitter={str(k):v for k,v in sorted(byjit.items())},
        mult=[l for l in lines if l.startswith('MULTCHECK')],
        best_line=best.split(' map ')[0],best=ev(bmap),rawbase=ev(rmap),
        out_hash=hashlib.sha256(open(f'/tmp/k1conval_out_{cid}.txt','rb').read()).hexdigest(),
        out_lines=len(lines))
print(json.dumps(out,ensure_ascii=False,indent=1))
open('/tmp/k1conval_summary.json','w').write(json.dumps(out))
```
