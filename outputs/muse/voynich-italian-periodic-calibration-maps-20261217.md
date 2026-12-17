# نتيجة فحص خرائط معايرة max مقابل خريطة أفضل مخطوط — الدوري الإيطالي — 2026-12-17 [من الشات]

الحكم لا وبند القتل اشتغل، لأن احتمال التبديل الدقيق 0.6756353377027162 أكبر من عتبة القفل 0.05. [استنتاجي]
اتفتح GitHub NoraaMahdy/voynich-research قبل أي ملف محلي واتقرا README والتقسيم وdecisions وregister وآخر commits وoutputs، والتقسيم الحالي ميوز دورية إيطالي وآخر commit ظاهر 83e770c606418e812e73b875d687388dae4a295b. [من الشات]
القياس من ملفات الصعودات المسجلة في تشغيل delta001 بس، من غير إعادة صعود ومن غير تشغيل مخطوط جديد. [من الشات]

## المطابقات مع خريطة أفضل مخطوط 55 [من الشات]
| خريطة max | خلايا مطابقة | المقام | خرائط غير max أكبر منها أو تساويها | المقام |
|---|---|---|---|---|
| 226 | 54 | 155 | 25 | 95 |
| 243 | 15 | 155 | 89 | 95 |
| 251 | 51 | 155 | 27 | 95 |
| 277 | 55 | 155 | 24 | 95 |
| 288 | 14 | 155 | 89 | 95 |

مجموع مطابقة الخمسة max يساوي 189 على مقام 5 يعني متوسط 37.8 خلية، ووسيطهم 51 على 155. [من الشات]
توزيع مطابقة خرائط المعايرة غير max الخمسة والتسعين أصغر قيمة 11 على 155 ووسيطه 36 على 155 ومتوسطه 43.36842105263158 على 155 وأكبر قيمة 99 على 155. [من الشات]
اختبار التبديل الدقيق لقى 50,866,909 اختيار من مجموع 75,287,520 اختيار لخمس خرائط من 100 متوسطه أكبر من متوسط الخمسة max أو يساويه، فالاحتمال 0.6756353377027162. [من الشات]
خط أساس الصدفة الحسابي من ترددات الحروف يساوي 17.016516129032258 خلية على مقام 155، وهو أقل بكتير من متوسط غير max المقاس 43.36842105263158 لأن خرائط الصعود نفسها بتتشارك بنية حروف منهارة. [من الشات]

## تقييم الخطوة والحساسية [من الشات]
تقييم الخطوة إن خرائط max مش أقرب لخريطة المخطوط من خرائط المعايرة العادية، فتشابه الخريطة مش تفسير وصول صعود max كل ضابط لدرجة قريبة من أفضل مخطوط. [استنتاجي]
الخمسة max منقسمين تلاتة عند 51 و54 و55 على 155 واتنين عند 14 و15 على 155، فمفيش قرب موحد لخريطة المخطوط ورا درجات max العالية. [من الشات]
الحكم ثابت عند عتبات 0.01 و0.05 و0.10 لأن الاحتمال 0.6756353377027162 فوق التلاتة، فالحكم محسوم في حدود معيار القفل ومش بيقلب بتغيير العتبة. [استنتاجي]
الخيط الإيجابي الحقيقي إن تفسير تشابه الخريطة اتقفل بقياس دقيق، وبقى الثابت إن درجات max العالية بتيجي من خرائط بعيدة عن خريطة المخطوط وقريبة منها على السواء. [استنتاجي]
الخطوة الجاية تبدأ فورًا داخل الدوري الإيطالي بس وهي فحص مطابقة خرائط max الخمسة لخريطة 55 بعد أفضل إعادة تسمية حروف لكل موضع من الملفات المسجلة بس، قبل أي تشغيل مخطوط جديد. [من الشات]
مفيش تغيير في v22 أو v24 أو المواصفات ومفيش كتابة على GitHub أو register. [من الشات]
ملف القفل هو voynich-italian-periodic-calibration-maps-lock-20261217.md وملف النتيجة هو voynich-italian-periodic-calibration-maps-20261217.md. [من الشات]

