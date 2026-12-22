## 6) الضوابط المبعترة

SCRAMBLED_SEED: 42
SCRAMBLED_N: 100 (95 عادي + 5 معايرة).
SCRAMBLED_SOURCE: النص الكامل بعد التنظيف.
SCRAMBLED_METHOD: خلط رموز كل كلمة عشوائي جوه حدودها.
INVARIANTS_PRESERVED: عدد الكلمات، أطوال الكلمات، أطوال السطور، مخزون الرموز (|A| وحدة).
INVARIANTS_NOT_PRESERVED: ترتيب الرموز جوه الكلمة، التوزيع الموضعي.
CONTROL_SPLIT: كل ضابط بيتقسم بنفس التقسيم الثلاثي.
SCRAMBLED_LENGTH: الضوابط بتتفك على الطول المختار من المخطوط، من غير مسح.

## 6.1) BAR_QUANTILE

BAR_DECISIVE: خامس أعلى درجة من الـ95. اسمه Bar_q.
ALPHA: 5 على 96 = 5.2%. بديل: رابع أعلى عند 4.2%.
PASS = MANUSCRIPT_EFFECTIVE_SCORE أكبر من Bar_q.
BAR_RAW: أعلى درجة، للعرض فقط.

## 6.2) DELTA_UNITS

DELTA لكل حرف، بنفس وحدة البار. العتبة 0.3 لكل حرف.

## 6.3) CALIBRATION_SET

الضوابط بتتولد بالتسلسل من مولّد واحد بذرته 42، وأرقامها من 1 لـ100.
- 1 إلى 5: ضوابط المعايرة، 20 صعود لكل واحد.
- 6 إلى 100: ضوابط البار، صعود واحد لكل واحد.
الترتيب وبصمة كل ضابط بيتطبعوا قبل التشغيل.

SELECTION_CALIBRATION:
- 95 ضابط عادي: 1 صعود لكل واحد.
- 5 ضوابط معايرة: 20 صعود لكل واحد. DELTA = mean(max-of-20 − median-of-20).
- MANUSCRIPT_EFFECTIVE_SCORE = manuscript_max − DELTA.
- PASS = MANUSCRIPT_EFFECTIVE_SCORE > Bar_q.
CALIBRATION_LIMITATION: لو DELTA > 0.3، التشغيل INVALID.

## 6.4) DELTA_STABILITY

DELTA بيتطبع لكل ضابط من الخمسة، ومعاه المدى. لو المدى > نص DELTA، التشغيل INVALID.

SAME PIPELINE: نفس الإجراء على الطرفين، ما عدا SCRAMBLED_LENGTH (معلن).
TEXT_LENGTH: كل ضابط بنفس عدد حروف عينة المخطوط.

---
