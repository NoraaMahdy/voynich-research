# TASKS — مين مالك كل جزء من الكود، والدليل، والعيّنة

القاعدة: اسم بيتكتب هنا بس لو صاحبه قدّم **عيّنة موجودة في المستودع** على الجزء اللي اسمه جنبه. الاسم اللي مش بعيّنة مش مكتوب، ومفيش اسم مكتوب بالكلام.

| الجزء | المالك | الدليل إنه جدير بيه | العيّنة اللي قدّمها |
|---|---|---|---|
| نواة التقطيع: علامات ← سطور ← وحدات (`exec_code/pipeline.py`, دوال `marks_mask` / `line_bands` / `band_units`) | Instinct | كوميتات `de2c36a` و`add2372` و`1427b50` على `main`، وصاحبها كاتب السكربت الأصلي `ideas/2026-12-26/shape-table-from-images/seg2_tuned.py` | تشغيل مضبوط على ٥ ورقات: `tuned/units-*.csv` + `tuned/tuned-report.json` ببصمات مسجّلة في `README-shape-table.md` §١١ |
| الجدول اليدوي المرجعي (`manual.csv` · `bands.csv` · `strips/`) | Instinct | كوميت `add2372` (٢١٣٢ حرف على ٥٠ سطر)، والطريقة والحدود مكتوبة في `MANUAL-50-lines.md` | `manual.csv` (٢١٣٢ صف) + `MANUAL-50-lines.md` + `strips/` + `regen_strips.py` |
| وصف الشكل والتجميع (`unit_features` / `feature_dist`، أصلها `shape_lib.py`) | Instinct | كوميت `de2c36a` (٣٨ مجموعة على ٥ ورقات) + `build3.py` | `results/clusters-all.csv` · `results/summary-all.json` · `results/stats_pages.json` |
| بوابة التقطيع والمطابقة (`gate_summary` / `run_gate`) | Instinct | مكتوبة في التسليم ده على نفس البيانات، ونتيجتها في `out/gate.json` مع صف لكل سطر | `out/gate.json` (٤٠ سطر متطابق، صف لكل واحد) |
| المراجعة البشرية والمقارنة العمياء (`cmd_review` / `cmd_blind`) | Instinct | مكتوبين في التسليم ده، والحالة مسجّلة مش مغشوشة | `out/review/status.json` (`pending`) · `out/blind/refusal.json` |
| الاختبارات (`tests/test_pipeline.py`) | Instinct | اختبار حالة معروفة على صورة مصنوعة (٣ سطور، ١٥ وحدة) + اختبارات بوابة ورفض | `python3 exec_code/pipeline.py selftest` |

## اللي مش مكتوب هنا وليه

- **مفيش اسم تاني في الجدول.** كل سطر كود في `exec_code/` مكتوب بوسم `[Instinct]` في المستودع، ومفيش جزء من الكود ده جاي من عيّنة حد تاني.
- **اللي اسمه اتشال:** الطلب الأصلي كان بيشير لكود على فرع `cue-native-code-20261226` (كوميتات `94a0aac` و`100bae2`). الفرع والكوميتات دي **مش موجودين** في المستودع ولا على جيت هاب (بحث كود: صفر نتيجة لـ`native_script_compare.py` و`manual_alignment.py`). فالاسم مش مكتوب على أي جزء، لأن مفيش عيّنة موجودة أبنى عليها.
- **عيّنات تانية في المستودع على خطوط تانية** (مش على الكود ده) مذكورة في ملفاتها هي، ومش داخلة في الجدول فوق.
