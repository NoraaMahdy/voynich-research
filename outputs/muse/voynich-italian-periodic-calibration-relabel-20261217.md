# نتيجة فحص المطابقة بعد أفضل إعادة تسمية حروف لكل موضع — الدوري الإيطالي — 2026-12-17 [من الشات]

الحكم لا وبند القتل اشتغل، لأن احتمال التبديل الدقيق 8,659,917 على 75,287,520 يساوي 0.11502460168697282 وهو أكبر من عتبة القفل 0.05. [استنتاجي]
اتفتح GitHub NoraaMahdy/voynich-research قبل أي ملف محلي واتقرا README والتقسيم وdecisions وregister وآخر commits وoutputs، والتقسيم الحالي ميوز دورية إيطالي وآخر commit ظاهر 83e770c606418e812e73b875d687388dae4a295b. [من الشات]
القياس من ملفات الصعودات المسجلة في تشغيل delta001 بس، من غير إعادة صعود ومن غير تشغيل مخطوط جديد. [من الشات]

## المطابقات بعد إعادة التسمية مع خريطة أفضل مخطوط 55 [من الشات]
| خريطة max | خلايا مطابقة بعد إعادة التسمية | المقام | مطابقات المواضع الخمسة | خرائط غير max أكبر منها أو تساويها | المقام |
|---|---|---|---|---|---|
| 226 | 111 | 155 | 19 و22 و25 و21 و24 | 6 | 95 |
| 243 | 107 | 155 | 20 و16 و24 و22 و25 | 46 | 95 |
| 251 | 107 | 155 | 19 و18 و26 و20 و24 | 46 | 95 |
| 277 | 111 | 155 | 20 و21 و25 و22 و23 | 6 | 95 |
| 288 | 104 | 155 | 18 و16 و24 و21 و25 | 68 | 95 |

مجموع مطابقة الخمسة max بعد إعادة التسمية يساوي 540 على مقام 5 يعني متوسط 108 خلايا، ووسيطهم 107 على 155. [من الشات]
توزيع مطابقة خرائط المعايرة غير max الخمسة والتسعين بنفس الإجراء أصغر قيمة 92 على 155 ووسيطه 106 على 155 ومتوسطه 105.73684210526316 على 155 وأكبر قيمة 114 على 155. [من الشات]
اختبار التبديل الدقيق لقى 8,659,917 اختيار من مجموع 75,287,520 اختيار لخمس خرائط من 100 متوسطه أكبر من متوسط الخمسة max أو يساويه، فالاحتمال 0.11502460168697282. [من الشات]

## تقييم الخطوة والحساسية [من الشات]
تقييم الخطوة إن إعادة التسمية رفعت مطابقة الكل لحوالي 106 على 155، ومتوسط max عند 108 على 155 مش أعلى بدلالة من توزيع غير max، فتشابه بنية الخريطة بعد إعادة التسمية مش تفسير وصول صعود max لدرجة قريبة من أفضل مخطوط. [استنتاجي]
الحكم ثابت عند عتبات 0.01 و0.05 و0.10 لأن الاحتمال 0.11502460168697282 فوق التلاتة، فالحكم محسوم في حدود معيار القفل ومش بيقلب بتغيير العتبة. [استنتاجي]
الخيط الإيجابي الحقيقي إن تفسير تشابه الخريطة اتقفل بصورتيه، بالمطابقة الخام وبعد أفضل إعادة تسمية لكل موضع، وبقى الثابت إن درجات max العالية مش جاية من قرب خريطتها لخريطة المخطوط بأي صورة من الصورتين. [استنتاجي]
الخطوة الجاية تبدأ فورًا داخل الدوري الإيطالي بس وهي فحص توزيع درجات اختيار خرائط max الخمسة نفسها قصاد غير max من الملفات المسجلة بس، قبل أي تشغيل مخطوط جديد. [من الشات]
مفيش تغيير في v22 أو v24 أو المواصفات ومفيش كتابة على GitHub أو register. [من الشات]
ملف القفل هو voynich-italian-periodic-calibration-relabel-lock-20261217.md وملف النتيجة هو voynich-italian-periodic-calibration-relabel-20261217.md. [من الشات]

