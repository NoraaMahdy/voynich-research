# المواصفة الكاملة — v24 مع التصحيحات

**الأساس:** v24 (`decisions/v24-spec.md`، كوميت cd24915، 21,690 بايت، SHA-256 b2dd74bdeeacd931b3c798a33648f6046a0e397904a72cf3ffcacb4efd07140a) + التصحيحات الخمسة (بلوكات [تصحيح] جنب النص الأصلي).

**قاعدة التصحيح:** نص v24 زي ما هو بالحرف. مفيش سطر اتعدل، ومفيش سطر اتشال، ومفيش رقم اتغيّر. كل تصحيح بلوك جديد موسوم **[تصحيح]** جنبه الموضع اللي بيصححه، والنص الأصلي فاضل مكانه كسجل تاريخي. وفي أي موضع فيه بلوك [تصحيح]، الحاكم هو التصحيح، والنص الأصلي بيتقري كسجل للي كان مكتوب قبله.

**توجيه الوكيل:** «صحح وما تخليش الدنيا مقيدة» (مفيش له نص مكتوب من نورا في المحادثة؛ أول ظهور ليه في الملف ده، كوميت ١٤ ديسمبر ٢٠٢٦، ٢٠:٤٣). كل تصحيح في اتجاه الفتح والتوسيع، مش الحذف.

**حالة التشغيل:** مفيش تشغيل لأي pipeline ومفيش تواصل مع أي أداة. كل رقم وهاش تحت جايين من ملفات المدخلات المسجّلة: `inputs/MANIFEST_v22_inputs.md` (المدونات المقفولة في v22) ومانيفست بحث المدخلات بتاع v23 (دانتي بتروكي والحالات الأربعة والحواشي وخريطتي الأقسام).

## التصحيحات الخمسة، سطر لكل واحد

| # | المكان | التصحيح | اتجاهه |
|---|---|---|---|
| ١ | §7.1 CORPUS_DANTE | Petrocchi طبعة مسمّاة أساس، وويكي مصدر نسخة مقارنة مسجّلة، الاتنين برابط وحجم وهاش | فتح: الطبعة المسمّاة بقت الأساس، والنسخة القديمة فضلت |
| ٢ | §7.1 CORPUS_CLEAN_v1 + CORPUS_DROP_RULE | الأربع حالات D/A/B/C بتتولّد وبتتسجل بأرقامها، ممنوع الاختيار، وD = 222,056 أساس BPS-1 ما يتغيرش | فتح: أربع نسخ بدل نسخة واحدة |
| ٣ | §7.1 الحواشي | النسختين محفوظتين، 222,056 و222,342، والقرار مسجّل كفرق مش كإلغاء | فتح: مفيش حذف بيانات |
| ٤ | §8 SECTION_MAP_FILE + SECTION_DEFINITION | التمثيلين مع بعض، ورقة بـ«+» وصفحة بصفحة، وممنوع قاعدة «قسم واحد لكل ورقة» | فتح: تمثيلين بدل تمثيل، ومفيش صفحات بتقع |
| ٥ | باقي §0 و§5 و§6 و§7 و§8 | كل موضع بيلزم بقرار واحد أو بيحذف بيانات اتسجل في ملحق هـ «مفتوح»، من غير ما نختار | تسجيل بدل قرار |

**فهرس:** ملحق د فيه جدول «اللي اتغير عن v24» بالتفصيل (المكان، النص الأصلي، النص المضاف، السبب). ملحق هـ فيه قايمة «مفتوح».

---

## من هنا نص v24 بالحرف، 21,690 بايت، الهاش b2dd74bd…07140a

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

### [تصحيح ١] CORPUS_DANTE: الطبعة المسمّاة أساس، وويكي مصدر نسخة مقارنة مسجّلة
**على:** CORPUS_DANTE فوق، في بلوك [ن٣].

**الطبعة المسمّاة (الأساس):** Dante Alighieri, *La Commedia secondo l'antica vulgata*, a cura di **Giorgio Petrocchi**, Edizione Nazionale a cura della Società Dantesca Italiana, vol. VII 1-4, Milano: Arnoldo Mondadori, 1966-1967.

