# بروتوكول مقفول: اختبار قايمة الأشكال على ٢٠ سطر جديد

نسخة ٢ · ٢٧ ديسمبر ٢٠٢٦ · المالك: instinct · الحالة: **مقفول قبل أي قراءة** · مفيش تشغيل ومفيش قياس في الملف ده

## ٠) الخلاصة

- الجدول الحالي مبني على ٥٠ سطر من ٧ صفحات (`ideas/2026-12-26/shape-table-from-images/manual.csv`، هاشه في §٥): ٢١٣٢ حرف، كلهم جوّه ١١ اسم، صفر شكل جديد.
- الاختبار ده بياخد ٢٠ سطر من ٤ صفحات **ما دخلتش** الخمسين، كلها من قسم النباتي، ويقيس نفس الحاجة: هل الأشكال بتفضل جوّه الأحداشر، وهل التوزيع زي الخمسين.
- الحكم مكتوب هنا قبل أي قراءة (§٢). الأرقام اللي في الملف ده كلها إحداثيات وصفحات وهاشات وبذرة. مفيش رقم واحد عن الكتاب مقاس في الملف ده.
- مفيش تعديل على أي ملف موجود في المستودع. كل الملفات الجديدة بتتكتب في مجلد واحد جديد.

## ١) الأسطر الجديدة

### ١.١ الصفحات الأربع

من `images/canonical/MANIFEST-herbal-129.csv` (قسم النباتي)، وكلها **مش** من السبع صفحات اللي اتبنى عليها الخمسين (f2r · f17r · f78r · f68v1 · f100r · f103r · f111r).

| الصفحة | القسم | IIIF id | المقاس | بايت | sha256 |
|---|---|---:|---|---:|---|
| f13r | نباتي | 1006098 | 2601×3723 | 2,246,956 | `454eb5f05db936ed0cf729c3881af0ded0993bc116246c6c8fd0c2789f4e9833` |
| f20r | نباتي | 1006112 | 2649×3743 | 2,246,148 | `2090ee8a14985ae1db08d465bb9229a7490620ac9f5c288118f3c37cc4c9398e` |
| f43r | نباتي | 1006158 | 2837×3751 | 2,546,968 | `cf92565c8f400c987e59359d77c297fc52afc2f6996bd60e5421cbc1074a4bd2` |
| f50r | نباتي | 1006172 | 2840×3751 | 2,469,159 | `a48565bbb583e5b9564f7ad0754d1cbe5802a9d8af48e64825434ad1b05ad70d` |

الروابط (نفس الشكل لكل صفحة، بتبديل الرقم):

`https://collections.library.yale.edu/iiif/2/1006098/full/full/0/default.jpg`

الصور بدقتها الأصلية `full/full`، مش نسخة ٢٠٠٠ بكسل. السبب إن `README-shape-table.md` §٠ سجّل إن نسخة ٢٠٠٠ بتقلل العد ٣ ل ٥ شكل في السطر، وكل صور جدول الأشكال اتعملت على الدقة الأصلية.

### ١.٢ الأسطر وحدودها

`line` من ٠ ل ٤، من فوق لتحت، وكلها أول خمس سطور في بلوك النص. الإحداثيات بالبكسل على مقاس الصورة الأصلية اللي في §١.١.

| الصفحة | line | ytop | ybot | x0 | x1 | صف القلب (core) |
|---|---:|---:|---:|---:|---:|---:|
| f13r | 0 | 453 | 539 | 200 | 2350 | 496 |
| f13r | 1 | 539 | 629 | 200 | 2350 | 582 |
| f13r | 2 | 629 | 717 | 200 | 2350 | 676 |
| f13r | 3 | 717 | 790 | 200 | 2350 | 758 |
| f13r | 4 | 790 | 854 | 200 | 2350 | 822 |
| f20r | 0 | 628 | 708 | 200 | 2350 | 668 |
| f20r | 1 | 708 | 784 | 200 | 2350 | 748 |
| f20r | 2 | 784 | 850 | 200 | 2350 | 821 |
| f20r | 3 | 850 | 928 | 200 | 2350 | 879 |
| f20r | 4 | 928 | 1026 | 200 | 2350 | 977 |
| f43r | 0 | 411 | 479 | 200 | 2350 | 445 |
| f43r | 1 | 479 | 543 | 200 | 2350 | 513 |
| f43r | 2 | 543 | 601 | 200 | 2350 | 573 |
| f43r | 3 | 601 | 659 | 200 | 2350 | 629 |
| f43r | 4 | 659 | 719 | 200 | 2350 | 689 |
| f50r | 0 | 428 | 491 | 200 | 2350 | 460 |
| f50r | 1 | 491 | 553 | 200 | 2350 | 523 |
| f50r | 2 | 553 | 619 | 200 | 2350 | 583 |
| f50r | 3 | 619 | 693 | 200 | 2350 | 655 |
| f50r | 4 | 693 | 769 | 200 | 2350 | 731 |

