# الخط التالت — نتيجة الاسترجاع الجزئي العام بلا مفتاح
BPS-1 SCHEMA HASH: `33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076` [من الشات]
القفل اتكتب قبل أي حساب في `voynich-line3-keyless-lock-20261215.md` وهاشه `f90cffb2184e2d5318f78f5dd0122fb6a6d9d9ef0262e83a9eeafa73f8fa0565`. [من الشات]
نوع الادعاء semantic وN يساوي 1 للمخطوط مع ضابطين إلزاميين. [من الشات]

## النتيجة
الحكم بند القتل ضرب على المحجوز، والادعاء غير مثبت بصيغة الخوارزمية المقفولة. [استنتاجي]
الضابط المعروف نجح بتطابق حرفي 100.000000% وكلمات حقيقية 100.000000% ودرجة ‎-2.811115 bits/char. [من الشات]
الضابط العشوائي ما نجحش، وكلماته الحقيقية 7.824760% ودرجته ‎-4.720699 bits/char. [من الشات]
المحجوز اتفتح بعد نجاح الضابط المعروف وفشل العشوائي بس. [من الشات]
نتيجة المحجوز كلمات حقيقية 16.353591% ودرجة ‎-3.522053 bits/char، فشرطا 50% و‎-3.0 ما اتحققوش. [من الشات]
تدريب المخطوط 3073 سطر و26061 كلمة و116737 وحدة، والمحجوز 617 سطر و6335 كلمة و30004 وحدة. [من الشات]
أحسن بداية للمخطوط رقم 17 بدرجة تدريب ‎-3.393584 bits/char. [من الشات]
انحراف مسجل: نص الضابط المعروف آخر 20% من دانتي طلع 80183 وحدة بس، أقل من وحدات تدريب المخطوط 116737، فاتستعمل كله بدل قصه لعدد أكبر مش موجود. [من الشات]
المحجوز بقى مفتوح بعد التقييم ده، فما ينفعش يتعامل كمحجوز نضيف لاختبار جاي بنفس الصفحات. [استنتاجي]

## تقييم الخطوة
النتيجة الإيجابية في الخيط إن نفس الخوارزمية استرجعت النص المعروف المشفر بالمفتاح المعروف استرجاعًا كاملًا وفشلت على العشوائي، فالفحص نفسه كان قادر يفرق. [استنتاجي]
فشل المخطوط على المحجوز بيقفل صيغة الخريطة الكتير-لواحد بلا دورة على إيطالية دانتي، ومش بيقفل كل استرجاع جزئي ممكن. [استنتاجي]
الخطوة الجاية المقترحة من غير تشغيلها قفل جديد بمحجوز جديد وخوارزمية مختلفة معلنة قبل أي حساب، مع نفس شرطي الضابط المعروف والعشوائي. [استنتاجي]
تاريخ حسم المتن البديل 2026-12-28 ودانتي كان كافيًا لتشغيل الصيغة المقفولة دي. [من الشات]

