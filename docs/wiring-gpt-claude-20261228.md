AUTHOR: Instinct
# ربط شغل جي بي تي وكلود بالكود — ٢٨ ديسمبر ٢٠٢٦

الغرض: جدول واحد يبيّن كل حاجة في المستودع جاية من شغل جي بي تي أو كلود، وكل عنصر ليه نهاية واحدة بس: **موصول** (له أمر تشغيل واختبار بيشتغل ويثبت إنه شغال) أو **مستبعد** (مكتوب في قايمة الاستبعاد بسبب).

الفرع: `gpt-claude-wiring-20261228`. `main` ما اتلمسش.

## معيار «موصول» في المستودع ده

المستودع مفيهوش برنامج واحد بيتنادى عليه؛ الكود فيه سكربتات مستقلة كل واحد بيقرا من جذر المستودع. فـ«موصول» هنا معناه تلاتة حاجات مع بعض:

1. **أمر تشغيل واحد** من جذر المستودع، مكتوب في المستودع نفسه (مش في شات).
2. **اختبار في المستودع** بيشغّل الأمر ده ويتحقق من نتيجته (مش مجرد إن الملف موجود).

المستودع بيشترط كمان إن الاختبار يشتغل في CI (زي `h6-clean-clone.yml` و`h6b-clean-clone.yml`). ده مش متاح دلوقتي: التوكن اللي بيدفع للمستودع مالوش صلاحية `workflow`، وجيت هاب رفض الدفعة اللي فيها ملف `.github/workflows/`. الاختبار موجود وشغال في المستودع، والملف بتاع CI جاهز في آخر الوثيقة عشان يتضاف أول ما الصلاحية تبقى موجودة.

«مستبعد» معناه: العنصر مش داخل في الكود ولا بيتنادى عليه، وده مكتوب بسبب. المستندات كلها مستبعدة بحكم إنها مستندات، ومكانها الصح مكتوب معاها.

## الجدول

