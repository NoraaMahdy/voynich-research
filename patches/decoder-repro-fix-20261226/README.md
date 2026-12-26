# decoder-repro-fix-20261226

باتش إصلاح قابلية إعادة التشغيل لمقارنة Voynich-Decoder (كوميت `18636de`).

- التقرير الكامل والنتائج: `REPRO-FIX-20261226.md`
- `compare_provenance.py` → انسخه في `prepared/` (بيسجل المعلمات مع كل رقم، و`--repeat` بيتحقق من التطابق)
- `derive_space_before.py` → انسخه في `prepared/` (بيشتق `space_before` من فجوة x ويكتب ملف جديد)
- `results_steps_sweep.csv` → نتائج الاختبار

الرفع على Voynich-Decoder مباشرة اترفض 403 (صلاحية التوكن على `voynich-research` بس)، فالباتش محفوظ هنا.
