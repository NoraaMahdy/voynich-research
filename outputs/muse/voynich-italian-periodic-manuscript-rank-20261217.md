# نتيجة رتبة درجة اختيار أفضل مخطوط عند طول 5 وδ تساوي 0.01 — الدوري الإيطالي — 2026-12-17 [من الشات]

الحكم أيوه على سؤال القفل وبند القتل ما اشتغلش، لأن عدد البار اللي درجته أكبر من درجة المخطوط أو تساويها 2 على 95 وهو أقل من حد 4 على 95. [استنتاجي]
درجة أفضل مخطوط نهائي هي الصعود 55 عند ‎-110101.71162734479 بت على مقام 37,597 يعني ‎-2.928470665939963 على حرف. [من الشات]
صعودات البار 95 على 95 من 113 إلى 207 وضابطاتها من 6 إلى 100، وكلها طول 5 على 95 ومقامها 37,597 على 95. [من الشات]
البارين اللي فوق المخطوط هما الصعود 203 ضابطة 96 عند ‎-109879.72456789053 بت على مقام 37,597 يعني ‎-2.922566283689936، والصعود 176 ضابطة 69 عند ‎-109963.26801419459 بت على مقام 37,597 يعني ‎-2.9247883611510117. [من الشات]
مفيش بار مساوي لدرجة المخطوط، فالأكبر 2 على 95 والمساوي صفر على 95 والمجموع 2 على 95، والمخطوط فوق 93 على 95 من البار. [من الشات]
تالت أعلى بار هو الصعود 199 عند ‎-110211.67198365399 بت على مقام 37,597 يعني ‎-2.931395376855972، وخامس أعلى بار وهو Bar_q هو الصعود 179 عند ‎-110241.81851646352 بت على مقام 37,597 يعني ‎-2.932197210321662. [من الشات]
المخطوط فوق Bar_q الخام ب140.1068891187315 بت على مقام 37,597 يعني 0.0037265443816988453 على حرف قبل خصم DELTA. [من الشات]

## تقييم الخطوة والحساسية [من الشات]
تقييم الخطوة إن الرتبة الخام للمخطوط التالتة بين 96 قيمة هي المخطوط و95 بار، لكنها مش محسومة كإشارة ومش خيط إيجابي لأن خصم DELTA وحده بيقلب العدد من 2 على 95 إلى 46 على 95 عند الدرجة الفعالة ‎-116538.35754857783 بت على مقام 37,597 يعني ‎-3.099671717120457. [استنتاجي]
حساسية اختيار صعود المخطوط إن أفضل مسح طول 5 وهو الصعود 13 عند ‎-108748.1156397324 بت على مقام 37,597 يعني ‎-2.8924679000912943 عدده صفر على 95، فالعدد نفسه بيتحرك بتغيير تعريف أفضل مخطوط من النهائي إلى المسح. [من الشات]
الخطوة الجاية تبدأ فورًا داخل الدوري الإيطالي بس وهي تشخيص تضخم DELTA عند طول 5 وحده من صعودات المعايرة المسجلة قبل أي تشغيل مخطوط جديد، لأن DELTA هي اللي قلبت الرتبة الخام. [استنتاجي]
مفيش تغيير في v22 أو v24 أو المواصفات ومفيش كتابة على GitHub أو register ومفيش تشغيل مخطوط جديد. [من الشات]
ملف القفل هو voynich-italian-periodic-manuscript-rank-lock-20261217.md وملف النتيجة هو voynich-italian-periodic-manuscript-rank-20261217.md ومصدر القياس مجلد voynich-italian-periodic-delta001-run-20261217-data. [من الشات]

الناتج الخام الأساسي هو bars يساوي 95 وge يساوي 2 وgt يساوي 2 وeq يساوي صفر ودرجة مخطوط ‎-110101.71162734479 بت على مقام 37,597 وBar_q يساوي ‎-110241.81851646352 بت على مقام 37,597. [من الشات]

