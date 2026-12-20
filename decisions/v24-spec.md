# المواصفة الكاملة — النسخة ٢٤

**الأساس:** v22 (النسخة المقفولة، ١٤ ديسمبر ٢٠٢٦، ٢:٤٠ م) + ورقة البنود العشرة من الوكيل (v22-decisions-10-626653e8.md، ١٤ ديسمبر ٢٠٢٦، ٧:٣٦ م، ولصقتها هي ٧:٤٣ م) + تعديلات v24.
**قاعدة النقل:** كل بند من ورقة الوكيل اتنقل بالحرف: نفس الصياغة، نفس الترتيب. نص v22 زي ما هو إلا 3 مواضع اتعدلت لتطبيق بنود من الورقة نفسها (موسومة بـ[مطبق]). علامات البنود `[ن١]` … `[ن١٠]`، والجدول بيحدد مكانها.

## جدول المطابقة — كل بند من العشرة → مكانه في v24

| # | البند (عنوانه زي ما في الورقة) | مكانه في v24 | حالته |
|---|---|---|---|
| ١ | SECTION_MAP_FILE + SECTION_DEFINITION + RESERVED_ROUNDING | §8، بلوك [ن١] | متسجل |
| ٢ | SPLIT_RULE_85 + SPLIT_ZERO_SEL_NOTE + SPLIT_ROUNDING_NOTE | §0 بعد NO_REUSE، بلوك [ن٢] | متسجل |
| ٣ | CORPUS_DANTE … REAL_WORD_NOTE | §7.1، بلوك [ن٣] | متسجل. REAL_WORD_NOTE مطبق على §10 (v24) |
| ٤ | SMOOTHING + NGRAM_BOUNDARY + … + V22_TEXT_ADJUSTMENT | §7 بعد SMOOTHING، بلوك [ن٤] | متسجل. V22_TEXT_ADJUSTMENT مطبق على §0 (v24) |
| ٥ | SEED_DERIVATION + SCRAMBLE_ALGO + SCRAMBLE_GENERATOR | §6 بعد SCRAMBLED_SOURCE، بلوك [ن٥] | متسجل |
| ٦ | ASCENT_OBJECTIVE + … + MANUSCRIPT_MAX_SET | §0 بعد LOOP_DEFINITION، بلوك [ن٦] | متسجل |
| ٧ | CONTROL_ALPHABET_ORDER + CONTROL_SHIFT_RULE + VINCI_SHIFTS | §5 بعد CONTROL_ENCODING_COUNT، بلوك [ن٧] | متسجل |
| ٨ | COVERAGE_DEFINITION + SIGMA_DEFINITION | §10 بعد A3، بلوك [ن٨] | متسجل |
| ٩ | DELIVERY_HASHES + SUPPORTING_HASHES | §11 بعد HASH FORMULA، بلوك [ن٩] | متسجل |
| ١٠ | OUTPUT_FORMATS + أعمدة الملفات + bps1_report.json | §13، بلوك [ن١٠] | متسجل. نتوسّع ليشمل results.csv وscrambled.csv وmanifest.json (v24) |

**حالة المطابقة:** 10/10 لهم مكان، ومفيش بند اتساب.

---

REGISTER_ITEM_TESTED: مدخل جديد في السجل، قسم «مفتوح»، برقمه التالي.
CONTEXT: ذات صلة بالمسار 17 (نايبي)، لكن الحكم هنا على الفرضية الجديدة، مش على 5.17.

---

## 0) المنهج

[same as v22 through LOOP_DEFINITION]

