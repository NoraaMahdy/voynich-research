# H3 — الضابطان: اللغة والطول · H3 controls: language and length — 2026-12-22

السكربت: `scripts/h3_controls-51c793a0.py` · md5 `51c793a0f69c4107c585bfca3e811120`
المخطوط: `inputs/ZL3b-n.txt` · دانتي: `inputs/dante_clean_v1.txt`
المخرجات: `results/h3-controls.json` · `results/h3-controls.csv`
السجل السابق: `outputs/2026-12-22-H3-value-arithmetic/` (تشغيلة أولى) و`outputs/2026-12-22-H3-replication/` (تكرار، M3 بنية · M1b غير مستقرة).

## التسجيل المسبق — مكتوب قبل التشغيل

**الغرض، مكتوب هنا مقدَّمًا: الضابطان للفصل لا للتأكيد.** الغرض تفريق إشارة M3 عن خاصية نص عامة وعن أثر طول الكلمة، مش تأكيد الإشارة.

* **الكتاب**: نفس تعريفات H3 (تقطيع H1، القيمة = عدد وحدات الرقم 0..6، الطول = عدد وحدات الكلمة)، والإحصاءات على الـ20% المحجوزة بترتيب الملف.
* **دانتي، تعريف مكافئ**: `inputs/dante_clean_v1.txt`، سطر الملف = سطر؛ الكلمات مفصولة بمسافة مع إسقاط غير الحروف؛ **القيمة = عدد حروف العلّة (a e i o u)**، والطول = عدد الحروف. **العينة، محددة هنا: أول 1000 سطر** (6,220 كلمة).
* **المقاييس** على الأزواج المتجاورة جوّه السطور: `raw` = سبيرمان lag-1 بين v(i) وv(i+1) · `partial` = الارتباط الجزئي (على الرتب) بين v(i) وv(i+1) مع تثبيت الطولين l(i) وl(i+1) بصيغة التحكم المزدوج القياسية · `length` = سبيرمان lag-1 بين l(i) وl(i+1).
* **الـnulls**: 2000 خلطة داخل كل سطر. مقاييس القيمة بتخلط القيم (الأطوال في مكانها)؛ مقياس الطول بيخلط الأطوال (القيم في مكانها). البذور 20261222 للقيم و20261224 للأطوال.
* **الإحصاء والتسامح**: p ثنائي الجانب من الرتب، **α = 0.00625** (بونفيروني 0.05/8 من التكرار)، والتسامح مطلق 0.05 على الفرق عن وسيط الـnull.
* **الخلايا**: C1 الكتاب A raw · C2 الكتاب B raw · C3 دانتي raw · C4 الكتاب A جزئي · C5 الكتاب B جزئي · C6 دانتي جزئي · C7 الكتاب A طول · C8 الكتاب B طول · C9 دانتي طول.
* **قاعدة الحكم، بهذا الترتيب**: أثر طول = (C1 عدّى وC4 فشل) و(C2 عدّى وC5 فشل) · خاصية نص عامة = C6 عدّى α و|C6| ≥ نصف min(C4، C5) · بنية مميزة = C4 وC5 عدّوا بالتسامح و(C6 فشل α أو |C6| < نصف min(C4، C5)) · وإلا مختلط بكل الأعلام.

## النتيجة

