# بروتوكول مقفول: اختبار قايمة الأشكال على ٢٠ سطر جديد

نسخة ٣٫١٣ · ٢٨ ديسمبر ٢٠٢٦ · المالك: instinct · الحالة: **مقفول قبل أي تشغيل** · مفيش تشغيل ومفيش قياس في الملف ده

## ٠) الخلاصة

- الجدول الحالي مبني على ٥٠ سطر من ٧ صفحات (`ideas/2026-12-26/shape-table-from-images/manual.csv`، هاشه في §٥): ٢١٣٢ حرف، كلهم جوّه ١١ اسم، صفر شكل جديد.
- الاختبار ده بياخد ٢٠ سطر من ٤ صفحات من قسم النباتي، **ما دخلتش** الخمسين، والاختيار بيتولد من بذرة معلنة، مش باختيار بشري.
- الحكم مكتوب هنا قبل أي قراءة (§٢). الأرقام اللي في الملف ده كلها إحداثيات وقوايم وهاشات. مفيش رقم واحد عن الكتاب مقاس في الملف ده.
- مفيش تعديل على أي ملف موجود في المستودع. كل الملفات الجديدة بتتكتب في مجلد واحد جديد.
- **«مش مغطى» اسمه `NC`**: العلامة اللي المفتاح البصري مالهوش cue ينطبق عليها بتتسجل صف باسم `NC` وبتفضل في العد. `n_out` = `NC` + `N<رقم>`، والحكم بيتحسب من `N<رقم>` بس، والتغطية `n_covered / n` بتتنشر مع كل حكم.
- **مرجع التشغيل هو `manual.csv`.** فيه تعارض وصفي مع `MANUAL-50-lines.md` في صف `d`، وعمود `conf` في المرجع مش داخل في أي حساب، فالتعارض مالوش أثر على أي حكم (§٢.١١).
- **V2 بيتحسب على نفس الدعم في الطرفين**: الأسماء السبعة اللي المفتاح البصري بيغطيها (c · 9 · o · 8 · 4 · H · 2). `a` و`w` و`u` و`d` بيتشالوا من طرف المرجع كمان، والطرفين بيتعاد تطبيعهم على نفس الدعم (§٢.٣). السكربت جاهز ومقفول، ومفيش بذرة ومفيش عينة لحد دلوقتي.

## ١) العينة: قوايم مقفولة واختيار آلي من بذرة

### ١.١ معايير الأهلية (مقفولة قبل أي تشغيل)

- **المصدر**: `images/canonical/MANIFEST-herbal-129.csv` في المستودع على الكوميت `4822ca2f236625c1e145cf3728b4054b63f59ae7`.
- **الصفحة المؤهلة** = ورقة واحدة بصورة واحدة في المانيفست، **مش** من السبع صفحات بتاعة الخمسين (`manual.csv`)، و**مش** جزء من مطوية: أي ورقة باسم فيه رقم جزء (زي f90r1 أو f95v2) مستبعدة، وكذلك f89v لأنه جزء، وأي صف في المانيفست مكتوب فيه foldout.
- **النتيجة**: ١١٤ صفحة مؤهلة، و٥٧٠ سطر مؤهل (٥ لكل صفحة).
- **السطر المؤهل** = السطر رقم k (من ٠ ل ٤) من بلوك النص العلوي في الصفحة، من فوق لتحت. مفيش اختيار لسطر معين: أول خمس سطور في البلوك العلوي هي القايمة.
- **الصفحات اللي دخلت تحليلات تانية** (أعداد الكلمات من التفريغ EVA، إحصاء سطوع الحبر لكل صفحة، كلمات أول سطر) **مش مستبعدة**، لأنها ما قاستش أشكال من الصور: واحدة من التفريغ، وواحدة سطوع الصفحة كلها. لو استبعدناها ما يفضلش غير ١٧ صفحة، وملف أوائل السطور بيغطي ١٢٩ صفحة كلها.
- **حارس صريح**: `guard()` بيرفض بأي قايمة (صفحات أو سطور) أو عينة فيها صفحة من المستبعدين، وبيرجع بخطأ وخروج ٤ قبل أي سحب. بيتنادى في `--check` وفي وقت الاختيار.
- **المستبعد من باب «محروق»**: السبع صفحات اللي اتقرت حروفها في الخمسين، **وكمان الأربع صفحات اللي اتفتحت في عينة v2** (f13r · f20r · f43r · f50r): الحدود اتقاست والشرايط اتولدت لهم قبل ما قاعدة الاختيار دي تتكتب، فاتستبعدوا بالاسم صريحًا في `EXCLUDE_OPENED` ومش ممكن يتسحبوا تاني.

| الملف | صفوف | بايت | sha256 |
|---|---:|---:|---|
| `eligible-pages.csv` | ١١٤ + عنوان | 2,746 | `26532ad16cb7bd1327c53dfcd85f901a7d5edd438c2502361348bb01ac306497` |
| `eligible-lines.csv` | ٥٧٠ + عنوان | 4,491 | `03c80b08d0ac6d22e485405e2f3e3eda3405a57569fb2b05efd92ddebc1c9f0b` |

القايمتين بيتولّدوا بالسكربت من المانيفست و`manual.csv` بأمر `--build-lists`، ومحتواهم الكامل في §٧.١ و§٧.٢. **مش بيتغيروا بعد كده.** أي تغيير فيهم = نسخة جديدة بهاش جديد.

### ١.٢ حدود السطر: بعين القارئ، بمراجعة بصرية

1. الصورة بالدقة الأصلية `full/full` من Yale IIIF (الرابط من `iiif_id` في `eligible-pages.csv`).
2. **الحدود بتتحدد بعين القارئ** على الصورة، مش بكاشف آلي: خمسة سطور لكل صفحة (٠ ل ٤ من فوق)، والحد بين كل سطرين في الفراغ اللي بينهم، وجسم كل سطر جوّه صندوقه. **الحد ما يقطعش قمة علامة طويلة ولا ساقها**: لو علامة طالعة من الباند، الباند يتوسّع لحد ما تحتويها كاملة.
3. `x0 = 200` ثابت في كل السطور. **`x1` = حد النص الفعلي على الصفحة**، بشرط `2350 ≤ x1 ≤ عرض الصورة − 20`. نص الصفحات النباتية واقع بين x ≈ ٣٠٠ و x ≈ ٢٢٦٠، وحد الصفحة الأسود بيبدأ عند x ≈ ٢٤٠٠ ل ٢٥٥٠، فـ`x1 = 2350` هو الأرضية اللي بتستبعد الحد وبتشيل السطر كامل؛ ولو النص عدّى ٢٣٥٠ على صفحة، `x1` بيزيد لحد آخر حبر نصي فيها، وما بيقطعش حرف.
4. `check_boxes.py` بيتحقق ميكانيكيًا بس: هيدر صحيح · ٥ صفوف لكل صفحة بارقام ٠–٤ · `0 ≤ ytop < ybot ≤ ارتفاع الصورة` · ارتفاع ٢٠–٢٠٠ · `x0=200` و`2350 ≤ x1 ≤ عرض الصورة − 20` · باندات مرتبة وغير متداخلة. أي واحدة تفشل: توقف وخروج ٢.
5. الهاش يتسجل **قبل** توليد أي شريط، والحدود تترسم على الصورة وتتشاف. **اللي يراجع بصريًا غير اللي حدد الحدود.**
6. **رفض الصندوق الفاسد**: أي صندوق مقلوب أو سالب، أو بارتفاع أقل من ٢٠ أو أكبر من ٢٠٠ بكسل، أو خارج حدود الصورة، بيوقف التشغيل بخروج ٢ قبل توليد أي شريط.
7. كاشف آلي للحدود اتكتب واتسجل مسبقًا (`prereg-bands-test.md`، هاش `6e98d47f…`) واتجرب على السبع صفحات المرجعية، ورفض (C1 وC2 وC3 فشلوا). **مش جزء من التشغيل، ومش مستخدم.**

### ١.٣ البذرة والاختيار

- **البذرة = sha256 على نص قرار نورا في الجروب** (رسالة seq1439 أو الرسالة اللي بترد عليها). النص بيتحفظ في `seed.txt` بايت-ببايت بترميز UTF-8، من غير أي تطبيع (NFC/NFD) ومن غير أي سطر زيادة، والبذرة = `sha256` على بايتات الملف زي ما هي. أي حد يقدر يتأكد بـ`sha256sum seed.txt`. الاختيار بيتولد من العدد الصحيح للهاش.
- **الاختيار**: `random.Random(seed).sample(eligible_pages, 4)` على القايمة المؤهلة مرتبة أبجديًا، وبعدين **كل الخمس سطور** بتاعة كل صفحة مختارة.
- **السكربت بيطبع** في كل تشغيل: البذرة (hex و int)، والقايمتين وأعدادهم، والصفحات المختارة، والعينة (٢٠ سطر)، والأعداد المتوقعة (٢٠ سطر وعدد الحروف المتوقع من وسيط الخمسين).
- **مفيش اختيار بشري** في أي خطوة: لا في الصفحات ولا في السطور.
- **اللي بيختار ما يقرأش**: اللي بيشغل سكربت الاختيار ما يبقاش هو اللي بيقرأ الشرايط. وأي حد شاف العينة قبل ما المفتاح يتقفل، مستبعد من بناء المفتاح ومن القراءة. المفتاح (الأحداشر) مقفول قبل العينة دي، ومحدش بناه بعد ما شاف العينة.

### ١.٤ ليه bands.csv ما اتستعملش

الملف بايظ بأربع طرق، وكلها بتمنع تحديد السطر منه:

- **f68v1**: ٨ صفوف بـ ytop و ybot فاضيين، يعني مفيش باند أصلًا.
- **f100r و f103r**: الباندات متسلسلة (2451، 2451، 2496، 2496) وجاية من `outN_*/units.csv` بتاع تشغيل تاني، مش من قراءة السطر.
- **f111r**: كل الباندات `centre±40`، نافذة ٨٠ بكسل ثابتة مش ارتفاع سطر، فبتقص فوق وتحت.
- **f17r السطر ٠**: ٢٩٨ بكسل لسطر واحد، بينما باقي سطور نفس الصفحة ٨٤ و ٩٧ و ٨٦.

عشان كده حدود الأسطر الجديدة بتتحسب من الصورة نفسها بالطريقة اللي في §١.٢، و`bands.csv` مش داخل في أي خطوة.

## ٢) المعيار

### ٢.١ الوحدة والقراءة

- **الوحدة = حرف**: شكل محدد بحدّين x0 و x1، زي `manual.csv` بالحرف. مفيش كلمات، مفيش مسافات، مفيش فواصل كلمات.
- **الأسماء**: الأحداشر (c · 9 · o · 8 · 4 · a · H · 2 · w · u · d). الحرف اللي الـcue بيطبقلو لكن فيه شك في العلامة نفسها (مش في الاسم) يتعلم `?` في آخر الاسم، والعمود `conf` يتحط `u`. لو الشك في الاسم نفسه، أو الـcue ما طابقش بوضوح، فالنتيجة `NC` مش اسم بـ`?`.
- **«مش مغطى» = `NC`**: علامة المفتاح البصري مالهاش cue ينطبق عليها (a · w · u · d · أي خانة `conf=u` · المطموس أو الملتحم أو المتداخل · أي شكل ما يطابقش cue واحد بوضوح). العلامة دي **بتتسجل صف كامل** باسم `NC`، والعمود `conf` بتاعها `u`. `NC` مش اسم شكل، ومش بديل عن `N<رقم>`: `N<رقم>` للحاجة اللي ليها شكل برّه الأحداشر وممكن تتوصف، و`NC` للحاجة اللي مفيش قاعدة بصرية تسمح بتسميتها في الجولة دي.
- **كل علامة ليها صف**: عدد الصفوف في كل سطر = عدد العلامات اللي القارئ شافها في السطر. مفيش علامة بدون صف، ومفيش صف من غير علامة. «مش مغطى» مش سبب لتخطي علامة ولا لحذفها من العد.
- **شكل برّه الأحداشر**: يتسمى `N1` و`N2` … ولازم يتسجل في `new-shapes.csv` (اسم، صفحة، سطر، ترتيب، x0، x1، وصف). لو ظهر في `letters.csv` وما اتسجلش، البوابة بتفشل ومفيش حكم.
- **قارئين مستقلين**: كل واحد يقرأ الشريط بمقاس ٢٫٢×، حرف حرف، من أول السطر لآخره، ويسجل فورًا: القارئ A في `letters.csv` والقارئ B في `letters-b.csv`. الترقيم `idx` من الشمال، زي `manual.csv` بالظبط. الاتنين يقرأوا نفس الشرايط، وكل واحد ما يشوفش ملف التاني قبل ما يخلص.
- **الأساس**: V1 وV2 بيتحسبوا من ملف القارئ A. مقارنة القارئين (§٢.١٠) بتتقال معاهم وما بتغيّرش حكمهم.
- **الشريط**: بيتولد بالسكربت في §٧.٤ بنفس قصّ ومقاس `regen_strips.py`. الشريط بارتفاع سطر كامل، فممكن يبان في طرفه العلوي أو السفلي طرف السطر اللي قبله أو بعده. السطر المطلوب هو اللي جسمه في وسط الشريط، والطرفين بيتقروا كخلفية مش كحروف.
- **قبل القراءة**: تتفتح شرايط العشرين سطر كلها وتتشاف مرة واحدة، عشان القارئ ياخد الأسماء البصرية من غير ما يبنيها وهو بيعد.