**النص الرقمي:** نسخة **William I. Johnston**، https://www.fleetingimage.com/wij/dante/index.html. صفحة Princeton E-Texts (https://dante.princeton.edu/pdp/da_e.htm) بتقول بالحرف إن الموصى بيه هو نص Petrocchi، وإن Johnston ضبط نسخته على طبعة Mondadori 1966-67. مرآة LiberLiber بنفس بيان المصدر: https://www.liberliber.eu/mediateca/libri/a/alighieri/la_divina_commedia/html/index.htm

**ملفات الأساس (رابط + حجم + SHA-256):**

| الرابط | بايت | SHA-256 |
|---|---:|---|
| https://www.fleetingimage.com/wij/dante/inferno-8.txt | 179,067 | dfef4b4ca8297b62a4b90000a574d52ffb307b19ba3dc135e89d941c92ad440b |
| https://www.fleetingimage.com/wij/dante/purgatorio-8.txt | 179,601 | 06d5c92afaf86a1339281e74090ad759ba05fdc369513c39543f51552863e979 |
| https://www.fleetingimage.com/wij/dante/paradiso-8.txt | 176,520 | bbd0f7ae31c52b6ae0466805eb375d7bacdaa1650f6e8648897ca4b13a32db93 |
| https://www.fleetingimage.com/wij/dante/commedia.zip | 357,737 | c7e50b60066ba45d6ab71444585e16e3169ca83a417685c3764606024c487e9f |
| `dante_petrocchi_commedia_raw.txt` (المجموع) | 559,902 | 0ddcc1b09fb79716dab6284702b4b1a32d57d797f9f8d3c0e8bbc224afd9cbb6 |

**التمام:** ١٠٠ أنشودة، ١٤,٢٣٣ سطر شعر (العدد القانوني، مطابق). الملفات الرقمية فيها نص القصيدة بس، بدون جهاز فروق وبدون حواشي. جدول «TAVOLA DEI CARATTERI SPECIALI» وبيان الطبعة اللي في آخر الملف بيفضلوا في raw وبيتشالوا من النظيف.

**النسخة التانية، مسجّلة ومش محذوفة:** ويكي مصدر الإيطالي، https://it.wikisource.org/wiki/Divina_Commedia، ١٠٠ أنشودة، ترويسة «XIV secolo»، الجودة 75%، من غير طبعة مطبوعة مسمّاة. ملفاتها: `dante_divina_commedia_raw.txt` 568,253 بايت / e67b436029e2bff603c258eecb96cb8db184be9fdda1691120c8732f0c3a548f، و`dante_divina_commedia_clean_v1.txt` 504,406 بايت / 45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8، والنتيجة 101,602 كلمة و12,611 صيغة، ومراجعة كل صفحة في `inputs/source-pages.csv` (17,667 بايت / 34e5c1e7cd58967474fd7ec7047b5efa7e2db8569b2966dceab36d9940e36a74). أرقامها المقفولة في v22 هي المرجع ليها.

**الحكم:** الأساس في التشغيل = Petrocchi. ويكي مصدر = نسخة مقارنة تانية، مسجّلة برابطها وحجمها وهاشها، وممنوع تتشال. الاتنين بيتسجلوا في `manifest.json`، ومفيش اختيار بينهم بيلغي التاني.

**السبب:** v24 حصر المدونة في نسخة ويكي مصدر اللي مفيهاش طبعة مسمّاة، وده يضيّق البحث على نص مجهول الأصل. Petrocchi هي الطبعة الحرجة الموصى بيها، وويكي مصدر تفضل موجودة للمقارنة بدل ما تتحذف.

### [تصحيح ٢] قاعدة الحروف: الأربع حالات بتتولّد وبتتسجل، ومفيش اختيار
**على:** CORPUS_CLEAN_v1 («حذف j k w x y») وCORPUS_DROP_RULE («أي كلمة فيها j/k/w/x/y = تتحذف بالكامل») فوق، في بلوك [ن٣].

البندين متعارضين: واحد بيحذف الحروف من جوه الكلمة، والتاني بيحذف الكلمة كلها. الملف ممنوع يختار. الأربع حالات بتتولّد في كل تشغيل وبتتسجل بأرقامها وهاشاتها:

**مانزوني (I promessi sposi 1840، 38 فصل، 2,949 سطر):**