### [ن٦] ASCENT_OBJECTIVE + CANDIDATE_SELECTION + STOPPING_POINT + MANUSCRIPT_MAX_SET
ASCENT_OBJECTIVE: الصعود يحسّن مجموع لوج-لايكليهد مجموعة التعلم لكل حرف، بنفس n اللي في LENGTH_PENALTY؛ الاختيار ما يدخلش في الصعود.
CANDIDATE_SELECTION: بعد 307 صعود، كل خريطة نهائية تتقاس على الاختيار، المختار = أعلى درجة اختيار؛ كسر التعادل: أقل طول دورة، ثم أقل بذرة؛ الجدول يُطبع.
STOPPING_POINT: زي LOOP_DEFINITION (مفيش زيادة في مسح كامل، أو 200 مسح، أو زيادة < 0.000001 بت/حرف)؛ الاختيار يأخذ درجة كل خريطة عند آخر مسح.
MANUSCRIPT_MAX_SET: manuscript_max = أعلى درجة من الـ20 صعود نهائي على الاختيار؛ درجات التعلم تُطبع جنبها للمراجعة.
CROSS_REF: 307 معرف في TOTAL_ASCENTS، والاختيار معرف في TEST_SPLIT — كلاهما تحت §0.

### [/ن٦]

TEST_SPLIT: تقسيم ثلاثي مقفول قبل التشغيل.
- 59.5% تعلم: منها بتتبني الخريطة.
- 25.5% اختيار: منها يتحدد طول الدورة والبذور ونقطة التوقف، **ومنها يتحقق من التنعيم** [مطبقاً بـV22_TEXT_ADJUSTMENT من ورقة الوكيل بند ٤].
- 15% اختبار: مقفولة تماماً.

NO_REUSE: الـ15% ما بتدخلش أي قرار.

### [ن٢] SPLIT_RULE_85 + SPLIT_ZERO_SEL_NOTE + SPLIT_ROUNDING_NOTE
SPLIT_RULE_85: كل قسم يتقسم لوحده بمفتاح SHA256(locus_id + "42") تصاعدي، n_learn = (7 × N_rem + 5) // 10، والباقي = اختيار. n_sel = N_rem − n_learn.
SPLIT_ZERO_SEL_NOTE: القسم اللي N_sel = 0 ما بيساهمش في الاختيار، وبيتسجل مع الانحراف؛ مجموع الاختيار لازم يفضل في 25.5% ± 0.5، وإلا INVALID.
SPLIT_ROUNDING_NOTE: 59.5 ÷ 85 = 0.70، 25.5 ÷ 85 = 0.30، فالتقسيم جوه القسم هو اللي يحقق النسبتين؛ الانحراف لكل قسم يتطبع.

### [/ن٢]

TOTAL_ASCENTS: 307. التفصيل:
- المخطوط: 36 مسح (12×3) + 20 نهائي = 56.
- الضابط المشفّر: 36 مسح + 20 نهائي = 56.
- الضوابط المبعترة (95 ضابط): 1 صعود لكل واحد = 95.
- الضوابط المعايرة (5 ضوابط): 20 صعود لكل واحد = 100.
- المجموع: 307.

INCREMENTAL_SCORING: إلزامي.
COMPUTE_DECLARATION: لو التحديث التزايدي ما اشتغلش، التشغيل يقف ويتبلغ.

المطبوع قبل الحكم: طول الدورة المختار، جدول درجات كل طول، أعلى عشر خرائط، النص المفكوك كامل على الـ15%، ودرجته، ونتائج المعايرة، وقايمة الوحدات، و|A|.

---

## 1) نسخة القاعدة

RULE_ID: 5.17-recovery
RULE_VERSION: 1.0
RULE_CLOSED_BY: Noraa
RULE_CLOSED_DATE: 2026-12-14
RULE_STATUS: frozen
RULE_FROZEN_BASIS: الحالة frozen مش draft مكتوبة بصيغة الوكيل في 14 ديسمبر 2026؛ مفيش في المحادثة أمر من نورا بالحالة دي، واللي فيها (14 ديسمبر 2026، 2:55 و2:56) طلب مراجعة النسخ ونسخة قوية من غير أخطاء. الإقفال نفسه مسند لرسالتها 14 ديسمبر 2026، 1:41:57 (ingressevent-01M9RWHNHAQM8A444J1HF7RSRH).
FROZEN_NOTE: ممنوع تعديل أي بند بعد التشغيل. أي تعديل = RULE_VERSION 2.0.
REGISTER_ENTRY: مدخل جديد، قسم «مفتوح»، برقمه التالي. حالته النهائية بعد التشغيل.