### ٢.٢ الحكم المسبق V1: التغطية

- `n` = عدد العلامات كلها في العشرين سطر (كل صف في `letters.csv`، بما فيهم `NC`).
- `n_nc` = عدد العلامات المسجلة `NC`. `n_new` = عدد العلامات باسم `N<رقم>`. `n_out = n_nc + n_new` (كل اللي اسمه برّه الأحداشر). `n_covered = n - n_nc`.

**`NC` بتدخل `n_out` بالتعريف، والحكم بيتحسب من `n_new` لوحده.** لو `NC` حرّك الحكم، أي علامة غير مغطاة كانت هتطلع «فيه شكل جديد»، وده غلط: `NC` معناها إن القاعدة ما اتطبقتش، مش إن فيه شكل جديد اتشاف. فالحكم بيتقال دايمًا ومعاه `n_nc` ونسبتها من `n` ومجالها (§٢.٨).

- **n_new = 0** → الحكم: **«مفيش شكل جديد في العينة»**، ومكتوب معاه بالحرف إنه حكم على المتغطي بس: `n_covered` من `n`، و`n_nc` مسجلة ومعدودة وغير محكومة. ومعاه أرضية الكشف `p95 = 1 - 0.05^(1/n_covered)`. أي شكل نسبته في الكتاب ≥ p95 كان لازم يظهر مرة واحدة على الأقل بين المتغطي باحتمال ٩٥٪. يعني الغياب بيثبت غياب الأشكال فوق p95، مش فوق أي نسبة.
- **n_new ≥ 1** → الحكم: **«فيه شكل جديد»**. يتعدّد، وتتسجل أول ٣ مواضع بكروب وإحداثيات، ويتكتب الشكل الجديد كاسم في الجدول. الشكل اللي ما اتكررش في سطرين مختلفين يتسجل «one-off» وميتسماش، ومش بيتشال من العد. مفيش دمج شكل جديد في اسم قديم، ومفيش إعادة تسمية لأي من الأحداشر في التشغيل ده.

**التغطية بتتنشر كرقم مع كل حكم**: `n_covered / n`، ومعاها نسبة `NC` ومجال Wilson بتاعها. حكم V1 ما يتقالش من غيرهم.

V1 مالهاش عتبة نسبة. أي n_new أكبر من صفر معناه إن الادعاء «صفر شكل جديد» مش صحيح للعينة دي، والحكم بيتقال كده بالحرف.

### ٢.٣ الحكم المسبق V2: التوزيع

- **الإحصائية**: TVD (total variation distance) بين توزيع الحروف الجديدة على الأسماء وبين توزيع الخمسين. TVD = 0.5 × مجموع فروق النسب، من ٠ (متطابقين) لـ١.
- **أساس الحساب — نفس الدعم في الطرفين**: TVD بيتحسب على الأسماء السبعة اللي المفتاح البصري v4 بيغطيها: `c` · `9` · `o` · `8` · `4` · `H` · `2`. `a` و`w` و`u` و`d` برّه تغطية المفتاح، فالقارئ ما يقدرش يطلعهم (بيتسجلوا `NC`)، ولو سبناهم في طرف المرجع كانت المقارنة بتبقى بين توزيع وتوزيع تاني ما يقدرش ينتجه: فرق مضمون بمقدار نصيبهم (٩٫٩٪ في المرجع = ٤٫٩٥ نقطة TVD على الأقل، قبل أي قياس).
  - **اللي بيتشال من طرف المرجع**: `a` · `w` · `u` · `d` بالاسم، وعددهم بيتطبع (١٨٠ · ٢٩ · ١ · ١).
  - **اللي بيتشال من طرف العينة**: `NC` (مش اسم) و`N<رقم>` (مالهوش نظير في المرجع)، وعددهم بيتطبع.
  - **الطرفين بيتعاد تطبيعهم** على السبعة: كل نصيب بيتقسم على مجموع السبعة في طرفه، مش على `n` ولا على ٢١٣٢.
  - لو مفيش ولا علامة على السبعة في العينة → بوابة تفشل ومفيش V2.
- **النل A (على مستوى السطر)**: ١٠٠٠٠ سحب، كل سحب ياخد ٢٠ سطر عشوائي (بإرجاع) من الخمسين، يجمع حروفهم، ويحسب TVD ضد توزيع الخمسين الكامل.
- **النل B (على مستوى الصفحة)**: ١٠٠٠٠ سحب، كل سحب ياخد ٤ صفحات عشوائية (بإرجاع) من السبع، وبعدين ٥ سطور من كل صفحة، ويحسب TVD. ده بيحافظ على تباين الصفحة اللي النل A بيمسحه.
- **القرار**:
  - TVD المقاس ≤ ٩٧٫٥٪ في **الاتنين** → **«متوافق»**: الفرق اللي في التوزيع جوّه اللي تباين السطر والصفحة بيعمله.
  - TVD المقاس > ٩٧٫٥٪ في **الاتنين** → **«مختلف»**: الفرق أكبر من تباين العينة. ويتقال أعلى ٣ أسماء مساهمة في الفرق.
  - غير كده → **«بين النلّين»**: مفيش حكم. بيتقال الرقمين والترتيبين وبس.
- **حدود الحكم**: حكم V2 بيتقال دايمًا مع أساسه: الأسماء السبعة، وعدد اللي اتشال من كل طرف. «متوافق» معناها إن توزيع العينة على السبعة جوّه تباين السطر والصفحة، مش إن العينة كلها زي الخمسين. ولو `n_new` أكبر من صفر، V2 بتتحسب برضه على السبعة بس، والحكم بيتقال مع `n_new`.
- **البذرة**: 20261227. عدد السحبات: 10000. الاتنين مثبتين في السكربت، مش في سطر أوامر.

V2 بتقيس التشابه مع الخمسين، مش مع أي لغة تانية. مفيش مقارنة خارج الكتاب في التشغيل ده.

### ٢.٤ بوابة السلامة (بتشتغل قبل أي رقم)

- **G1**: مجموعة (صفحة، سطر) في `letters.csv` هي نفسها اللي في `boxes.csv` بالظبط.
- **G2**: كل صفحة في العينة فيها ٥ سطور مرقمين ٠ ل ٤.
- **G3**: `idx` متصل من ٠ في كل سطر.
- **G4**: `x0 < x1`، وكل حرف جوّه حدود صندوقه في `boxes.csv` ±٤٠: `x0 ≥ x0(الصندوق) − 40` و`x1 ≤ x1(الصندوق) + 40`. الحد الأعلى مش رقم ثابت — بيتبع `x1` بتاع الصفحة، فصفحة نصها بيعدّي ٢٣٥٠ حدودها بتتوسّع معاها.
- **G5**: كل اسم إما من الأحداشر، أو `NC`، أو `N<رقم>` ومسجل في `new-shapes.csv`. `NC` استثناء صريح: مش شكل ومش محتاج تسجيل.
- **G5ب**: كل صف `NC` لازم `conf=u`، والاسم يكون `NC` بالظبط من غير أي لاحقة (`NC?` مرفوض). `NC` معناها إن الاسم ما اتحددش، فما ينفعش تتحمل ثقة.
- **G6**: `manual.csv` فيه ٢١٣٢ صف و٥٠ سطر و٧ صفحات، وأسماءه هي الأحداشر بالظبط.
- **G7**: مجموعة (صفحة، سطر) في `letters-b.csv` هي نفسها اللي في `boxes.csv` بالظبط.
- **G8**: كل (صفحة، سطر) في `boxes.csv` لازم يكون ليه صف واحد على الأقل في `letters.csv` وفي `letters-b.csv`. سطر فاضي = علامات اتخطّت.
- **G9**: `n_covered > 0`. لو كل العلامات `NC`، مفيش حاجة تتحكم عليها، والتشغيل بيتوقف.

أي واحدة تفشل: **يتوقف التشغيل، مفيش حكم، ويتقال إيه اللي فشل**. مفيش تصليح للملف بعد ما يبدأ التحليل.

### ٢.٥ الملفات اللي بتتكتب

- `seed.txt`: نص قرار نورا زي ما هو، بايت-ببايت.
- `seed-source.txt`: seq والقناة والكاتب وعدد البايتات وهاش البذرة، مخرج `seed_pin.py`.
- `sample.csv`: الصفحات والسطور المختارة (`page,line`)، مخرج سكربت الاختيار.
- `boxes.csv`: `page,line,ytop,ybot,x0,x1`، الحدود المقاسة بقاعدة §١.٢.
- `letters.csv`: `page,line,idx,label,x0,x1,conf`، نفس شكل `manual.csv`، الإحداثيات بالبكسل على الصورة الأصلية. `label` من الأحداشر أو `NC` أو `N<رقم>`، وكل علامة ليها صف.
- `letters-b.csv`: نفس شكل `letters.csv`، للقارئ B.
- `strips-manifest.csv`: مخرج سكربت الشرايط، سطر لكل شريط: الصفحة، السطر، ملف الصورة المصدر وهاشه، الحدود، وملف الشريط وهاشه.
- `new-shapes.csv`: `name,page,line,idx,x0,x1,description`. لو مفيش شكل جديد، الملف بيتكتب بالعنوان بس.
- `results.json`: مخرج السكربت، فيه البوابة والأرقام والحكمين.

### ٢.٦ أقل عينة للادعاء

- أي ادعاء «مفيش شكل جديد فوق نسبة p» لازم `p ≥ 3/n_covered`، و`n_covered` هو عدد العلامات المتغطية (اللي اسمها من الأحداشر أو `N<رقم>`). العلامات `NC` ما اتحكمتش، فما بتنفعش في مقام ادعاء عن الغياب: لو حسبناها في المقام، الادعاء بيطلع أضيق من اللي البيانات بتسمح بيه. العلاقة من قاعدة الثلاثة: لو مفيش ولا حالة في `n_covered`، فالحد الأعلى ٩٥٪ للنسبة هو `3/n_covered`، فأي ادعاء أضيق من كده (أصغر) مش مسموح.
- الادعاء يتكتب بالنسبة اللي `n_covered` بتسمح بيها فعلًا، مش بالنسبة اللي عايزينها. لو `n_covered` = ٩٠٠، أضيق ادعاء مسموح هو ٠٫٣٣٪، وادعاء ٠٫١٪ مش مسموح. ولو `n_covered` أقل من ٩٠٠، مفيش ادعاء عند ٠٫٣٣٪.
- العلاقة على أمثلة: `n_covered` = ٣٠٠ → ١٪ · ٦٠٠ → ٠٫٥٪ · ٩٠٠ → ٠٫٣٣٪ · ٢١٤٣ → ٠٫١٤٪.
- السكربت بيطبع أضيق نسبة يسمح بيها `n_covered` في `claim_max_pct`، وأي ادعاء أضيق من كده في التقرير يعتبر غلط.

### ٢.٧ الشكل ياخد اسم