| الحالة | كلمات | صيغ مختلفة | بايت | SHA-256 |
|---|---:|---:|---:|---|
| **D** حذف الحروف من جوه الكلمة (المطبّق في v22، أساس BPS-1) | 222,056 | 19,083 | 1,239,673 | cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678 |
| **A** الكلمة اللي فيها أي حرف منهم تتحذف كلها | 222,023 | 19,064 | 1,239,471 | 753dcfb20b5aad0285ebfd799aeb64849e3091b0e767e4c0588196ef2b97edf5 |
| **B** الحروف تبقى فواصل (الكلمة تتقسم) | 222,071 | 19,083 | 1,239,688 | 15a357d4c492a6379340075c8e6cb12baa2fd7846742666db13bc625c91e27ef |
| **C** الحروف تفضل حروف (الأبجدية 26) | 222,058 | 19,089 | 1,239,712 | 1a6ae678c236543a2fc9f2cbc11f557b765a7aa8fa627003641bfed2645cd8ea |

**دانتي (نص Petrocchi):**

| الحالة | كلمات | صيغ مختلفة | بايت | SHA-256 |
|---|---:|---:|---:|---|
| **D** حذف الحروف من جوه الكلمة | 101,602 | 12,614 | 504,397 | a14cf6079a71b2c97c6819ee7c4978de2b11415fda34675503e20294f7a26cd1 |
| **C** الحروف تفضل حروف | 101,602 | 12,614 | 504,403 | 5bf6f602673a83a6ba71c6db02ce83ce5c3d911eedbf3bff95e237ca0e3671e4 |
| **A** الكلمة كلها تتحذف | 101,596 | 12,608 | 504,361 | a30bd4167b1e9cc9e5803fad23cdefc016507d15bf82b48e32daf7f03f0c83fb |
| **B** الحروف فواصل | 101,606 | 12,615 | 504,401 | 5d55e0b73c6de30b9a8c1cebd4df3730f01b2c2abec0ec9a4ff52668606736fa |

**الفرق بالظبط:** مانزوني فيه ٣٥ كلمة فيها حرف من الخمسة (٢٥ صيغة): ayamonte, dexterae, ex, excelencia, excelsi, exercicio, extra, hynojosa, indizj, jerlaltro, juan, juicio, jure, maxima, maximum, mejor, ox, rey, subjectis, testimonj, vox, wallenstein, xiii, y, ya. D→A: −33 كلمة و−19 صيغة. D→B: +15 كلمة وصفر صيغة. D→C: +2 كلمة و+6 صيغ. دانتي فيه ٦ كلمات بس بالحروف دي: aegypto, excelsis, exitu, jausen, joi, vexilla.

**الحكم:** الأربع حالات بيتولّدوا في كل تشغيل، وكل واحدة بتتسجل في `bps1_report.json` و`manifest.json` برقمها وهاشها. **D = 222,056** هو أساس BPS-1 المقفول وما يتغيرش، والتلاتة التانية بتتسجل كفروق جنبه، مش كبدايل ليه. القاعدة الحاكمة للـpipeline تفضل D لحد ما القرار يتاخد (شوف ملحق هـ).

**السبب:** الاختيار بين القاعدتين بيغيّر المدونة بـ٣٣ كلمة من غير أي مبرر مقفول، والأرقام الأربعة موجودة ومحسوبة، فالتسجيل أرخص من الاختيار.

### [تصحيح ٣] الحواشي: النسختين محفوظتين، والقرار مسجّل كفرق مش كإلغاء
**على:** «بدون عناوين و«Argomenti» وحواشي» في CORPUS_DANTE، و«بدون مقدمة و«Storia della colonna infame» وملاحظات لغوية» في CORPUS_MANZONI، فوق في بلوك [ن٣].

**مانزوني، النسختين بالأرقام:**

| الحالة | كلمات | صيغ مختلفة | بايت | SHA-256 |
|---|---:|---:|---:|---|
| بدون حواشي (المقفول في v22) | 222,056 | 19,083 | 1,239,673 | cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678 |
| بالحواشي | 222,342 | 19,169 | 1,241,426 | 17371d821041212f538586e5301048470f945f78586dc29cdefe2c37bafdda17 |