---

## 2) سقف التشغيل

[same as v22]

---

## 3) صنف الآلية

[same as v22]

---

## 4) حماية المخطوط

[same as v22 through CLEANING]

## 4.1) البوابة الحقيقية

[same as v22]

## 4.2) البوابة كتجربة

[same as v22]

---

## 5) الضابط المشفّر

[same as v22 through CONTROL_ENCODING_COUNT]

### [ن٧] CONTROL_ALPHABET_ORDER + CONTROL_SHIFT_RULE + VINCI_SHIFTS
CONTROL_ALPHABET_ORDER: 31 وحدة = 21 حرف إيطالي، المكرر بنسختيه جنب بعض: a_A، a_B، b، c_A، c_B، d، e_A، e_B، f، g، h، i_A، i_B، l_A، l_B، m، n_A، n_B، o_A، o_B، p، q، r_A، r_B، s_A، s_B، t_A، t_B، u، v، z. الفهرس 0..30؛ الجدول يُطبع قبل التشغيل.
CONTROL_SHIFT_RULE: إزاحة الحرف = فهرسه في الأبجدية الـ21 (a=0..z=20)؛ المكرر (a e i o n r t s l c) إزاحته بفهرس أصله مش نسخته؛ التطبيق: unit_out = (unit_in + shift) mod 31.
VINCI_SHIFTS: V=19، I=8، N=11، C=2، I=8؛ الطول 5.

### [/ن٧]

[same as v22 through end of §5]

---

## 6) الضوابط المبعترة

SCRAMBLED_SEED: 42
SCRAMBLED_N: 100 (95 عادي + 5 معايرة).
SCRAMBLED_SOURCE: النص الكامل بعد التنظيف.

### [ن٥] SEED_DERIVATION + SCRAMBLE_ALGO + SCRAMBLE_GENERATOR
SEED_DERIVATION: بذرة الصعود j = أول 8 بايت من SHA256("42|ascent|" + str(j)) uint64 big-endian، j = 1..307؛ التوزيع: 1–56 مخطوط، 57–112 مشفّر، 113–207 مبعتر، 208–307 معايرة؛ الجدول والهاش يُطبعان قبل التشغيل.
SCRAMBLE_ALGO: لكل كلمة (فهرس i، طول L) ولضابط c من 1..100: L < 2 ما تتلمسش؛ Fisher–Yates تنازلي، r = uint64(SHA256("42|control|" + str(c) + "|word|" + str(i) + "|" + str(k))) mod (k+1)؛ لو التبديل هوية، الكلمة تتدوّر شمال خطوة واحدة (حتمي، بدون إعادة سحب)؛ عدد التدويرات يُطبع.
SCRAMBLE_GENERATOR: مولّد واحد بذرة 42، 1..100 بالتسلسل، ترتيب التوليد = ترتيب السطور بعد التنظيف؛ c داخل الهاش فالضوابط مختلفة بالبناء.

### [/ن٥]

**BINDING (v24):** SCRAMBLE_ALGO في [ن٥] هو الحاكم. SCRAMBLED_METHOD تحت (من v22) وصفي فقط ولا يتجاوز SCRAMBLE_ALGO.

**CALIBRATION_SEED_MAP (v24، توضيح):** j = 208..307 موزعة على 5 ضوابط معايرة: 208–227 لـcontrol 1، 228–247 لـcontrol 2، 248–267 لـcontrol 3، 268–287 لـcontrol 4، 288–307 لـcontrol 5.

