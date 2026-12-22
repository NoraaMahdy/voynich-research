# قالب السطر · Line template — 2026-12-22

السكربت: `scripts/line_template-e8d9a2d5.py` · md5 `e8d9a2d54f441f8b6ced6ae060ca31d6`
المخطوط: `inputs/ZL3b-n.txt` (ZL3b-n، sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`)
المخرجات: `results/line_template-results.json` · `results/line-shapes.csv` · `results/line-shape-top.csv` · `results/section-sharing.csv`

## التعريف — مكتوب قبل التشغيل

* **الوحدة**: حرف EVA واحد، والديجرافات `ch sh ee ii` وحدة واحدة لكل منها (نفس تقطيع البار الخامس في الخطوات 2–7، ونفس تعريف الوحدة في بندي الريجستر 5.2 و5.4).
* **السطر**: سطر نص جارٍ من ZL3b-n، أي locus حقل نوعه `P`. نص فقط: وسوم `<...>` تُحذف، `[أ:ب]` يأخذ أ، `{}` تُحذف، ثم القسمة على `[.,;=\s]+`.
* **التوكنة**: قطعة من القسمة فيها وحدتان أو أكثر. ما دون ذلك يُسقط.
* **الصنف**: عدد وحدات الرقم في التوكنة، والأرقام `o=6 y=5 e=4 ch=3 i=2 a=1 d=0`، و`6` تعني 6 أو أكثر. توكنة بلا أي وحدة رقم → الصنف `0`. توكنة فيها وحدة غير مقروءة `?` → الصنف `X` (بلا قيمة).
* **الشكل**: تتابع أصناف السطر بالترتيب.
* **القياس**: عدد الأشكال المختلفة، وتغطية الخمسة الأوائل والعشرة الأوائل = نسبة السطور التي شكلها من أكثر 5 (10) أشكال تكرارًا.
* **الضابط**: 200 خلطة لمجمع التوكنات داخل مجموعة اللغة، تُعاد قسمتها بأطوال السطور الأصلية (مجموعة التوكنات وأطوال السطور محفوظة). البذرة 20261222.
* **الحكم**: قالب موجود (Standing) إذا كانت تغطية الخمسة الأوائل أعلى تمامًا من المئين 95 للـ200 خلطة؛ وإلا Failed.
* **ثابت/متغير** (يُطبَّق فقط لو القالب موجود): داخل مجموعة الطول الخاصة بالشكل الأعلى، الموضع ثابت إذا كانت إنتروبيا صنفه أقل من 1.0 بت، ومتغير فيما عدا ذلك.
* **الأقسام**: أسماء أقسام تعليقات الصفحات، مُحوَّلة بنفس خريطة `outputs/2026-12-16/scripts/context_test-c51d36e4.py`.
* **ضابط الأقسام**: 200 خلطة لتسميات الأقسام على السطور مع الحفاظ على أحجام الأقسام.

## النتيجة

المتن: 4,130 سطرًا فيها توكنات (27 منها فيها توكنة واحدة)، 33,265 توكنة. الأصناف: `X` في 95 توكنة، `0` في 116 توكنة. A: 1,557 سطرًا على 114 صفحة، B: 2,478 سطرًا على 83 صفحة، و95 سطرًا على 10 صفحات بلا `$L`.

| المجموعة | السطور | الأشكال المختلفة | تغطية 5 (خطوط) | وسيط الخلط | مئين 95 للخلط | تغطية 10 | مئين 95 للخلط | p (أعلى) | p (أدنى) | الحكم |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 1,557 | 1,381 | 0.0193 (30 سطرًا) | 0.0218 | 0.0257 | 0.0334 | 0.0417 | 0.9104 | 0.1542 | **Failed** |
| B | 2,478 | 2,431 | 0.0085 (21 سطرًا) | 0.0081 | 0.0093 | 0.0145 | 0.0145 | 0.3831 | 0.8259 | **Failed** |
| الكل | 4,130 | 3,780 | 0.0114 (47 سطرًا) | 0.0109 | 0.0126 | 0.0196 | 0.0206 | 0.3284 | 0.7562 | **Failed** |

أعلى خمسة أشكال في A: `3-3-2` (7 سطور)، `2-2-2-2` (6)، `2-2-3` (6)، `3-2-2` (6)، `2-3` (5). في B: `4` (5)، `1-3` (4)، `2-2-2-2` (4)، `3` (4)، `3-3` (4).

توزيع الأصناف على التوكنات — A: `0` 31، `1` 1,943، `2` 4,089، `3` 2,649، `4` 1,022، `5` 428، `6` 208، `X` 36. B: `0` 85، `1` 3,936، `2` 7,644، `3` 6,144، `4` 3,626، `5` 1,080، `6` 285، `X` 59.

حساسية: لو أُسقطت توكنات `X` بدل تصنيفها، A: 1,383 شكلًا وتغطية 5 = 0.019194 و10 = 0.033909؛ B: 2,490 و0.009739 و0.016751؛ الكل: 3,767 و0.011380 و0.020097.

المواضع: ملف `line_template-results.json` فيه، لكل مجموعة، إنتروبيا كل موضع على مجموعة الطول الخاصة بأعلى خمسة أشكال (يُقرأ فقط لو القالب موجود؛ الأرقام محفوظة كما هي بلا حكم).

## الحكم — قالب السطر

**Failed في A وB والكل.** تغطية الخمسة الأوائل 1.93% في A و0.85% في B، وكلتاهما داخل مدى الخلط (A: وسيط 2.18% ومئين 95 = 2.57%؛ B: 0.81% و0.93%)، وp أعلى 0.9104 و0.3831. عدد الأشكال المختلفة يقارب عدد السطور (1,381 من 1,557 في A؛ 2,431 من 2,478 في B).

## إضافة: هل الأشكال المتكررة تتقاسمها الأقسام؟

| القسم | السطور | الأشكال المختلفة | أشكال مشتركة مع أقسام أخرى | نسبة السطور التي شكلها موجود في قسم آخر |
|---|---|---|---|---|
| astronomical | 56 | 51 | 23 | 0.500000 |
| biological | 745 | 729 | 41 | 0.075168 |
| cosmological | 107 | 103 | 23 | 0.252336 |
| herbal | 1,608 | 1,420 | 97 | 0.118159 |
| pharmaceutical | 224 | 224 | 8 | 0.035714 |
| text-only | 1,390 | 1,384 | 46 | 0.035252 |

من 3,780 شكلًا: 3,673 يظهرون في قسم واحد، 88 في قسمين، 14 في ثلاثة، 5 في أربعة.

الإجمالي: نسبة السطور التي شكلها يظهر في قسم آخر = 0.086683، مقابل وسيط خلط 0.108959 ومئين 95 = 0.113317؛ p أعلى 1.0، **p أدنى 0.004975**. متوسط Jaccard الزوجي = 0.007182، مقابل وسيط خلط 0.009127 ومئين 95 = 0.010850، p أدنى 0.009950. أعلى الأزواج: `biological|herbal` 0.016080، `astronomical|herbal` 0.014480، `cosmological|herbal` 0.013980.

الحكم على سؤال «هل تتقاسم الأقسام أشكالها أكثر من العشوائي»: **Failed** (0.0867 ليس أعلى من 0.1133)، والرقم يقع تحت الذيل الأدنى للخلط (p = 0.004975): الأقسام تحتفظ بأشكالها أكثر من العشوائي.

## التشغيل والإعادة

```
python3 outputs/2026-12-22-line-template/scripts/line_template-e8d9a2d5.py
python3 line_template-e8d9a2d5.py                 # من داخل scripts/
python3 outputs/2026-12-22-line-template/scripts/line_template-e8d9a2d5.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` اختياري؛ بدون مسار يبحث السكربت عن `inputs/ZL3b-n.txt` صعودًا من مكانه. لا مسارات مطلقة في السكربت. المسارات الثلاثة أُنتجت وتطابقت بايتًا ببايت في stdout وفي sha256 للمخرجات الأربعة.

sha256 للمخرجات:
```
d5b9bbde418694dae4282e8b5d95a45197b77ab034e312360a0a15c5d3acc46c  line-shape-top.csv
4de8ebd193be8ffc3ee8eb692213aedd94f71577133bcfdef283bef22dbc67fc  line-shapes.csv
b080714a7243c82470d95dda6a2d4de86401499e51586014b36c9586a48ea8a5  line_template-results.json
e78fa8b92fac72945a1e1e4ce5292376c154bf3a5709452d915697d81794b11f  section-sharing.csv
```

---

# English

Script: `scripts/line_template-e8d9a2d5.py`, md5 `e8d9a2d54f441f8b6ced6ae060ca31d6`. Manuscript `inputs/ZL3b-n.txt`.

## Definition, written before the run

* **Unit**: one EVA letter; the digraphs `ch sh ee ii` are one unit each (the bar5 tokenizer of steps 2-7, and the unit definition of register entries 5.2 and 5.4).
* **Line**: a running-text line of ZL3b-n, i.e. a locus whose code field is `P`. Text only: `<...>` tags removed, `[a:b]` takes `a`, `{}` removed, then split on `[.,;=\s]+`.
* **Token**: a split piece with two units or more. Shorter pieces are dropped.
* **Class**: the number of digit-units in the token, digits being `o=6 y=5 e=4 ch=3 i=2 a=1 d=0`, where `6` means six or more. A token with no digit-unit is class `0`. A token containing the unreadable unit `?` is class `X` (no value).
* **Shape**: the sequence of classes of the line.
* **Metric**: number of distinct shapes; top-5 and top-10 coverage = the share of lines whose shape is one of the five (ten) most frequent shapes.
* **Control**: 200 shuffles of the token pool inside the language group, re-cut by the original line lengths (token multiset and line lengths kept). Seed 20261222.
* **Verdict**: a template exists (Standing) if top-5 coverage is strictly above the 95th percentile of the 200 shuffles; otherwise Failed.
* **Fixed/variable** (applies only if a template exists): inside the length group of a top shape, a position is fixed if the entropy of its class is below 1.0 bit, variable otherwise.
* **Sections**: the section names of the page comments, mapped exactly as `outputs/2026-12-16/scripts/context_test-c51d36e4.py` maps them.
* **Section control**: 200 shuffles of section labels across lines, section sizes kept.

## Result

The corpus holds 4,130 lines with tokens (27 of them with a single token) and 33,265 tokens. Class `X` occurs in 95 tokens, class `0` in 116. A: 1,557 lines over 114 pages. B: 2,478 lines over 83 pages. 95 lines sit on 10 pages with no `$L`.

| Group | Lines | Distinct shapes | Top-5 coverage (lines) | Shuffle median | Shuffle p95 | Top-10 | Shuffle p95 | p (high) | p (low) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 1,557 | 1,381 | 0.0193 (30 lines) | 0.0218 | 0.0257 | 0.0334 | 0.0417 | 0.9104 | 0.1542 | **Failed** |
| B | 2,478 | 2,431 | 0.0085 (21 lines) | 0.0081 | 0.0093 | 0.0145 | 0.0145 | 0.3831 | 0.8259 | **Failed** |
| All | 4,130 | 3,780 | 0.0114 (47 lines) | 0.0109 | 0.0126 | 0.0196 | 0.0206 | 0.3284 | 0.7562 | **Failed** |

Top five shapes in A: `3-3-2` (7 lines), `2-2-2-2` (6), `2-2-3` (6), `3-2-2` (6), `2-3` (5). In B: `4` (5), `1-3` (4), `2-2-2-2` (4), `3` (4), `3-3` (4).

Class counts per token, A: `0` 31, `1` 1,943, `2` 4,089, `3` 2,649, `4` 1,022, `5` 428, `6` 208, `X` 36. B: `0` 85, `1` 3,936, `2` 7,644, `3` 6,144, `4` 3,626, `5` 1,080, `6` 285, `X` 59.

Sensitivity: dropping `X` tokens instead of classing them, A gives 1,383 shapes, top-5 0.019194, top-10 0.033909; B gives 2,490, 0.009739, 0.016751; all gives 3,767, 0.011380, 0.020097.

Positions: `line_template-results.json` holds, per group, the per-position entropy over the length group of each of the top five shapes. It is read only if a template exists; the numbers are recorded as they stand, with no verdict attached.

## Verdict on the line template

**Failed in A, in B and over all lines.** Top-5 coverage is 1.93% in A and 0.85% in B, both inside the shuffle range (A: median 2.18%, p95 2.57%; B: 0.81%, 0.93%), with high-tail p 0.9104 and 0.3831. Distinct shapes are close to the number of lines: 1,381 of 1,557 in A, 2,431 of 2,478 in B.

## Addition: do repeated shapes get shared between sections?

| Section | Lines | Distinct shapes | Shapes shared with another section | Share of lines whose shape occurs elsewhere |
|---|---|---|---|---|
| astronomical | 56 | 51 | 23 | 0.500000 |
| biological | 745 | 729 | 41 | 0.075168 |
| cosmological | 107 | 103 | 23 | 0.252336 |
| herbal | 1,608 | 1,420 | 97 | 0.118159 |
| pharmaceutical | 224 | 224 | 8 | 0.035714 |
| text-only | 1,390 | 1,384 | 46 | 0.035252 |

Of 3,780 shapes, 3,673 occur in one section, 88 in two, 14 in three and 5 in four.

Overall, the share of lines whose shape occurs in another section is 0.086683, against a shuffle median of 0.108959 and a p95 of 0.113317; high-tail p 1.0, **low-tail p 0.004975**. Mean pairwise Jaccard is 0.007182, against a shuffle median of 0.009127 and a p95 of 0.010850, low-tail p 0.009950. The highest pairs are `biological|herbal` 0.016080, `astronomical|herbal` 0.014480, `cosmological|herbal` 0.013980.

Verdict on "do sections share their shapes more than chance": **Failed** (0.0867 is not above 0.1133), and the value sits in the low tail of the shuffle (p = 0.004975): sections keep their own shapes more than chance.

## Reproducing

```
python3 outputs/2026-12-22-line-template/scripts/line_template-e8d9a2d5.py
python3 line_template-e8d9a2d5.py                 # from inside scripts/
python3 outputs/2026-12-22-line-template/scripts/line_template-e8d9a2d5.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` is optional; without it the script searches upward from its own location for `inputs/ZL3b-n.txt`. No absolute paths. The three invocation paths were run and matched byte for byte in stdout and in the sha256 of all four outputs (listed above).