الناتج الخام الأساسي هو مطابقات max تساوي 54 و15 و51 و55 و14 على مقام 155 ومجموعها 189 على 5 ومتوسط غير max يساوي 43.36842105263158 على مقام 95 واحتمال التبديل 50,866,909 على 75,287,520 يساوي 0.6756353377027162. [من الشات]

## سكربت القياس حرفيًا [من الشات]
```python
import json, glob, statistics
from collections import Counter
base='/home/hatch/workspace/research_notes/voynich-italian-periodic-delta001-run-20261217-data/'
recs={r['id']:r for r in (json.load(open(f)) for f in glob.glob(base+'ascent_*.json'))}
ms=recs[55]['map']; assert len(ms)==155 and recs[55]['length']==5
max_ids=[226,243,251,277,288]
cal=[r for r in recs.values() if r['role']=='calib']
assert len(cal)==100 and all(len(r['map'])==155 and r['length']==5 for r in cal)
def match(m): return sum(1 for a,b in zip(m,ms) if a==b)
max_m={i:match(recs[i]['map']) for i in max_ids}
non=[(r['id'],match(r['map'])) for r in cal if r['id'] not in max_ids]
non_vals=[v for _,v in non]
print('max_matches',max_m)
print('non_n',len(non_vals),'min',min(non_vals),'median',statistics.median(non_vals),'mean',sum(non_vals)/len(non_vals),'max',max(non_vals))
print('non_counter',sorted(Counter(non_vals).items()))
for i,v in max_m.items():
    print(i,v,'non_ge',sum(1 for x in non_vals if x>=v),'/',len(non_vals))
mean_max=sum(max_m.values())/5
print('mean_max',mean_max,'sum_max',sum(max_m.values()))
# exact permutation: choose 5 of 100 values (max+non), P(sum>=sum_max)
vals=list(max_m.values())+non_vals
cnt=Counter(vals)
# dp[k][s]=ways
dp={0:{0:1}}
for v,c in cnt.items():
    ndp={}
    from math import comb
    for k,d in dp.items():
        for s,w in d.items():
            for t in range(0,min(c,5-k)+1):
                ndp.setdefault(k+t,{})[s+t*v]=ndp.setdefault(k+t,{}).get(s+t*v,0)+w*comb(c,t)
    dp=ndp
dist=dp[5]; total=sum(dist.values()); ge=sum(w for s,w in dist.items() if s>=sum(max_m.values()))
print('combos_total',total,'combos_ge',ge,'p',ge/total)
# chance baseline
f_ms=Counter(ms); f_cal=Counter()
for r in cal: f_cal.update(r['map'])
exp=155*sum((f_ms[l]/155)*(f_cal[l]/(100*155)) for l in set(f_ms)|set(f_cal))
print('expected_chance',exp)
print('ms_letter_counter',sorted(f_ms.items()))
# sensitivity: each max vs non distribution ranks; median of max
print('median_max',statistics.median(max_m.values()))
```

## القائمة الأخيرة الواحدة [من الشات]
1. توزيع المقارنة هو خرائط المعايرة غير max الخمسة والتسعين، لأنها نفس عملية الصعود ونفس الطول من غير اختيار max. [استنتاجي]
2. اختبار التبديل على متوسط الخمسة مش على كل خريطة لوحدها، لأن السؤال عن مجموعة max الخمسة كمجموعة. [استنتاجي]
3. العدّ الدقيق بتوزيع القيم بدل المحاكاة، لأنه بيلغي خطأ البذرة من الاحتمال. [استنتاجي]
4. عتبة الحكم 0.05 مع حساسية 0.01 و0.10، لأن قلب الحكم بتغيير معامل واحد لازم يتصرح بيه. [استنتاجي]