SCRAMBLED_METHOD: خلط رموز كل كلمة عشوائي جوه حدودها. [وصفي فقط؛ SCRAMBLE_ALGO هو الحاكم.]

[same as v22 through §6.4]

---

## 7) البار

[same as v22 through SMOOTHING]

### [ن٤] SMOOTHING + NGRAM_BOUNDARY + SMOOTHING_VALIDITY_CHECK + SMOOTHING_VALIDITY_THRESHOLD + V22_TEXT_ADJUSTMENT
SMOOTHING: add-δ، δ = 0.1، |V| = 21: P(c|ctx) = (count(ctx,c) + 0.1) ÷ (count(ctx) + 2.1).
NGRAM_BOUNDARY: السياق ما يعديش حدود الكلمة ولا السطر؛ يبدأ من أول الكلمة بسياق مقتطع (0–3 حروف)؛ مفيش رمز حد؛ كل حرف يُحسب مرة في المقام.
SMOOTHING_VALIDITY_CHECK: δ = 0.1 ثابت قبل التشغيل؛ الاختيار يفحص: لو الدرجة عند 0.1 أسوأ من 0.01 أو 1.0 بأكتر من عتبة معلنة، INVALID.
SMOOTHING_VALIDITY_THRESHOLD: العتبة = نصف standard error للفرق في log-likelihood-per-char على مجموعة الاختيار، تُحسب قبل التشغيل وتُطبع؛ أي رقم ثابت زي 0.005 ممنوع.
V22_TEXT_ADJUSTMENT: v22 §0 «يحدد ... والتنعيم» ← «والتحقق من التنعيم».

### [/ن٤]

**APPLIED (v24):** V22_TEXT_ADJUSTMENT مطبق في §0 TEST_SPLIT (انظر §0).

TRAINING_LIMITATION: [same as v22]

## 7.1) المدونات — بند نورا ٣

### [ن٣] CORPUS_DANTE + … + REAL_WORD_NOTE
CORPUS_DANTE: Divina Commedia، النص الكامل (100 أنشودة)، بدون عناوين و«Argomenti» وحواشي، من ويكي مصدر الإيطالي https://it.wikisource.org/ — رابط مباشر + SHA-256 قبل التشغيل.
CORPUS_MANZONI: I promessi sposi، طبعة 1840–1842 (الكارانتانا)، 38 فصل، بدون مقدمة و«Storia della colonna infame» وملاحظات لغوية، من ويكي مصدر الإيطالي — بنفس شرط التثبيت.
CORPUS_CLEAN_v1: NFC، حروف صغيرة، 21 حرف إيطالي بس، حذف j k w x y، الحروف المشكولة (à è é ì ò ù) لأصلها، apostrophe = word_break، الترقيم والأرقام = deleted، مسافات متعددة = فاصل واحد، line_break = not_rejoined.
CORPUS_WORD_LIMITS: بدون اقتطاع؛ دانتي ≥ 80,000 كلمة، مانزوني ≥ 100,000؛ تحت الحد = التشغيل يقف.
CORPUS_DROP_RULE: أي كلمة فيها j/k/w/x/y = تتحذف بالكامل؛ أي كلمة فاضية بعد التنظيف = تتحذف.
REAL_WORD_NOTE: REAL_WORD_DEFINITION في v22 + «بعد تطبيع الحالة وشيل الحروف المشكولة»؛ القايمة تتطبع في نسختين مطبّعة ومش مطبّعة، والمطابقة على المطبّعة.

### [/ن٣]

**APPLIED (v24):** REAL_WORD_NOTE مطبق في §10 REAL_WORD_DEFINITION (انظر §10).

---

## 8) الصفحات المحجوزة

[same as v22 through WHAT_RESERVED_MEANS]