الفرق: **+286 كلمة، +86 صيغة، +1,753 بايت**. الحواشي ٢٦ حاشية في ٦ فصول (IX, XII, XXVIII, XXXI, XXXII, XXXVII) زائد ٦ عناوين «Note»، وكلها إحالات ببليوغرافية (Ripamonti, Tadino, Rivola, Verri وغيرهم). الطبعة دي مفيهاش ولا حاشية لغوية.

**دانتي:** صفحات ويكي مصدر مفيهاش حواشي أصلاً، ونص Petrocchi الرقمي بدون جهاز، فالنسختين عند دانتي متطابقتين. ده مسجّل كواقع مش كاختيار.

**الحكم:** النسختين بيتولّدوا وبيتسجلوا. الحواشي مش بتتحذف من الـraw: الملف الخام `manzoni_promessi_sposi_1840_raw.txt` فيه كل حاجة (1,341,926 بايت / 62a20c8531a7ac1a3a6765a4d2afe3fa930c5d9554c4957c890300d3b7defdbe). القرار بين 222,056 و222,342 يتسجل كفرق، مش كإلغاء، ويظهر في `bps1_report.json` و`manifest.json`.

**السبب:** استبعاد الحواشي بيشيل ٢٨٦ كلمة من البيانات، والنسختين موجودتين بأرقامهم، فمفيش سبب لحذف واحدة.


**APPLIED (v24):** REAL_WORD_NOTE مطبق في §10 REAL_WORD_DEFINITION (انظر §10).

---

## 8) الصفحات المحجوزة

[same as v22 through WHAT_RESERVED_MEANS]

### [ن١] SECTION_MAP_FILE + SECTION_DEFINITION + RESERVED_ROUNDING
SECTION_MAP_FILE: section-map.csv — UTF-8، LF، بدون BOM، صف رأس واحد، عمودين: folio (زي f57v)، section (herbal، astro، balneo، pharma، recipes، text_only).
SECTION_DEFINITION: القسم = قسم محتوى المخطوط زي ما هو في جدول أقسام زاندبرجن على voynich.nu؛ حدود القسم = أول ورقة وآخر ورقة في الجدول؛ الورقة بتنتمي لقسم واحد.
RESERVED_ROUNDING: n_reserved = (3 × N_section + 10) // 20 على عدد سطور العنوان؛ مجموع المحجوز وانحراف كل قسم عن 15% بيتطبعوا.

### [/ن١]

### [تصحيح ٤] خريطة الأقسام: التمثيلين مع بعض، ومفيش قاعدة «قسم واحد لكل ورقة»
**على:** SECTION_MAP_FILE وSECTION_DEFINITION فوق، في بلوك [ن١].

**التمثيل الأول، على مستوى الورقة بعلامة «+»:** `inputs/section-map.csv`، عمودين `folio,section`، ١٠٢ صف (كل ورقة موجودة في المخطوط)، 1,491 بايت، 7cd79ad3118b2c458104ba9b0ffa7c21f649137a18399f692818a584112d8963. الورقة المركبة بتاخد التسميتين بالترتيب الثابت: herbal ثم astronomical ثم cosmological ثم zodiac ثم biological ثم pharmaceutical ثم recipes ثم text-only ثم unclassified.

**التمثيل التاني، على مستوى الصفحة:** `inputs/section-map-pages.csv`، أربع أعمدة `page,folio,section,quire`، ٢٢٧ صف (الصفحات والألواح المركبة زي f67r1 وf72v3 وf89r2 صفوف مستقلة)، 5,231 بايت، 937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d. ورقة الوردية `fRos` موجودة هنا بس، لأنها لوح مش ورقة.

**العشر أوراق المركبة:** f1 (text-only r + herbal v)، f57 (herbal r + cosmological v)، f66 (text-only r + herbal v)، f67 (astronomical r1/r2/v1 + cosmological v2)، f68 (astronomical r1/r2/r3/v2 + cosmological v3/v1)، f70 (cosmological r1/r2 + zodiac v2/v1)، f76 (text-only r + biological v)، f85 (text-only r1 + cosmological r2)، f86 (cosmological v3/v4 + text-only v5/v6)، f116 (recipes r + unclassified v).