## السكربت حرفيًا — Python
```python
#!/usr/bin/env python3
print('BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076')
import collections, hashlib, json, math, random, re, struct, subprocess, sys
from pathlib import Path
HOME=Path.home(); WORK=HOME/'workspace/goals/voynich-language-solution-nightly-reading-work/hidden_files/line3'
ALPHA='abcdefghilmnopqrstuvz'; AIDX={c:i for i,c in enumerate(ALPHA)}
HELD={'f108r','f108v','f111r','f111v','f112r','f112v','f113r','f113v','f114r','f114v','f115r','f115v','f116r','f116v'}
COMPOUNDS=('cth','ckh','cph','cfh','ch','sh'); KEPT={'@P0','+P0'}
def clean_words(text):
    text=re.sub(r'<[^>]*>','',text); text=re.sub(r'\{[^}]*\}','',text)
    text=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',text); text=re.sub(r'@\d+;?','',text)
    text=re.sub(r'[.,\-]',' ',text); text=re.sub(r'[^A-Za-z ]','',text)
    return [w for w in text.split() if w]
def units(word):
    out=[];i=0
    while i<len(word):
        for c in COMPOUNDS:
            if word.startswith(c,i): out.append(c);i+=len(c);break
        else: out.append(word[i]);i+=1
    return out
def parse_ms():
    rows=[]
    for line in (HOME/'workspace/voynich/test13/ZL3b-n.txt').read_text(encoding='utf-8').splitlines():
        m=re.match(r'<([^,>]+),([^>]+)>\s*(.*)',line)
        if m:
            locus,typ,text=m.groups(); words=clean_words(text)
            if typ in KEPT and len(words)>=4: rows.append((locus,words))
    return rows
def dante_lines():
    txt=(HOME/'workspace/user/files/dante_petrocchi_commedia_clean_D-aa74330e.txt').read_text(encoding='utf-8')
    return [[w for w in line.split() if w and all(c in AIDX for c in w)] for line in txt.splitlines()]
def model_tables(lines):
    counts=[collections.Counter() for _ in range(4)]; ctx=[collections.Counter() for _ in range(4)]
    for words in lines:
        for w in words:
            ids=[AIDX[c] for c in w]
            for i,x in enumerate(ids):
                for L in range(4):
                    if i>=L:
                        c=tuple(ids[i-L:i]); counts[L][(c,x)]+=1; ctx[L][c]+=1
    tables=[]
    for L in range(4):
        size=21**L; tab=[0.0]*(size*21)
        for code in range(size):
            c=[]; z=code
            for _ in range(L): c.append(z%21);z//=21
            c=tuple(reversed(c)); denom=ctx[L][c]+2.1
            for x in range(21): tab[code*21+x]=math.log2((counts[L][(c,x)]+0.1)/denom)
        tables.append(tab)
    return tables
def write_model(path,tables):
    with open(path,'wb') as f:
        for tab in tables: f.write(struct.pack('<%dd'%len(tab),*tab))
def write_words(path,words):
    with open(path,'wb') as f:
        f.write(struct.pack('<i',len(words)))
        for w in words: f.write(struct.pack('<i',len(w))); f.write(bytes(w))
def run_engine(name,words,tables):
    wp=WORK/(name+'.bin'); mp=WORK/(name+'_model.bin')
    write_words(wp,words); write_model(mp,tables)
    seeds=[str(int.from_bytes(hashlib.sha256(f'42|line3|restart|{j}'.encode()).digest()[:8],'big')) for j in range(1,21)]
    out=subprocess.check_output([str(WORK/'ascent'),str(wp),str(mp)]+seeds,text=True)
    print(name+'_ENGINE_RAW'); print(out.strip())
    best=None
    for line in out.splitlines():
        p=line.split()
        if p and p[0]=='RESTART':
            rec={'restart':int(p[1]),'seed':p[2],'sweeps':int(p[3]),'score':float(p[4]),'map':[int(x) for x in p[5].split(',')]}
            if best is None or rec['score']>best['score']: best=rec
    return best
def decode(words,mp): return [''.join(ALPHA[mp[u]] for u in w) for w in words]
def score_words(decoded,tables):
    total=0.0;n=0
    for w in decoded:
        ids=[AIDX[c] for c in w]
        for i,x in enumerate(ids):
            L=min(3,i); code=0
            for c in ids[i-L:i]: code=code*21+c
            total+=tables[L][code*21+x];n+=1
    return total/n if n else float('nan')
def real_rate(decoded,dictionary):
    return 100.0*sum(w in dictionary for w in decoded)/len(decoded) if decoded else 0.0

rows=parse_ms(); train_rows=[r for r in rows if r[0].split('.')[0] not in HELD]
unit_list=sorted({u for _,ws in train_rows for w in ws for u in units(w)})
# Held-out units may contain a unit absent in training; inventory is fixed 31 from gate, but do not inspect held-out here.
# Use training inventory for controls/manuscript training; report size. If <31, unseen held-out units are handled only after controls.
uidx={u:i for i,u in enumerate(unit_list)}; nunits=len(unit_list)
train_words=[[uidx[u] for u in units(w)] for _,ws in train_rows for w in ws]
train_units=sum(len(w) for w in train_words)
print(f'manuscript_train_lines={len(train_rows)} train_words={len(train_words)} train_units={train_units} train_unit_inventory={nunits}')
print('unit_list='+','.join(unit_list))
dlines=dante_lines(); dall=[w for ws in dlines for w in ws]; dictionary=set(dall)
split=int(len(dlines)*0.8); model80=model_tables(dlines[:split]); model_full=model_tables(dlines)
print(f'dante_words={len(dall)} dante_types={len(dictionary)} dante_split_line={split}')
# Known control: last 20% Dante, truncate to train_units letters, encode to 31 categories.
control_units_order=['a_A','a_B','b','c_A','c_B','d','e_A','e_B','f','g','h','i_A','i_B','l_A','l_B','m','n_A','n_B','o_A','o_B','p','q','r_A','r_B','s_A','s_B','t_A','t_B','u','v','z']
variants={}
for i,name in enumerate(control_units_order): variants.setdefault(name[0],[]).append(i)
known_words=[]; known_plain=[]; pos=0
for ws in dlines[split:]:
    for w in ws:
        if pos>=train_units: break
        enc=[]
        for c in w:
            if pos>=train_units: break
            opts=variants[c]; v=int.from_bytes(hashlib.sha256((str(pos)+'42').encode()).digest()[:8],'big')%len(opts)
            enc.append(opts[v]); pos+=1
        if enc: known_words.append(enc); known_plain.append(w[:len(enc)])
    if pos>=train_units: break
print(f'known_control_words={len(known_words)} known_control_units={sum(len(w) for w in known_words)}')
known_best=run_engine('known',known_words,model80)
known_dec=decode(known_words,known_best['map'])
match=sum(a==b for dw,pw in zip(known_dec,known_plain) for a,b in zip(dw,pw)); tot=sum(len(w) for w in known_plain)
known_match=100.0*match/tot; known_real=real_rate(known_dec,dictionary); known_score=score_words(known_dec,model80)
print(f'known_best_restart={known_best["restart"]} known_train_score={known_best["score"]:.6f} known_match_pct={known_match:.6f} known_real_pct={known_real:.6f} known_score={known_score:.6f}')
known_pass=known_match>=90.0 and known_real>=70.0
print(f'known_pass={known_pass}')
# Random control: same training skeleton, iid manuscript train unigram; eval skeleton last 15% train lines.
freq=collections.Counter(u for w in train_words for u in w); weights=[freq[i] for i in range(nunits)]
seed=int.from_bytes(hashlib.sha256(b'42|line3|random').digest()[:8],'big'); rng=random.Random(seed)
random_words=[rng.choices(range(nunits),weights=weights,k=len(w)) for w in train_words]
random_best=run_engine('random',random_words,model_full)
eval_start=int(len(train_rows)*0.85); eval_skeleton=[w for _,ws in train_rows[eval_start:] for w in ws]
# skeleton lengths only from training words
train_word_objs=train_words; word_index=0; eval_lengths=[]
# reconstruct word count offset
offset=sum(len(ws) for _,ws in train_rows[:eval_start]); eval_lengths=[len(w) for w in train_word_objs[offset:]]
random_eval=[rng.choices(range(nunits),weights=weights,k=L) for L in eval_lengths]
random_dec=decode(random_eval,random_best['map']); random_real=real_rate(random_dec,dictionary); random_score=score_words(random_dec,model_full)
print(f'random_best_restart={random_best["restart"]} random_train_score={random_best["score"]:.6f} random_eval_words={len(random_eval)} random_real_pct={random_real:.6f} random_score={random_score:.6f}')
random_success=random_real>=50.0 and random_score>=-3.0
print(f'random_success={random_success}')
result={'known_pass':known_pass,'known_match_pct':known_match,'known_real_pct':known_real,'known_score':known_score,
'random_success':random_success,'random_real_pct':random_real,'random_score':random_score,
'train_lines':len(train_rows),'train_words':len(train_words),'train_units':train_units,'unit_inventory':nunits}
if not known_pass or random_success:
    result['verdict']='KILL_CONTROLS'; result['heldout_opened']=False
    print('VERDICT KILL_CONTROLS heldout_opened=False')
else:
    ms_best=run_engine('manuscript',train_words,model_full)
    held_rows=[r for r in rows if r[0].split('.')[0] in HELD]
    held_words_raw=[w for _,ws in held_rows for w in ws]
    unseen=sorted({u for w in held_words_raw for u in units(w)}-set(unit_list))
    # Unseen units: map by training-frequency-weighted? Lock silent; assign most frequent training unit's letter via id of max freq, record.
    fallback=max(range(nunits),key=lambda i:freq[i])
    held_words=[[uidx.get(u,fallback) for u in units(w)] for w in held_words_raw]
    held_dec=decode(held_words,ms_best['map']); held_real=real_rate(held_dec,dictionary); held_score=score_words(held_dec,model_full)
    success=held_real>=50.0 and held_score>=-3.0
    print(f'manuscript_best_restart={ms_best["restart"]} manuscript_train_score={ms_best["score"]:.6f}')
    print(f'heldout_lines={len(held_rows)} heldout_words={len(held_words)} heldout_units={sum(len(w) for w in held_words)} unseen_units={",".join(unseen) if unseen else "none"} fallback_unit={unit_list[fallback]}')
    print(f'heldout_real_pct={held_real:.6f} heldout_score={held_score:.6f} heldout_success={success}')
    print('heldout_decoded_first_100_words='+' '.join(held_dec[:100]))
    result.update({'verdict':'PASS' if success else 'KILL_HELDOUT','heldout_opened':True,'heldout_real_pct':held_real,'heldout_score':held_score,'heldout_words':len(held_words),'unseen_units':unseen,'manuscript_map':ms_best['map'],'unit_list':unit_list})
print('RESULT_JSON '+json.dumps(result,sort_keys=True))

```