### [ن١] SECTION_MAP_FILE + SECTION_DEFINITION + RESERVED_ROUNDING
SECTION_MAP_FILE: section-map.csv — UTF-8، LF، بدون BOM، صف رأس واحد، عمودين: folio (زي f57v)، section (herbal، astro، balneo، pharma، recipes، text_only).
SECTION_DEFINITION: القسم = قسم محتوى المخطوط زي ما هو في جدول أقسام زاندبرجن على voynich.nu؛ حدود القسم = أول ورقة وآخر ورقة في الجدول؛ الورقة بتنتمي لقسم واحد.
RESERVED_ROUNDING: n_reserved = (3 × N_section + 10) // 20 على عدد سطور العنوان؛ مجموع المحجوز وانحراف كل قسم عن 15% بيتطبعوا.

### [/ن١]

[same as v22 §9 through ITALIAN_H1W]

NUMBER_PROVENANCE: [same as v22]

---

## 10) شرط القبول

[same as v22 through A3 bullets]

### [ن٨] COVERAGE_DEFINITION + SIGMA_DEFINITION
COVERAGE_DEFINITION: التغطية = (عدد الأنواع الحقيقية المميزة في النص المفكوك على 15%) ÷ (عدد الأنواع المميزة في نفس النص بعد التطبيع). أنواع مش أفراد.
SIGMA_DEFINITION: σ = الانحراف المعياري العيني (المقام n−1) لتوزيع Y على الـ95 ضابط مبعتر؛ Y لكل ضابط على مجموعة اختياره؛ الحد الحاكم = max(50%، max(Y) + 2σ).

### [/ن٨]

REAL_WORD_DEFINITION: الكلمة حقيقية لو موجودة في قايمة المفردات المعلنة، بعد تطبيع حالة الحروف **وشيل الحروف المشكولة** [مطبقاً بـREAL_WORD_NOTE من ورقة الوكيل بند ٣].

[same as v22 through NUMBER_PROVENANCE]

---

## 11) BPS-1

[same as v22 through HASH FORMULA]

### [ن٩] DELIVERY_HASHES + SUPPORTING_HASHES
DELIVERY_HASHES: الأربعة زي Claude v2 وGPT v2 (مطابقين لـInstinct §6 VERIFY_1): INPUT_FILES_HASH، OUTPUT_FILES_HASH، SCRIPT_HASH (أو not applicable)، BPS1_HASH (SHA-256 على UTF-8 لـ schema_hash + LF + cleaning_function_text + LF + rules_json بمفاتيح مرتبة).
SUPPORTING_HASHES: RESERVED_HASH (قايمة المحجوزة كاملة بعد الطبع وقبل التشغيل)، SCHEMA_HASH (33d94ca8…8dd4076)، GATE_OUTPUT_HASH (يطابق بين البوابة والتشغيل)، SECTION_MAP_HASH — مساندة، في manifest.json.

### [/ن٩]

[same as v22 through BPS-2 note]

---

## 12) إعادة التشغيل

RE-RUNNER: Instinct.

## 13) صيغ المخرجات

### [ن١٠] OUTPUT_FORMATS + أعمدة الملفات + bps1_report.json
OUTPUT_FORMATS: CSV = UTF-8، LF، بدون BOM، صف رأس واحد، فاصلة، 6 خانات عشرية؛ JSON = UTF-8، مفاتيح أبجدية، بدون مسافات زايدة.
sensitivity.csv: run_id، param، value، split، score_bits_per_char، delta_vs_base، verdict — param ∈ {cycle_length، smoothing_delta، ngram_boundary، alphabet_size، reserved_rounding}؛ split ∈ {learning، selection}؛ verdict ∈ {base، better، worse، invalid}.
comparison.csv: control_id، type، split، score_bits_per_char، decoded_length، real_word_pct، rank — **102 صف**: 95 bar + 5 calibration + 1 manuscript (control_id=MS) + 1 ciphered (control_id=CIPH)؛ type ∈ {bar، calibration، manuscript، ciphered}.
sample_check.csv: locus_id، locus_type، line_raw، units_clean، sha_gate، matches_original — 100 صف من GATE_4.
sample_check_10.csv (اختياري): 10 صفوف عشوائية SHA256(id + "sample") مع quote_literal — لـInstinct A7 (زي Claude/GPT).
bps1_report.json: schema_hash، bps1_hash، cleaning_function_text_hash، rules (12 مفتاح)، n_tokens، n_types، n_hapax، mean_token_length، n_lines، n_words، n_pairs، unit_inventory (31 بأعدادها)، alphabet_size، determinism_hash، declared_deviations، verdict ∈ {PASS، STOP}.