الجدول ده هو المرجع. لو `boxes.csv` اختلف عنه، الجدول يكسب والملف يتصلح.

### ١.٣ إزاي اتحدد السطر من الصورة (مش من bands.csv)

1. الصفحة كاملة بالدقة الأصلية من Yale IIIF (الرابط والمقاس والهاش في §١.١).
2. بلوك النص = البلوك العريض اللي فوق الصفحة. في الأربع صفحات النباتية الرسمة تحت والكتابة فوق، فمفيش لبس بين نص ورسم.
3. السطر = صف كتابة واحد. الترقيم ٠ ل ٤ = أول خمس صفوف في البلوك من فوق لتحت.
4. صف القلب: لكل سطر، على عرض x ٢٠٠ ل ٢٣٥٠، اتحسب عدد بكسلات الحبر في كل صف (حبر = أغمق من وسيط الصفحة بـ٢٠ درجة)، والصف اللي فيه أكتر حبر = قلب السطر. حدّ السطر = منتصف المسافة بين قلب سطر وقلب اللي بعده. ده نفس قاعدة README §٢.٤ (الحد بين سطرين = منتصف المسافة بين القمتين)، بس مبنية على القلب المقاس مباشرة.
5. تحقق بصري: الحدود اتّرسمت على الصفحة واتشافت عند مقاس بين ٠٫٥ و١:١ قبل ما تتقفل. كل صندوق فيه سطر واحد، وقلب السطر واقع بين ٣٧٪ و٥٦٪ من أول الصندوق وأغلبهم قريب من ٥٠٪ (الوحيد البعيد عن النص هو f20r السطر ٣، وهو سطر قصير بأربع كلمات، فقلبه بيطلع فوق شوية).
6. `x0 = 200` و`x1 = 2350` لكل السطور: نص الأربع صفحات واقع بين x ≈ ٣٠٠ و x ≈ ٢٢٦٠ (مقاس على بروفايل الأعمدة)، وحد الصفحة الأسود بيبدأ عند x ≈ ٢٤٠٠ ل ٢٥٥٠. فالحدين بيدّوا السطر كامل مع هامش، وبيستبعدوا حد الصفحة.

### ١.٤ ليه bands.csv ما اتستعملش

الملف بايظ بأربع طرق، وكلها بتمنع تحديد السطر منه:

- **f68v1**: ٨ صفوف بـ ytop و ybot فاضيين، يعني مفيش باند أصلًا.
- **f100r و f103r**: الباندات متسلسلة (2451، 2451، 2496، 2496) وجاية من `outN_*/units.csv` بتاع تشغيل تاني، مش من قراءة السطر.
- **f111r**: كل الباندات `centre±40`، نافذة ٨٠ بكسل ثابتة مش ارتفاع سطر، فبتقص فوق وتحت.
- **f17r السطر ٠**: ٢٩٨ بكسل لسطر واحد، بينما باقي سطور نفس الصفحة ٨٤ و ٩٧ و ٨٦.

عشان كده حدود الأسطر الجديدة اتحسبت من الصورة نفسها بالطريقة اللي في §١.٣، و`bands.csv` مش داخل في أي خطوة.

## ٢) المعيار

### ٢.١ الوحدة والقراءة