| الخلية | الأزواج | rho | وسيط null | مدى null [2.5، 97.5] | p | الفرق | جوّه التسامح؟ | عدّى؟ |
|---|---|---|---|---|---|---|---|---|
| C1 الكتاب A raw | 2,374 | **0.1132** | 0.0567 | [0.0214، 0.0921] | 0.00200 | 0.0565 | نعم | نعم |
| C2 الكتاب B raw | 4,311 | **0.1409** | 0.0670 | [0.0427، 0.0928] | 0.00100 | 0.0739 | نعم | نعم |
| C3 دانتي raw | 5,220 | **−0.0713** | −0.0333 | [−0.0556، −0.0106] | 0.00400 | 0.0380 | لا | لا |
| C4 الكتاب A جزئي (تثبيت الطول) | 2,374 | **0.0262** | 0.0299 | [−0.0078، 0.0666] | 0.83958 | 0.0037 | لا | **لا** |
| C5 الكتاب B جزئي (تثبيت الطول) | 4,311 | **−0.0147** | 0.0405 | [0.0144، 0.0669] | 0.00100 | 0.0552 | نعم | «عدّى» في الاتجاه **السالب** |
| C6 دانتي جزئي | 5,220 | **−0.0702** | −0.0652 | [−0.0884، −0.0416] | 0.67466 | 0.0050 | لا | لا |
| C7 الكتاب A طول | 2,374 | 0.1342 | 0.0610 | [0.0275، 0.0964] | 0.00100 | 0.0732 | نعم | نعم |
| C8 الكتاب B طول | 4,311 | 0.1854 | 0.0725 | [0.0466، 0.0971] | 0.00100 | 0.1129 | نعم | نعم |
| C9 دانتي طول | 5,220 | −0.0762 | −0.0387 | [−0.0609، −0.0155] | 0.00100 | 0.0375 | لا | لا |

العينات: الكتاب A — 1,557 سطرًا، الـ20% = 312 سطرًا و2,686 كلمة؛ B — 2,478 سطرًا، الـ20% = 496 سطرًا و4,807 كلمة؛ دانتي — 1,000 سطر و6,220 كلمة.

الأعلام: `length_effect` لا · `general_property` لا · `distinctive` لا · `book_partial_survives` لا · `dante_above_half_of_book_partial` نعم. **الحالة بالقاعدة الحرفية: مختلط.**

## الحكم

**أثر طول.** الإشارة ما بتعدّيش تثبيت الطول في أي مجموعة:

* في A: الارتباط الجزئي 0.0262 مقابل وسيط null 0.0299، داخل المدى [−0.0078، 0.0666]، p = 0.83958 — **راح تمامًا**.
* في B: الارتباط الجزئي −0.0147، **أقل** من مدى null [0.0144، 0.0669]، p = 0.00100 — راح كمان (في الاتجاه السالب).
* وفي نفس الوقت ارتباط الطول نفسه قوي في المجموعتين: A 0.1342 (null 0.0610) وB 0.1854 (null 0.0725)، p = 0.00100 في الاتنين، وأكبر من ارتباط القيمة نفسه (0.1132 و0.1409).

**ضابط اللغة:** دانتي **مش** بيحمل نفس الإشارة. ارتباط القيمة عنده −0.0713 (null −0.0333) — **إشارة سالبة**، عكس إشارة الكتاب، ومقدارها 63% من A و51% من B، والفرق عن وسيط الـnull 0.0380 أقل من التسامح المكتوب 0.05. والجزئي عنده −0.0702 داخل مداه [−0.0884، −0.0416] (p = 0.67466). يعني: مفيش خاصية نص عامة بالحجم ده في الاتجاه الموجب؛ اللي في دانتي حاجة تانية أصغر وبإشارة معاكسة.

**عيبان في القاعدة اللي كتبتها قبل التشغيل، لازم يتقالوا:**
1. شرط «أثر طول» كان مكتوب «C5 يفشل»، وC5 عدّى في **الاتجاه السالب** (تحت مدى الـnull)، فالقاعدة ما التقطتش أثر الطول وطلّعت «مختلط». الشرط الصح كان «الارتباط الجزئي الموجب ما يعدّيش».
2. عتبة «نصف min(C4، C5)» بقت **سالبة** (−0.00735) لأن C5 سالب، فمقارنة دانتي بيها بقت تتحقق تلقائيًا. العتبة الصح تُحسب على القيم الموجبة أو على المقدار.