## سكربت القياس حرفيًا [من الشات]
```python
import json, glob, os, hashlib
base=os.path.expanduser('~/workspace/research_notes/voynich-italian-periodic-delta001-run-20261217-data')
ms=json.load(open(f'{base}/ascent_055.json'))
print('ms', ms['id'], ms['role'], ms['length'], ms['selection_bits'], ms['n_selection'], ms['score_selection'])
bars=[]
for f in sorted(glob.glob(f'{base}/ascent_*.json')):
    d=json.load(open(f))
    if d['role']=='bar':
        bars.append(d)
print('bars', len(bars), 'ids', bars[0]['id'], bars[-1]['id'], 'controls', bars[0]['control'], bars[-1]['control'])
print('lengths', sorted(set(d['length'] for d in bars)), 'n_sel', sorted(set(d['n_selection'] for d in bars)))
msb=ms['selection_bits']
ge=[d for d in bars if d['selection_bits']>=msb]
gt=[d for d in bars if d['selection_bits']>msb]
eq=[d for d in bars if d['selection_bits']==msb]
print('ge',len(ge),'gt',len(gt),'eq',len(eq))
srt=sorted(bars,key=lambda d:-d['selection_bits'])
for i,d in enumerate(srt[:10],1):
    print(i, d['id'], 'control',d['control'], d['selection_bits'], d['score_selection'], 'diff_bits_vs_ms', d['selection_bits']-msb)
print('bar_q_5th', srt[4]['selection_bits'], srt[4]['score_selection'])
print('ms_minus_barq_bits', msb-srt[4]['selection_bits'], 'per_char', (msb-srt[4]['selection_bits'])/37597)
import statistics
scores=[d['score_selection'] for d in bars]
print('bar max/min/median', max(scores), min(scores), statistics.median(scores))
scan=json.load(open(f'{base}/ascent_013.json'))
print('scan13', scan['role'], scan['length'], scan['selection_bits'], scan['score_selection'], 'ge_count', sum(1 for d in bars if d['selection_bits']>=scan['selection_bits']))
delta=0.17120105118049392
eff_bits=msb-delta*37597
print('effective_bits', eff_bits, 'eff_score', eff_bits/37597, 'ge_count_eff', sum(1 for d in bars if d['selection_bits']>=eff_bits))
for name in ['ascent_055.json','summary.json']:
    print(name, hashlib.sha256(open(f'{base}/{name}','rb').read()).hexdigest())
```

## الناتج الخام حرفيًا [من الشات]
```text
ms 55 ms_final 5 -110101.71162734479 37597 -2.928470665939963
bars 95 ids 113 207 controls 6 100
lengths [5] n_sel [37597]
ge 2 gt 2 eq 0
1 203 control 96 -109879.72456789053 -2.922566283689936 diff_bits_vs_ms 221.987059454259
2 176 control 69 -109963.26801419459 -2.9247883611510117 diff_bits_vs_ms 138.4436131502007
3 199 control 92 -110211.67198365399 -2.931395376855972 diff_bits_vs_ms -109.96035630919505
4 197 control 90 -110218.85977094992 -2.9315865566654233 diff_bits_vs_ms -117.14814360512537
5 179 control 72 -110241.81851646352 -2.932197210321662 diff_bits_vs_ms -140.1068891187315
6 152 control 45 -110450.86391468452 -2.937757371989375 diff_bits_vs_ms -349.15228733973345
7 145 control 38 -110508.7952411485 -2.93929822169717 diff_bits_vs_ms -407.08361380371207
8 156 control 49 -110512.17288071776 -2.939388059704704 diff_bits_vs_ms -410.4612533729669
9 147 control 40 -110551.30323278166 -2.9404288435987356 diff_bits_vs_ms -449.59160543687176
10 191 control 84 -112637.39250693034 -2.9959143683520053 diff_bits_vs_ms -2535.680879585547
bar_q_5th -110241.81851646352 -2.932197210321662
ms_minus_barq_bits 140.1068891187315 per_char 0.0037265443816988453
bar max/min/median -2.922566283689936 -4.178595540585127 -3.134646671705271
scan13 ms_sweep 5 -108748.1156397324 -2.8924679000912943 ge_count 0
effective_bits -116538.35754857783 eff_score -3.099671717120457 ge_count_eff 46
ascent_055.json 5afac2a29d211f666678ca8d56935c664fbd3b1842cedcefd04014d9b97d6836
summary.json 8a426e91c9cdbcb4fd5f565e48c3ee809b02a92cd3146963a01c687ec388f778
```

## القائمة الأخيرة الواحدة [من الشات]
1. درجة المخطوط هي أفضل النهائي المسجل في نتيجة delta001 مش أفضل مسح طول 5، لأنها هي manuscript_max اللي دخلت K2. [استنتاجي]
2. المقارنة على selection_bits الخام لأن المقام واحد 37,597 للكل، فترتيب البت هو ترتيب القيمة على حرف. [استنتاجي]
3. المساواة بتتحسب مع البار الأكبر أو المساوي، لأن السؤال نفسه أكبر أو تساوي. [استنتاجي]
4. حساسية DELTA وأفضل المسح اتحسبت من نفس الملفات المسجلة بس، لأنها بتوري قلب الحكم من غير تشغيل جديد. [استنتاجي]