- **الوحدة = حرف**: شكل محدد بحدّين x0 و x1، زي `manual.csv` بالحرف. مفيش كلمات، مفيش مسافات، مفيش فواصل كلمات.
- **الأسماء**: الأحداشر (c · 9 · o · 8 · 4 · a · H · 2 · w · u · d). الحرف اللي مش واضح يتعلم `?` في آخر الاسم، والعمود `conf` يتحط `u` بدل `c`.
- **شكل برّه الأحداشر**: يتسمى `N1` و`N2` … ولازم يتسجل في `new-shapes.csv` (اسم، صفحة، سطر، ترتيب، x0، x1، وصف). لو ظهر في `letters.csv` وما اتسجلش، البوابة بتفشل ومفيش حكم.
- **قارئ واحد**: يقرأ الشريط بمقاس ٢٫٢×، حرف حرف، من أول السطر لآخره، ويسجل كل حرف في `letters.csv` فورًا. الترقيم `idx` من الشمال، زي `manual.csv` بالظبط.
- **الشريط**: بيتولد بالسكربت في §٧.٢ بنفس قصّ ومقاس `regen_strips.py`. الشريط بارتفاع سطر كامل، فممكن يبان في طرفه العلوي أو السفلي طرف السطر اللي قبله أو بعده. السطر المطلوب هو اللي جسمه في وسط الشريط، والطرفين بيتقروا كخلفية مش كحروف.
- **قبل القراءة**: تتفتح الشرايط العشرين كلها وتتشاف مرة واحدة، عشان القارئ ياخد الأسماء البصرية من غير ما يبنيها وهو بيعد.

### ٢.٢ الحكم المسبق V1: التغطية

`n` = عدد الحروف في العشرين سطر. `n_out` = عدد الحروف اللي اسمهم برّه الأحداشر.

- **n_out = 0** → الحكم: **«مفيش شكل جديد في العينة»**. ومعاه أرضية الكشف: `p95 = 1 - 0.05^(1/n)`. أي شكل نسبته في الكتاب ≥ p95 كان لازم يظهر مرة واحدة على الأقل في العينة دي باحتمال ٩٥٪. يعني الغياب بيثبت غياب الأشكال فوق p95، مش فوق أي نسبة.
- **n_out ≥ 1** → الحكم: **«فيه شكل جديد»**. يتعدّد، وتتسجل أول ٣ مواضع بكروب وإحداثيات، ويتكتب الشكل الجديد كاسم في الجدول. الشكل اللي ظهر مرة واحدة يتسجل «one-off» وميتسماش، ومش بيتشال من العد. مفيش دمج شكل جديد في اسم قديم، ومفيش إعادة تسمية لأي من الأحداشر في التشغيل ده.

V1 مالهاش عتبة نسبة. أي n_out أكبر من صفر معناه إن الادعاء «صفر شكل جديد» مش صحيح للعينة دي، والحكم بيتقال كده بالحرف.

### ٢.٣ الحكم المسبق V2: التوزيع

- **الإحصائية**: TVD (total variation distance) بين توزيع الحروف الجديدة على الأسماء وبين توزيع الخمسين. TVD = 0.5 × مجموع فروق النسب، من ٠ (متطابقين) لـ١.
- **النل A (على مستوى السطر)**: ١٠٠٠٠ سحب، كل سحب ياخد ٢٠ سطر عشوائي (بإرجاع) من الخمسين، يجمع حروفهم، ويحسب TVD ضد توزيع الخمسين الكامل.
- **النل B (على مستوى الصفحة)**: ١٠٠٠٠ سحب، كل سحب ياخد ٤ صفحات عشوائية (بإرجاع) من السبع، وبعدين ٥ سطور من كل صفحة، ويحسب TVD. ده بيحافظ على تباين الصفحة اللي النل A بيمسحه.
- **القرار**:
  - TVD المقاس ≤ ٩٧٫٥٪ في **الاتنين** → **«متوافق»**: الفرق اللي في التوزيع جوّه اللي تباين السطر والصفحة بيعمله.
  - TVD المقاس > ٩٧٫٥٪ في **الاتنين** → **«مختلف»**: الفرق أكبر من تباين العينة. ويتقال أعلى ٣ أسماء مساهمة في الفرق.
  - غير كده → **«بين النلّين»**: مفيش حكم. بيتقال الرقمين والترتيبين وبس.
- **البذرة**: 20261227. عدد السحبات: 10000. الاتنين مثبتين في السكربت، مش في سطر أوامر.