**الحكم:** الملفين بيتقرأوا مع بعض في كل تشغيل، والاتنين بيتسجلوا في `manifest.json` بهاشهم. ممنوع تفرض قاعدة «قسم واحد لكل ورقة»، وممنوع تختار تمثيل واحد بدل التاني. RESERVED_ROUNDING بيتحسب على التمثيلين والاتنين بيتطبعوا. أي قاعدة محتاجة تسمية واحدة لكل ورقة بتتطبق فوق الملفين، وبتتعلن وتتطبع، ومش بتتقرر هنا (شوف ملحق هـ).

**السبب:** v24 كان بيفرض ورقة بقسم واحد، و١٠ أوراق في المصدر بتقع في أكتر من قسم، فالقاعدة كانت بتحذف صفحات من غير ما تقول. الملفين موجودين ومقفولين بهاشاتهم.

**ملاحظة على المفردات (تسجيل مش قرار):** SECTION_MAP_FILE فوق بيعدد ٦ قيم (`herbal, astro, balneo, pharma, recipes, text_only`)، والملفين في المستودع بيستخدموا تسميات المصدر التسعة (`herbal, astronomical, cosmological, zodiac, biological, pharmaceutical, recipes, text-only, unclassified`). `zodiac` و`unclassified` مش في قايمة الستة، و`astro` مش مقسوم. التوحيد مش متقرر هنا، وهو مسجّل في ملحق هـ.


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

---

## ملحق د، اللي اتغير عن v24

### د-١ جدول مختصر

| # | المكان | النص الأصلي في v24 | النص المضاف | السبب |
|---|---|---|---|---|
| ١ | §7.1، بلوك [ن٣]، بعد [/ن٣] | CORPUS_DANTE: «من ويكي مصدر الإيطالي … بدون عناوين و«Argomenti» وحواشي … رابط مباشر + SHA-256 قبل التشغيل» | [تصحيح ١]: طبعة Petrocchi (Edizione Nazionale، Mondadori 1966-67) أساس، نص Johnston + Princeton E-Texts، أربع ملفات برابط وحجم وهاش، وويكي مصدر نسخة مقارنة مسجّلة برابطها وحجمها وهاشها | v24 حصر المدونة في نسخة مفيهاش طبعة مسمّاة، وده يضيّق البحث. الطبعة الحرجة بقت الأساس، والنسخة القديمة فضلت مسجّلة |
| ٢ | §7.1، بلوك [ن٣]، بعد [/ن٣] | CORPUS_CLEAN_v1: «حذف j k w x y» + CORPUS_DROP_RULE: «أي كلمة فيها j/k/w/x/y = تتحذف بالكامل» | [تصحيح ٢]: الأربع حالات بالأرقام والهاشات (مانزوني D 222,056 / A 222,023 / B 222,071 / C 222,058، ودانتي 101,602 / 101,596 / 101,606 / 101,602)، كلها بتتولّد وبتتسجل، وD أساس BPS-1 ثابت | البندين متعارضين، والاختيار بينهم بيغيّر المدونة بـ٣٣ كلمة. الأرقام موجودة للأربعة، فالتسجيل بدل الاختيار |
| ٣ | §7.1، بلوك [ن٣]، بعد [/ن٣] | CORPUS_DANTE: «بدون … حواشي» + CORPUS_MANZONI: «بدون مقدمة و«Storia della colonna infame» وملاحظات لغوية» | [تصحيح ٣]: نسختين محفوظتين، 222,056 (19,083 صيغة، 1,239,673 بايت) و222,342 (19,169 صيغة، 1,241,426 بايت)، +286 كلمة، والقرار فرق مش إلغاء، والـraw فيه كل حاجة | استبعاد الحواشي بيشيل ٢٨٦ كلمة من البيانات، والنسختين موجودتين بأرقامهم |
| ٤ | §8، بلوك [ن١]، بعد [/ن١] | SECTION_MAP_FILE: «section-map.csv … عمودين: folio، section» + SECTION_DEFINITION: «الورقة بتنتمي لقسم واحد» | [تصحيح ٤]: التمثيلين مع بعض، `section-map.csv` (١٠٢ صف، 1,491 بايت، 7cd79ad3…) و`section-map-pages.csv` (٢٢٧ صف، 5,231 بايت، 937b22e8…)، العشر أوراق المركبة بالاسم، وممنوع قاعدة القسم الواحد | ١٠ أوراق في المصدر بتقع في أكتر من قسم، فالقاعدة كانت بتحذف صفحات من غير ما تقول. الملفين موجودين ومقفولين بهاشاتهم |
| ٥ | §0 [ن٦]، §5 [ن٧]، §6 [ن٥]، §7 [ن٤]، §7.1 CORPUS_MANZONI، §8 | مواضع بتلزم بقرار واحد أو بتحذف بيانات | [ملحق هـ]: قايمة «مفتوح» بتسع بنود، كل واحد بمكانه وباللي بيلزمه، من غير قرار | تسجيل بدل اختيار |

