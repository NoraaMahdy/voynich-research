# H3 — هل فيه علاقة حسابية بين القيم المتتالية؟ · Is there an arithmetic relation between consecutive values? — 2026-12-22

السكربت: `scripts/h3_value_arithmetic-bd8af903.py` · md5 `bd8af90301affa98c5a8fd30b95dc341`
المخطوط: `inputs/ZL3b-n.txt` (sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`)
المخرجات: `results/h3-results.json` · `results/h3-metrics.csv` · `results/h3-value-histograms.csv`

## التعريف — مكتوب قبل التشغيل

* **الكلمة**: نفس تقطيع H1 بالظبط: السطر = locus نوعه P، `<...>` تُحذف، `[أ:ب]` يأخذ أ، `{}` تُحذف، قسمة على `[.,;=\s]+`، التوكنة ≥2 وحدة، والوحدة حرف EVA والديجرافات `ch sh ee ii` وحدة واحدة.
* **القيمة**: عدد وحدات الرقم في الكلمة، والأرقام `o=6 y=5 e=4 ch=3 i=2 a=1 d=0`، و6 تعني 6 أو أكثر، والكلمة بلا أي وحدة رقم قيمتها 0.
* **التقسيم**: لكل مجموعة لغة (A، B) بترتيب الملف: أول 80% تدريب، آخر 20% اختبار. التقسيم بلا أرقام عشوائية. كل الإحصاءات تحت على المجموعة المحجوزة (20%).
* **M1a**: عدد المجاميع المختلفة لمجاميع السطور (مجموع قيم كلمات السطر).
* **M1b**: تغطية أعلى 5 مجاميع = نسبة السطور التي مجموعها واحد من أكثر 5 مجاميع تكرارًا.
* **M2**: متوسط |v(i) − v(i+1)| على كل الأزواج المتجاورة داخل السطر.
* **M3**: سبيرمان (lag-1) على الأزواج المتجاورة (v(i)، v(i+1)) مجمَّعة من كل السطور، والرتب المتساوية بمتوسطها.
* **null**: 200 خلطة بتكسر العلاقة وتحافظ على الهوامش، وكل مقياس بخلطته:
  * M1a وM1b — خلط **الكلمات بين السطور** (أطوال السطور ومجموعة الكلمات الكلية محفوظة؛ مجموع السطر نفسه هو اللي بيتكسر). خلط القيم داخل السطر بيحافظ على كل مجموع، فمش قادر يختبر المقياس ده.
  * M2 وM3 — خلط **القيم داخل كل سطر** (مجموع السطر محفوظ، والترتيب بيتكسر).
* **bootstrap**: 1000 إعادة سحب لسطور المجموعة المحجوزة مع الإرجاع بنفس العدد، بذرة 20261222؛ بيدي نطاق تذبذب المعاينة [مئين2.5، مئين97.5] لكل إحصاء ملاحَظ. **الـbootstrap بيحجم ضوضاء المعاينة، ومش هو null الحكم**، لأن القيمة الملاحَظة هي مركز توزيع الـbootstrap بتاعها بالبناء وبتقع جوّه مداها دايمًا (الجدول بيوضّح ده: في التلات مقاييس اللي تحت، القيمة الملاحَظة جوّه نطاق الـbootstrap الخاص بيها).
* **التسامح، مكتوب قبل التشغيل**: المقياس بيدل على علاقة لو تحقق التلاتة: (١) القيمة الملاحَظة برّه نطاق الـnull [مئين2.5، مئين97.5] للـ200 خلطة؛ (٢) نطاق الـbootstrap بتاع القيمة الملاحَظة ما يتقاطعش مع نطاق الـnull؛ (٣) فرق القيمة عن وسيط الـnull ≥ التسامح — نسبي 10% في M1a وM1b وM2، ومطلق 0.05 في M3 (مقياسه ارتباط).
* **الحكم**: مفيش أي مقياس بيدل على علاقة ⇒ مفيش علاقة حسابية بين القيم المتتالية. واحد أو أكتر ⇒ فيه، مع اسم المقياس والاتجاه والرقم.

## النتيجة

| المجموعة | سطور الكل | اختبار (سطور/توكنات) | قيمة 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|---|---|
| A | 1,557 | 312 / 2,686 | 4 | 446 | 995 | 743 | 291 | 146 | 61 |
| B | 2,478 | 496 / 4,807 | 19 | 842 | 1,612 | 1,256 | 750 | 266 | 62 |

مجاميع السطور: A — 50 مجموعًا مختلفًا، من 3 إلى 57، المتوسط 22.1955، وأعلى خمسة: 21 (25 سطرًا)، 23 (25)، 22 (21)، 24 (19)، 17 (15). B — 38 مجموعًا، من 5 إلى 43، المتوسط 25.2742، وأعلى خمسة: 25 (39)، 28 (35)، 26 (33)، 24 (30)، 30 (30).
|v(i)−v(i+1)|: A — 0:643، 1:1024، 2:441، 3:196، 4:55، 5:15. B — 0:1131، 1:1788، 2:944، 3:354، 4:85، 5:9.

| المجموعة | المقياس | ملاحَظ | null [2.5، 97.5] | وسيط null | bootstrap [2.5، 97.5] | برّه الـnull؟ | تقاطع؟ | الفرق | جوّه التسامح؟ | علاقة؟ |
|---|---|---|---|---|---|---|---|---|---|---|
| A | M1a مجاميع مختلفة | 50 | [49، 56] | 53 | [39، 47] | لا | لا | 3 (5.7%) | لا | لا |
| A | M1b تغطية أعلى 5 | 0.336538 | [0.2436، 0.2949] | 0.269231 | [0.3077، 0.4071] | نعم | لا | 0.0673 (25.0%) | نعم | **نعم — أعلى** |
| A | M2 متوسط الفرق | 1.1748 | [1.1908، 1.2422] | 1.2178 | [1.1284، 1.2236] | نعم (أدنى) | نعم | 0.0430 (3.5%) | لا | لا |
| A | M3 سبيرمان lag-1 | 0.1132 | [0.0237، 0.0930] | 0.0572 | [0.0741، 0.1538] | نعم (أعلى) | نعم | 0.0560 | نعم | لا (تقاطع) |
| B | M1a مجاميع مختلفة | 38 | [37، 42] | 40 | [34، 38] | لا | نعم | 2 (5.0%) | لا | لا |
| B | M1b تغطية أعلى 5 | 0.3367 | [0.2903، 0.3468] | 0.3145 | [0.3145، 0.3871] | لا | نعم | 0.0222 (7.1%) | لا | لا |
| B | M2 متوسط الفرق | 1.1884 | [1.2259، 1.2712] | 1.2473 | [1.1554، 1.2211] | نعم (أدنى) | لا | 0.0589 (4.7%) | لا | لا |
| B | M3 سبيرمان lag-1 | 0.140915 | [0.0423، 0.0908] | 0.066853 | [0.1123، 0.1677] | نعم (أعلى) | لا | 0.0741 | نعم | **نعم — أعلى** |

## الحكم

**A: فيه علاقة حسابية — M1b فوق الـnull.** تغطية أعلى 5 مجاميع = 0.336538 مقابل وسيط null 0.269231 (نطاق null 0.2436–0.2949)، أي 33.65% من السطور مقابل 26.92%، والفرق 0.0673 (25.0%). أعلى خمسة مجاميع في A: 21 و23 و22 و24 و17، تغطي 105 سطورًا من 312.

**B: فيه علاقة حسابية — M3 فوق الـnull.** سبيرمان lag-1 = 0.140915 مقابل وسيط null 0.066853 (نطاق null 0.0423–0.0908)، والفرق 0.0741 فوق تسامح 0.05.

بقراءة القاعدة الأخف (خارج نطاق الـnull بس، بدون شرطي التقاطع والتسامح): A فيه علاقة في M1b وM2 (أدنى) وM3 (أعلى)، وB في M2 (أدنى) وM3 (أعلى). نفس الاستنتاج العام (فيه علاقة) في المجموعتين. المقياسان اللي بيعدّوا التسامح المكتوب هما M1b في A وM3 في B.

## الإعادة

```
python3 outputs/2026-12-22-H3-value-arithmetic/scripts/h3_value_arithmetic-bd8af903.py
python3 h3_value_arithmetic-bd8af903.py                 # من داخل scripts/
python3 outputs/2026-12-22-H3-value-arithmetic/scripts/h3_value_arithmetic-bd8af903.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` اختياري؛ بدون مسار يبحث عن `inputs/ZL3b-n.txt` صعودًا من مكان السكربت ويكتب في `../results/`. لا مسارات مطلقة. المسارات الثلاثة أعطت نفس الـstdout ونفس sha256 للمخرجات التلاتة.

sha256 للمخرجات:
```
e4534eb427fdf700362a47140183377832ede103c0357514ece1cfeb5482ddb5  h3-metrics.csv
4011d690b4442bfe0244c931aef98bbb0565689dcb50165e06e7cd80562c61bd  h3-results.json
e8c51ac3769003844d3b5a99776ccee593be7880f2a1dbd80d91c9abe36e2033  h3-value-histograms.csv
```

---

# English

Script `scripts/h3_value_arithmetic-bd8af903.py`, md5 `bd8af90301affa98c5a8fd30b95dc341`. Manuscript `inputs/ZL3b-n.txt`.

## Definition, written before the run

* **Word**: the H1 tokenisation unchanged: a line is a P-locus running-text line; `<...>` removed, `[a:b]` takes `a`, `{}` removed, split on `[.,;=\s]+`; a token needs two units or more; a unit is one EVA letter with `ch sh ee ii` folded.
* **Value**: the number of digit-units in the word, digits `o=6 y=5 e=4 ch=3 i=2 a=1 d=0`, with 6 meaning six or more, and a word with no digit-unit having value 0.
* **Split**: per language group (A, B) in file order, the first 80% train and the last 20% test. The split uses no random numbers. Every statistic below is measured on the held-out 20%.
* **M1a**: the number of distinct line sums (the sum of the values of the line's words).
* **M1b**: top-5 sum coverage, the share of lines whose sum is one of the five most frequent sums.
* **M2**: mean |v(i) − v(i+1)| over all adjacent pairs inside a line.
* **M3**: Spearman rank correlation at lag 1 over the pooled adjacent pairs (v(i), v(i+1)) inside lines, ties given average ranks.
* **null**: 200 shuffles that destroy the relation and keep the marginals, chosen per metric:
  * M1a and M1b: words shuffled **across lines** (line lengths and the global word multiset kept; the per-line sum is what breaks). A within-line shuffle keeps every sum and cannot test this metric.
  * M2 and M3: values shuffled **within each line** (each line's sum kept, the order broken).
* **bootstrap**: 1000 resamples of the held-out lines with replacement at the same line count, seed 20261222, giving the sampling band [p2.5, p97.5] of each observed statistic. The bootstrap sizes sampling noise and is not the decision null, because the observed value is by construction the centre of its own bootstrap distribution and always falls inside it (visible in the table: every observed value sits inside its own bootstrap band).
* **Tolerance, fixed before the run**: a metric shows a relation only when all three hold: (i) the observed value lies outside the null band [p2.5, p97.5] of its 200 shuffles; (ii) the observed value's bootstrap band does not overlap the null band; (iii) the gap from the null median is at least the tolerance, 10% relative for M1a, M1b and M2, and 0.05 absolute for M3, whose scale is a correlation.
* **Verdict**: no metric shows a relation means no arithmetic relation between consecutive values. One or more means there is one, with the metric, the direction and the number named.

## Result

| Group | Lines | Test (lines/tokens) | Value 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|---|---|
| A | 1,557 | 312 / 2,686 | 4 | 446 | 995 | 743 | 291 | 146 | 61 |
| B | 2,478 | 496 / 4,807 | 19 | 842 | 1,612 | 1,256 | 750 | 266 | 62 |

Line sums: A has 50 distinct sums from 3 to 57, mean 22.1955, top five 21 (25 lines), 23 (25), 22 (21), 24 (19), 17 (15). B has 38 distinct sums from 5 to 43, mean 25.2742, top five 25 (39), 28 (35), 26 (33), 24 (30), 30 (30).
|v(i)−v(i+1)|: A 0:643, 1:1024, 2:441, 3:196, 4:55, 5:15. B 0:1131, 1:1788, 2:944, 3:354, 4:85, 5:9.

| Group | Metric | Observed | Null [2.5, 97.5] | Null median | Bootstrap [2.5, 97.5] | Outside null? | Overlap? | Gap | Within tolerance? | Relation? |
|---|---|---|---|---|---|---|---|---|---|---|
| A | M1a distinct sums | 50 | [49, 56] | 53 | [39, 47] | no | no | 3 (5.7%) | no | no |
| A | M1b top-5 coverage | 0.336538 | [0.2436, 0.2949] | 0.269231 | [0.3077, 0.4071] | yes | no | 0.0673 (25.0%) | yes | **yes, above** |
| A | M2 mean abs diff | 1.1748 | [1.1908, 1.2422] | 1.2178 | [1.1284, 1.2236] | yes (below) | yes | 0.0430 (3.5%) | no | no |
| A | M3 Spearman lag-1 | 0.1132 | [0.0237, 0.0930] | 0.0572 | [0.0741, 0.1538] | yes (above) | yes | 0.0560 | yes | no (overlap) |
| B | M1a distinct sums | 38 | [37, 42] | 40 | [34, 38] | no | yes | 2 (5.0%) | no | no |
| B | M1b top-5 coverage | 0.3367 | [0.2903, 0.3468] | 0.3145 | [0.3145, 0.3871] | no | yes | 0.0222 (7.1%) | no | no |
| B | M2 mean abs diff | 1.1884 | [1.2259, 1.2712] | 1.2473 | [1.1554, 1.2211] | yes (below) | no | 0.0589 (4.7%) | no | no |
| B | M3 Spearman lag-1 | 0.140915 | [0.0423, 0.0908] | 0.066853 | [0.1123, 0.1677] | yes (above) | no | 0.0741 | yes | **yes, above** |

## Verdict

**A: an arithmetic relation is present, M1b above the null.** Top-5 sum coverage is 0.336538 against a null median of 0.269231 (null band 0.2436-0.2949), that is 33.65% of lines against 26.92%, a gap of 0.0673 (25.0%). The five most frequent sums in A, 21, 23, 22, 24 and 17, cover 105 of the 312 test lines.

**B: an arithmetic relation is present, M3 above the null.** Spearman lag-1 is 0.140915 against a null median of 0.066853 (null band 0.0423-0.0908), a gap of 0.0741 against a tolerance of 0.05.

Under the looser reading of the rule (outside the null band alone, without the overlap and tolerance conditions): A shows a relation in M1b, M2 (below) and M3 (above); B shows one in M2 (below) and M3 (above). The overall conclusion, a relation is present, holds in both groups. The two metrics that pass the written tolerance are M1b in A and M3 in B.

## Reproducing

```
python3 outputs/2026-12-22-H3-value-arithmetic/scripts/h3_value_arithmetic-bd8af903.py
python3 h3_value_arithmetic-bd8af903.py                 # from inside scripts/
python3 outputs/2026-12-22-H3-value-arithmetic/scripts/h3_value_arithmetic-bd8af903.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` is optional; without it the script searches upward from its own location for `inputs/ZL3b-n.txt` and writes to `../results/`. No absolute paths. The three invocation paths gave the same stdout and the same sha256 for all three outputs (listed above).