- الشكل الجديد ياخد اسم في الجدول لو ظهر في سطرين مختلفين على الأقل. مرتين في نفس السطر مش كفاية.
- أقل من كده: يتسجل «one-off» بعدده ونسبته، ويفضل في العد، وميتشالش وميتقالش عليه «مش شكل».
- البند ده بيحل محل جزء التسمية في §٢.٢ (جملة إن اللي ظهر مرة واحدة يتسجل one-off). باقي §٢.٢ زي ما هو.
- السكربت بيحسب لكل اسم جديد عدده وسطوره وحالته (`named` أو `one-off`) ويطبعهم.
- `NC` مش شكل، فما بيدخلش في البند ده أصلًا: ما بيتسمى، وما بيتسجلش one-off، وما بيتحسبش في `per_label`. عدده ونسبته بيتنشروا في بند التغطية بتاع §٢.٢.

### ٢.٨ مجال الثقة لأي نسبة شكل

- أي نسبة لشكل في التقرير لازم معاها مجال ثقة ٩٥٪ (Wilson).
- لو العدد صغير، المجال بيتكتب واسع زي ما هو، من غير قصّ ومن غير تحسين. مثال: ٣ ظهور في ٩٠٠ حرف مجالهم ٠٫١١٪ ل ٠٫٩٨٪، والاتنين بيتقالوا مع بعض، مش الرقم ٠٫٣٣٪ لوحده.
- السكربت بيطبع المجال لكل اسم في `per_label`.

### ٢.٩ حدود الشكل اللي مش قابلة للتثبيت

- لو حدود شكل مش قابلة للتثبيت بشكل متسق (الحدين x0 و x1 مش بيثبتوا على نفس الموضع، أو الشكل ملتحم بجاره)، بيتسجل `NC` بإحداثياته أحسن تقدير، ويفضل في العد. السبب: cue ما ينفعش يتطبق من غير حدود، فالحالة دي غير مغطاة مش one-off. «one-off» بتفضل للحالة اللي الشكل فيها موصوف ومحدد وظهر مرة واحدة بس.
- مش بيتحذف، ومش بيتمسح من العد، ومش بيتقال عليه «مش شكل»: «مش مغطى» معناها إن القاعدة ما اتطبقتش، مش إن العلامة مش موجودة.
- ده مش فشل بوابة: `NC` استثناء صريح في G5 وما بتحتاجش تسجيل في `new-shapes.csv`.

### ٢.١٠ مقارنة القارئين

- **الغرض**: تشوف الفرق بين قراءتين مستقلتين لنفس الشرايط: نفس الشكل، نفس الموضع، وفرق الحدود وعدد الحروف.
- **الربط**: في كل سطر، كل حرف في A بيتربط بحرف واحد في B بمركز x (منتصف x0 وx1)، بشرط إن المسافة ≤ ٠٫٦ × وسيط عرض الحرف في A.
- **الربط أمثل مش جشِع**: أكبر عدد أزواج الأول، وبعدها أصغر مجموع فروق، ببرمجة ديناميكية على السطرين مرتبين بالمركز (في بعد واحد الترتيب الأمثل ما بيتقاطعش، فالـDP بيدي الأمثل بالظبط). الجشِع بيغلط: عند tolerance ١٢ بكسل وA = [90,110] و[102,122] وB = [78,98] و[90,110]، الجشِع بيدّي زوج واحد والأمثل بيدّي ٢. الحرف اللي ما لقاش ربط بيتحسب غير مربوط.
- **اللي بيتقال**: عدد حروف A وB، وعدد أزواج الربط، وعدد غير المربوط في كل جهة، ونسبة اتفاق الاسم على الأزواج المربوطة، ووسيط وp90 وأقصى |Δx0| و|Δx1| بالبكسل، وعدد الأزواج اللي فرقها ≤ ١٠ بكسل.
- **اللي بيتطبع، وبس**: عدد حروف A وB، عدد أزواج الربط، غير المربوط في كل جهة، اتفاق الأسماء على الأزواج، وسيط وp90 وأقصى |Δx0| و|Δx1|، وعدد الأزواج اللي فرقها ≤ ١٠ بكسل، **وكمان سطر لكل سطر** (nA · nB · الأزواج · غير المربوط في كل جهة · الاتفاق).
- **مفيش أرقام مرجعية ومفيش مقارنة بمرجع**: الخمسين فيه قارئ واحد، فمفيش اتفاق قارئين مرجعي يتقاس عليه أصلًا. فمفيش w مرجعي ولا نسب مرجعية في البروتوكول ولا في السكربت.
- **مفيش حكم ومفيش إيقاف**: مفيش pass/fail، ومفيش `READERS_CONSISTENT`، والمقارنة ما بتوقفش V1 ولا V2 وما بتغيّرهمش.
- أي حدّ قبول لو اتطلب بعدين، لازم يتقفل قبل جولة جديدة مستقلة، ومش على نفس البيانات دي.
- المقارنة ما بتغيّرش V1 ولا V2. لو القارئين اختلفوا في حرف، الحرف بيفضل في عدّ A زي ما هو، والاختلاف بيتقال في المقارنة. واتفاق الاتنين على `NC` بيتحسب اتفاق تسمية زي أي اسم تاني، بس ما بيتقريش كاتفاق على الشكل: الاتنين ممكن يقولو `NC` لسببين مختلفين.

### ٢.١١ تعارض وصفي في مرجع الخمسين

`manual.csv` سطر ٤٨٣ بيسجل `d` بـ`conf=c`، و`MANUAL-50-lines.md` سطر ١٠١ بيقول إن `u` و`d` غير مؤكدين. عمود `conf` في المرجع مش داخل في أي حساب في السكربت، فالتعارض وصفي ومالوش أثر على V1 ولا V2 ولا على NC.

- **المرجع العملي هو `manual.csv`**: هو اللي كل السكربتات بتقراه، وهو المقفول بالهاش في §٥. الـ`.md` وصف مش مدخل، ومفيش سكربت بيقراه.
- صف `u` في `manual.csv` سطر ٢٠٣ بـ`conf=u` زي ما الوصف بيقول. الخلاف في صف `d` بس.
- عدد صفوف `conf=u` في الملف ٨٣، ولو الوصف كان صح كان ٨٤. الفرق صف واحد، ومش بيغيّر أي رقم في V1 ولا V2.
- `u` و`d` برّه تغطية المفتاح البصري لسبب تاني (ظهور واحد لكل واحد)، ففي العينة الجديدة الاتنين بيتسجلوا `NC` مهما كان `conf` بتاعهم في المرجع.
- تصحيح الوصف نفسه (سطر ١٠١) تعديل على المستودع، ومش جزء من التسليم ده.

## ٣) أمر التشغيل بالحرف

```bash
# ٠) المستودع على الكوميت المقفول
git clone https://github.com/NoraaMahdy/voynich-research.git repo
cd repo && git checkout 4822ca2f236625c1e145cf3728b4054b63f59ae7 && cd ..
M=repo/ideas/2026-12-26/shape-table-from-images/manual.csv
F=repo/images/canonical/MANIFEST-herbal-129.csv

# ١) التحقق من القوايم المقفولة (مفيش سحب ولا بذرة)
python3 heldout_select.py --manual $M --manifest $F --check
# لازم يطبع ١١٤ صفحة و٥٧٠ سطر والهاشين اللي في §١.١

# ٢) تثبيت البذرة: نص قرار نورا بايت-ببايت، مع التحقق من seq والقناة والكاتب
python3 seed_pin.py --message-file msg.txt --seq <رقم seq> --channel Pachat --author Nora
#    بيكتب seed.txt وseed-source.txt ويطبع الهاش، ومبيسحبش عينة. بيرفض لو seed.txt موجود.

# ٢ب) الاختيار
python3 heldout_select.py --manual $M --manifest $F --seed-file seed.txt --out sample.csv
# يطبع: البذرة (hex و int)، الصفحات المختارة، العينة، الأعداد المتوقعة

# ٣) الصور للسطور المختارة بس (iiif_id من eligible-pages.csv)
mkdir -p img && cd img
for p in <الصفحات المختارة>; do curl -sS -o $p.jpg "https://collections.library.yale.edu/iiif/2/<iiif_id>/full/full/0/default.jpg"; done
sha256sum *.jpg     # يتسجل في تقرير التشغيل
cd ..

# ٤) الحدود بعين القارئ (x0=200، و2350 ≤ x1 ≤ عرض الصورة − 20)، وبعدها التحقق الميكانيكي والمراجعة البصرية والهاش
python3 check_boxes.py boxes.csv --imgdir img --pages <الصفحات المختارة>

# ٥) الشرايط: اسم كل صفحة مربوط بصورتها، ورفض الكتابة فوق أي ملف موجود
python3 heldout_strips.py boxes.csv img strips

# ٦) القراءة: قارئين مستقلين على نفس الشرايط
#    letters.csv (القارئ A، وهو الأساس في V1 وV2) و letters-b.csv (القارئ B)
#    وnew-shapes.csv لو ظهر شكل جديد. كل علامة ليها صف: `NC` للعلامة اللي المفتاح مالهوش cue ينطبق عليها، والاسم من الأحداشر لو الـcue طابق.

# ٧) التحليل
python3 heldout_stats.py letters.csv $M new-shapes.csv boxes.csv letters-b.csv

# ٨) تحقق إعادة التشغيل: السلسلة كلها مرتين على داتا صناعية ومقارنة بايت-ببايت
python3 run_chain.py --workdir /tmp/chain
```

**إصدارات**: Python 3.10.12 · Pillow 12.3.0 · numpy 2.2.6 · Linux x86_64. سكربت الشرايط محتاج PIL، وسكربت الاختيار محتاج مكتبة بايثون القياسية بس، وسكربت التحليل محتاج المكتبة القياسية بس.

**وقف إلزامي**: أي هاش مختلف، أو أي بوابة فاشلة، أو أي حرف برّه النطاق، أو صفحة ما طلعتش ٥ سطور بحدود سليمة، معناه وقف وتقرير. مفيش استبدال ومفيش تشغيل «بعد تصليح سريع».

## ٤) إيه اللي مش هيتعمل

- مفيش تفريغ لاتيني، ولا EVA، ولا تقسيم كلمات، ولا أي مصدر حروف غير الصورة.
- مفيش كلام عن الحبر، ولا ضربة القلم، ولا اليد، ولا اتجاه القراءة، ولا القسم، ولا الناسخ. الاختبار بيعدّ أشكال بس.
- مفيش مقارنة بلغة تانية ولا مع نص تاني. ومفيش نسبة من غير ما يتقال أساسها (المقام والنل) في نفس السطر.
- مفيش تعديل على أي ملف موجود في المستودع. الملفات الجديدة كلها في مجلد واحد جديد.
- مفيش إعادة تعريف للأحداشر، ولا دمج، ولا حذف، ولا «تصحيح» لاسم في النص.
- مفيش استعمال لـ`bands.csv` ولا لنسخة ٢٠٠٠ بكسل.
- مفيش رقم عن الكتاب يتقال من التشغيل ده قبل ما يعدّي البوابة ويتكتب في `results.json`.
- مفيش اختيار بشري لصفحة أو سطر، ومفيش استبدال لصفحة فشلت.

## ٥) الهاشات والإصدارات

| الملف | بايت | sha256 |
|---|---:|---|
| `images/canonical/MANIFEST-herbal-129.csv` (المستودع) | 26,244 | `b914f7d6ba7c8c3466990e313988676c55986ab20349bc0ab76161395269be6b` |
| `ideas/2026-12-26/shape-table-from-images/manual.csv` (المستودع) | 52,739 | `6afb4ef1e83886fe6467ee7a5a09ba3a6818b5fa317cc51ec24157e362f0088b` |
| `eligible-pages.csv` | 2,746 | `26532ad16cb7bd1327c53dfcd85f901a7d5edd438c2502361348bb01ac306497` |
| `eligible-lines.csv` | 4,491 | `03c80b08d0ac6d22e485405e2f3e3eda3405a57569fb2b05efd92ddebc1c9f0b` |
| `heldout_select.py` | 5,377 | `8ad3497f80f96c77509061de613c762a54bb4ce37274b16316578d6b36e1e50f` |
| `heldout_strips.py` | 5,725 | `ca5e1d62e5ea801ac2e77b17654e0e103dbc99626f09b9ac3eec4e35f4698305` |
| `heldout_stats.py` | 17,743 | `9433d1e36148676b7e2666eff1ce180d998e6459cd7bf65a29a0ad6255671989` |
| `seed_pin.py` | 2,296 | `28e5c5871a573abffc61fa7e563367f0cbc4ffe291321b61617c12627d192b1d` |
| `run_chain.py` | 7,708 | `52d93f516cae78da16332a6051cf923f4848dfdf5cf6d748fe09528208b1f558` |
| `check_boxes.py` | 4,521 | `18725de1fad74a7ea9d64c948e1070624a021f6ce591b777714a178a8b8c91a3` |