### [/ن١٠]

### [ن١٠-أ] ملفات إضافية من v22 §0 (v24)

**results.csv** — 307 صف:
ascent_id (1..307) | subject (manuscript / ciphered / scrambled / calibration) | ascent_type (scan / final / single / calibration_rep) | cycle_length (1..12 للـscan؛ المختار للـfinal) | seed (uint64 من SEED_DERIVATION) | iterations | converged (yes/no) | score_learning (bits/char) | score_selection (bits/char) | map_hash (SHA-256 للخريطة) | control_id (1..100 للـscrambled/calibration؛ n/a لغيرها)

**scrambled.csv** — 100 صف:
control_id (1..100) | type (bar / calibration) | score_selection (bits/char بعد الفك بالطول المختار) | decrypted_length (الطول المختار) | decrypted_hash (SHA-256 للنص المفكوك)

**manifest.json:**
{
  "run_id": "...",
  "date_utc": "...",
  "rule_id": "5.17-recovery",
  "rule_version": "1.0",
  "bps1_schema_hash": "33d94ca8...8dd4076",
  "bps1_hash": "<BPS-1 HASH المحسوب>",
  "gate_passed_at": "...",
  "gate_output_hash": "...",
  "files": [{"name": "...", "hash": "..."}, ...],
  "input_files": [{"name": "...", "hash": "..."}, ...],
  "row_counts": {"results": 307, "sensitivity": N, "scrambled": 100, "comparison": 102, "sample_check": 100, "sample_check_10": 10 or null},
  "parameters": {كل المعاملات المستخدمة، الـ30+ حقلاً من v22+v24},
  "declared_deviations": [...]
}

### [ن١٠-ب] تعريفات الحقول (v24)

- `cleaning_function_text_hash`: SHA-256 على النص الحرفي لدالة التنظيف كما هو في bps1_report.
- `determinism_hash`: SHA-256 على الناتج الكامل لـGATE_2 (إعادة تشغيل التنظيف).
- `declared_deviations`: قائمة نصية بأي انحرافات عن v22 أُعلنت (مثلاً تطبيق V22_TEXT_ADJUSTMENT أو REAL_WORD_NOTE).
- `verdict`: `PASS` لو كل البوابات نجحت وكل الأربع هاشات تطابقت؛ `STOP` فيما عدا ذلك.
- `manifest.row_counts.sample_check_10`: `null` لو Muse ما أنتجش sample_check_10.csv؛ عدد لو أنتجه.

### [ن١٠-ج] ملاحظة على sample_check_10.csv (v24)

sample_check_10.csv اختياري للأدوات التانية (Claude/GPT). Muse v22 **مش بيفرضه**، وInstinct v2 §6 VERIFY_3 **مش بيتحقق منه** لـMuse. لو Muse أنتجه، مفيش external verifier يفحصه في v2. A7 (التحقق الخارجي) لـMuse **مش منفذ في v22** — محتاج إضافة A7 لـMuse (نفس نمط Claude/GPT) قبل ما sample_check_10.csv يبقى له معنى.

---

## ملحق: اللي اتغير عن v21

[same as v23 (from v22 changelog)]

## ملحق أ — ملاحظات ورقة الوكيل كما هي

[same as v23]

## ملحق ب — اللي اتغير عن v22

[same as v23]

## ملحق ج — اللي اتغير عن v23

