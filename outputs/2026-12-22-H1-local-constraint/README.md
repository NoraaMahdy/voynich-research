# H1 — هل المولَّد بيطابق الكتاب؟ · Does the order-1 generator match the book? — 2026-12-22

السكربت: `scripts/h1_local_constraint-cded9183.py` · md5 `cded918307ea1c5d2058e67428fd4c19`
المخطوط: `inputs/ZL3b-n.txt` (sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`)
المخرجات: `results/h1-results.json` · `results/h1-metrics.csv` · `results/generated-A.txt` · `results/generated-B.txt`

## تصحيح الحكم الأول (مسجل هنا بالتاريخ والسبب)

التشغيلة الأولى (٢٢ ديسمبر ٢٠٢٦، ٥:١٤ م EET، السكربت `h1_local_constraint-33decc5a.py`) حكمت «local — القيد محلي» لأن المولَّد كان **خارج** مدى ضابط الخلط في التلات مقاييس. الحكم ده **مسحوب**.

السبب: الضابط كان معطوبًا. الخلط بيخلط الكلمات جوّه السطر، فبيحافظ على كل كلمة، وبالتالي على كل طول كلمة وكل عدّ نوع. النتيجة: M1 = 0 و M2 = قيمة الكتاب بالظبط في الـ200 خلطة كلها — مدى عرضه صفر — فأي نص يطلع «برّه المدى» فيهم بالضرورة، والحكم كان حتمي مش قياس. وكمان السؤال الأصلي هو **هل المولَّد بيطابق الكتاب**، مش هل بيختلف عن الخلط.

التصحيح (٥:١٦ م EET): الضابط بقى **bootstrap على سطور المجموعة المحجوزة** — ١٠٠٠ إعادة سحب بنفس الحجم وبذرة 20261222 — والمقارنة بقت مع الكتاب. النتيجة: **Failed في A وB**. أرقام التشغيلة الأولى (المولَّد والخلط) محفوظة في JSON تحت `metrics_vs_shuffle_secondary` للسجل، ومش هي أساس الحكم.

## التعريف — مكتوب قبل التشغيل

* **الكلمات**: نفس تقطيع تشغيلة قالب السطر (2026-12-22): السطر = locus نوعه P، `<...>` تُحذف، `[أ:ب]` يأخذ أ، `{}` تُحذف، قسمة على `[.,;=\s]+`، التوكنة ≥2 وحدة، والوحدة حرف EVA والديجرافات `ch sh ee ii` وحدة واحدة. الكلمة = تتابع وحدات التوكنة.
* **التقسيم**: لكل مجموعة لغة (A، B) بترتيب الملف: أول 80% تدريب، آخر 20% اختبار. التقسيم بلا أرقام عشوائية، فبذرته غير منطبقة ومسجلة `null`. بذرة التوليد 20261222.
* **الموديل**: ماركوف رتبة أولى على مستوى الكلمة، مقدَّر على سطور التدريب وحدها. الحالات = أنواع الكلمات + `START` + `END`؛ كل سطر تدريب هو `START w1 … wn END`، وكل انتقال يُعد مرة لكل ظهور.
* **التوليد**: عدد سطور مساوٍ لعدد سطور الاختبار؛ كل سطر يبدأ من `START` ويسحب الكلمة التالية من توزيع الحالة حتى `END` أو حتى 40 توكنة (السقف وعدد السطور التي بلغته مسجلان).
* **المقاييس**، وكلها تُحسب بنفس الدالة على أي مجموعة سطور:
  * **M1 توزيع أطوال الكلمات**: TVD بين توزيع أطوال كلمات النص وتوزيع مجموعة الاختبار المحجوزة. الطول بالوحدات، مجمَّع 2..20 و«≥21».
  * **M2 تغطية أعلى 50 نوعًا**: نسبة التوكنات التي تنتمي إلى أكثر 50 نوع كلمة تكرارًا في النص نفسه.
  * **M3 تغطية أعلى 50 bigram**: نسبة توكنات الـbigram التي تنتمي إلى أكثر 50 bigram تكرارًا في النص نفسه. الـbigram = زوج مرتب متجاور داخل السطر، و`START` قبل أول كلمة و`END` بعد آخر كلمة.
* **الضابط**: bootstrap على سطور المجموعة المحجوزة — ١٠٠٠ إعادة سحب مع الإرجاع بنفس عدد السطور، بذرة 20261222؛ تُحسب M1 وM2 وM3 على كل إعادة، والمدى هو الفترة المركزية 95% [مئين 2.5، مئين 97.5]، والوسيط مسجل.
* **التسامح، مكتوب قبل التشغيل**: المقياس **مطابق** إذا تحقق الشرطان: (١) قيمة المولَّد داخل فترة الـ95% المركزية للـbootstrap؛ (٢) فرقه عن قيمة الكتاب جوّه التسامح — فرق نسبي ≤ 10% في M2 وM3، وفرق مطلق ≤ 0.05 في M1 (قيمة الكتاب فيه صفر بالبناء).
* **الحكم**: مطابق إذا تطابقت التلات مقاييس؛ وإلا **مش مطابق** مع تسمية المقاييس اللي فشلت.

## النتيجة

| المجموعة | سطور تدريب/توكنات | اختبار/توكنات | مفردات | انتقالات | مولَّد سطور/توكنات | بلغوا السقف |
|---|---|---|---|---|---|---|
| A | 1,245 / 7,683 | 312 / 2,686 | 2,760 | 7,424 | 312 / 1,959 | 1 |
| B | 1,982 / 17,570 | 496 / 4,807 | 4,099 | 15,128 | 496 / 4,357 | 1 |

| المجموعة | المقياس | الكتاب | المولَّد | bootstrap مئين2.5 | وسيط | مئين97.5 | داخل 95%؟ | الفرق | جوّه التسامح؟ | مطابق؟ |
|---|---|---|---|---|---|---|---|---|---|---|
| A | M1 TVD أطوال | 0 | 0.094737 | 0.011661 | 0.021660 | 0.036291 | لا | 0.094737 | لا (>0.05) | **لا** |
| A | M2 تغطية 50 نوعًا | 0.367461 | 0.388974 | 0.354348 | 0.378399 | 0.401543 | نعم | 0.021513 (5.9%) | نعم | نعم |
| A | M3 تغطية 50 bigram | 0.064376 | 0.105680 | 0.080991 | 0.089983 | 0.102387 | لا | 0.041304 (64.2%) | لا | **لا** |
| B | M1 TVD أطوال | 0 | 0.025470 | 0.007094 | 0.014388 | 0.024861 | لا | 0.025470 | نعم (≤0.05) | **لا** |
| B | M2 تغطية 50 نوعًا | 0.333680 | 0.392931 | 0.325659 | 0.340157 | 0.355039 | لا | 0.059251 (17.8%) | لا | **لا** |
| B | M3 تغطية 50 bigram | 0.050915 | 0.064496 | 0.058325 | 0.063782 | 0.070048 | نعم | 0.013582 (26.7%) | لا | **لا** |

أقصى قيمة في الـ1000 إعادة: A — M1 0.044158، M2 0.414317، M3 0.110928. B — M1 0.032222، M2 0.364650، M3 0.072897.
عدد الأنواع والـbigrams: A المولَّد 886 نوعًا و1,859 bigram مقابل 1,202 و2,762 في الاختبار؛ B المولَّد 1,429 و3,857 مقابل 1,766 و4,791.

## الحكم

**A: مش مطابق — Failed (فشل M1 وM3). B: مش مطابق — Failed (فشل M1 وM2 وM3).**

المولَّد بيركّز على الـbigrams الأعلى أكتر من الكتاب: A 0.105680 مقابل 0.064376 (فرق 64.2%، فوق مئين 97.5 = 0.102387 وتحت أقصى الـ1000 إعادة 0.110928)، وB 0.064496 مقابل 0.050915 (فرق 26.7%، داخل الـ95% بس برّه تسامح الـ10%). وفي B فشل M2 كذلك: 0.392931 مقابل 0.333680، فوق مئين 97.5 = 0.355039.

**سجل ثانوي (مش أساس الحكم):** في التشغيلة الأولى، مقابل 200 خلطة داخل السطور: A خارج المدى في التلاتة، B خارج المدى في التلاتة — وده محفوظ في JSON تحت `metrics_vs_shuffle_secondary` مع تحذير أن M1 وM2 مداهما صفر بالبناء.

## الإعادة

```
python3 outputs/2026-12-22-H1-local-constraint/scripts/h1_local_constraint-cded9183.py
python3 h1_local_constraint-cded9183.py                 # من داخل scripts/
python3 outputs/2026-12-22-H1-local-constraint/scripts/h1_local_constraint-cded9183.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` اختياري؛ بدون مسار يبحث عن `inputs/ZL3b-n.txt` صعودًا من مكان السكربت ويكتب في `../results/`. لا مسارات مطلقة. المسارات الثلاثة أعطت نفس الـstdout ونفس sha256 للمخرجات الأربعة. ملفات `generated-A.txt` و`generated-B.txt` طلعت بنفس sha256 بتاع التشغيلة الأولى بالظبط (التوليد ما اتغيرش، المقارنة هي اللي اتغيرت).

sha256 للمخرجات:
```
f8e40d4a9a6351b793ad9d8067e1c09d0b6f3f27c41438398872243e35d9502b  generated-A.txt (7,961 بايت)
6e629aa40cc68ca7d599c34755270f4da0fc6970eedf4853e7d2d21a13b1f262  generated-B.txt (11,017)
0eff08091a9ed30ddb049ca11153f1f546096f761acf47b09ba82aa0faa92dad  h1-metrics.csv
739922810902da5aa5ff5084af76131965e9015e5b4d3801d6731acce955da31  h1-results.json
```

---

# English

Script `scripts/h1_local_constraint-cded9183.py`, md5 `cded918307ea1c5d2058e67428fd4c19`. Manuscript `inputs/ZL3b-n.txt`.

## Correction of the first verdict (recorded here with date and reason)

The first run (22 Dec 2026, 5:14 PM EET, script `h1_local_constraint-33decc5a.py`) returned "local" because the generator sat outside the within-line shuffle range on all three metrics. That verdict is withdrawn.

The control was broken. Shuffling words inside a line keeps every word, and with it every word length and every type count. M1 was therefore 0 and M2 was exactly the book's value in all 200 shuffles, a range of zero width, so any text lands "outside" those two by construction and the verdict was inevitable rather than measured. The question is also whether the generator matches the book, not whether it differs from a shuffle.

Corrected at 5:16 PM EET: the control is now a bootstrap on the held-out lines, 1000 resamples at the same size with seed 20261222, and the comparison is against the book. The result is **Failed in A and B**. The first run's generator and shuffle numbers stay in the JSON under `metrics_vs_shuffle_secondary` for the record and are not the basis of the verdict.

## Definition, written before the run

* **Words**: the tokenisation of the line-template run (2026-12-22): a line is a P-locus running-text line; `<...>` removed, `[a:b]` takes `a`, `{}` removed, split on `[.,;=\s]+`; a token needs two units or more; a unit is one EVA letter with `ch sh ee ii` folded. A word is the token's unit sequence.
* **Split**: per language group (A, B) in file order, the first 80% train and the last 20% test. The split uses no random numbers, so its seed is not applicable and is recorded as `null`. Generation seed 20261222.
* **Model**: a first-order Markov model over words, estimated on the training lines only. States are word types plus `START` and `END`; each training line is `START w1 … wn END`, and each transition is counted once per occurrence.
* **Generation**: as many lines as the test set holds; each line starts at `START` and draws the next word from the state's distribution until `END` or until 40 tokens (the cap and the number of lines that hit it are recorded).
* **Metrics**, each computed by the same function on any set of lines:
  * **M1 length distribution**: TVD between the text's word-length histogram and that of the held-out test set. Length in units, bucketed 2..20 and ">=21".
  * **M2 top-50 type coverage**: the share of word tokens belonging to the 50 most frequent word types of the text itself.
  * **M3 top-50 bigram coverage**: the share of bigram tokens belonging to the 50 most frequent bigrams of the text itself. A bigram is an ordered adjacent pair inside a line, with `START` before the first word and `END` after the last.
* **Control**: bootstrap on the held-out lines, 1000 resamples with replacement at the same line count, seed 20261222; M1, M2 and M3 recomputed on each resample. The range is the central 95% interval [p2.5, p97.5], with the median recorded.
* **Tolerance, fixed before the run**: a metric is MATCHED when both hold: (i) the generator's value lies inside the central 95% bootstrap interval; (ii) its gap from the book's own value is within tolerance, a relative gap of at most 10% for M2 and M3 and an absolute gap of at most 0.05 for M1, whose book value is 0 by construction.
* **Verdict**: matching iff all three metrics match; otherwise not matching, with the failing metrics named.

## Result

| Group | Train lines/tokens | Test lines/tokens | Vocab | Transitions | Generated lines/tokens | Cap hits |
|---|---|---|---|---|---|---|
| A | 1,245 / 7,683 | 312 / 2,686 | 2,760 | 7,424 | 312 / 1,959 | 1 |
| B | 1,982 / 17,570 | 496 / 4,807 | 4,099 | 15,128 | 496 / 4,357 | 1 |

| Group | Metric | Book | Generator | Boot p2.5 | Median | Boot p97.5 | Inside 95%? | Gap | Within tolerance? | Matched? |
|---|---|---|---|---|---|---|---|---|---|---|
| A | M1 length TVD | 0 | 0.094737 | 0.011661 | 0.021660 | 0.036291 | no | 0.094737 | no (>0.05) | **no** |
| A | M2 top-50 types | 0.367461 | 0.388974 | 0.354348 | 0.378399 | 0.401543 | yes | 0.021513 (5.9%) | yes | yes |
| A | M3 top-50 bigrams | 0.064376 | 0.105680 | 0.080991 | 0.089983 | 0.102387 | no | 0.041304 (64.2%) | no | **no** |
| B | M1 length TVD | 0 | 0.025470 | 0.007094 | 0.014388 | 0.024861 | no | 0.025470 | yes (<=0.05) | **no** |
| B | M2 top-50 types | 0.333680 | 0.392931 | 0.325659 | 0.340157 | 0.355039 | no | 0.059251 (17.8%) | no | **no** |
| B | M3 top-50 bigrams | 0.050915 | 0.064496 | 0.058325 | 0.063782 | 0.070048 | yes | 0.013582 (26.7%) | no | **no** |

Bootstrap extremes over the 1000 resamples: A M1 0.044158, M2 0.414317, M3 0.110928; B M1 0.032222, M2 0.364650, M3 0.072897.
Types and bigrams: A generated 886 types and 1,859 bigrams against 1,202 and 2,762 in the test set; B generated 1,429 and 3,857 against 1,766 and 4,791.

## Verdict

**A: not matching, Failed (M1 and M3 fail). B: not matching, Failed (M1, M2 and M3 fail).**

The generator concentrates more of the text on the top bigrams than the book does: A 0.105680 against 0.064376, a 64.2% gap and above the bootstrap p97.5 of 0.102387; B 0.064496 against 0.050915, a 26.7% gap, inside the 95% interval but outside the 10% tolerance. In B, M2 fails as well: 0.392931 against 0.333680, above the p97.5 of 0.355039.

**Secondary record (not the basis of the verdict):** against the 200 within-line word shuffles of the first run, the generator was outside the range on all three metrics in A and in B. That is kept in the JSON under `metrics_vs_shuffle_secondary`, with the note that M1 and M2 had zero-width ranges by construction.

## Reproducing

```
python3 outputs/2026-12-22-H1-local-constraint/scripts/h1_local_constraint-cded9183.py
python3 h1_local_constraint-cded9183.py                 # from inside scripts/
python3 outputs/2026-12-22-H1-local-constraint/scripts/h1_local_constraint-cded9183.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` is optional; without it the script searches upward from its own location for `inputs/ZL3b-n.txt` and writes to `../results/`. No absolute paths. The three invocation paths gave the same stdout and the same sha256 for all four outputs. `generated-A.txt` and `generated-B.txt` came out with exactly the same sha256 as in the first run: generation did not change, only the comparison.