## السكربت حرفيًا — C
```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
static double *tab[4];
static int nwords,*wlen,*flat,*posinword,npos,nunits;
static uint64_t splitmix(uint64_t *x){uint64_t z=(*x+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
static double pos_score(int p,int *dec){
 int L=posinword[p]<3?posinword[p]:3; int code=0;
 for(int k=L;k>=1;k--) code=code*21+dec[p-k];
 return tab[L][code*21+dec[p]];
}
int main(int argc,char**argv){
 FILE*f=fopen(argv[1],"rb"); fread(&nwords,4,1,f); wlen=malloc(nwords*sizeof(int)); npos=0;
 int cap=1024; flat=malloc(cap*sizeof(int)); posinword=malloc(cap*sizeof(int)); nunits=0;
 for(int i=0;i<nwords;i++){int L;fread(&L,4,1,f);wlen[i]=L; if(npos+L>cap){while(npos+L>cap)cap*=2;flat=realloc(flat,cap*sizeof(int));posinword=realloc(posinword,cap*sizeof(int));}
  for(int j=0;j<L;j++){unsigned char u;fread(&u,1,1,f);flat[npos]=u;posinword[npos]=j;if(u+1>nunits)nunits=u+1;npos++;}}
 fclose(f);
 f=fopen(argv[2],"rb"); int sizes[4]={21,441,9261,194481};
 for(int L=0;L<4;L++){tab[L]=malloc(sizes[L]*sizeof(double));fread(tab[L],sizeof(double),sizes[L],f);} fclose(f);
 // occurrences and affected per unit
 int *occ_count=calloc(nunits,sizeof(int)); for(int p=0;p<npos;p++)occ_count[flat[p]]++;
 int **occ=malloc(nunits*sizeof(int*)); int **aff=malloc(nunits*sizeof(int*)); int *aff_count=calloc(nunits,sizeof(int));
 char *seen=malloc(npos);
 for(int u=0;u<nunits;u++){occ[u]=malloc((occ_count[u]?occ_count[u]:1)*sizeof(int)); int k=0; for(int p=0;p<npos;p++)if(flat[p]==u)occ[u][k++]=p;
  memset(seen,0,npos); int ac=0; for(int i=0;i<occ_count[u];i++){int p=occ[u][i]; for(int d=0;d<4&&p+d<npos;d++){if(d>0&&posinword[p+d]==0)break; if(!seen[p+d]){seen[p+d]=1;ac++;}}}
  aff[u]=malloc((ac?ac:1)*sizeof(int)); aff_count[u]=ac; int q=0; for(int p=0;p<npos;p++)if(seen[p])aff[u][q++]=p;}
 #pragma omp parallel
 {
  int *dec=malloc(npos*sizeof(int)); int *map=malloc(nunits*sizeof(int));
  #pragma omp for schedule(dynamic)
  for(int restart=1;restart<=20;restart++){
   // seeds passed by Python: first 8 bytes SHA256("42|line3|restart|j") uint64 BE
   uint64_t st=strtoull(argv[2+restart],NULL,10); uint64_t seed0=st;
   for(int u=0;u<nunits;u++)map[u]=splitmix(&st)%21;
   for(int p=0;p<npos;p++)dec[p]=map[flat[p]];
   double total=0; for(int p=0;p<npos;p++)total+=pos_score(p,dec);
   int sweeps=0;
   for(int sweep=0;sweep<200;sweep++){sweeps=sweep+1; double before=total;
    for(int u=0;u<nunits;u++){
     int cur=map[u]; double best_aff=-1e100; int best=cur;
     for(int cand=0;cand<21;cand++){
      for(int i=0;i<occ_count[u];i++)dec[occ[u][i]]=cand;
      double s=0; for(int i=0;i<aff_count[u];i++)s+=pos_score(aff[u][i],dec);
      if(s>best_aff+1e-12){best_aff=s;best=cand;}
     }
     // restore current affected score then apply best
     for(int i=0;i<occ_count[u];i++)dec[occ[u][i]]=cur;
     double cur_aff=0; for(int i=0;i<aff_count[u];i++)cur_aff+=pos_score(aff[u][i],dec);
     if(best!=cur){for(int i=0;i<occ_count[u];i++)dec[occ[u][i]]=best; map[u]=best; total+=best_aff-cur_aff;}
    }
    if(total-before < 1e-6*npos) break;
   }
   #pragma omp critical
   {printf("RESTART %d %llu %d %.6f ",restart,(unsigned long long)seed0,sweeps,total/npos);
    for(int u=0;u<nunits;u++)printf("%d%s",map[u],u+1<nunits?",":""); printf("\n"); fflush(stdout);}
  }
  free(dec);free(map);
 }
 return 0;
}

```