### د-٢ التفصيل، كل تصحيح بأربع خانات

**١) CORPUS_DANTE**
- **المكان:** §7.1، جوه بلوك [ن٣]، والبلوك المضاف بعد `### [/ن٣]`.
- **النص الأصلي بالحرف:** «CORPUS_DANTE: Divina Commedia، النص الكامل (100 أنشودة)، بدون عناوين و«Argomenti» وحواشي، من ويكي مصدر الإيطالي https://it.wikisource.org/ — رابط مباشر + SHA-256 قبل التشغيل.»
- **النص المضاف:** طبعة Petrocchi مسمّاة (Edizione Nazionale a cura della Società Dantesca Italiana، Mondadori، Milano 1966-1967)، نص Johnston الموصى بيه من Princeton E-Texts، أربع ملفات (inferno-8.txt 179,067 / dfef4b4c…، purgatorio-8.txt 179,601 / 06d5c92a…، paradiso-8.txt 176,520 / bbd0f7ae…، commedia.zip 357,737 / c7e50b60…) والمجموع 559,902 / 0ddcc1b0…، ١٠٠ أنشودة و١٤,٢٣٣ سطر، وويكي مصدر مسجّلة نسخة مقارنة (568,253 / e67b4360… للـraw، و504,406 / 45dc87ab… للنظيف، 101,602 كلمة و12,611 صيغة، ومراجعات الصفحات في source-pages.csv 17,667 / 34e5c1e7…).
- **السبب:** v24 كان بيبني على نص مجهول الطبعة، وده بيضيّق البحث على نص واحد مش مثبت. الطبعة الحرجة بقت الأساس، والنسخة القديمة فضلت مسجّلة بدل ما تتحذف.

**٢) قاعدة الحروف j k w x y**
- **المكان:** §7.1، CORPUS_CLEAN_v1 وCORPUS_DROP_RULE، والبلوك المضاف بعد `### [/ن٣]`.
- **النص الأصلي بالحرف:** «CORPUS_CLEAN_v1: NFC، حروف صغيرة، 21 حرف إيطالي بس، حذف j k w x y، الحروف المشكولة (à è é ì ò ù) لأصلها، apostrophe = word_break، الترقيم والأرقام = deleted، مسافات متعددة = فاصل واحد، line_break = not_rejoined.» و«CORPUS_DROP_RULE: أي كلمة فيها j/k/w/x/y = تتحذف بالكامل؛ أي كلمة فاضية بعد التنظيف = تتحذف.»
- **النص المضاف:** جدولين بالأربع حالات (مانزوني ودانتي) بالكلمات والصيغ والبايت والهاش: مانزوني D 222,056 / 19,083 / 1,239,673 / cc8dcb36…، A 222,023 / 19,064 / 1,239,471 / 753dcfb2…، B 222,071 / 19,083 / 1,239,688 / 15a357d4…، C 222,058 / 19,089 / 1,239,712 / 1a6ae678…. دانتي D 101,602 / 12,614 / 504,397 / a14cf607…، C 101,602 / 12,614 / 504,403 / 5bf6f602…، A 101,596 / 12,608 / 504,361 / a30bd416…، B 101,606 / 12,615 / 504,401 / 5d55e0b7…. والفرق بالظبط (٣٥ كلمة في مانزوني، ٦ في دانتي) بالأسماء. والقاعدة: الأربعة بيتولّدوا وبيتسجلوا في كل تشغيل، وD = 222,056 أساس BPS-1 المقفول ما يتغيرش.
- **السبب:** البندين في v24 بيتناقضوا، والاختيار بينهم بيفرق ٣٣ كلمة في مانزوني. الأرقام الأربعة محسوبة ومثبتة، فالتسجيل أرخص من قرار مخمّن.