- كوميت المستودع: `4822ca2f236625c1e145cf3728b4054b63f59ae7` (٢٦ ديسمبر ٢٠٢٦).
- صور الصفحات: هاش كل صورة full/full بيتسجل في تقرير التشغيل بعد التحميل، لأن الصفحات نفسها مش معروفة قبل البذرة.
- البذرة: بتتحسب من نص قرار نورا وقت التشغيل، وبتتنشر زي ما هي مع الهاش. بذرة V2 الداخلية للسحبات الإحصائية (مش الاختيار): `20261227`، وعدد السحبات `10000`.

## ٦) حدود المعيار

1. **قارئ واحد**. زي الخمسين. الاختبار ده مش تكرار مستقل، هو نفس العين بتمدد على صفحات جديدة. لو عايزين تكرار مستقل، لازم قارئ تاني يعدّ نفس العشرين سطر من غير ما يشوف `letters.csv`.
2. **نباتي بس**. الصفحات المؤهلة كلها من قسم النباتي، فالتغطية بتتوسع على النباتي. الصيدلي والفلكي والنص والبيولوجي ما اتلمسوش في الاختبار ده.
3. **أرضية الكشف**. بتتحسب من `n` بعد العد. لو `n` حوالي ٩٠٠، الأرضية حوالي ٠٫٣٣٪، وهي أوسع من ٠٫١٤٪ اللي الخمسين وصلوا لها. يعني الاختبار ده ما يأكدش حد الخمسين، بيأكد حد أوسع على صفحات جديدة.
4. **الأسطر مش مستقلة**. الكلمات بتتكرر جوّه الصفحة، فالنل B بيحسب تباين الصفحة والنل A تباين السطر، والقرار بيطلب الاتنين مع بعض.
5. **الأحداشر أسماء بصرية مش حروف**. الاختبار بيختبر قايمة الأسماء وتوزيعها، مش معنى الحروف ولا نظام الكتاب.
6. **طرف الشريط**. الشرايط بارتفاع سطر كامل، فطرفها بيشيل حتة من السطر اللي جنبه. القارئ بيقرأ السطر اللي في الوسط.
7. **القراءة اليدوية**. حدود الحرف مش حدود حبر، هي الحد اللي اتشاف. إعادة العدّ من نفس الشرايط بتدّي نفس العدد تقريبًا.
8. **التغطية سقف على كل حكم**. `NC` بتفضل في العد، بس V1 ما بيقدرش يقول حاجة عن العلامات دي، وV2 بيتحسب على الأسماء السبعة اللي المفتاح بيغطيها (الطرفين على نفس الدعم). لو نسبة `NC` كبيرة، الحكمين بيتقالوا مع النسبة، والادعاء بيتضيق بالمقام `n_covered` مش `n`.
9. **الصفحات مش مغطاة كلها**. العينة ٤ صفحات من ١١٤. أي نتيجة بتتكلم عن العينة، والادعاء على الكتاب كله محدود بـ p95 اللي n بتسمح بيه.

## ٧) الملاحق

### ٧.١ eligible-pages.csv

```csv
page,iiif_id,w2000,h2000
f10r,1006094,2000,2779
f10v,1006095,2000,2675
f11r,1006096,2000,2802
f11v,1006097,2000,2673
f13v,1006099,2000,2681
f14r,1006100,2000,2809
f14v,1006101,2000,2683
f15r,1006102,2000,2816
f15v,1006103,2000,2664
f16r,1006104,2000,2828
f16v,1006105,2000,2671
f17v,1006107,2000,2656
f18r,1006108,2000,2826
f18v,1006109,2000,2657
f19r,1006110,2000,2826
f19v,1006111,2000,2646
f1v,1006077,2000,2708
f20v,1006113,2000,2646
f21r,1006114,2000,2826
f21v,1006115,2000,2646
f22r,1006116,2000,2826
f22v,1006117,2000,2664
f23r,1006118,2000,2796
f23v,1006119,2000,2654
f24r,1006120,2000,2767
f24v,1006121,2000,2633
f25r,1006122,2000,2763
f25v,1006123,2000,2633
f26r,1006124,2000,2745
f26v,1006125,2000,2646
f27r,1006126,2000,2764
f27v,1006127,2000,2646
f28r,1006128,2000,2745
f28v,1006129,2000,2620
f29r,1006130,2000,2754
f29v,1006131,2000,2627
f2v,1006079,2000,2741
f30r,1006132,2000,2730
f30v,1006133,2000,2646
f31r,1006134,2000,2755
f31v,1006135,2000,2646
f32r,1006136,2000,2729
f32v,1006137,2000,2646
f33r,1006138,2000,2706
f33v,1006139,2000,2626
f34r,1006140,2000,2696
f34v,1006141,2000,2629
f35r,1006142,2000,2680
f35v,1006143,2000,2642
f36r,1006144,2000,2680
f36v,1006145,2000,2646
f37r,1006146,2000,2680
f37v,1006147,2000,2616
f38r,1006148,2000,2680
f38v,1006149,2000,2616
f39r,1006150,2000,2680
f39v,1006151,2000,2616
f3r,1006080,2000,2802
f3v,1006081,2000,2749
f40r,1006152,2000,2674
f40v,1006153,2000,2616
f41r,1006154,2000,2636
f41v,1006155,2000,2616
f42r,1006156,2000,2633
f42v,1006157,2000,2616
f43v,1006159,2000,2616
f44r,1006160,2000,2664
f44v,1006161,2000,2616
f45r,1006162,2000,2626
f45v,1006163,2000,2599
f46r,1006164,2000,2596
f46v,1006165,2000,2566
f47r,1006166,2000,2630
f47v,1006167,2000,2571
f48r,1006168,2000,2602
f48v,1006169,2000,2555
f49r,1006170,2000,2652
f49v,1006171,2000,2568
f4r,1006082,2000,2789
f4v,1006083,2000,2743
f50v,1006173,2000,2562
f51r,1006174,2000,2655
f51v,1006175,2000,2575
f52r,1006176,2000,2659
f52v,1006177,2000,2568
f53r,1006178,2000,2654
f53v,1006179,2000,2564
f54r,1006180,2000,2662
f54v,1006181,2000,2514
f55r,1006182,2000,2677
f55v,1006183,2000,2530
f56r,1006184,2000,2654
f56v,1006185,2000,2530
f57r,1006186,2000,2645
f5r,1006084,2000,2825
f5v,1006085,2000,2752
f65r,1006190,2000,2654
f65v,1006191,2000,2504
f66v,1006193,2000,2515
f6r,1006086,2000,2800
f6v,1006087,2000,2758
f7r,1006088,2000,2802
f7v,1006089,2000,2706
f87r,1006232,2000,2721
f87v,1043429,2000,2556
f8r,1006090,2000,2796
f8v,1006091,2000,2721
f93r,1006238,2000,2765
f93v,1006239,2000,2605
f94r,1006240,2000,2752
f96r,1006244,2000,2775
f96v,1006245,2000,2587
f9r,1006092,2000,2777
f9v,1006093,2000,2701
```

### ٧.٢ eligible-lines.csv

الملف ٥٧٠ صف: (page, line) لكل صفحة مؤهلة × ٥ سطور. القاعدة في §١.١، والهاش في §١.١ و§٥. أول ٦ صفوف وآخر ٣:

```csv
page,line
f10r,0
f10r,1
f10r,2
f10r,3
f10r,4
...
f9v,2
f9v,3
f9v,4
```

### ٧.٣ heldout_select.py

```python
#!/usr/bin/env python3
"""heldout_select.py - mechanical, seeded sample selection for the held-out shape test.

Nothing here is chosen by hand. The eligible pages and the eligible lines are
built from stated rules, published as CSVs with their hashes, and frozen before
any run. The draw is generated from a seed that is the sha256 of Nora's own
decision text in the group (no seed is invented here).

usage:
  python3 heldout_select.py --manual M --manifest F --build-lists
  python3 heldout_select.py --manual M --manifest F --check
  python3 heldout_select.py --manual M --manifest F --seed-file SEED.txt --out boxes.csv
"""
import argparse, csv, hashlib, os, random, re, sys

N_PAGES = 4
N_LINES = 5
# Pages opened in the v2 sample (line bands measured, strips generated) before this
# selection rule existed. They are excluded by name so they can never be drawn again.
EXCLUDE_OPENED = ['f13r', 'f20r', 'f43r', 'f50r']
PART = re.compile(r'^f\d+[rv]\d+$')
LISTS = ('eligible-pages.csv', 'eligible-lines.csv')


def load_manifest(path):
    out = {}
    for r in csv.DictReader(open(path, newline='')):
        covers = (r.get('covers') or '').strip()
        if not covers or ';' in covers:
            continue
        if PART.match(covers) or covers == 'f89v':
            continue
        if 'foldout' in (r.get('note') or '').lower():
            continue
        out[covers] = dict(iiif_id=r['iiif_id'], width=r['width'], height=r['height'])
    return out


def burned(manual_path):
    return sorted({r['page'].strip() for r in csv.DictReader(open(manual_path, newline=''))})


def build(manual, manifest):
    man = load_manifest(manifest)
    el = sorted(set(man) - set(burned(manual)) - set(EXCLUDE_OPENED))
    pages = [[p, man[p]['iiif_id'], man[p]['width'], man[p]['height']] for p in el]
    lines = [[p, k] for p in el for k in range(N_LINES)]
    with open('eligible-pages.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'iiif_id', 'w2000', 'h2000']); w.writerows(pages)
    with open('eligible-lines.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line']); w.writerows(lines)
    return el, pages, lines


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def guard(pages, brn, what):
    """Refuse any list or sample that still carries an excluded page."""
    bad = sorted({p for p in pages} & (set(EXCLUDE_OPENED) | set(brn)))
    if bad:
        print('REFUSING: %s carries excluded page(s): %s' % (what, ' '.join(bad)))
        raise SystemExit(4)
    print('guard ok: %s clean (%d pages)' % (what, len(set(pages))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manual', required=True)
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--seed-file')
    ap.add_argument('--out', default='boxes.csv')
    ap.add_argument('--build-lists', action='store_true')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()

    if a.build_lists:
        el, pages, lines = build(a.manual, a.manifest)
        print('eligible pages %d   eligible lines %d' % (len(pages), len(lines)))
        for f in LISTS:
            print('%-22s %s  %s' % (f, sha(f), os.path.getsize(f)))
        return 0

    if not os.path.exists(LISTS[0]) or not os.path.exists(LISTS[1]):
        print('eligible lists missing; run --build-lists first')
        return 2
    el = [r['page'] for r in csv.DictReader(open(LISTS[0]))]
    lmap = {}
    for r in csv.DictReader(open(LISTS[1])):
        lmap.setdefault(r['page'], []).append(int(r['line']))
    brn = burned(a.manual)
    guard(el, brn, 'eligible-pages.csv')
    guard(list(lmap), brn, 'eligible-lines.csv')
    print('eligible pages %d   eligible lines %d' % (len(el), sum(len(v) for v in lmap.values())))
    print('eligible-pages.csv %s' % sha(LISTS[0]))
    print('eligible-lines.csv %s' % sha(LISTS[1]))
    if a.check:
        print('check only: no draw, no seed used')
        return 0
    if not a.seed_file or not os.path.exists(a.seed_file):
        print('refusing: no seed file. The seed is the sha256 of Nora\'s decision text.')
        return 3
    raw = open(a.seed_file, 'rb').read()
    if not raw.strip():
        print('refusing: seed file is empty')
        return 3
    seed_hex = hashlib.sha256(raw).hexdigest()
    seed_int = int(seed_hex, 16)
    rng = random.Random(seed_int)
    draw = sorted(rng.sample(el, N_PAGES))
    rows = [[p, k] for p in draw for k in sorted(lmap[p])]
    guard([p for p, _ in rows], brn, 'sample')
    with open(a.out, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line']); w.writerows(rows)
    ref = {}
    for r in csv.DictReader(open(a.manual)):
        ref[(r['page'], r['line'])] = ref.get((r['page'], r['line']), 0) + 1
    c = sorted(ref.values())
    print('SEED sha256(text) = %s' % seed_hex)
    print('SEED as int      = %d' % seed_int)
    print('draw (%d pages): %s' % (N_PAGES, ' '.join(draw)))
    print('sample (%d lines): %s' % (len(rows), ' '.join('%s_L%d' % (p, k) for p, k in rows)))
    print('expected letters: %d (median %d per line in the 50-line reference; per-line range %d-%d)'
          % (len(rows) * c[len(c) // 2], c[len(c) // 2], c[0], c[-1]))
    print('wrote %s  %s' % (a.out, sha(a.out)))
    return 0


if __name__ == '__main__':
    sys.exit(main())

```