## المخرج الخام
```text
BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076
manuscript_train_lines=3073 train_words=26061 train_units=116737 train_unit_inventory=31
unit_list=a,b,c,cfh,ch,ckh,cph,cth,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,sh,t,u,v,x,y,z
dante_words=101602 dante_types=12614 dante_split_line=11386
known_control_words=19909 known_control_units=80183
known_ENGINE_RAW
RESTART 2 17344631400386436492 5 -3.468918 4,4,17,17,17,3,4,4,17,15,15,8,8,16,16,16,11,11,4,4,17,16,15,15,16,16,17,17,8,15,17
RESTART 3 14763968478807170597 5 -3.784882 15,15,4,0,0,0,11,17,0,4,11,15,15,4,4,4,8,8,15,15,0,0,4,4,4,4,0,0,15,0,0
RESTART 4 1875124275976368633 5 -4.050813 11,11,4,17,4,15,8,8,4,17,15,8,8,0,0,0,0,0,15,15,15,12,0,0,0,0,15,15,15,12,17
RESTART 1 11460208701199864842 7 -3.834000 17,17,8,8,8,8,17,11,8,8,0,11,11,0,0,0,0,0,17,17,8,12,0,0,0,0,11,8,11,8,0
RESTART 6 4307535958937883416 4 -3.752898 4,4,16,17,17,16,8,8,15,16,15,8,8,16,16,15,16,16,4,4,16,9,16,16,16,16,16,16,4,3,16
RESTART 5 6333175913376797712 5 -3.449997 0,0,15,17,17,3,4,4,17,15,8,4,4,15,15,15,11,11,0,0,15,16,15,15,17,17,17,17,8,15,17
RESTART 8 5940834219763961968 4 -4.075067 8,8,0,0,0,0,8,8,0,15,15,15,15,0,0,0,0,0,8,8,15,10,0,0,0,0,15,15,10,0,0
RESTART 7 17076053537737711297 6 -3.478957 0,0,17,17,17,3,4,4,17,15,8,4,4,15,15,15,11,11,12,0,17,16,15,15,11,11,17,17,8,17,17
RESTART 9 16721407180808691062 4 -4.024525 8,8,15,17,0,9,8,8,15,17,15,17,17,0,0,0,0,0,8,8,9,12,0,0,0,0,17,17,15,0,0
RESTART 10 11875037365105687004 4 -3.641758 0,0,15,8,8,8,0,0,15,15,11,4,4,15,15,15,15,15,0,0,8,11,17,17,15,15,8,8,17,10,15
RESTART 11 7116029565456785000 4 -3.976936 8,8,0,15,15,9,8,8,15,17,0,17,17,0,0,15,0,0,8,8,9,12,0,0,0,0,17,17,15,0,17
RESTART 12 15554798150698808711 4 -4.102952 8,8,12,9,0,9,8,8,0,17,9,8,8,0,0,0,0,0,17,17,15,6,0,0,0,0,11,9,9,0,17
RESTART 13 16735372012619325611 5 -4.035060 8,8,15,17,12,4,8,8,15,15,15,15,15,0,0,0,0,0,8,8,15,16,0,0,0,0,17,17,17,0,0
RESTART 14 12165595283637455682 6 -2.811115 0,0,1,2,2,3,4,4,5,6,7,8,8,9,9,10,11,11,12,12,13,14,15,15,16,16,17,17,18,19,20
RESTART 15 468586291834340513 6 -3.449997 0,0,15,17,17,3,4,4,17,15,8,4,4,15,15,15,11,11,0,0,15,16,15,15,17,17,17,17,8,15,17
RESTART 17 749031154328397338 3 -3.663193 0,0,8,8,8,8,0,0,15,15,11,0,0,15,15,10,15,15,0,0,8,4,15,15,15,15,8,8,15,10,8
RESTART 16 8914433764843175192 9 -2.811115 0,0,1,2,2,3,4,4,5,6,7,8,8,9,9,10,11,11,12,12,13,14,15,15,16,16,17,17,18,19,20
RESTART 18 3770903893049092163 6 -3.673763 0,0,15,9,9,8,0,0,15,15,8,4,4,15,15,15,15,15,0,0,8,4,17,17,15,15,8,8,15,10,9
RESTART 20 11746260603199322944 5 -3.817074 0,0,8,8,8,8,0,0,8,8,11,11,11,11,11,8,17,17,0,0,8,15,11,11,15,15,8,8,4,8,8
RESTART 19 16202942237821209674 7 -2.811115 0,0,1,2,2,3,4,4,5,6,7,8,8,9,9,10,11,11,12,12,13,14,15,15,16,16,17,17,18,19,20
known_best_restart=14 known_train_score=-2.811115 known_match_pct=100.000000 known_real_pct=100.000000 known_score=-2.811115
known_pass=True
random_ENGINE_RAW
RESTART 4 1875124275976368633 6 -4.769197 0,4,4,11,8,11,0,8,8,8,4,11,10,11,17,11,0,8,12,4,0,11,11,12,11,11,10,3,0,11,11
RESTART 1 11460208701199864842 6 -4.690823 15,4,17,0,0,4,15,0,8,0,17,4,9,8,15,8,4,8,4,15,4,0,17,8,17,17,8,17,4,17,3
RESTART 3 14763968478807170597 5 -4.701684 0,17,0,17,17,4,17,17,0,8,4,15,4,4,4,17,15,15,15,8,15,0,15,15,17,0,11,19,12,17,0
RESTART 2 17344631400386436492 5 -4.695436 17,17,0,8,0,0,17,15,8,8,17,15,4,0,8,15,15,8,17,4,4,0,15,15,8,15,8,1,0,17,0
RESTART 5 6333175913376797712 5 -4.687992 0,17,3,17,15,8,17,17,8,8,17,8,4,0,0,15,15,15,0,17,15,0,8,17,17,17,0,2,0,4,8
RESTART 6 4307535958937883416 6 -4.748398 0,0,12,11,8,8,0,12,0,8,8,11,17,11,11,8,12,12,12,11,11,0,11,0,11,11,8,17,0,11,11
RESTART 7 17076053537737711297 6 -4.684980 0,4,8,8,8,8,0,4,4,8,4,8,9,17,17,15,17,8,8,15,17,0,17,8,17,17,15,10,8,0,8
RESTART 8 5940834219763961968 5 -4.696843 0,4,15,8,0,17,15,0,8,8,15,8,9,8,15,0,4,15,17,15,17,4,15,17,17,17,15,17,4,17,0
RESTART 9 16721407180808691062 4 -4.692712 17,0,16,4,8,0,8,0,8,4,15,0,15,8,17,15,15,15,8,17,15,0,15,17,15,0,17,16,8,0,12
RESTART 11 7116029565456785000 4 -4.682348 0,12,0,17,17,8,8,0,4,8,4,8,11,8,0,8,0,15,0,15,17,0,15,17,17,17,17,10,0,17,8
RESTART 10 11875037365105687004 5 -4.699995 0,17,4,17,8,8,0,4,0,8,17,8,0,8,0,0,15,17,4,15,17,4,17,0,17,17,0,8,8,17,8
RESTART 12 15554798150698808711 7 -4.679205 0,11,0,17,17,8,15,0,4,8,17,8,11,8,0,8,4,15,0,15,17,0,15,17,17,0,17,10,0,17,11
RESTART 14 12165595283637455682 4 -4.743338 8,16,17,8,8,4,8,0,8,8,16,0,9,4,0,8,16,16,16,16,16,4,0,16,16,8,0,10,0,16,8
RESTART 13 16735372012619325611 4 -4.772064 8,11,17,11,11,12,11,11,11,11,12,15,0,8,15,8,8,11,11,4,0,12,0,11,11,11,10,17,11,0,0
RESTART 15 468586291834340513 5 -4.688167 17,4,17,0,0,15,0,0,8,0,17,4,13,8,17,4,8,8,8,15,17,4,17,15,15,0,17,17,15,17,3
RESTART 17 749031154328397338 5 -4.680260 17,0,0,4,4,8,0,0,8,8,8,15,16,15,11,15,0,4,8,0,4,15,17,4,15,17,15,0,8,17,4
RESTART 16 8914433764843175192 5 -4.753329 0,0,12,8,0,8,12,8,11,8,11,0,3,8,11,12,8,11,0,11,12,0,11,11,11,12,11,0,0,11,10
RESTART 18 3770903893049092163 8 -4.695519 17,4,0,4,0,17,0,15,0,8,4,15,17,8,15,15,8,0,15,4,0,15,15,0,17,15,11,16,4,17,11
RESTART 19 16202942237821209674 5 -4.755420 11,12,20,8,8,11,11,8,12,8,11,8,12,8,12,11,11,8,0,11,0,0,12,0,11,11,12,11,0,0,4
RESTART 20 11746260603199322944 6 -4.693117 0,4,0,17,15,17,8,8,8,8,17,8,9,0,0,8,4,15,0,15,17,0,17,4,17,17,17,17,0,17,11
random_best_restart=12 random_train_score=-4.679205 random_eval_words=4588 random_real_pct=7.824760 random_score=-4.720699
random_success=False
manuscript_ENGINE_RAW
RESTART 1 11460208701199864842 4 -3.707959 17,8,4,4,17,4,12,4,0,8,0,0,8,12,0,0,8,12,15,15,0,4,0,0,17,0,11,4,0,11,15
RESTART 2 17344631400386436492 5 -3.465009 0,3,8,17,17,15,17,17,15,8,11,15,8,15,15,11,15,11,4,4,11,8,15,15,17,11,0,13,15,4,17
RESTART 3 14763968478807170597 6 -3.424436 0,2,12,17,17,15,17,15,15,8,11,8,8,11,8,15,15,11,12,4,11,13,11,15,17,15,4,10,17,0,19
RESTART 4 1875124275976368633 6 -3.680535 4,12,15,17,8,17,17,17,15,17,15,0,17,8,15,15,15,11,11,4,15,16,11,15,8,15,0,10,17,0,16
RESTART 6 4307535958937883416 4 -3.955010 8,0,8,9,4,9,4,9,9,9,9,0,8,16,0,9,0,0,4,9,9,4,0,12,4,9,0,9,9,8,4
RESTART 7 17076053537737711297 6 -3.554163 8,0,11,15,4,15,15,15,15,15,17,0,15,17,11,15,17,17,0,0,15,10,17,15,4,15,0,9,15,0,0
RESTART 5 6333175913376797712 5 -3.492279 0,12,11,17,8,17,11,17,15,17,15,8,17,15,15,11,15,11,4,4,15,10,15,15,8,11,12,13,17,0,17
RESTART 9 16721407180808691062 4 -4.006613 17,16,0,8,17,15,8,8,15,4,8,8,12,12,8,8,0,12,15,15,8,4,0,8,17,8,0,4,8,0,15
RESTART 8 5940834219763961968 5 -3.816693 8,0,17,0,17,0,0,0,15,17,0,0,15,0,0,0,0,0,11,8,0,9,0,0,16,0,8,12,12,8,11
RESTART 10 11875037365105687004 5 -3.853460 0,12,11,17,0,17,17,17,4,17,17,17,15,11,15,4,11,11,12,8,17,9,11,17,0,17,15,10,17,15,8
RESTART 11 7116029565456785000 5 -3.543928 0,9,8,15,15,17,15,17,17,8,17,8,4,11,17,17,17,11,12,0,17,9,17,17,15,17,12,9,8,0,15
RESTART 14 12165595283637455682 5 -3.858837 4,15,11,15,8,15,15,15,15,0,15,17,16,8,15,11,15,11,3,4,15,8,11,17,8,15,4,10,3,4,15
RESTART 12 15554798150698808711 7 -3.720844 11,0,3,0,11,0,12,12,0,11,12,11,20,4,12,12,0,12,11,8,12,16,0,0,12,12,11,12,11,11,0
RESTART 13 16735372012619325611 5 -3.461802 0,12,15,17,8,17,17,17,15,17,15,8,17,11,17,17,15,11,12,0,15,15,11,15,8,17,12,8,2,12,9
RESTART 16 8914433764843175192 4 -3.837285 8,5,0,15,8,0,0,0,0,4,17,11,17,9,0,17,0,0,4,15,0,0,0,0,15,17,15,4,4,11,10
RESTART 15 468586291834340513 7 -3.761073 8,0,3,0,11,0,12,12,0,11,12,0,20,0,0,12,0,0,11,8,12,6,0,0,12,12,11,12,11,11,15
RESTART 17 749031154328397338 5 -3.393584 0,0,15,17,8,17,17,17,15,17,15,8,17,11,15,15,15,11,12,4,15,13,11,15,8,15,0,10,17,0,17
RESTART 18 3770903893049092163 5 -3.650283 8,0,15,4,17,4,0,0,4,17,0,0,15,9,0,0,0,0,0,8,0,9,0,0,17,0,15,12,12,15,17
RESTART 19 16202942237821209674 5 -3.957497 17,11,12,15,17,15,15,15,15,4,11,0,4,12,0,11,0,12,15,8,16,3,0,15,17,16,4,12,15,0,8
RESTART 20 11746260603199322944 5 -3.797024 11,12,15,4,0,4,4,4,4,17,15,0,15,4,0,0,17,17,11,8,15,9,0,4,0,4,15,12,11,15,4
manuscript_best_restart=17 manuscript_train_score=-3.393584
heldout_lines=617 heldout_words=6335 heldout_units=30004 unseen_units=none fallback_unit=o
heldout_real_pct=16.353591 heldout_score=-3.522053 heldout_success=False
heldout_decoded_first_100_words=rtertten peritra erttera erirria rerat eran ae rrann era ertra rtrara perttra iertra iettr perten itra erar eranno ertra pertia erira pera iteria pertn ertra ertar rrtrar ertra ertra ertrar ittra iertrar aitranno ira ira erttera itren ittra riertra ita ertta ertta rrtrtra erit a rieran ite ritra pertra erer er iter pe pertta pertta perttra itera ertra perta perita iran anno a erita ertra peritra itra pertra eran ira eran ian iranno ira reitra ia ierttran ar rtrar ieria peran i ertta panno erttra ptran tta itrano itra ertra rrtra nananno peran erar rtra an ann ettra ranno irttra
RESULT_JSON {"heldout_opened": true, "heldout_real_pct": 16.353591160220994, "heldout_score": -3.5220531147392773, "heldout_words": 6335, "known_match_pct": 100.0, "known_pass": true, "known_real_pct": 100.0, "known_score": -2.8111149315741457, "manuscript_map": [0, 0, 15, 17, 8, 17, 17, 17, 15, 17, 15, 8, 17, 11, 15, 15, 15, 11, 12, 4, 15, 13, 11, 15, 8, 15, 0, 10, 17, 0, 17], "random_real_pct": 7.824760244115083, "random_score": -4.720699196606578, "random_success": false, "train_lines": 3073, "train_units": 116737, "train_words": 26061, "unit_inventory": 31, "unit_list": ["a", "b", "c", "cfh", "ch", "ckh", "cph", "cth", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "sh", "t", "u", "v", "x", "y", "z"], "unseen_units": [], "verdict": "KILL_HELDOUT"}

```
