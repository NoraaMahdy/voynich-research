# بند السجل — قالب السطر ومشاركة الأشكال بين الأقسام — ٢٢ ديسمبر ٢٠٢٦

REGISTER_ITEM: قالب السطر (line template) — مدخل جديد، القسم «مفتوح» ثم يُقفل بحالته هنا.
DATE: 2026-12-22 · RUN: `outputs/2026-12-22-line-template/scripts/line_template-e8d9a2d5.py`
SCRIPT md5: e8d9a2d54f441f8b6ced6ae060ca31d6 · sha256: d61e6521ce07f2d76c5c1cfbf8c9f56cdf0e49e240fc9a2c927ede98090b28d1

## التعريف (مكتوب قبل التشغيل)
صنف السطر = عدد وحدات الرقم في كل كلمة (٠–٦)، وX لو الحرف غير مقروء. الضابط: ٢٠٠ خلطة، بذرة 20261222، عتبة ٩٥٪.

## النتيجة — قالب السطر: **Failed**
| العيّنة | أسطر | أشكال مختلفة | تغطية أعلى ٥ | وسيط الخلط | مئين ٩٥ | p |
|---|---:|---:|---:|---:|---:|---:|
| A | 1,557 | 1,381 | 1.93% | 2.18% | 2.57% | 0.9104 |
| B | 2,478 | 2,431 | 0.85% | 0.81% | 0.93% | 0.3831 |
| الكل | 4,130 | 3,780 | 1.14% | 1.09% | 1.26% | 0.3284 |

عدد الأشكال ≈ عدد السطور (1,381/1,557 و2,431/2,478) ⇒ السطر مش استمارة متكررة.

## النتيجة — مشاركة الأشكال بين الأقسام: **Failed**
- تشابه الأشكال بين الأقسام: **0.086683** مقابل وسيط العشوائي **0.108959** (مئين ٩٥ = 0.1133)، p الأدنى **0.004975** في الاتجاه الأدنى.
- Jaccard: 0.007182 مقابل 0.009127 (p = 0.00995).
- أعلى الأزواج: biological|herbal = 0.0161، astronomical|herbal = 0.0145.
- التفسير الحرفي: الأقسام **بتحتفظ** بأشكالها أكتر من العشوائي؛ الأشكال مش بتتشارك بين الأقسام أكتر من الصدفة.

## التكرار
اتشغّل من كلون جديد بلا وسائط؛ المخرجات الأربعة طلعت **مطابقة بالبايت** للمسلَّم:
- results/line-shapes.csv — 4de8ebd193be8ffc3ee8eb692213aedd94f71577133bcfdef283bef22dbc67fc
- results/line-shape-top.csv — d5b9bbde418694dae4282e8b5d95a45197b77ab034e312360a0a15c5d3acc46c
- results/section-sharing.csv — e78fa8b92fac72945a1e1e4ce5292376c154bf3a5709452d915697d81794b11f
- results/line_template-results.json — b080714a7243c82470d95dda6a2d4de86401499e51586014b36c9586a48ea8a5

---

## English
**Line template: Failed.** Line shape class = the count of digit-units per word (0–6, X if unreadable). A: 1,557 lines / 1,381 distinct shapes, top-5 coverage 1.93% vs shuffle median 2.18% (p95 2.57%), p = 0.9104. B: 2,478 / 2,431, 0.85% vs 0.81% (0.93%), p = 0.3831. All: 4,130 / 3,780, 1.14% vs 1.09%, p = 0.3284. Distinct shapes ≈ line count, so a line is not a repeated form.
**Cross-section shape sharing: Failed.** Observed sharing 0.086683 vs shuffle median 0.108959 (p95 0.1133), lowest p = 0.004975 in the lower direction; Jaccard 0.007182 vs 0.009127 (p = 0.00995). Sections retain their own shapes more than chance; shapes are not shared across sections beyond chance.