### ٧.٤ heldout_strips.py

```python
#!/usr/bin/env python3
"""heldout_strips.py - ruler strips for the held-out lines, one image per page.

usage: python3 heldout_strips.py boxes.csv IMGDIR OUTDIR

boxes.csv columns: page,line,ytop,ybot,x0,x1
For every row the page name is bound to IMGDIR/<page>.jpg; a row whose page has no
image stops the run. Every output is OUTDIR/<page>_L<line>.png. An existing output
stops the run: nothing is ever overwritten. A manifest (strips-manifest.csv) records,
for each strip, the page, the line, the source file, the source sha256, the band and
the output sha256, and the run checks the output count and the binding afterwards.
"""
import csv, hashlib, os, sys
from PIL import Image, ImageDraw

SCALE = 2.2
TILE = 760
PAD = 6
MANIFEST = 'strips-manifest.csv'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def strip(im, x0, x1, ytop, ybot, out):
    W, H = im.size
    yt = max(0, ytop - PAD); yb = min(H, ybot + PAD)
    xa = max(0, x0 - 40); xb = min(W, x1 + 40)
    crop = im.crop((xa, yt, xb, yb))
    crop = crop.resize((int(crop.width * SCALE), int(crop.height * SCALE)), Image.LANCZOS)
    tiles = [crop.crop((i, 0, min(i + TILE, crop.width), crop.height)) for i in range(0, crop.width, TILE)]
    TW = max(t.width for t in tiles)
    out_im = Image.new('L', (TW, sum(t.height + 16 for t in tiles)), 255)
    d = ImageDraw.Draw(out_im); y = 0
    for i, t in enumerate(tiles):
        d.text((2, y + 2), 'x %d-%d' % (int(xa + i * TILE / SCALE), int(xa + min((i + 1) * TILE, crop.width) / SCALE)), fill=0)
        for px in range(0, t.width, 100):
            d.line([(px, y + 12), (px, y + 16)], fill=0)
            d.text((px + 1, y + 2), str(int(xa + (i * TILE + px) / SCALE)), fill=0)
        out_im.paste(t, (0, y + 16)); y += t.height + 16
    out_im.save(out)


def main():
    boxes, imgdir, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = list(csv.DictReader(open(boxes, newline='')))
    if not rows:
        print('REFUSING: boxes.csv is empty'); return 2
    pages = sorted({r['page'].strip() for r in rows})
    # every box must be inside its image and look like a line band
    bad_rows = []
    for r in rows:
        try:
            x0, x1, yt, yb = int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot'])
        except (TypeError, ValueError):
            bad_rows.append('%s_L%s: non-integer box' % (r['page'], r['line'])); continue
        if not (0 <= x0 < x1 and 0 <= yt < yb):
            bad_rows.append('%s_L%s: inverted or negative box' % (r['page'], r['line']))
            continue
        if not (20 <= yb - yt <= 200):
            bad_rows.append('%s_L%s: band height %d px outside 20-200' % (r['page'], r['line'], yb - yt))
    if bad_rows:
        print('REFUSING: bad box(es) in boxes.csv')
        [print(' -', b) for b in bad_rows]
        return 2

    imgs = {}
    for p in pages:
        path = os.path.join(imgdir, p + '.jpg')
        if not os.path.exists(path):
            print('REFUSING: no image for page %s at %s' % (p, path)); return 2
        imgs[p] = (path, sha(path))
    for r in rows:
        w, h = Image.open(imgs[r['page'].strip()][0]).size
        if int(r['x1']) > w or int(r['ybot']) > h:
            print('REFUSING: %s_L%s box exceeds image %dx%d' % (r['page'], r['line'], w, h)); return 2
    os.makedirs(outdir, exist_ok=True)
    outs = [os.path.join(outdir, '%s_L%s.png' % (r['page'].strip(), r['line'].strip())) for r in rows]
    if len(set(outs)) != len(outs):
        print('REFUSING: boxes.csv repeats a (page,line) pair'); return 2
    for o in outs:
        if os.path.exists(o):
            print('REFUSING: output exists, will not overwrite: %s' % o); return 2
    mpath = os.path.join(outdir, MANIFEST)
    if os.path.exists(mpath):
        print('REFUSING: manifest exists, will not overwrite: %s' % mpath); return 2

    man = []
    for r, o in zip(rows, outs):
        p = r['page'].strip(); ln = r['line'].strip()
        path, h = imgs[p]
        im = Image.open(path).convert('L')
        strip(im, int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot']), o)
        man.append([p, ln, os.path.basename(path), h, im.size[0], im.size[1],
                    r['ytop'], r['ybot'], r['x0'], r['x1'], os.path.basename(o), sha(o)])
    with open(mpath, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['page', 'line', 'source_file', 'source_sha256', 'source_w', 'source_h',
                    'ytop', 'ybot', 'x0', 'x1', 'out_file', 'out_sha256'])
        w.writerows(man)

    # post-checks: count, binding, one output per (page,line)
    bad = []
    if len(man) != len(rows):
        bad.append('manifest rows %d != boxes rows %d' % (len(man), len(rows)))
    if len(rows) != len(pages) * 5:
        bad.append('rows %d != pages %d x 5' % (len(rows), len(pages)))
    for m in man:
        if not m[2].startswith(m[0] + '.'):
            bad.append('%s_L%s came from %s' % (m[0], m[1], m[2]))
        if m[3] != imgs[m[0]][1]:
            bad.append('%s_L%s source hash mismatch' % (m[0], m[1]))
        if sha(os.path.join(outdir, m[10])) != m[11]:
            bad.append('%s_L%s output changed after writing' % (m[0], m[1]))
    if bad:
        print('POST-CHECK FAILED'); [print(' -', b) for b in bad]; return 3
    print('pages %d   strips %d   one image per page   no overwrite' % (len(pages), len(man)))
    for p in pages:
        print('  %-6s %s  %s  -> %d strips' % (p, imgs[p][0], imgs[p][1][:16], sum(1 for m in man if m[0] == p)))
    print('manifest %s  %s' % (mpath, sha(mpath)))
    return 0


if __name__ == '__main__':
    sys.exit(main())

```

### ٧.٥ heldout_stats.py

