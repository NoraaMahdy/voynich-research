# 4.9 — جداول نايبه: ٤١٤ تعيين · Naibbe tables — 2026-12-22

**الحكم: مكتمل ٤١٤.**

السكربت: `scripts/naibbe_tables.py` · الجدول: `data/naibbe_414.csv` · الفحوص: `results/naibbe-checks.json` · التسجيل المسبق: `PREREG.md`
المصدر: Greshko, «The Naibbe cipher…», **Cryptologia**، ص 573–609، DOI `10.1080/01611194.2025.2566408`، جداوله 1–3 من أزرار «Download CSV» بتاعة المقال نفسها (اتجابت ٢٢ ديسمبر ٢٠٢٦، ٥:٥٦ م EET، HTTP 200، من متصفح السحابة لأن المسار المباشر محجوب بـCloudflare).

## اللي اتعمل

1. **الاستخراج**: الجداول التلاتة اتنزّلت كما هي (`data/table1-alpha-beta1.csv` · `data/table2-beta2-beta3.csv` · `data/table3-gamma1-gamma2.csv`) واتفكّت لجدول واحد: **414 صفًا** = (الجدول: α β1 β2 β3 γ1 γ2) × (الحرف: 23 حرفًا بلا J K W) × (الحالة: unigram · bigram start · bigram end). كل صف فيه الرمز كما في المصدر (`<...>`)، والرمز بلا أقواس، والحالة، والجدول، ورقم جدول الورقة، ونص المصدر بالـDOI.
2. **الفاضي**: ولا خلية فاضية. `status` = ok في 414.
3. **المقارنة مع الريبو**: مفيش نسخة جداول في الريبو أصلًا. 13 سكربت قديم في `outputs/2026-12-16/scripts/` بيقرأوا ملفًا اسمه `naibbe_tables_greshko2025-f3504ab9.csv` مش موجود في الشجرة ولا في تاريخ git (0 نتيجة في `git log --all`). يعني الفرق = «الريبو كان بيشير لجدول مش موجود؛ الجدول بقى موجود دلوقتي بـ414 تعيين».
4. **التحقق**:

| الحالة | التعيينات | موجودة في ZL3b | النسبة | غير الموجودة |
|---|---|---|---|---|
| unigram | 138 | 136 | 98.55% | `qotdy` · `olkdy` |
| bigram start | 138 | 138 | 100% | — |
| bigram end | 138 | 138 | 100% | — |

* **التعارضات**: صفر حالة (حرف، جدول، حالة) بأكثر من رمز. لكن **48 رمزًا** بيتكرروا على أكثر من (حرف، جدول، حالة) — أعلىهم `dar` في 4 مواضع، و`air` و`al` و`ar` و`dair` و`dal` و`ol` و`or` في 3 مواضع لكل منهم. ده تجميع أصوات (homophony) عبر الجداول، ومسجل بالتفصيل في `results/naibbe-checks.json` تحت `conflicts.details`.
* **الرمزين الناقصين**: `qotdy` و`olkdy` مش موجودين في ZL3b لا كلمة ولا جزء من كلمة (0 ظهور). الورقة نفسها بتقول إن الأفيشات اتجابت من تقطيع VT، فالتوقع إنهم من VT مش من ZL3b — مسجل كملاحظة، مش تصحيح.

## حدود مسجلة

* المصدر هو ملفات CSV اللي بتقدمها الدار على صفحة المقال (نفس الجداول 1–3)، مش نسخة PDF مطبوعة.
* القابلية للتطبيق اتفحصت على **تقطيع H1** (سطور P، حروف EVA). الرموز اللي فيها حروف مش موجودة في ZL3b أصلًا مش ممكن تتحقق، ومفيش ولا واحد منها هنا.
* التعارضات المسجلة هي تكرار رموز، مش خطأ في المصدر: الجدول مبني على إعادة استخدام الأصوات عبر الجداول الستة.

## الإعادة

```
python3 outputs/2026-12-22-4.9-naibbe-tables/scripts/naibbe_tables.py
python3 naibbe_tables.py                       # من داخل scripts/
python3 outputs/2026-12-22-4.9-naibbe-tables/scripts/naibbe_tables.py --manuscript inputs/ZL3b-n.txt
```
`--manuscript` اختياري؛ يبحث عن `inputs/ZL3b-n.txt` صعودًا. لا مسارات مطلقة. البيانات في `data/` مرفقة مع السكربت، فالجدول بيتعاد بناؤه من المصدر المنزّل بلا شبكة.

---

# English

**Verdict: complete 414.**

Script `scripts/naibbe_tables.py`, table `data/naibbe_414.csv`, checks `results/naibbe-checks.json`, pre-registration `PREREG.md`. Source: Greshko, "The Naibbe cipher…", Cryptologia, pp. 573–609, DOI `10.1080/01611194.2025.2566408`, tables 1–3 taken from the article's own Download CSV endpoints on 22 Dec 2026, 17:56 EET (HTTP 200, through the cloud browser because the direct path is Cloudflare-blocked).

## What was done

1. **Extraction**: the three CSVs were saved verbatim (`data/table1-alpha-beta1.csv`, `data/table2-beta2-beta3.csv`, `data/table3-gamma1-gamma2.csv`) and expanded into one table of **414 rows** = (table: α β1 β2 β3 γ1 γ2) × (letter: 23, no J K W) × (state: unigram, bigram start, bigram end). Each row carries the symbol as published (`<...>`), the symbol without brackets, the state, the table, the paper table number and the source string with the DOI.
2. **Empty cells**: none. `status` is ok for all 414.
3. **Comparison with the repo**: the repo holds no copy of the tables. Thirteen old scripts under `outputs/2026-12-16/scripts/` read a file named `naibbe_tables_greshko2025-f3504ab9.csv` that exists neither in the tree nor in git history (0 hits in `git log --all`). The difference is therefore: the repo pointed at a table it did not have, and the table now exists with 414 assignments.
4. **Verification**:

| State | Assignments | Present in ZL3b | Share | Missing |
|---|---|---|---|---|
| unigram | 138 | 136 | 98.55% | `qotdy`, `olkdy` |
| bigram start | 138 | 138 | 100% | none |
| bigram end | 138 | 138 | 100% | none |

* **Conflicts**: no (letter, table, state) triple carries more than one symbol. But **48 symbols** are reused across more than one triple: `dar` in 4, and `air`, `al`, `ar`, `dair`, `dal`, `ol`, `or` in 3 each. That is homophony across the six tables, and it is listed in full in `results/naibbe-checks.json` under `conflicts.details`.
* **The two missing symbols**: `qotdy` and `olkdy` occur nowhere in ZL3b, neither as a word nor inside one. The paper states that its affixes were drawn from the VT transliteration, so they are expected to be VT-only; recorded as a note, not a correction.

## Limits on the record

* The source is the CSV files the publisher serves on the article page (the same tables 1–3), not a printed PDF copy.
* Applicability was checked on the H1 tokenisation (P-loci, EVA letters). Symbols containing letters absent from ZL3b cannot be checked; none of the 414 has that problem.
* The recorded "conflicts" are symbol reuse, not a source error: the tables are built to reuse sounds across the six tables.