| العنصر | النوع | المكان | الحالة | السبب أو الاختبار |
|---|---|---|---|---|
| `outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py` (7,431 بايت) | كود (Python، stdlib) | `main` | **موصول** | اتربط: أمر `bash scripts/run_gpt_t1_check.sh` واختبار `tests/test_gpt_t1_check.py`. الاختبار بيعدّي (٥ اختبارات)، والتشغيل طلع نفس أرقام `gpt-t1-check-results.md` بالظبط (T1 عشبي 0.0242 على 124 صفحة، T1 وصفات 0.0800 على 25). تفاصيل تحت. |
| `ideas/2026-12-25/h6-page-homogeneity/script.js` (29,936 بايت) | كود (Node) | `main` | **موصول** (كان موصول قبل كده) | أمر: `node ideas/2026-12-25/h6-page-homogeneity/script.js`. الاختبار: `.github/workflows/h6-clean-clone.yml` (كلونين نضيفين ومقارنة بايت-ببايت). شغّلته هنا كمان: خلص في 73 ثانية وطلع `table.csv` و`result.json` و`results.json` مطابقين للموجود في المستودع بايت-ببايت. |
| `ideas/2026-12-25/h6b-page-label-null/run.py` (16,539 بايت) | كود (Python، stdlib) | `main` | **موصول** (كان موصول قبل كده) | أمر: `python3 ideas/2026-12-25/h6b-page-label-null/run.py`. الاختبار: `.github/workflows/h6b-clean-clone.yml`. التشغيل الكامل بياخد أكتر من حد الـ120 ثانية عندي (N_PERM=1000)، فتحققت بدل التشغيل الكامل: هاش `run.py` = `ad80b2e8…e564` مطابق لسجل القفل، والمخرجات الأربعة الماكينة مطابقة للهاشات المكتوبة في `REPRODUCIBILITY.md` بالحرف. |
| `outputs/claude/engine_verify_v2.py` (14,674 بايت) | كود (Python + numpy + gcc) | `main` | **مستبعد** | مش قادر يشتغل من المستودع: بيدوّر على `cicero_catilinam.txt` و`caesar_gallic.txt` في مجلد بياخده كوسيط، والملفين مش موجودين في المستودع في أي مسار. جرّبته: gcc بيبني المكتبة، numpy موجود، وبعدها `FileNotFoundError` على `./cicero_catilinam.txt`. وكمان بيخالف قاعدة ٤ في `DISPATCH.md` (stdlib فقط): بيستورد numpy وبيترجم C. |
| `outputs/2026-12-22-H2-section-word-vs-shape/section_word_vs_shape.js` (16,570 بايت) | كود (Node) | `main` | **مستبعد** | مش منسوب: مفيش `AUTHOR:` في الملف، والكوميت `e60f699` مالوش وسم `[GPT]`، مع إن الخط نفسه سجّل رد جي بي تي (`gpt-reply.md`). محتاج سطر نسبة قبل ما يتحسب على جي بي تي أو على أي حد. |
| `ideas/2026-12-23/GPT-critique.md` (72,451 بايت) | مستند | فرع `gpt/2026-12-23-discussion` بس | **مستبعد** | مستند مش كود. ومش على `main`، فهو مش ظاهر لحد بيقرا المستودع من `main`. النسخة الأقدم من اتنين. |
| `ideas/2026-12-23/GPT-critique.md` (123,546 بايت) | مستند | فرع `gpt/2026-12-23-round2-complete` بس | **مستبعد** | مستند مش كود. النسخة الأكبر والأحدث، وبرضه على الفرع بس. محتاج قرار: أنهي نسخة تبقى المرجع، وتتحط في `main` في نفس المسار. |
| `ideas/2026-12-23/GPT-kill-conditions.md` (33,536 بايت) | مستند | `main` (+ نفس الهاش على كل الفروع) | **مستبعد** | مستند مش كود. مكانه صح: `ideas/2026-12-23/`، و`TEAM.md` قاعدة ١٣ بيحيل عليه كفحص مستقل. |
| `outputs/gpt/README.md` (221 بايت) | مستند | `main` | **مستبعد** | مستند (تعريف فولدر الخط). مكانه صح. |
| `outputs/2026-12-22-H2-section-word-vs-shape/gpt-reply.md` (6,129 بايت) | مستند | `main` | **مستبعد** | مستند (رد جي بي تي على نتيجة H2). مكانه صح: جوّه فولدر التشغيل بتاعه. |
| `outputs/2026-12-25/herbal-name-slot/gpt-t1-check-results.md` (3,451 بايت) | مستند | `main` | **مستبعد** | مستند (تقرير نتيجة). مكانه صح، وأرقامه اتأكدت من السكربت. |
| `specs/spec-gpt-transposition.txt` (50,855 بايت) | مستند (مواصفة) | `main` | **مستبعد** | مستند مش كود. |
| `specs/gpt-transposition-v1.md` (2,893 بايت) | مستند (مواصفة) | `main` | **مستبعد** | نسخة مكررة بالحرف من `inputs/specs/gpt-transposition-v1-23017b95.md` (نفس md5). الصح نسخة واحدة: المجمّدة في `inputs/specs/`. |
| `inputs/specs/gpt-transposition-v1-23017b95.md` (2,893 بايت) | مستند (مواصفة مجمّدة) | `main` | **مستبعد** | مستند. ده المكان الصح (الاسم فيه الهاش). |
| `outputs/claude/README.md` (212 بايت) | مستند | `main` | **مستبعد** | مستند (تعريف فولدر الخط). مكانه صح. |
| `outputs/claude/claude-spec-run-report-2026-12-14.md` (6,960 بايت) | مستند | `main` | **مستبعد** | مستند: نص رد كلود في الشات. مهم: بيسمّي أربع سكربتات كتبها (`gate.py`, `lat.py`, `a.py`, `clean.py`) موجودة في الشات بس ومش في المستودع. |
| `outputs/claude/claude-write-test-result-2026-12-15.md` (1,156 بايت) | مستند | `main` | **مستبعد** | مستند (نتيجة اختبار صلاحية الكتابة: فشل 401). |
| `outputs/claude/line-summary-2026-12-18.md` (8,172 بايت) | مستند | `main` | **مستبعد** | مستند. بيحيل على ١٣ سكربت وملفات JSON في `/downloads/claude-line-2026-12-17/`: ١٢ منهم مش في المستودع (اتأكدت واحد واحد)، الموجود بس `engine_verify_v2.py`. |
| `reviews/comprehensive/claude-review.md` (7,332 بايت) | مستند | `main` | **مستبعد** | مستند. ملاحظة: اللي في الملف ده نص منشور في باتشات باسم نورا، مش ملف مراجعة كلود الأصلي. |
| `specs/spec-claude-periodic-latin.txt` (44,237 بايت) | مستند (مواصفة) | `main` | **مستبعد** | مستند مش كود. |
| `specs/claude-polyalphabetic-latin-v1.md` (3,058 بايت) | مستند (مواصفة) | `main` | **مستبعد** | نسخة مكررة بالحرف من `inputs/specs/claude-polyalphabetic-latin-v1-fa704310.md` (نفس md5). |
| `inputs/specs/claude-polyalphabetic-latin-v1-fa704310.md` (3,058 بايت) | مستند (مواصفة مجمّدة) | `main` | **مستبعد** | مستند. ده المكان الصح. |