```python
#!/usr/bin/env python3
"""heldout_stats.py - pre-registered analysis for the held-out shape test (2026-12-27).

Reads letters.csv (reader A), letters-b.csv (reader B), manual.csv (the 50-line reference)
and boxes.csv (the sample definition).
Writes results.json next to letters.csv and prints a short summary.
No network, no image access, no other input. Seed and draw count are fixed here.
"""
import csv, json, random, collections, math, sys

NAMES = ['c', '9', 'o', '8', '4', 'a', 'H', '2', 'w', 'u', 'd']
# NC = a mark the locked visual key gives no applicable cue for (a, w, u, d, conf=u,
# ambiguous / merged / overlapping ink). Registered label, never a shape name.
# Every mark gets a row, so NC stays in the count and in the coverage denominator.
NC = 'NC'
# The names the locked visual key (visual-key-v4, sha256 d7b991b9...) gives a positive cue
# for. V2 compares the two sides on this support only: a, w, u and d are outside the key's
# coverage, so the new read can never produce them (they become NC), and leaving them in
# the reference side would compare a distribution against one it cannot produce.
KEY_COVERED = ['c', '9', 'o', '8', '4', 'H', '2']
UNCOVERED_NAMES = ['a', 'w', 'u', 'd']
LINES_PER_PAGE = 5
XMIN = 200          # letters start at the box's left edge; the right bound comes from boxes.csv per page
SEED = 20261227
DRAWS = 10000
REF_ROWS, REF_LINES, REF_PAGES = 2132, 50, 7


def load(path):
    out = []
    for r in csv.DictReader(open(path, newline='')):
        lab = r['label'].strip()
        out.append(dict(page=r['page'].strip(), line=int(r['line']), idx=int(r['idx']),
                        label=lab, base=lab.rstrip('?'), x0=int(r['x0']), x1=int(r['x1']),
                        conf=r['conf'].strip()))
    return out


def by_line(rows):
    d = collections.defaultdict(list)
    for r in rows:
        d[(r['page'], r['line'])].append(r)
    return d


def tvd(ca, cb, keys):
    na = sum(ca[k] for k in keys); nb = sum(cb[k] for k in keys)
    if na == 0 or nb == 0:
        return None
    return 0.5 * sum(abs(ca[k] / na - cb[k] / nb) for k in keys)


def pct_rank(obs, draws):
    lo = sum(1 for v in draws if v <= obs)
    return lo / len(draws)


def pctl(draws, p):
    s = sorted(draws); k = int(round(p * (len(s) - 1)))
    return s[k]


def wilson(k, n, z=1.96):
    """95% Wilson interval for k successes in n trials."""
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def match_lines(a, b):
    """Optimal one-to-one matching of letters by centre.

    Max cardinality first, then minimum total |difference|. Exact for 1-D
    absolute distance: the optimal assignment never crosses, so a DP over the
    two centre-sorted sequences gives the optimum. Greedy nearest is not
    optimal: with tol2 = 24, A = [40,60],[60,80] and B = [20,40],[50,70],
    greedy matches 1 pair and this matches 2.
    """
    if not a or not b:
        return [], list(a), list(b)
    widths = sorted(r['x1'] - r['x0'] for r in a)
    tol2 = 2 * 0.6 * widths[len(widths) // 2]
    A = sorted(a, key=lambda r: r['x0'] + r['x1'])
    B = sorted(b, key=lambda r: r['x0'] + r['x1'])
    ca = [r['x0'] + r['x1'] for r in A]
    cb = [r['x0'] + r['x1'] for r in B]
    n, m = len(A), len(B)
    best = [[(0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            cand = best[i + 1][j] if best[i + 1][j] >= best[i][j + 1] else best[i][j + 1]
            d = abs(ca[i] - cb[j])
            if d <= tol2:
                mm, cc = best[i + 1][j + 1]
                alt = (mm + 1, cc - d)
                if alt > cand:
                    cand = alt
            best[i][j] = cand
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        d = abs(ca[i] - cb[j])
        mm, cc = best[i + 1][j + 1]
        if d <= tol2 and (mm + 1, cc - d) == best[i][j]:
            pairs.append((A[i], B[j])); i += 1; j += 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    ua = {id(x) for x, _ in pairs}
    ub = {id(y) for _, y in pairs}
    return pairs, [r for r in a if id(r) not in ua], [r for r in b if id(r) not in ub]


def compare_readers(A, B):
    lines = sorted(set(A) & set(B))
    per_line, all_pairs = [], []
    for key in lines:
        a = sorted(A[key], key=lambda r: r['idx'])
        b = sorted(B[key], key=lambda r: r['idx'])
        pairs, un_a, un_b = match_lines(a, b)
        all_pairs.extend(pairs)
        per_line.append({'page': key[0], 'line': key[1], 'n_a': len(a), 'n_b': len(b),
                         'matched': len(pairs), 'unmatched_a': len(un_a), 'unmatched_b': len(un_b),
                         'label_agree': sum(1 for x, y in pairs if x['base'] == y['base'])})
    d0 = sorted(abs(x['x0'] - y['x0']) for x, y in all_pairs)
    d1 = sorted(abs(x['x1'] - y['x1']) for x, y in all_pairs)
    def q(v, f):
        return v[min(len(v) - 1, int(f * (len(v) - 1)))] if v else None
    w = None
    if A:
        ws = sorted(r['x1'] - r['x0'] for rows in A.values() for r in rows)
        w = ws[len(ws) // 2]
    res = {'lines': len(lines), 'pairs': len(all_pairs),
            'letters_a': sum(p['n_a'] for p in per_line), 'letters_b': sum(p['n_b'] for p in per_line),
            'label_agree': sum(p['label_agree'] for p in per_line),
            'label_agree_share': (sum(p['label_agree'] for p in per_line) / len(all_pairs)) if all_pairs else None,
            'unmatched_a': sum(p['unmatched_a'] for p in per_line),
            'unmatched_b': sum(p['unmatched_b'] for p in per_line),
            'dx0_median': q(d0, .5), 'dx0_p90': q(d0, .9), 'dx0_max': d0[-1] if d0 else None,
            'dx1_median': q(d1, .5), 'dx1_p90': q(d1, .9), 'dx1_max': d1[-1] if d1 else None,
            'within_10px_x0': sum(1 for v in d0 if v <= 10), 'within_10px_x1': sum(1 for v in d1 if v <= 10),
            'median_letter_width': w, 'per_line': per_line}
    return res


def main(letters_path, manual_path, newshapes_path, boxes_path, letters_b_path):
    fails = []
    new = load(letters_path)
    ref = load(manual_path)
    new_lines = by_line(new)
    ref_lines = by_line(ref)
    box_rows = list(csv.DictReader(open(boxes_path, newline='')))
    sample = [(r['page'].strip(), int(r['line'])) for r in box_rows]
    SAMPLE = set(sample)
    # G4's right bound is the page's own x1 from boxes.csv, not a fixed number: a page whose
    # text runs past 2350 has x1 above it, and its letters are allowed to reach that x1 + 40.
    BOXX = {(r['page'].strip(), int(r['line'])): (int(r['x0']), int(r['x1'])) for r in box_rows}
    PAGES = sorted({p for p, _ in sample})
    newB = load(letters_b_path)
    linesB = by_line(newB)
    cn = collections.Counter(r['base'] for r in new)
    n = len(new)
    n_nc = cn.get(NC, 0)
    n_new = sum(v for k, v in cn.items() if k not in NAMES and k != NC)
    n_out = n_nc + n_new
    n_covered = n - n_nc

    # ---- gates: stop before any statistic if one fails
    if sorted(new_lines) != sorted(SAMPLE):
        fails.append('G1 (page,line) set in letters.csv != boxes.csv')
    if sorted(linesB) != sorted(SAMPLE):
        fails.append('G7 (page,line) set in letters-b.csv != boxes.csv')
    for p in PAGES:
        ls = sorted(l for (pp, l) in new_lines if pp == p)
        if ls != list(range(LINES_PER_PAGE)):
            fails.append('G2 %s lines %s' % (p, ls))
    for key, rows in new_lines.items():
        idx = sorted(r['idx'] for r in rows)
        if idx != list(range(len(idx))):
            fails.append('G3 idx not contiguous %s' % (key,))
    for r in new:
        if not r['x0'] < r['x1']:
            fails.append('G4 x0>=x1 %s L%s i%s' % (r['page'], r['line'], r['idx']))
        bx0, bx1 = BOXX[(r['page'], r['line'])]
        if r['x1'] > bx1 + 40 or r['x0'] < bx0 - 40:
            fails.append('G4 x outside the page box %d..%d +-40 %s L%s i%s'
                         % (bx0, bx1, r['page'], r['line'], r['idx']))
    declared = set()
    if newshapes_path:
        try:
            for r in csv.DictReader(open(newshapes_path, newline='')):
                declared.add(r['name'].strip())
        except FileNotFoundError:
            pass
    for r in new:
        b = r['base']
        if b in NAMES:
            continue
        if b == NC:
            continue                      # G5 exception: NC is a registered label, not a shape
        if not (b.startswith('N') and b[1:].isdigit()):
            fails.append('G5 undeclared label "%s" %s L%s i%s' % (r['label'], r['page'], r['line'], r['idx']))
        elif b not in declared:
            fails.append('G5 label %s missing from new-shapes.csv' % b)
    for r in new:
        if r['base'] == NC and r['conf'] != 'u':
            fails.append('G5b NC with conf=%s %s L%s i%s' % (r['conf'], r['page'], r['line'], r['idx']))
        if r['base'] == NC and r['label'] != NC:
            fails.append('G5b NC carries a suffix "%s" %s L%s i%s' % (r['label'], r['page'], r['line'], r['idx']))
    for key in sorted(SAMPLE):
        if len(new_lines.get(key, [])) == 0:
            fails.append('G8 no letters.csv rows for %s L%s' % key)
        if len(linesB.get(key, [])) == 0:
            fails.append('G8 no letters-b.csv rows for %s L%s' % key)
    if n_covered == 0:
        fails.append('V1 no covered marks: every mark is NC, nothing can be judged')
    if sum(cn.get(k, 0) for k in KEY_COVERED) == 0:
        fails.append('V2 no marks on the key support: nothing to compare against the 50 lines')
    if len(ref) != REF_ROWS or len(ref_lines) != REF_LINES or len({r['page'] for r in ref}) != REF_PAGES:
        fails.append('G6 manual.csv shape %d rows / %d lines / %d pages' % (
            len(ref), len(ref_lines), len({r['page'] for r in ref})))
    ref_names = {r['base'] for r in ref}
    if ref_names != set(NAMES):
        fails.append('G6 manual.csv labels %s' % sorted(ref_names))

    res = {'seed': SEED, 'draws': DRAWS, 'names': NAMES, 'pages': PAGES,
           'n_letters_new': len(new), 'n_lines_new': len(new_lines),
           'n_letters_ref': len(ref), 'n_lines_ref': len(ref_lines)}

    if fails:
        res['gate'] = 'FAIL'
        res['failures'] = fails
        json.dump(res, open('results.json', 'w'), ensure_ascii=False, indent=1)
        print('GATE FAIL - no statistic computed')
        for f in fails:
            print(' -', f)
        return 2

    res['gate'] = 'PASS'
    keys = [k for k in (NAMES + sorted({r['base'] for r in new if r['base'] not in NAMES})) if k != NC]
    cr = collections.Counter(r['base'] for r in ref)

    # ---- V1 coverage
    # n_out = every mark whose name is outside the eleven. Two parts, and the verdict
    # uses only one: NC marks were not nameable in this round, so they are not evidence
    # of a new shape. Keeping them inside n_out keeps them counted.
    per_label = {}
    for k in keys:
        if k == NC:
            continue
        k_cnt = cn.get(k, 0)
        lo, hi = wilson(k_cnt, n_covered)
        per_label[k] = {'count': k_cnt, 'share': k_cnt / n_covered, 'ci95': [lo, hi]}
    new_detail = {}
    for k in keys:
        if k in NAMES:
            continue
        lines = sorted({(r['page'], r['line']) for r in new if r['base'] == k})
        new_detail[k] = {'count': cn.get(k, 0),
                         'lines': ['%s_L%d' % ln for ln in lines],
                         'status': 'named' if len(lines) >= 2 else 'one-off'}
    nc_lo, nc_hi = wilson(n_nc, n)
    res['V1'] = {
        'n_total': n,
        'n_out': n_out,
        'n_out_nc': n_nc,
        'n_out_new': n_new,
        'n_covered': n_covered,
        'nc_share_of_all_marks': n_nc / n,
        'nc_ci95': [nc_lo, nc_hi],
        'coverage_share': n_covered / n,
        'verdict_scope': 'covered marks only (n_covered); NC marks are counted but not judged',
        'per_label': per_label,
        'per_page': {p: dict(collections.Counter(r['base'] for r in new if r['page'] == p)) for p in PAGES},
        'uncertain': sum(1 for r in new if r['label'].endswith('?') or r['conf'] == 'u'),
        'verdict': 'NO_NEW_SHAPE' if n_new == 0 else 'NEW_SHAPE_PRESENT',
        'new_shapes': new_detail,
        'detection_floor_p95': 1 - 0.05 ** (1.0 / n_covered),
        'claim_rule': 'p >= 3/n_covered (NC marks are not judged, so not in the denominator)',
        'claim_max_share': 3.0 / n_covered,
        'claim_max_pct': 300.0 / n_covered,
        'per_line_letters': {('%s_L%d' % k): len(v) for k, v in sorted(new_lines.items())},
    }

    # ---- V2 distribution against the 50 lines, two nulls
    v2_keys = [k for k in keys if k in KEY_COVERED]
    v2_n = sum(cn.get(k, 0) for k in v2_keys)
    v2_ref_n = sum(cr.get(k, 0) for k in v2_keys)
    obs = tvd(cn, cr, v2_keys)
    ref_pool = [ref_lines[k] for k in sorted(ref_lines)]
    ref_pages = sorted({r['page'] for r in ref})
    rng = random.Random(SEED)
    nullA, nullB = [], []
    for _ in range(DRAWS):
        pick = [rng.choice(ref_pool) for _ in range(len(new_lines))]
        c = collections.Counter(r['base'] for ln in pick for r in ln)
        nullA.append(tvd(c, cr, v2_keys))
    for _ in range(DRAWS):
        pick = []
        for _ in range(len(PAGES)):
            pg = rng.choice(ref_pages)
            ls = [ref_lines[k] for k in sorted(ref_lines) if k[0] == pg]
            for _ in range(LINES_PER_PAGE):
                pick.append(rng.choice(ls))
        c = collections.Counter(r['base'] for ln in pick for r in ln)
        nullB.append(tvd(c, cr, v2_keys))
    pA, pB = pct_rank(obs, nullA), pct_rank(obs, nullB)
    if pA <= 0.975 and pB <= 0.975:
        verdict2 = 'CONSISTENT'
    elif pA > 0.975 and pB > 0.975:
        verdict2 = 'DIFFERS'
    else:
        verdict2 = 'INCONCLUSIVE_BETWEEN_NULLS'
    contrib = sorted(((k, abs(cn.get(k, 0) / v2_n - cr.get(k, 0) / v2_ref_n)) for k in v2_keys),
                     key=lambda t: -t[1])[:3]
    res['V2'] = {'tvd_basis': 'same support on both sides: the seven names the key covers (c 9 o 8 4 H 2), '
                              'both sides renormalised; a w u d and NC and N<k> excluded',
                 'tvd_support': v2_keys,
                 'n_new_marks_on_support': v2_n,
                 'n_ref_marks_on_support': v2_ref_n,
                 'excluded_from_ref': {k: cr.get(k, 0) for k in UNCOVERED_NAMES},
                 'n_nc_excluded': n_nc,
                 'n_new_excluded': n_new,
                 'observed_tvd': obs,
                 'nullA_line': {'median': pctl(nullA, .5), 'p025': pctl(nullA, .025), 'p975': pctl(nullA, .975), 'rank': pA},
                 'nullB_page': {'median': pctl(nullB, .5), 'p025': pctl(nullB, .025), 'p975': pctl(nullB, .975), 'rank': pB},
                 'top_contributors': contrib,
                 'ref_share': {k: cr.get(k, 0) / v2_ref_n for k in v2_keys},
                 'verdict': verdict2}

    res['readers'] = compare_readers(new_lines, linesB)

    json.dump(res, open('results.json', 'w'), ensure_ascii=False, indent=1)
    print('gate PASS  marks %d  lines %d  outside11 %d (NC %d + new %d)  covered %d  coverage %.4f'
          % (n, len(new_lines), n_out, n_nc, n_new, n_covered, n_covered / n))
    print('NC %d of %d marks = %.4f [%.4f, %.4f] recorded, not judged' % (
        n_nc, n, n_nc / n, res['V1']['nc_ci95'][0], res['V1']['nc_ci95'][1]))
    r = res['readers']
    print('readers: A %d letters, B %d letters, %d lines; matched %d pairs (A unmatched %d, B unmatched %d)'
          % (r['letters_a'], r['letters_b'], r['lines'], r['pairs'], r['unmatched_a'], r['unmatched_b']))
    if r['pairs']:
        print('  label agreement %d/%d = %.4f' % (r['label_agree'], r['pairs'], r['label_agree_share']))
        print('  |dx0| median %s p90 %s max %s ; |dx1| median %s p90 %s max %s (px)'
              % (r['dx0_median'], r['dx0_p90'], r['dx0_max'], r['dx1_median'], r['dx1_p90'], r['dx1_max']))
        print('  within 10 px: x0 %d/%d, x1 %d/%d' % (r['within_10px_x0'], r['pairs'], r['within_10px_x1'], r['pairs']))
    print('readers: raw measures only, no reference, no pass/fail (protocol 2.10)')
    print('  per line: page_Lk  nA  nB  matched  unmatchedA  unmatchedB  agree')
    for pl in r['per_line']:
        print('    %s_L%d  %d  %d  %d  %d  %d  %d' % (pl['page'], pl['line'], pl['n_a'], pl['n_b'],
                                                       pl['matched'], pl['unmatched_a'], pl['unmatched_b'], pl['label_agree']))
    print('V1', res['V1']['verdict'], ' (covered marks only)  detection floor p95 %.4f%%' % (100 * res['V1']['detection_floor_p95']))
    print('claim: n_covered=%d allows "no new shape above %.4f%%" (3/n_covered), among covered marks only;'
          ' no claim tighter than that' % (n_covered, 300.0 / n_covered))
    for k, d in res['V1']['new_shapes'].items():
        print('  new shape %s: count %d, lines %d -> %s' % (k, d['count'], len(d['lines']), d['status']))
    print('V2 basis: seven covered names on both sides (a w u d dropped from the reference: %s); '
          'NC %d and N<k> %d excluded' % (
              ', '.join('%s=%d' % (k, cr.get(k, 0)) for k in UNCOVERED_NAMES), n_nc, n_new))
    print('V2 tvd %.4f  nullA %.4f [%.4f,%.4f] rank %.3f  nullB %.4f [%.4f,%.4f] rank %.3f  -> %s' % (
        obs, pctl(nullA, .5), pctl(nullA, .025), pctl(nullA, .975), pA,
        pctl(nullB, .5), pctl(nullB, .025), pctl(nullB, .975), pB, verdict2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[4], sys.argv[5]))
```