**٣) الحواشي**
- **المكان:** §7.1، جملة «بدون … حواشي» في CORPUS_DANTE وجملة «بدون … ملاحظات لغوية» في CORPUS_MANZONI، والبلوك المضاف بعد `### [/ن٣]`.
- **النص الأصلي بالحرف:** «بدون عناوين و«Argomenti» وحواشي» (دانتي)، و«بدون مقدمة و«Storia della colonna infame» وملاحظات لغوية» (مانزوني).
- **النص المضاف:** النسختين محفوظتين بالأرقام: بدون حواشي 222,056 / 19,083 / 1,239,673 / cc8dcb36…، وبالحواشي 222,342 / 19,169 / 1,241,426 / 17371d82…. الفرق +286 كلمة و+86 صيغة و+1,753 بايت، و٢٦ حاشية في ٦ فصول (IX, XII, XXVIII, XXXI, XXXII, XXXVII) كلها إحالات ببليوغرافية، والطبعة مفيهاش حاشية لغوية. الـraw فيه كل حاجة (1,341,926 / 62a20c85…). عند دانتي النسختين متطابقتين لأن مفيش حواشي في المصدرين.
- **السبب:** v24 كان بيحذف بيانات (٢٨٦ كلمة) من غير ما يسجل إنها موجودة. النسختين بتتسجل، والقرار يبقى فرق ظاهر مش إلغاء.

**٤) خريطة الأقسام**
- **المكان:** §8، SECTION_MAP_FILE وSECTION_DEFINITION، والبلوك المضاف بعد `### [/ن١]`.
- **النص الأصلي بالحرف:** «SECTION_MAP_FILE: section-map.csv — UTF-8، LF، بدون BOM، صف رأس واحد، عمودين: folio (زي f57v)، section (herbal، astro، balneo، pharma، recipes، text_only).» و«SECTION_DEFINITION: القسم = قسم محتوى المخطوط زي ما هو في جدول أقسام زاندبرجن على voynich.nu؛ حدود القسم = أول ورقة وآخر ورقة في الجدول؛ الورقة بتنتمي لقسم واحد.»
- **النص المضاف:** التمثيلين مع بعض: `inputs/section-map.csv` (folio,section، ١٠٢ صف، 1,491 بايت، 7cd79ad3…) و`inputs/section-map-pages.csv` (page,folio,section,quire، ٢٢٧ صف، 5,231 بايت، 937b22e8…)، والعشر أوراق المركبة بالاسم وبأقسامها، و`fRos` في ملف الصفحات بس، والحكم: ممنوع قاعدة «قسم واحد لكل ورقة» وممنوع اختيار تمثيل واحد، والاتنين في manifest، وRESERVED_ROUNDING بيتحسب على الاتنين. وملاحظة تسجيل على تعارض مفردات الستة قيم مع التسعة في الملفين.
- **السبب:** v24 كان بيفرض ورقة بقسم واحد، والمصدر فيه ١٠ أوراق مركبة، فالقاعدة كانت بتحذف صفحات. الملفين موجودين ومقفولين بهاشاتهم، فمفيش داعي للاختيار.

**٥) باقي المواضع**
- **المكان:** §0 [ن٦] CANDIDATE_SELECTION، §5 [ن٧] CONTROL_ALPHABET_ORDER وCONTROL_SHIFT_RULE، §6 [ن٥] BINDING، §7 [ن٤] SMOOTHING_VALIDITY_CHECK، §7.1 CORPUS_MANZONI، §8 مفردات الأقسام.
- **النص الأصلي بالحرف:** زي ما هو في v24، مفيش تعديل عليه.
- **النص المضاف:** ملحق هـ، قايمة «مفتوح» بتسع بنود.
- **السبب:** كل واحد فيهم بيلزم بقرار واحد بين بديلين أو بيحذف بيانات، والتصحيح المطلوب إنه يتسجل مش إنه يتقرر.

---

## ملحق هـ، قايمة «مفتوح»

البنود دي مواضع في v24 بتلزم بقرار واحد أو بتحذف بيانات. الملف مسجّلهم ومش حاسمهم، وكل واحد بيقول مكانه وبيلزم إيه.