V2 بتقيس التشابه مع الخمسين، مش مع أي لغة تانية. مفيش مقارنة خارج الكتاب في التشغيل ده.

### ٢.٤ بوابة السلامة (بتشتغل قبل أي رقم)

- **G1**: الصفحات في `letters.csv` هي الأربع بالظبط.
- **G2**: كل صفحة فيها ٥ سطور مرقمين ٠ ل ٤.
- **G3**: `idx` متصل من ٠ في كل سطر.
- **G4**: `x0 < x1`، وكل الحروف جوّه ٢٠٠ ل ٢٣٥٠ (±٤٠).
- **G5**: كل اسم إما من الأحداشر، أو `N<رقم>` ومسجل في `new-shapes.csv`.
- **G6**: `manual.csv` فيه ٢١٣٢ صف و٥٠ سطر و٧ صفحات، وأسماءه هي الأحداشر بالظبط.

أي واحدة تفشل: **يتوقف التشغيل، مفيش حكم، ويتقال إيه اللي فشل**. مفيش تصليح للملف بعد ما يبدأ التحليل.

### ٢.٥ الملفات اللي بتتكتب

- `letters.csv`: `page,line,idx,label,x0,x1,conf`، نفس شكل `manual.csv`، الإحداثيات بالبكسل على الصورة الأصلية.
- `new-shapes.csv`: `name,page,line,idx,x0,x1,description`. لو مفيش شكل جديد، الملف بيتكتب بالعنوان بس.
- `results.json`: مخرج السكربت، فيه البوابة والأرقام والحكمين.

### ٢.٦ أقل عينة للادعاء

- أي ادعاء «مفيش شكل برّه الأحداشر فوق نسبة p» لازم `p ≤ 3/n`، و n هو عدد حروف العينة. العلاقة من قاعدة الثلاثة: لو مفيش ولا حالة في n، فالحد الأعلى ٩٥٪ للنسبة هو 3/n.
- الادعاء يتكتب بالنسبة اللي n بتسمح بيها فعلًا، مش بالنسبة اللي عايزينها. لو n = ٩٠٠، أقصى ادعاء هو ٠٫٣٣٪. لو n أقل من ٩٠٠، مفيش ادعاء عند ٠٫٣٣٪.
- العلاقة على أمثلة: n = ٣٠٠ → ١٪ · n = ٦٠٠ → ٠٫٥٪ · n = ٩٠٠ → ٠٫٣٣٪ · n = ٢١٤٣ → ٠٫١٤٪.
- السكربت بيطبع أقصى نسبة يسمح بيها n في `claim_max_pct`، وأي ادعاء أضيق من كده في التقرير يعتبر غلط.

### ٢.٧ الشكل ياخد اسم

- الشكل الجديد ياخد اسم في الجدول لو ظهر في سطرين مختلفين على الأقل. مرتين في نفس السطر مش كفاية.
- أقل من كده: يتسجل «one-off» بعدده ونسبته، ويفضل في العد، وميتشالش وميتقالش عليه «مش شكل».
- البند ده بيحل محل جزء التسمية في §٢.٢ (جملة إن اللي ظهر مرة واحدة يتسجل one-off). باقي §٢.٢ زي ما هو.
- السكربت بيحسب لكل اسم جديد عدده وسطوره وحالته (`named` أو `one-off`) ويطبعهم.

### ٢.٨ مجال الثقة لأي نسبة شكل

- أي نسبة لشكل في التقرير لازم معاها مجال ثقة ٩٥٪ (Wilson).
- لو العدد صغير، المجال بيتكتب واسع زي ما هو، من غير قصّ ومن غير تحسين. مثال: ٣ ظهور في ٩٠٠ حرف مجالهم ٠٫١١٪ ل ٠٫٩٨٪، والاتنين بيتقالوا مع بعض، مش الرقم ٠٫٣٣٪ لوحده.
- السكربت بيطبع المجال لكل اسم في `per_label`.

### ٢.٩ حدود الشكل اللي مش قابلة للتثبيت