### ٧.٦ seed_pin.py

```python
#!/usr/bin/env python3
"""seed_pin.py - pin the decision message and write seed.txt. No draw, no sample.

usage: python3 seed_pin.py --message-file MSG.txt --seq 1439 --channel Pachat --author Nora

Checks the message is the account owner's own message on the declared channel with a
numeric seq, copies its bytes unchanged to seed.txt (UTF-8, no normalisation, no added
newline), records the metadata in seed-source.txt, and prints the sha256 of the bytes.
Refuses if seed.txt or seed-source.txt already exists.
"""
import argparse, hashlib, os, re, sys

OWNER = 'Nora'
CHANNELS = ('Pachat', 'whatsapp', 'app')


def refuse(msg):
    print('REFUSING: %s' % msg)
    return 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--message-file', required=True)
    ap.add_argument('--seq', required=True)
    ap.add_argument('--channel', required=True)
    ap.add_argument('--author', required=True)
    ap.add_argument('--out', default='seed.txt')
    a = ap.parse_args()

    if not re.fullmatch(r'\d+', a.seq.strip()):
        return refuse('seq is not numeric: %r' % a.seq)
    if a.channel.strip() not in CHANNELS:
        return refuse('channel %r not in %s' % (a.channel, CHANNELS))
    if a.author.strip() != OWNER:
        return refuse('author %r is not the account owner (%s)' % (a.author, OWNER))
    if not os.path.exists(a.message_file):
        return refuse('message file missing: %s' % a.message_file)
    raw = open(a.message_file, 'rb').read()
    if not raw.strip():
        return refuse('message file is empty')
    if os.path.exists(a.out):
        return refuse('output exists, will not overwrite: %s' % a.out)
    src = os.path.join(os.path.dirname(a.out) or '.', 'seed-source.txt')
    if os.path.exists(src):
        return refuse('output exists, will not overwrite: %s' % src)

    with open(a.out, 'wb') as fh:
        fh.write(raw)
    h = hashlib.sha256(raw).hexdigest()
    with open(src, 'w') as fh:
        fh.write('seq=%s\nchannel=%s\nauthor=%s\nbytes=%d\nsha256=%s\n' % (a.seq, a.channel, a.author, len(raw), h))
    print('pinned seq=%s channel=%s author=%s' % (a.seq, a.channel, a.author))
    print('seed.txt %d bytes  sha256 %s' % (len(raw), h))
    print('no sample drawn')
    return 0


if __name__ == '__main__':
    sys.exit(main())

```

### ٧.٧ run_chain.py

```python
#!/usr/bin/env python3
"""run_chain.py - run the whole chain twice on synthetic data, compare byte-for-byte.

usage: python3 run_chain.py --workdir DIR [--python PYTHON]

Builds synthetic inputs (4 page images, a 50-line/2132-row reference, a decision
message), runs seed_pin -> select -> strips -> stats in two separate directories,
and compares every output byte-for-byte. Exits 3 if anything differs.
Synthetic data only: never touches the manuscript.
"""
import argparse, csv, hashlib, os, random, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ['c', '9', 'o', '8', '4', 'a', 'H', '2', 'w', 'u', 'd']
# names the locked visual key gives no cue for: in a read they are recorded NC, not named
UNCOVERED = ('a', 'w', 'u', 'd')
WEIGHTS = [.25, .16, .15, .11, .10, .08, .07, .05, .02, .005, .005]
PAGES = ['t1r', 't2r', 't3r', 't4r']
REF_PAGES = ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7']
REF_LINES = [3, 4, 12, 8, 3, 5, 15]


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def build_inputs(d):
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    for i, p in enumerate(PAGES):
        im = Image.new('L', (2600, 3800), 250 - i * 18)
        dr = ImageDraw.Draw(im)
        for k in range(8):
            y = 400 + k * 90
            dr.rectangle([300, y, 2300, y + 30], fill=60)
        im.save(os.path.join(d, 'img', p + '.jpg'))
    with open(os.path.join(d, 'MANIFEST.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['file', 'covers', 'iiif_id', 'canvas_label', 'bytes', 'sha256', 'width', 'height', 'source_url', 'fetched', 'note'])
        for i, p in enumerate(PAGES):
            w.writerow([p + '.jpg', p, str(900000 + i), p, '1', 'x', '2600', '3800', 'synthetic', '2026-12-27', ''])
    r = random.Random(3)
    counts = [42] * 50
    for i in range(2132 - 42 * 50):
        counts[i] += 1
    rows, k = [], 0
    for pi, p in enumerate(REF_PAGES):
        for L in range(REF_LINES[pi]):
            for i in range(counts[k]):
                rows.append([p, L, i, r.choices(NAMES, WEIGHTS)[0], 100 + i * 30, 130 + i * 30, 'c'])
            k += 1
    with open(os.path.join(d, 'manual.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line', 'idx', 'label', 'x0', 'x1', 'conf']); w.writerows(rows)
    with open(os.path.join(d, 'msg.txt'), 'wb') as fh:
        fh.write('synthetic decision message for the chain test'.encode('utf-8'))


def step(cmd, cwd, expect=0):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode != expect:
        print('STEP FAILED (%d) %s\n%s\n%s' % (p.returncode, ' '.join(cmd[-3:]), p.stdout[-800:], p.stderr[-800:]))
        raise SystemExit(4)
    return p.stdout


def run_once(d, py):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    build_inputs(d)
    sel = os.path.join(HERE, 'heldout_select.py')
    step([py, sel, '--manual', 'manual.csv', '--manifest', 'MANIFEST.csv', '--build-lists'], d)
    step([py, os.path.join(HERE, 'seed_pin.py'), '--message-file', 'msg.txt', '--seq', '1439',
          '--channel', 'Pachat', '--author', 'Nora'], d)
    step([py, sel, '--manual', 'manual.csv', '--manifest', 'MANIFEST.csv', '--seed-file', 'seed.txt', '--out', 'sample.csv'], d)
    sample = list(csv.DictReader(open(os.path.join(d, 'sample.csv'))))
    with open(os.path.join(d, 'boxes.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line', 'ytop', 'ybot', 'x0', 'x1'])
        for r in sample:
            k = int(r['line'])
            w.writerow([r['page'], k, 400 + k * 90 - 20, 400 + k * 90 + 70, 200, 2350])
    step([py, os.path.join(HERE, 'heldout_strips.py'), 'boxes.csv', 'img', 'strips'], d)
    r = random.Random(11)
    # marks whose name the key does not cover are recorded NC, exactly as the reading rule
    # says, so the chain exercises the NC path end to end: registered label, conf=u, counted
    A = []
    for row in sample:
        for i in range(40):
            lab = r.choices(NAMES, WEIGHTS)[0]
            if lab in UNCOVERED:
                lab = 'NC'
            A.append([row['page'], row['line'], i, lab, 300 + i * 40, 320 + i * 40,
                      'u' if lab == 'NC' else 'c'])
    B = []
    for j, row in enumerate(A):
        if j == 7:
            continue
        lab = 'd' if j == 11 else row[3]
        B.append([row[0], row[1], row[2], lab, row[4] + 3, row[5] + 2,
                  'u' if lab == 'NC' else 'c'])
    from collections import defaultdict
    for name, rows in (('letters.csv', A), ('letters-b.csv', B)):
        cnt = defaultdict(int)
        for row in rows:
            row[2] = cnt[(row[0], row[1])]; cnt[(row[0], row[1])] += 1
        with open(os.path.join(d, name), 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['page', 'line', 'idx', 'label', 'x0', 'x1', 'conf']); w.writerows(rows)
    with open(os.path.join(d, 'new-shapes.csv'), 'w', newline='') as fh:
        csv.writer(fh).writerow(['name', 'page', 'line', 'idx', 'x0', 'x1', 'description'])
    out = step([py, os.path.join(HERE, 'heldout_stats.py'), 'letters.csv', 'manual.csv',
                'new-shapes.csv', 'boxes.csv', 'letters-b.csv'], d)
    import json
    res = json.load(open(os.path.join(d, 'results.json')))
    if res.get('gate') != 'PASS':
        print('STEP FAILED stats gate %s %s' % (res.get('gate'), res.get('failures')))
        raise SystemExit(4)
    v1 = res['V1']
    if v1['n_out_nc'] == 0 or v1['n_covered'] == 0:
        print('STEP FAILED synthetic data did not exercise NC: %s' % v1)
        raise SystemExit(4)
    print('  NC exercised: n_total %d, n_out_nc %d, n_out_new %d, n_covered %d, verdict %s'
          % (v1['n_total'], v1['n_out_nc'], v1['n_out_new'], v1['n_covered'], v1['verdict']))
    named = {r['label'] for r in csv.DictReader(open(os.path.join(d, 'letters.csv'), newline=''))}
    leaked = sorted(named & set(UNCOVERED))
    if leaked:
        print('STEP FAILED uncovered names still named in letters.csv: %s' % leaked)
        raise SystemExit(4)
    v2 = res['V2']
    print('  V2 basis %s | ref excluded %s | tvd %.4f -> %s'
          % (v2['tvd_support'], v2['excluded_from_ref'], v2['observed_tvd'], v2['verdict']))


def walk(d):
    out = {}
    for root, _, files in os.walk(d):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, d)] = sha(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workdir', required=True)
    ap.add_argument('--python', default=sys.executable)
    a = ap.parse_args()
    d1, d2 = os.path.join(a.workdir, 'run1'), os.path.join(a.workdir, 'run2')
    os.makedirs(a.workdir, exist_ok=True)
    print('run 1'); run_once(d1, a.python)
    print('run 2'); run_once(d2, a.python)
    f1, f2 = walk(d1), walk(d2)
    skip = {'MANIFEST.csv', 'manual.csv', 'msg.txt'}
    common = sorted((set(f1) & set(f2)) - skip)
    only1 = sorted(set(f1) - set(f2) - skip); only2 = sorted(set(f2) - set(f1) - skip)
    diff = [f for f in common if f1[f] != f2[f]]
    print('files compared %d, identical %d, different %d, only in run1 %d, only in run2 %d'
          % (len(common), len(common) - len(diff), len(diff), len(only1), len(only2)))
    for f in diff[:10]:
        print('  DIFF %s %s %s' % (f, f1[f][:12], f2[f][:12]))
    for f in (only1 + only2)[:10]:
        print('  ONLY %s' % f)
    if diff or only1 or only2:
        print('CHAIN_NOT_REPRODUCIBLE'); return 3
    print('CHAIN_REPRODUCIBLE %d files byte-identical' % len(common))
    return 0


if __name__ == '__main__':
    sys.exit(main())
```

