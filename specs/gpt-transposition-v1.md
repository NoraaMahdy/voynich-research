# مواصفة GPT — Transposition — النسخة ١

الغرض: اختبار الفرضية إن المخطوطة = transposition (إعادة ترتيب) فوق إيطالي.

## الفرضية
المخطوطة = نص إيطالي (21 حرف) أُعيد ترتيبه (بدون تغيير الحروف). الفائض 9 وحدات = إما nulls أو رموز compound (ch, sh, cth, ckh).

## الدليل المبدئي
- transposition بيحافظ على H0 (ترددات الرموز الأحادية)
- H0(Voynich) = 3.8642 vs H0(Italian) ~ 4.0 (فرق 0.14) — قريب لكن مش متطابق، يستوجب اختبار
- transposition لا يفسر 30 vs 21 بطبيعته (يحتاج nulls أو compound symbols)

## الآلية
- MAP_TYPE: transposition (إعادة ترتيب)
- Scytale (أبسط نموذج): النص يُكتب على أسطوانة بعرض W، يُقرأ بعد دوران R
- W ∈ [2, 50] (عرض الأسطوانة)، R ∈ [0, W-1] (دوران)
- المجموع: ~1250 اختبار (sum(W) لـW=2..50)
- إمكانية nulls: 30 رمز vs 21 حرف = 9 nulls (اختبار منفصل)

## القياس
- MEASUREMENT: لوج-لايكليهد لكل حرف إيطالي 4-جرام
- CORPUS: v22 §7 (دانتي للتدريب، مانزوني للمعايرة)
- UNIT: بت/حرف

## البحث
- لكل W من 2..50:
  - لكل R من 0..W-1:
    - فك التشفير بـ(W, R)
    - احسب الدرجة
- المختار: أعلى درجة
- TOTAL_ASCENTS: ~1250 (بس كل اختبار أرخص من v22 — مش صعود إحداثي، فك مباشر)

## الضابط
- K1 (baseline): transposition معروف (W=10, R=3 مثلاً) على متن إيطالي (دانتي)، يُفكّ ≥ 90% حرف وطالع
- SCRAMBLED: 100 نص مبعتر (نفس v22 §6)
- BAR_Q: خامس أعلى من 95

## بند القتل
- K1: baseline transposition لا يُفكّ ≥ 90% → الخوارزمية لا تعمل
- K2: MANUSCRIPT_EFFECTIVE_SCORE ≤ Bar_q → لا إشارة فوق الضجيج
- K3: H0(decrypted) ≠ H0(Voynich) — transposition بيحافظ على H0، لو مختلف، يبقى مش transposition نقي (nulls موجودة)
- K4: الحروف المكشوفة ليست إيطالية (A3 فشل)

## القبول
- A1: K2 يعدي
- A2: K3 ما يضربش
- A3: النص المفكوك إيطالي (50% كلمات، 20 كلمة سلسلة)

## الفروق عن v22
- MAP_TYPE: transposition (بدل substitution دوري)
- لا CONTROL_CIPHER (VINCI ملغي)، لا CONTROL_LENGTH
- البحث: مسح W × R (بدل 12 طول × 3 بذور)
- K3: H0 preserved test (بدل H0/H1w ± 0.02)
- لا TEST_SPLIT الثلاثي

## ما يبقى من v22 (بدون تغيير)
- GATE_1 لـ5، §4.1
- BPS-1، §11
- RE-RUNNER: سكربت deterministic
- STOP DATE
- MAX_PIPELINE_RUNS
- الكلمات الممنوعة