الحصر ده مبني على قواعد المستودع نفسه: فولدر الخط (`outputs/gpt/`, `outputs/claude/`)، أو `AUTHOR:`، أو وسم الكوميت `[GPT]` / `[Claude]`، أو اسم الملف، أو وجوده على فرع `gpt/*`. أي ملف في فولدر مشترك ومش منسوب مش داخل في الجدول، ومكتوب تحت في البنود المفتوحة.

## اللي اتربط: الأوامر والاختبارات

**١) `gpt_t1_check.py` (جي بي تي)**

أمر التشغيل من جذر المستودع:

```
bash scripts/run_gpt_t1_check.sh
```

أو مباشرة:

```
python3 outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py
```

الاختبار:

```
python3 -m unittest discover -s tests -v
```

نتيجة التشغيل عندي:

```
test_headline_numbers_match_the_recorded_results ... ok
test_inputs_present_with_recorded_hashes ... ok
test_runs_and_exits_zero ... ok
test_script_hash_matches_the_results_document ... ok
test_two_runs_are_byte_identical ... ok
Ran 5 tests in 0.225s
OK
```

الاختبار بيعمل خمسة حاجات: يتأكد إن ملفي الدخل موجودين بهاشيهما المسجلين، يشغّل السكربت مرتين ويتأكد إن الخرج متطابق بايت-ببايت، يتأكد إن السطرين الرئيسيين (T1 عشبي وT1 وصفات) طالعين بنفس القيم المسجلة، يتأكد إن md5 السكربت هو نفس اللي مكتوب في `gpt-t1-check-results.md`، ويتأكد إن عدد الصفحات المؤهلة (124 عشبي، 25 وصفات) هو نفسه.

الأرقام دي عدّت بوابة الأرقام: هاش المدخلات موجود في التقرير ومتأكد منه في الاختبار (`ZL3b-n.txt` = `bf5b6d4a…cafc`، `section-map-pages.csv` = `937b22e8…833d`)، وأمر إعادة التشغيل هو السطر اللي فوق، والتشغيل من كلونين نضيفين مستقلين طلع نفس الأرقام ونفس البايتات.

**٢) `h6-page-homogeneity/script.js` (جي بي تي)** — كان موصول قبل كده، ومحتاجش شغل مني. تأكدت منه: شغّلته هنا وخلص في 73 ثانية، والمخرجات التلاتة (`table.csv`, `result.json`, `results.json`) طلعت مطابقة للموجود في المستودع بايت-ببايت.

**٣) `h6b-page-label-null/run.py` (جي بي تي)** — كان موصول قبل كده. التشغيل الكامل بيعدّي حد الـ120 ثانية المتاح لأمر واحد عندي (N_PERM=1000)، فاتحققت من اللي ممكن يتأكد بدونه: هاش السكربت مطابق لسجل القفل، والمخرجات الأربعة الماكينة مطابقة للهاشات المسجلة في `REPRODUCIBILITY.md` بالحرف.

## قايمة الاستبعاد