- لو حدود شكل مش قابلة للتثبيت بشكل متسق (الحدين x0 و x1 مش بيثبتوا على نفس الموضع، أو الشكل ملتحم بجاره)، بيتسجل «one-off» بمواضعه وعدده، ويفضل في العد.
- مش بيتحذف، ومش بيتمسح من العد، ومش بيتقال عليه «مش شكل».
- ده مش فشل بوابة: G5 بتطلب إن الاسم يتسجل في `new-shapes.csv`، والوصف فيه بيتكتب إن الحدود مش قابلة للتثبيت.

## ٣) أمر التشغيل بالحرف

```bash
# ٠) المستودع، على الكوميت المقفول
git clone https://github.com/NoraaMahdy/voynich-research.git repo
cd repo && git checkout 4822ca2f236625c1e145cf3728b4054b63f59ae7 && cd ..

# ١) الصور بالدقة الأصلية
mkdir -p img && cd img
curl -sS -o f13r.jpg "https://collections.library.yale.edu/iiif/2/1006098/full/full/0/default.jpg"
curl -sS -o f20r.jpg "https://collections.library.yale.edu/iiif/2/1006112/full/full/0/default.jpg"
curl -sS -o f43r.jpg "https://collections.library.yale.edu/iiif/2/1006158/full/full/0/default.jpg"
curl -sS -o f50r.jpg "https://collections.library.yale.edu/iiif/2/1006172/full/full/0/default.jpg"
sha256sum f13r.jpg f20r.jpg f43r.jpg f50r.jpg
cd ..

# ٢) الصندوقات: تتكتب من جدول §١.٢ بالحرف، وبعدين تتأكد
sha256sum boxes.csv        # لازم 83efd925b4e215ff1575bdeef70155cbfe049f6ccbf534fb1ccdd7c268e204e5

# ٣) الشرايط (٢٠ شريط)
for p in f13r f20r f43r f50r; do python3 heldout_strips.py boxes.csv img/$p.jpg strips; done

# ٤) القراءة: تتكتب letters.csv (وnew-shapes.csv لو ظهر شكل جديد)

# ٥) التحليل
python3 heldout_stats.py letters.csv repo/ideas/2026-12-26/shape-table-from-images/manual.csv new-shapes.csv
```

**إصدارات**: Python 3.10.12 · Pillow 12.3.0 · Linux x86_64. السكربتين مش محتاجين غير PIL (سكربت الشرايط) ومكتبة بايثون القياسية (سكربت التحليل). مفيش numpy.

**وقف إلزامي**: أي هاش مختلف، أو أي بوابة فاشلة، أو أي حرف برّه النطاق، معناه وقف وتقرير. مفيش تشغيل «بعد تصليح سريع».

## ٤) إيه اللي مش هيتعمل

- مفيش تفريغ لاتيني، ولا EVA، ولا تقسيم كلمات، ولا أي مصدر حروف غير الصورة.
- مفيش كلام عن الحبر، ولا ضربة القلم، ولا اليد، ولا اتجاه القراءة، ولا القسم، ولا الناسخ. الاختبار بيعدّ أشكال بس.
- مفيش مقارنة بلغة تانية ولا مع نص تاني. ومفيش نسبة من غير ما يتقال أساسها (المقام والنل) في نفس السطر.
- مفيش تعديل على أي ملف موجود في المستودع. الملفات الجديدة كلها في مجلد واحد جديد.
- مفيش إعادة تعريف للأحداشر، ولا دمج، ولا حذف، ولا «تصحيح» لاسم في النص.
- مفيش استعمال لـ`bands.csv` ولا لنسخة ٢٠٠٠ بكسل.
- مفيش رقم عن الكتاب يتقال من التشغيل ده قبل ما يعدّي البوابة ويتكتب في `results.json`.

## ٥) الهاشات والإصدارات

| الملف | بايت | sha256 |
|---|---:|---|
| `images/canonical/MANIFEST-herbal-129.csv` (المستودع) | 26,244 | `b914f7d6ba7c8c3466990e313988676c55986ab20349bc0ab76161395269be6b` |
| `ideas/2026-12-26/shape-table-from-images/manual.csv` (المستودع) | 52,739 | `6afb4ef1e83886fe6467ee7a5a09ba3a6818b5fa317cc51ec24157e362f0088b` |
| `heldout_strips.py` | 1,906 | `1691030efa3c81b20a5c16d168459a3997ef303cf454a53fe0d6e46228e4c955` |
| `heldout_stats.py` | 8,521 | `6ebad52bb2261ff72f168fa6b5b244720cfcf324f4b36abff4291e4c9374a7bc` |
| `boxes.csv` | 528 | `83efd925b4e215ff1575bdeef70155cbfe049f6ccbf534fb1ccdd7c268e204e5` |