بالتصحيح ده، الحالة الوحيدة اللي بتوصف الأرقام هي **أثر طول**: إشارة القيمة في الكتاب هي نتيجة لترابط أطوال الكلمات المتجاورة، مش ترابط في القيم نفسها.

## الإعادة

```
python3 outputs/2026-12-22-H3-controls/scripts/h3_controls-51c793a0.py
python3 h3_controls-51c793a0.py                 # من داخل scripts/
python3 outputs/2026-12-22-H3-controls/scripts/h3_controls-51c793a0.py --manuscript inputs/ZL3b-n.txt --dante inputs/dante_clean_v1.txt
```
`--manuscript` و`--dante` اختياريان؛ بدونهم السكربت يبحث عن `inputs/ZL3b-n.txt` و`inputs/dante_clean_v1.txt` صعودًا ويكتب في `../results/`. لا مسارات مطلقة. المسارات التلاتة أعطت نفس الـstdout ونفس sha256 للمخرجات.

sha256 للمخرجات:
```
28a4aaab93556ea316fb88053ed84af7bc6dda77f9f0ad336742855ca39fca01  h3-controls.csv (1,072 بايت)
aa71ce9b099729a5749aa02c973c9390fc2d1b7ddcf9c2479eefa60f4779ce5b  h3-controls.json (4,334)
```

---

# English — H3 controls

Script `scripts/h3_controls-51c793a0.py`, md5 `51c793a0f69c4107c585bfca3e811120`. Book `inputs/ZL3b-n.txt`, Dante `inputs/dante_clean_v1.txt`. Prior records: the first run and the replication (M3 structure, M1b unstable).

## Pre-registration, written before the run

**Purpose, stated in advance: these controls separate, they do not confirm.** They exist to tell the M3 signal apart from a general property of text and from a word-length artifact.

* **Book**: the H3 definitions (H1 tokenisation, value = number of digit-units 0..6, length = units in the word), statistics on the held-out 20% in file order.
* **Dante, equivalent definition**: `inputs/dante_clean_v1.txt`, one line of the file per line, words split on whitespace with non-letters dropped; **value = number of vowel letters (a e i o u)**, length = number of letters. **Sample fixed here: the first 1000 lines** (6,220 words).
* **Measures** over adjacent pairs inside lines: `raw` = Spearman lag-1 between v(i) and v(i+1); `partial` = the rank partial correlation between v(i) and v(i+1) controlling for both lengths l(i) and l(i+1) with the standard two-control recursion; `length` = Spearman lag-1 between l(i) and l(i+1).
* **Nulls**: 2000 shuffles inside each line. Value measures shuffle the values (lengths stay in place); the length measure shuffles the lengths (values stay in place). Seeds 20261222 for values, 20261224 for lengths.
* **Statistic and tolerance**: two-sided rank p, **alpha = 0.00625** (Bonferroni 0.05/8 carried over from the replication), absolute tolerance 0.05 on the gap from the null median.
* **Cells**: C1 book A raw, C2 book B raw, C3 Dante raw, C4 book A partial, C5 book B partial, C6 Dante partial, C7 book A length, C8 book B length, C9 Dante length.
* **Verdict rule, in this order**: length effect = (C1 passes and C4 fails) and (C2 passes and C5 fails); general property = C6 passes alpha and |C6| >= half of min(C4, C5); distinctive = C4 and C5 both pass with tolerance and (C6 fails alpha or |C6| < half of min(C4, C5)); otherwise mixed, with every flag printed.

## Result