### ٧.٨ إيه اللي اتعمل واتحقق منه قبل ما الملف يتقفل

- **مفيش تشغيل ومفيش اختيار.** سكربت الاختيار ما اتشغلش بأي بذرة: لا البذرة الحقيقية (مش موجودة قبل قرار نورا) ولا بذرة مؤقتة. اللي اتعمل بس هو `--build-lists` (توليد القايمتين من المانيفست و`manual.csv`) و`--check` (التحقق من الأعداد والهاشات، وده مش بيسحب صفحات).
- **مفيش قياس على الكتاب.** لا عدّ حروف، ولا تقطيع، ولا فتح شرائط.
- **السكربتات اتجربت على داتا وهمية** (ملف مرجعي وملف حروف مصطنعين وقايمة صندوقات مصطنعة) للتأكد إن البوابة بتمر وبتفشل في الحالات الصح. الداتا الوهمية مش من الكتاب، ومفيش أي ناتج منها في الملف ده.
- **اختبار الشرايط على صور صناعية**: ٤ صور، كل واحدة فيها علامة تميزها و٨ صفوف، و`boxes.csv` فيه ٤ صفحات × ٥ سطور. النتيجة: ٢٠ شريط، ٥ لكل صفحة، **٢٠ من ٢٠** شريط اتأكد إنه متولد من صورته هو (إعادة توليد ومقارنة هاش: صفر خطأ)، وكل شريط مكتوب باسم صفحته وسطره. التشغيل التاني على نفس المخرجات اترفض (`REFUSING: output exists, will not overwrite`) وخروج ٢.
- **اختبار مقارنة القارئين على داتا صناعية**: القارئ B = A بإزاحة +٣ بكسل في x0 و+٢ في x1، وحرف واحد اتغير اسمه، وحرف واحد ناقص. النتيجة: A ٦٠٠ حرف، B ٥٩٩، أزواج الربط ٥٩٩، غير مربوط في A = ١ وفي B = ٠، اتفاق الأسماء ٥٩٨/٥٩٩، وسيط |Δx0| = ٣ وp90 = ٣، ووسيط |Δx1| = ٢ وp90 = ٢، وكل الأزواج جوّه ١٠ بكسل.
- **اختبار المطابقة الأمثل**: حالة A = [90,110] و[102,122] وB = [78,98] و[90,110] عند tolerance ١٢: الجشِع ١ زوج، الأمثل ٢ زوج (صفر غير مربوط). ومقارنة عشوائية مع مطابق Muse (min-cost max-flow) على ٢٠٠ حالة: نفس عدد الأزواج في ٢٠٠ من ٢٠٠، وحالة Muse المنشورة A=[10,20] وB=[0,19] عند ١٠ بتدّي ٢ عند الاتنين.
- **اختبار حماية المخرجات**: تشغيل سليم ٢٠/٢٠ شريط؛ تشغيل تاني والـPNG موجودة → رفض وخروج ٢؛ حذف الـPNG وترك `strips-manifest.csv` لوحده → رفض وخروج ٢.
- **اختبار الصندوق الفاسد**: صندوق بارتفاع ٩٥٩٩ بكسل وصندوق مقلوب → رفض الاتنين بخروج ٢ وصفر ملفات؛ وصندوق بـx1 = ٣٠٠٠ على صورة عرضها ٢٦٠٠ → رفض بخروج ٢.
- **اختبار تثبيت البذرة**: رسالة سليمة → بيتكتب `seed.txt` والهاش المطبوع = `sha256sum seed.txt`؛ إعادة تشغيل → رفض وخروج ٢؛ كاتب غلط → رفض؛ رسالة فاضية → رفض.
- **اختبار السلسلة**: `run_chain.py` شغّل seed_pin → select → strips → stats مرتين على داتا صناعية: **٣٥ ملف، ٣٥ متطابق بايت-ببايت، صفر مختلف** → `CHAIN_REPRODUCIBLE`. ولما اتغير بايت واحد في `results.json` بعد التشغيل، المقارنة لقطته. والمولّد بيحوّل `a` `w` `u` `d` لـ`NC` زي قاعدة القراءة، والسلسلة بتتحقق من ٣ حاجات وإلا بتفشل: البوابة PASS، و`n_out_nc > 0`، ومفيش اسم من الأربعة في `letters.csv`. النتيجة: **٨٠٠ علامة، ٩٠ `NC`، ٧١٠ متغطية، `NO_NEW_SHAPE`**، وV2 على السبعة بـTVD ٠٫٠٢٨٠ → `CONSISTENT`.
- **اختبار مقارنة القارئين**: حالة قريبة (إزاحة ٣ و٢ بكسل، حرف اتغير اسمه، حرف ناقص) طلعت ٥٩٩ زوج، وغير مربوط في A = ١، واتفاق ٥٩٨/٥٩٩، ووسيط الفرق ٣/٢ بكسل، مع سطر لكل سطر. وحالة بعيدة (إزاحة ٣٠ بكسل و٢٠٪ أسماء متغيرة) طلعت الأرقام مختلفة. **مفيش مرجع ومفيش حكم في الحالتين**، وV1/V2 ما اتوقفوش في أي منهما.
- **اختبار `NC`** على داتا صناعية (٢٠ سطر × ١٢ علامة = ٢٤٠ علامة، ٦٠ منهم `NC`): البوابة PASS، و`n_out` = ٦٠ (NC ٦٠ + جديد ٠)، و`n_covered` = ١٨٠، والحكم `NO_NEW_SHAPE`، ونسبة `NC` = ٠٫٢٥ ومجالها [٠٫١٩٩٤، ٠٫٣٠٨٤]، و`claim_max_pct` من ١٨٠ = ١٫٦٧٪ مش من ٢٤٠. `NC` من غير تسجيل في `new-shapes.csv` → البوابة بتفوت (استثناء G5). `NC` بـ`conf=c` → G5ب رفض بخروج ٢. `NC?` → G5ب رفض. سطر من غير صفوف → G8 رفض (مع G1 وG2). كل العلامات `NC` → G9 رفض «no covered marks». شكل `N1` مسجل مع `NC` → `NEW_SHAPE_PRESENT` بـ`n_new` = ٢٠ والحالة `named`. و`results.json` فيه `tvd_basis` و`n_nc_excluded` = ٦٠. و`results.json` فيه `tvd_basis` و`tvd_support` و`excluded_from_ref` و`n_nc_excluded`.
- **اختبار أساس V2 على نفس الدعم**: داتا صناعية مبنية من صفوف `manual.csv` نفسه، بنفس الأعداد بالحرف، والأربعة (`a` `w` `u` `d`) محوّلين لـ`NC`. التوقع إن التوزيعين متطابقين، والنتيجة: **TVD = 0.0000** و`CONSISTENT`، والنل A وسيطه ٠٫٠٣٩٧ والنل B ٠٫٠٧٩١. ولو حُسب بالأساس القديم (المرجع لسه فيه الأربعة والعينة مفيهاش) كان TVD = **0.0495** قبل أي قياس — يعني الخلل كان بيدفع V2 بـ٤٫٩٥ نقطة ثابتة ناحية «مختلف». في نفس الحالة: ٢١٣٢ علامة، ٢١١ `NC`، ١٩٢١ على السبعة في الطرفين، والحكم `NO_NEW_SHAPE`.
- **كل هاش في الملف ده محسوب من الملف الفعلي**، مش منقول.

### ٧.٩ check_boxes.py

```python
#!/usr/bin/env python3
"""check_boxes.py - mechanical check of a hand-placed boxes.csv. No measurement.

The line bands are placed by the reader; this script only verifies the file obeys the
protocol's mechanical gates before any strip is generated:

  G-b1  header is exactly page,line,ytop,ybot,x0,x1
  G-b2  exactly five rows per page, lines 0..4 each exactly once
  G-b3  0 <= ytop < ybot <= page height
  G-b4  20 <= ybot - ytop <= 200
  G-b5  x0 == 200 exactly, and 2350 <= x1 <= image width - 20
  G-b6  x1 < image width (implied by G-b5's upper bound)
  G-b7  bands are ordered and non-overlapping inside a page (ytop[k] >= ybot[k-1])

Exit 0 when every gate passes, 2 with the full failure list otherwise.
Page heights and widths come from the images (--imgdir), never from the file.
"""
import argparse, csv, os, sys

HEADER = ['page', 'line', 'ytop', 'ybot', 'x0', 'x1']
X0 = 200
X1_MIN = 2350
X1_MARGIN = 20
MIN_H, MAX_H = 20, 200
N_LINES = 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('boxes')
    ap.add_argument('--imgdir', required=True, help='directory holding <page>.jpg')
    ap.add_argument('--pages', help='comma separated expected pages (default: the pages in the file)')
    a = ap.parse_args()
    from PIL import Image

    fails = []
    rows = list(csv.reader(open(a.boxes, newline='')))
    if not rows or [c.strip() for c in rows[0]] != HEADER:
        print('G-b1 header is %s, expected %s' % (rows[0] if rows else None, HEADER))
        return 2
    data = rows[1:]
    pages = [p.strip() for p in a.pages.split(',')] if a.pages else sorted({r[0].strip() for r in data})
    sizes = {}
    for p in pages:
        path = os.path.join(a.imgdir, p + '.jpg')
        if not os.path.exists(path):
            fails.append('G-b6 image missing for page %s (%s)' % (p, path))
            continue
        w, h = Image.open(path).size
        sizes[p] = (w, h)

    per = {p: [] for p in pages}
    for i, r in enumerate(data, start=2):
        if len(r) != 6:
            fails.append('row %d has %d columns' % (i, len(r)))
            continue
        page = r[0].strip()
        try:
            line, ytop, ybot, x0, x1 = [int(x) for x in r[1:]]
        except ValueError:
            fails.append('row %d is not numeric: %s' % (i, r))
            continue
        if page not in per:
            fails.append('row %d: page %s not in the expected set %s' % (i, page, pages))
            continue
        per[page].append((line, ytop, ybot, x0, x1, i))

    for p in pages:
        got = sorted(per[p])
        if len(got) != N_LINES:
            fails.append('G-b2 %s has %d rows, expected %d' % (p, len(got), N_LINES))
        if sorted(x[0] for x in got) != list(range(N_LINES)):
            fails.append('G-b2 %s lines are %s, expected 0..4' % (p, sorted(x[0] for x in got)))
        h = sizes.get(p, (None, None))[1]
        prev_bot = None
        for line, ytop, ybot, x0, x1, row in got:
            if h is not None and not (0 <= ytop < ybot <= h):
                fails.append('G-b3 row %d (%s L%d): %d..%d outside 0..%d or inverted' % (row, p, line, ytop, ybot, h))
            if not (MIN_H <= ybot - ytop <= MAX_H):
                fails.append('G-b4 row %d (%s L%d): height %d outside %d..%d' % (row, p, line, ybot - ytop, MIN_H, MAX_H))
            if x0 != X0:
                fails.append('G-b5 row %d (%s L%d): x0=%d, expected %d' % (row, p, line, x0, X0))
            if p in sizes:
                w = sizes[p][0]
                if not (X1_MIN <= x1 <= w - X1_MARGIN):
                    fails.append('G-b5 row %d (%s L%d): x1=%d outside %d..%d (image width %d)'
                                 % (row, p, line, x1, X1_MIN, w - X1_MARGIN, w))
            if prev_bot is not None and ytop < prev_bot:
                fails.append('G-b7 row %d (%s L%d): ytop %d overlaps the previous band ending %d'
                             % (row, p, line, ytop, prev_bot))
            prev_bot = ybot

    if fails:
        print('BOXES FAIL - %d problem(s)' % len(fails))
        for f in fails:
            print(' -', f)
        return 2
    print('BOXES PASS  %d rows  %d pages x %d lines  x0=%d' % (len(data), len(pages), N_LINES, X0))
    for p in pages:
        xs = sorted({x1 for _, _, _, _, x1, _ in per[p]})
        print('  %-6s x1=%s  %s' % (p, ','.join(str(v) for v in xs),
                                    ' | '.join('%d..%d' % (t, b) for _, t, b, _, _, _ in sorted(per[p]))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
```