- كوميت المستودع: `4822ca2f236625c1e145cf3728b4054b63f59ae7` (٢٦ ديسمبر ٢٠٢٦).
- صور الصفحات الأربع: الهاشات في §١.١.
- البذرة: `20261227`. السحبات: `10000`.

## ٦) حدود المعيار

1. **قارئ واحد**. زي الخمسين. الاختبار ده مش تكرار مستقل، هو نفس العين بتمدد على صفحات جديدة. لو عايزين تكرار مستقل، لازم قارئ تاني يعدّ نفس العشرين سطر من غير ما يشوف `letters.csv`.
2. **نباتي بس**. الأربع صفحات من قسم النباتي، فالتغطية بتتوسع على النباتي. الصيدلي والفلكي والنص والبيولوجي ما اتلمسوش في الاختبار ده.
3. **أرضية الكشف**. بتتحسب من `n` بعد العد. لو `n` حوالي ٩٠٠، الأرضية حوالي ٠٫٣٣٪، وهي أوسع من ٠٫١٤٪ اللي الخمسين وصلوا لها. يعني الاختبار ده ما يأكدش حد الخمسين، بيأكد حد أوسع على صفحات جديدة.
4. **الأسطر مش مستقلة**. الكلمات بتتكرر جوّه الصفحة، فالنل B بيحسب تباين الصفحة والنل A تباين السطر، والقرار بيطلب الاتنين مع بعض.
5. **الأحداشر أسماء بصرية مش حروف**. الاختبار بيختبر قايمة الأسماء وتوزيعها، مش معنى الحروف ولا نظام الكتاب.
6. **طرف الشريط**. الشرايط بارتفاع سطر كامل، فطرفها بيشيل حتة من السطر اللي جنبه. القارئ بيقرأ السطر اللي في الوسط.
7. **القراءة اليدوية**. حدود الحرف مش حدود حبر، هي الحد اللي اتشاف. إعادة العدّ من نفس الشرايط بتدّي نفس العدد تقريبًا.

## ٧) الملاحق

### ٧.١ boxes.csv

```
page,line,ytop,ybot,x0,x1
f13r,0,453,539,200,2350
f13r,1,539,629,200,2350
f13r,2,629,717,200,2350
f13r,3,717,790,200,2350
f13r,4,790,854,200,2350
f20r,0,628,708,200,2350
f20r,1,708,784,200,2350
f20r,2,784,850,200,2350
f20r,3,850,928,200,2350
f20r,4,928,1026,200,2350
f43r,0,411,479,200,2350
f43r,1,479,543,200,2350
f43r,2,543,601,200,2350
f43r,3,601,659,200,2350
f43r,4,659,719,200,2350
f50r,0,428,491,200,2350
f50r,1,491,553,200,2350
f50r,2,553,619,200,2350
f50r,3,619,693,200,2350
f50r,4,693,769,200,2350
```

### ٧.٢ heldout_strips.py

```python
#!/usr/bin/env python3
"""heldout_strips.py - ruler strips for the held-out lines, from explicit boxes.

Same crop/scale/tile/ruler layout as ideas/2026-12-26/shape-table-from-images/regen_strips.py,
but the band comes from boxes.csv (page,line,ytop,ybot,x0,x1) instead of bands.csv.

usage: python3 heldout_strips.py boxes.csv PAGE_full.jpg OUTDIR
"""
import csv, os, sys
from PIL import Image, ImageDraw

SCALE = 2.2
TILE = 760
PAD = 6

def strip(im, x0, x1, ytop, ybot, out):
    W, H = im.size
    yt = max(0, ytop - PAD); yb = min(H, ybot + PAD)
    xa = max(0, x0 - 40); xb = min(W, x1 + 40)
    crop = im.crop((xa, yt, xb, yb))
    crop = crop.resize((int(crop.width * SCALE), int(crop.height * SCALE)), Image.LANCZOS)
    tiles = [crop.crop((i, 0, min(i + TILE, crop.width), crop.height)) for i in range(0, crop.width, TILE)]
    TW = max(t.width for t in tiles); TH = crop.height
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
    boxes, img, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    im = Image.open(img).convert('L')
    n = 0
    for r in csv.DictReader(open(boxes, newline='')):
        out = os.path.join(outdir, '%s_L%s.png' % (r['page'], r['line']))
        strip(im, int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot']), out)
        print(out); n += 1
    print('%d strips from %s' % (n, img))

if __name__ == '__main__':
    main()
```