| Cell | Pairs | rho | Null median | Null band [2.5, 97.5] | p | Gap | Within tolerance? | Passes? |
|---|---|---|---|---|---|---|---|---|
| C1 book A raw | 2,374 | **0.1132** | 0.0567 | [0.0214, 0.0921] | 0.00200 | 0.0565 | yes | yes |
| C2 book B raw | 4,311 | **0.1409** | 0.0670 | [0.0427, 0.0928] | 0.00100 | 0.0739 | yes | yes |
| C3 Dante raw | 5,220 | **-0.0713** | -0.0333 | [-0.0556, -0.0106] | 0.00400 | 0.0380 | no | no |
| C4 book A partial (length controlled) | 2,374 | **0.0262** | 0.0299 | [-0.0078, 0.0666] | 0.83958 | 0.0037 | no | **no** |
| C5 book B partial (length controlled) | 4,311 | **-0.0147** | 0.0405 | [0.0144, 0.0669] | 0.00100 | 0.0552 | yes | "passes" in the **negative** direction |
| C6 Dante partial | 5,220 | **-0.0702** | -0.0652 | [-0.0884, -0.0416] | 0.67466 | 0.0050 | no | no |
| C7 book A length | 2,374 | 0.1342 | 0.0610 | [0.0275, 0.0964] | 0.00100 | 0.0732 | yes | yes |
| C8 book B length | 4,311 | 0.1854 | 0.0725 | [0.0466, 0.0971] | 0.00100 | 0.1129 | yes | yes |
| C9 Dante length | 5,220 | -0.0762 | -0.0387 | [-0.0609, -0.0155] | 0.00100 | 0.0375 | no | no |

Samples: book A, 1,557 lines, held-out 312 lines and 2,686 words; book B, 2,478 lines, held-out 496 lines and 4,807 words; Dante, 1,000 lines and 6,220 words.

Flags: `length_effect` no, `general_property` no, `distinctive` no, `book_partial_survives` no, `dante_above_half_of_book_partial` yes. **State by the literal rule: mixed.**

## Verdict

**Length effect.** The signal does not survive the length control in either group:

* In A the partial correlation is 0.0262 against a null median of 0.0299, inside the band [-0.0078, 0.0666], p = 0.83958: it is gone.
* In B the partial correlation is -0.0147, below the null band [0.0144, 0.0669], p = 0.00100: it is gone there too, in the negative direction.
* Meanwhile the length correlation itself is strong in both groups: A 0.1342 (null 0.0610), B 0.1854 (null 0.0725), p = 0.00100 in both, and larger than the value correlation itself (0.1132 and 0.1409).

**Language control:** Dante does not carry the same signal. Its value correlation is -0.0713 (null -0.0333), a negative signal, opposite in sign to the book's, 63% of A's magnitude and 51% of B's, and its gap from the null median, 0.0380, is below the written tolerance of 0.05. Its partial is -0.0702, inside [-0.0884, -0.0416], p = 0.67466. There is no general property of this size in the positive direction; what Dante has is smaller and of the opposite sign.

**Two defects in the rule I wrote before the run, on the record:**
1. The "length effect" condition was written as "C5 fails", but C5 passed in the **negative** direction (below the null band), so the rule missed the length effect and returned mixed. The correct condition is "the positive partial correlation fails".
2. The "half of min(C4, C5)" threshold became **negative** (-0.00735) because C5 is negative, so the Dante comparison against it held automatically. The threshold should be computed on the positive values or on magnitudes.

With that correction the only state that describes the numbers is **length effect**: the value correlation in the book is a by-product of the correlation between the lengths of adjacent words, not a correlation in the values themselves.

## Reproducing

```
python3 outputs/2026-12-22-H3-controls/scripts/h3_controls-51c793a0.py
python3 h3_controls-51c793a0.py                 # from inside scripts/
python3 outputs/2026-12-22-H3-controls/scripts/h3_controls-51c793a0.py --manuscript inputs/ZL3b-n.txt --dante inputs/dante_clean_v1.txt
```
`--manuscript` and `--dante` are optional; without them the script searches upward for `inputs/ZL3b-n.txt` and `inputs/dante_clean_v1.txt` and writes to `../results/`. No absolute paths. The three invocation paths gave the same stdout and the same sha256 for both outputs.