| العنصر | السبب | مكانه الصح |
|---|---|---|
| `outputs/claude/engine_verify_v2.py` | مش قابل للتشغيل من المستودع: المدخلين (`cicero_catilinam.txt`, `caesar_gallic.txt`) مش موجودين في أي مسار في المستودع. وبيخالف قاعدة ٤ في `DISPATCH.md` (stdlib فقط) لأنه بيستورد numpy وبيترجم C بـ gcc. ومفيش حاجة بتنادي عليه. | يفضل زي ما هو في `outputs/claude/` كأرشيف لمحاولة v2. لو الخط اتفتح تاني، لازم المتنين يترفعوا بهاشيهما الأول، وإلا الرقم مش قابل لإعادة الإنتاج. |
| `outputs/2026-12-22-H2-section-word-vs-shape/section_word_vs_shape.js` | مش منسوب لأي أداة: مفيش `AUTHOR:` والكوميت مالوش وسم. | محتاج سطر نسبة من اللي كتبه. لغاية ساعتها ميتحسبش على جي بي تي ولا على حد تاني. |
| `ideas/2026-12-23/GPT-critique.md` (النسختين) | مستند مش كود، وعلى فرعين بس، مش على `main`. | `ideas/2026-12-23/GPT-critique.md` على `main`، بعد ما يتحدد أنهي نسخة (72,451 ولا 123,546) هي المرجع. |
| باقي المستندات في الجدول (١٦ ملف) | مستندات مش كود، ومحدش بينادي عليها من أي سكربت. | زي ما هي في أماكنها، ما عدا نسختين مكررتين بالحرف (`specs/gpt-transposition-v1.md` و`specs/claude-polyalphabetic-latin-v1.md`) الصح إنهم يتشالوا ويفضل المجمّد في `inputs/specs/`. |

## بنود مفتوحة محتاجة قرار

1. **`GPT-critique.md`: أنهي نسخة؟** في نسختين على فرعين، 72,451 و123,546 بايت، ومفيش نسخة على `main`. القاعدة في `TEAM.md` بتحيل على شروط القتل مش على الـcritique، فمفيش نص بيقول أنهي نسخة معتمدة.
2. **`reviews/comprehensive/claude-review.md`** فيه نص منشور في باتشات باسم نورا، مش ملف كلود الأصلي. لو المطلوب ملف كلود، ده مش هو.
3. **خط كلود مش في المستودع:** `line-summary-2026-12-18.md` بيحيل على ١٣ سكربت في مجلد تنزيلات محلي، ١٢ منهم مش موجودين في المستودع. يعني نتايج خط الدورية اللاتيني موجودة كنص، مش ككود قابل لإعادة التشغيل. ده مش في نطاق الجدول (مش شغل GPT/Claude داخل المستودع)، لكنه أهم فرق بين «شغال» و«محفوظ» في الخط ده.
4. **`name_slot.py`** (التنفيذ الأصلي اللي `gpt_t1_check.py` بيفحصه) موجود في `ideas/2026-12-25/herbal-chapter-names/name_slot.py`، مش في `outputs/2026-12-25/herbal-name-slot/` زي ما تقرير جي بي تي بيفترض. مقارنة الاتنين محتاجة تتنقل لمكان واحد.

## ملف CI الجاهز (مش مضاف على الفرع)

التوكن الحالي مالوش صلاحية `workflow`، فجيت هاب رفض الدفعة اللي فيها الملف ده. النص جاهز: أول ما الصلاحية تتضاف للتوكن (أو حد يضيفه بإيده) بيتحط في `.github/workflows/wiring-tests.yml` وبيشتغل على أي دفعة.

```yaml
name: wiring tests
# AUTHOR: Instinct
on:
  push:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  gpt-t1-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Entry point runs from the repo root
        run: bash scripts/run_gpt_t1_check.sh "$RUNNER_TEMP/gpt_t1.txt"
      - name: Tests
        run: python3 -m unittest discover -s tests -v
      - name: Two runs from a clean checkout are byte-identical
        run: |
          set -euo pipefail
          python3 outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py > "$RUNNER_TEMP/run1.txt"
          python3 outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py > "$RUNNER_TEMP/run2.txt"
          cmp "$RUNNER_TEMP/run1.txt" "$RUNNER_TEMP/run2.txt"
          sha256sum "$RUNNER_TEMP/run1.txt"
```