**هـ-١ (§7.1، CORPUS_MANZONI) المقدمة و«Storia della colonna infame» والطبعات البديلة.** v24 بيستبعد المقدمة والـ«Storia della colonna infame» من المدونة، والاتنين مش من الـ38 فصل، فمفيش نسخة فيهم. كمان «طبعة 1840–1842 (الكارانتانا)» مدى سنتين، والنسخة المقفولة هي سكان 1840 (Guglielmini e Redaelli، 58,740,976 بايت على كومونس، وبند الإنترنت أرشيف IPromessiSposi…)، وفيه ٣ سكانات تانية لنفس الطبعة على الإنترنت أرشيف (india.history.resource.100536، bub_gb_90vjmNfAnnwC، ipromessisposis22manzgoog). أي سكان يتعتمد، وهل المقدمة والـStoria تتولّد كنسخة زيادة، مش متقرر.

**هـ-٢ (§8، SECTION_MAP_FILE) مفردات الأقسام.** v24 بيعدد ٦ قيم (`herbal, astro, balneo, pharma, recipes, text_only`)، والملفين في المستودع بيستخدموا تسميات المصدر التسعة (`herbal, astronomical, cosmological, zodiac, biological, pharmaceutical, recipes, text-only, unclassified`). `zodiac` (١٢ صفحة) و`unclassified` (صفحة واحدة، f116v) مش في الستة، و`astro` بيجمع astronomical وcosmological. التوحيد بين الستة والتسعة مش متقرر.

**هـ-٣ (§8، SECTION_DEFINITION) حدود الأقسام.** «حدود القسم = أول ورقة وآخر ورقة» بتفترض حدود متصلة، و١٠ أوراق مركبة بتقع في أكتر من قسم. التصحيح ٤ شال إلزام «قسم واحد لكل ورقة»، لكن إزاي تتحدد حدود القسم على الأوراق المركبة مش متقرر.

**هـ-٤ (§6، [ن٥] BINDING) منهج الخلط.** v24 بيخلي SCRAMBLE_ALGO حاكم وSCRAMBLED_METHOD وصفي فقط، يعني قرار واحد بين منهجين. v24 نفسه سجّله في ب-٩، وفضل مفتوح.

**هـ-٥ (§0، [ن٦] CANDIDATE_SELECTION) كسر التعادل.** الترتيب «أقل طول دورة، ثم أقل بذرة» ترتيب واحد مفروض، والترتيبات التانية مش بتتسجل. مفتوح.

**هـ-٦ (§5، [ن٧]) ترتيب الضابط المشفّر.** CONTROL_ALPHABET_ORDER بيثبّت ترتيب الـ31 وحدة، ومنه مين من الحرفين المكررين (a_A وa_B …) يجي الأول، وCONTROL_SHIFT_RULE بياخد فهرس الأصل للمكرر. ده قرار واحد، والبدائل مش متسجلة. مفتوح.

**هـ-٧ (§7، [ن٤] SMOOTHING_VALIDITY_CHECK) قيمة δ.** δ = 0.1 مثبتة، والفحص على 0.01 و1.0 بس. قيم تانية مش بتتسجل. مفتوح.

**هـ-٨ (§7.1، [تصحيح ١]) تشغيل نسخة ويكي مصدر.** ويكي مصدر بقت مسجّلة نسخة مقارنة، لكن هل بتتشغّل في نفس التشغيل كمسار مقارنة جنب بتروكي، ولا بتفضل مسجّلة للرجوع بس، مش متقرر.

**هـ-٩ (§13، [ن١٠-ج]) A7 لـMuse.** منقول من v24 ب-٨: sample_check_10.csv اختياري، وInstinct v2 §6 VERIFY_3 مش بيتحقق من Muse. لو عايزة A7 لـMuse، محتاج تعديل Instinct v2. مفتوح زي ما هو.

---

**الخلاصة:** الملف = v24 بالحرف زائد خمس تصحيحات بتفتح البحث (طبعة مسمّاة، أربع حالات للحروف، نسختين للحواشي، تمثيلين للأقسام، وتسع نقاط مفتوحة مسجّلة). مفيش حرف من نص الورقة اتغير، ومفيش بيانات اتشالت، ومفيش تشغيل اتعمل.