1. **§0 TEST_SPLIT:** «يحدد ... والتنعيم» ← «يتحدد طول الدورة والبذور ونقطة التوقف، ويتحقق من التنعيم». السبب: V22_TEXT_ADJUSTMENT من [ن٤] كان Proposal مش Applied في v23. v24 طبقه. علامة [مطبقاً] موضوعة في §0.
2. **§10 REAL_WORD_DEFINITION:** اتضاف «وشيل الحروف المشكولة». السبب: REAL_WORD_NOTE من [ن٣] كان في §7.1 بس، مش مطبق على §10. v24 طبقه. علامة [مطبقاً] موضوعة في §10.
3. **§13:** اتضافت 3 schemas جديدة: `results.csv`، `scrambled.csv`، `manifest.json`. السبب: v22 §0 بيذكرهم كمخرجات، لكن مش موصوفين في [ن١٠]. v24 بيكمل.
4. **§13 comparison.csv:** 101 → 102 صف (اتضاف `type=ciphered` للضابط المشفّر من §5 CONTROL_BAR). السبب: الضابط المشفّر كان مفقود.
5. **§13 حقول غامضة:** اتضافت تعريفات لـ`cleaning_function_text_hash`، `determinism_hash`، `declared_deviations`، `verdict`، `manifest.row_counts.sample_check_10`. السبب: حقول جديدة من [ن١٠] مش معرّفة.
6. **§13 ملاحظة على sample_check_10.csv:** توضيح إنه اختياري وأن Instinct v2 مش بيتحقق منه لـMuse (A7 مفقود). السبب: "اختياري" كان ملتبس.
7. **[ن٤] APPLIED:** V22_TEXT_ADJUSTMENT مطبق في §0.
8. **[ن٣] APPLIED:** REAL_WORD_NOTE مطبق في §10.
9. **[ن٥] BINDING:** SCRAMBLE_ALGO هو الحاكم؛ SCRAMBLED_METHOD وصفي فقط. السبب: كان فيه التباس بين الاثنين.
10. **[ن٥] CALIBRATION_SEED_MAP:** j=208..307 موزعة على 5 ضوابط × 20. السبب: التوزيع كان غير محدد.
11. **[ن٦] CROSS_REF:** 307 والاختيار معرّفان تحت §0. السبب: ترتيب [ن٦] قبل TEST_SPLIT صعّب القراءة. أُضيفت إحالة.

اللي ما اتغيرش: نص v22 في كل موضع تاني. البنود [ن١] [ن٢] [ن٥] [ن٦] [ن٧] [ن٨] [ن٩] [ن١٠] [ن١٠-أ..ج] متنقلة بالحرف (بس [ن١٠] حقولها اتعرّفت). §6.1–§6.4، §7.1 (بعد [ن٣])، §8 (بعد [ن١])، §9 و§9.1، §10 (بعد [ن٨])، §11 وBPS-1 DEFECTS، §12 — كلها زي v22/v23 بدون تغيير.

## بعد المواصفة — بنود محتاجة قرار أو رقم من برّه

[نفس القائمة في v23 ملحق «بعد المواصفة»، مع إضافة:]

**ب-٨ (v24):** A7 لـMuse مفقود. sample_check_10.csv اختياري، لكن Instinct v2 §6 VERIFY_3 مش بيتحقق من Muse. لو عايزة A7 لـMuse، محتاج تعديل Instinct v2 (إضافة 10 صفوف عشوائية من Muse + تحقق حرفي في ZL3b).

**ب-٩ (v24):** SCRAMBLED_METHOD (v22) vs SCRAMBLE_ALGO ([ن٥]). v24 غيّر SCRAMBLED_METHOD إلى وصفي فقط. هل ده مقبول، أم يجب حذف SCRAMBLED_METHOD أصلاً؟ (الإبقاء = تاريخ + ربط لـv22؛ الحذف = نص v22 يتغير.)