الناتج الخام الأساسي هو مطابقات max بعد إعادة التسمية تساوي 111 و107 و107 و111 و104 على مقام 155 ومجموعها 540 على 5 ومتوسط غير max يساوي 105.73684210526316 على مقام 95 واحتمال التبديل 8,659,917 على 75,287,520 يساوي 0.11502460168697282. [من الشات]

## سكربت القياس حرفيًا [من الشات]
```python
import json, glob, statistics
from collections import Counter
from math import comb
from scipy.optimize import linear_sum_assignment
base='/home/hatch/workspace/research_notes/voynich-italian-periodic-delta001-run-20261217-data/'
recs={r['id']:r for r in (json.load(open(f)) for f in glob.glob(base+'ascent_*.json'))}
ms=recs[55]['map']; assert len(ms)==155 and recs[55]['length']==5
max_ids=[226,243,251,277,288]
cal=[r for r in recs.values() if r['role']=='calib']
assert len(cal)==100
def best(m):
    total=0; per=[]
    for p in range(5):
        W=[[0]*21 for _ in range(21)]
        for i in range(31):
            j=p*31+i; W[m[j]][ms[j]]+=1
        r,c=linear_sum_assignment([[-x for x in row] for row in W])
        v=sum(W[a][b] for a,b in zip(r,c)); per.append(v); total+=v
    return total,per
max_m={i:best(recs[i]['map']) for i in max_ids}
non=[(r['id'],best(r['map'])[0]) for r in cal if r['id'] not in max_ids]
non_vals=[v for _,v in non]
print('max',max_m)
print('non n',len(non_vals),'min',min(non_vals),'median',statistics.median(non_vals),'mean',sum(non_vals)/len(non_vals),'max',max(non_vals))
print('non_counter',sorted(Counter(non_vals).items()))
for i,(v,per) in max_m.items(): print(i,v,per,'non_ge',sum(1 for x in non_vals if x>=v),'/',len(non_vals))
vals=[v for v,_ in max_m.values()]+non_vals
cnt=Counter(vals); dp={0:{0:1}}
for v,c in cnt.items():
    ndp={}
    for k,d in dp.items():
        for s,w in d.items():
            for t in range(min(c,5-k)+1):
                ndp.setdefault(k+t,{})[s+t*v]=ndp.setdefault(k+t,{}).get(s+t*v,0)+w*comb(c,t)
    dp=ndp
dist=dp[5]; total=sum(dist.values()); S=sum(v for v,_ in max_m.values())
ge=sum(w for s,w in dist.items() if s>=S)
print('sum_max',S,'mean_max',S/5,'combos',total,'ge',ge,'p',ge/total)
print('median_max',statistics.median([v for v,_ in max_m.values()]))
def raw(m): return sum(1 for a,b in zip(m,ms) if a==b)
print('raw_max',{i:raw(recs[i]['map']) for i in max_ids})
```

## القائمة الأخيرة الواحدة [من الشات]
1. إعادة التسمية تبديلة حروف كاملة لكل موضع لوحده لأن كل موضع في الدورة له خريطة مستقلة أصلًا. [استنتاجي]
2. أكبر مطابقة للموضع اتحسبت بحل إسناد أمثل دقيق لأن عدد الحروف 21 بس. [استنتاجي]
3. ترتيب خلايا الخريطة موضع ثم وحدة لأن سكربت التشغيل المسجل بيقرا الخلية عند الموضع في 31 زائد الوحدة. [استنتاجي]
4. إحصاءة الحكم متوسط الخمسة مش كل خريطة لوحدها لأن السؤال عن مجموعة max كمجموعة. [استنتاجي]
5. عتبة الحكم 0.05 مع حساسية 0.01 و0.10 لأن قلب الحكم بتغيير معامل واحد لازم يتصرح بيه. [استنتاجي]
