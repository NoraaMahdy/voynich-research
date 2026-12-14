# مواصفة Claude — Polyalphabetic Latin — النسخة ١

الغرض: اختبار الفرضية إن المخطوطة = شفرة دورية (Vigenère-type) فوق لاتيني (تكرار لـMuse v22 لكن بلغة تانية).

## الفرضية
المخطوطة = شفرة دورية (substitution مع period) فوق لاتيني كلاسيكي (25-26 حرف). نفس آلية v22 (polyalphabetic Italian) لكن بلغة لاتينية.

## الدليل المبدئي
- v22 (polyalphabetic Italian) — إن فشل، اللاتيني هو اللغة التانية المنطقية للاختبار
- 5.6 (الست مقاييس) استخدم Latin (Caesar) كضابط، فالمقارنة اللاتينية متاحة
- المعلومات المكتسبة من v22 Italian: هل النمط يتكرر في لاتيني؟

## الآلية
- MAP_TYPE: periodic substitution (Vigenère-type)
- LATIN_ALPHABET: 25 حرف (a-z بدون j, w — أو 23 حرف كلاسيكي بدون j, u, w)
- طول الدورة: 1..12 (نفس v22)
- CONTROL_KEY: لاتيني (مثلاً "ROMA" — 4 أحرف) بدل VINCI
- CONTROL_BAR: نفس v22 (طول 5، تطابق 90%)

## القياس
- MEASUREMENT: لوج-لايكليهد لكل حرف لاتيني 4-جرام
- CORPUS_TRAINING: Latin (Caesar Bellum Gallicum — 5.6 already used it)
- CORPUS_CALIBRATION: Latin (نص لاتيني تاني — Cicero أو Ovid)
- UNIT: بت/حرف

## البحث
- نفس v22 §0 (coordinate ascent على 12 طول × 3 بذور + 20 نهائي)
- TOTAL_ASCENTS: 56 (مخطوط) + 56 (ضابط مشفّر) + 95 + 100 = 307 (نفس v22)

## الضابط
- K1: ciphered control = Vigenère على Latin (Caesar) بمفتاح ROMA، يُفكّ ≥ 90% حرف
- SCRAMBLED: 100 نص مبعتر
- BAR_Q: خامس أعلى من 95

## بند القتل
- K1: baseline Vigenère Latin لا يُفكّ ≥ 90%
- K2: MANUSCRIPT_EFFECTIVE_SCORE ≤ Bar_q
- K3: H0/H1w داخل ±0.02 من المخطوط
- K4: A3 فشل (النص ليس لاتيني)

## القبول
- A1: K2 يعدي
- A2: K3 ما يضربش
- A3: النص المفكوك لاتيني (50% كلمات لاتينية، 20 كلمة سلسلة)

## الفروق عن v22
- ITALIAN_ALPHABET (21) → LATIN_ALPHABET (25)
- CORPUS (دانتي) → CORPUS (Caesar / لاتيني)
- REAL_WORD_SOURCE (FrequencyWords Italian) → Latin word list (William Whitaker's Words مثلاً)
- CONTROL_KEY: VINCI → ROMA
- CONTROL_CIPHER: Vigenère Italian → Vigenère Latin
- K1 baseline: Caesar Latin Vigenère
- A3: Latin (not Italian)

## ما يبقى من v22 (بدون تغيير)
- MAP_TYPE: many-to-one periodic (نفس v22)
- CONTROL_ENCODING (10 مكررة + 11 مفرد = 21 حرف... يتغير لـ25 حرف)
- CONTROL_LENGTH, CONTROL_BAR (نفس v22)
- SCRAMBLED: 100 نص مبعتر
- BAR_Q: خامس أعلى من 95
- K3_THRESHOLD_RULE
- TEST_SPLIT (59.5/25.5/15)
- BPS-1, §11
- GATE_1 لـ5
- RE-RUNNER: سكربت deterministic
- STOP DATE, MAX_PIPELINE_RUNS
- الكلمات الممنوعة