### ٧.٣ heldout_stats.py

```python
#!/usr/bin/env python3
"""heldout_stats.py - pre-registered analysis for the held-out shape test (2026-12-27).

Reads letters.csv (the 20 new lines) and manual.csv (the 50-line reference).
Writes results.json next to letters.csv and prints a short summary.
No network, no image access, no other input. Seed and draw count are fixed here.
"""
import csv, json, random, collections, math, sys

NAMES = ['c', '9', 'o', '8', '4', 'a', 'H', '2', 'w', 'u', 'd']
PAGES = ['f13r', 'f20r', 'f43r', 'f50r']
LINES_PER_PAGE = 5
XMIN, XMAX = 200, 2350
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


def main(letters_path, manual_path, newshapes_path):
    fails = []
    new = load(letters_path)
    ref = load(manual_path)
    new_lines = by_line(new)
    ref_lines = by_line(ref)

    # ---- gates: stop before any statistic if one fails
    pages = sorted({r['page'] for r in new})
    if pages != sorted(PAGES):
        fails.append('G1 pages %s != %s' % (pages, sorted(PAGES)))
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
        if r['x1'] > XMAX + 40 or r['x0'] < XMIN - 40:
            fails.append('G4 x outside declared range %s L%s i%s' % (r['page'], r['line'], r['idx']))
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
        if not (b.startswith('N') and b[1:].isdigit()):
            fails.append('G5 undeclared label "%s" %s L%s i%s' % (r['label'], r['page'], r['line'], r['idx']))
        elif b not in declared:
            fails.append('G5 label %s missing from new-shapes.csv' % b)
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
    keys = NAMES + sorted({r['base'] for r in new if r['base'] not in NAMES})
    cn = collections.Counter(r['base'] for r in new)
    cr = collections.Counter(r['base'] for r in ref)
    n = len(new)

    # ---- V1 coverage
    n_out = sum(v for k, v in cn.items() if k not in NAMES)
    per_label = {}
    for k in keys:
        k_cnt = cn.get(k, 0)
        lo, hi = wilson(k_cnt, n)
        per_label[k] = {'count': k_cnt, 'share': k_cnt / n, 'ci95': [lo, hi]}
    new_detail = {}
    for k in keys:
        if k in NAMES:
            continue
        lines = sorted({(r['page'], r['line']) for r in new if r['base'] == k})
        new_detail[k] = {'count': cn.get(k, 0),
                         'lines': ['%s_L%d' % ln for ln in lines],
                         'status': 'named' if len(lines) >= 2 else 'one-off'}
    res['V1'] = {
        'n_out': n_out,
        'coverage_share': (n - n_out) / n,
        'per_label': per_label,
        'per_page': {p: dict(collections.Counter(r['base'] for r in new if r['page'] == p)) for p in PAGES},
        'uncertain': sum(1 for r in new if r['label'].endswith('?') or r['conf'] == 'u'),
        'verdict': 'NO_NEW_SHAPE' if n_out == 0 else 'NEW_SHAPE_PRESENT',
        'new_shapes': new_detail,
        'detection_floor_p95': 1 - 0.05 ** (1.0 / n),
        'claim_rule': 'p <= 3/n',
        'claim_max_share': 3.0 / n,
        'claim_max_pct': 300.0 / n,
        'per_line_letters': {('%s_L%d' % k): len(v) for k, v in sorted(new_lines.items())},
    }

    # ---- V2 distribution against the 50 lines, two nulls
    obs = tvd(cn, cr, keys)
    ref_pool = [ref_lines[k] for k in sorted(ref_lines)]
    ref_pages = sorted({r['page'] for r in ref})
    rng = random.Random(SEED)
    nullA, nullB = [], []
    for _ in range(DRAWS):
        pick = [rng.choice(ref_pool) for _ in range(len(new_lines))]
        c = collections.Counter(r['base'] for ln in pick for r in ln)
        nullA.append(tvd(c, cr, keys))
    for _ in range(DRAWS):
        pick = []
        for _ in range(len(PAGES)):
            pg = rng.choice(ref_pages)
            ls = [ref_lines[k] for k in sorted(ref_lines) if k[0] == pg]
            for _ in range(LINES_PER_PAGE):
                pick.append(rng.choice(ls))
        c = collections.Counter(r['base'] for ln in pick for r in ln)
        nullB.append(tvd(c, cr, keys))
    pA, pB = pct_rank(obs, nullA), pct_rank(obs, nullB)
    if pA <= 0.975 and pB <= 0.975:
        verdict2 = 'CONSISTENT'
    elif pA > 0.975 and pB > 0.975:
        verdict2 = 'DIFFERS'
    else:
        verdict2 = 'INCONCLUSIVE_BETWEEN_NULLS'
    contrib = sorted(((k, abs(cn.get(k, 0) / n - cr.get(k, 0) / len(ref))) for k in keys),
                     key=lambda t: -t[1])[:3]
    res['V2'] = {'observed_tvd': obs,
                 'nullA_line': {'median': pctl(nullA, .5), 'p025': pctl(nullA, .025), 'p975': pctl(nullA, .975), 'rank': pA},
                 'nullB_page': {'median': pctl(nullB, .5), 'p025': pctl(nullB, .025), 'p975': pctl(nullB, .975), 'rank': pB},
                 'top_contributors': contrib,
                 'ref_share': {k: cr.get(k, 0) / len(ref) for k in keys},
                 'verdict': verdict2}

    json.dump(res, open('results.json', 'w'), ensure_ascii=False, indent=1)
    print('gate PASS  letters %d  lines %d  out %d  coverage %.4f' % (n, len(new_lines), n_out, (n - n_out) / n))
    print('V1', res['V1']['verdict'], ' detection floor p95 %.4f%%' % (100 * res['V1']['detection_floor_p95']))
    print('claim: n=%d allows "no shape outside the 11 above %.4f%%" (3/n); no claim tighter than that' % (n, 300.0 / n))
    for k, d in res['V1']['new_shapes'].items():
        print('  new shape %s: count %d, lines %d -> %s' % (k, d['count'], len(d['lines']), d['status']))
    print('V2 tvd %.4f  nullA %.4f [%.4f,%.4f] rank %.3f  nullB %.4f [%.4f,%.4f] rank %.3f  -> %s' % (
        obs, pctl(nullA, .5), pctl(nullA, .025), pctl(nullA, .975), pA,
        pctl(nullB, .5), pctl(nullB, .025), pctl(nullB, .975), pB, verdict2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))

```

### ٧.٤ إيه اللي اتعمل واتحقق منه قبل ما الملف يتقفل

- مفيش أي قياس على الكتاب اتعمل في تجهيز الملف ده: لا عدّ حروف، ولا تقطيع، ولا تشغيل على صور الصفحات الأربع غير فتحها لتحديد حدود الأسطر والتحقق منها بالعين.
- السكربتين اتجربوا على داتا وهمية (ملف مرجعي وملف حروف مصطنعين) للتأكد إنهم بيشتغلوا وبيطلعوا الحكمين. الداتا الوهمية مش من الكتاب، ومفيش أي ناتج منها في الملف ده.
- سكربت التحليل في النسخة دي اتجرب كمان على حالة فيها شكل ظهر مرة واحدة وشكل ظهر في سطرين، وطلع الأول `one-off` والتاني `named` زي §٢.٧، وطبع أقصى ادعاء مسموح (٠٫٣٣٣٣٪ عند n = ٩٠٠).
- حدود الأسطر اتحققت بصريًا: الحدود اترسمت على الصفحات الأربع عند مقاس قريب من ١:١ واتشافت، وقلب كل سطر طلع في وسط صندوقه.
- كل هاش في الملف ده محسوب من الملف الفعلي، مش منقول.
