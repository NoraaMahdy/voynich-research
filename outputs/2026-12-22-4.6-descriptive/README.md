# 4.6 — العمود الوصفي لأشكال الحروف · Descriptive column — 2026-12-22

**الحالة: العمود الوصفي مبني ومقيس لـ26 رمزًا، والعمود البياني متحقق صفًا بصف: 0 فرق.**

الملفات: `scripts/verify_letters.py` · `scripts/shape_features.py` · `scripts/make_readme.py` · `data/glyph-features.csv` · `data/glyph-table.md` · `results/verify-diff.json` · `results/shape-distinctness.json` · `crops/` (26 صورة قصّة، صورة لكل رمز)

## ١) التحقق من العمود البياني

أعدت حساب الجدول من `inputs/ZL3b-n.txt` بنفس تطبيع `letter_inventory.py`، وقارنته صفًا بصف مع `outputs/2026-12-22/4.6-letter-table/letters.csv`:

| البند | نتيجتي | جدول الريبو |
|---|---:|---:|
| السطور | 5,376 | — |
| الكلمات | 38,206 | — |
| الأحرف | 193,091 | 193,091 |
| الرموز المختلفة | 26 | 26 |
| فروق في الحقول × الصفوف | **0** | — |
| رموز في نتيجتي فقط / في الريبو فقط | لا شيء / لا شيء | — |

المجموعة: `Iabcdefghijklmnopqrstuvxyz` — 25 حرفًا + `I`.

## ٢) من أين جاءت القياسات

* **المخزون**: الرموز الـ26 من جدول الريبو نفسه، بعدد كل رمز منه.
* **الشكل المرجعي**: رسم EVA المنشور — *EVA Alphabet Font Version 2 Reference*، G. Landini 1997–2004، `https://www.voynich.nu/hist/gabriel/eva2_reference.pdf`، صفحة 1 (جدول BASIC EVA CHARACTERS)، مصدَّرة بـ600 نقطة/بوصة.
* **القياس آلي**: كل خلية قصّت من جدول الشكل، وأُزيلت حدود الجدول والبقع الأصغر من 10 بكسل، ثم حُسبت عشر خصائص بالكود: المكوّنات المتصلة، الحلقات المغلقة، نسبة الحبر، العرض/الارتفاع، الارتفاع داخل الخلية، التماثل الرأسي والأفقي (IoU مع الصورة المعكوسة)، مركز الحبر، وأطراف ووصلات الهيكل بعد ترقيق Zhang–Suen.
* **التحقق من التفريق**: المسافة بين رمزين = عدد الخصائص العشر المختلفة. **26 متجهًا مختلفًا من 26، 0 تصادم**، وأقرب زوج `n`/`b` بمسافة 6.

## ٣) الجدول (26 صفًا، مرتب بالعدد تنازليًا)

الخصائص العشر بالترتيب: المكوّنات · الحلقات · نسبة الحبر · العرض/الارتفاع · الارتفاع · التماثل الرأسي · التماثل الأفقي · مركز الحبر · الأطراف · الوصلات

| الرمز | العدد | الوصف المكتوب | الخصائص العشر | أقرب حرف | عدد الخصائص المختلفة |
|---|---:|---|---|---|---:|
| o | 25,619 | حلقة مغلقة صغيرة، بلا ذيل ولا طرف حر | 1 · 1 · 0.5576 · 1.1053 · 0.2303 · 0.5318 · 0.5478 · 0.5997 · 0 · 34 | I | 8 |
| e | 20,425 | قوس صغير مفتوح بلا حلقة | 1 · 0 · 0.4587 · 1.2353 · 0.2048 · 0.3877 · 0.4819 · 0.6308 · 2 · 20 | b | 7 |
| y | 17,879 | حلقة أعلى بذيل هابط يلتف ليسار | 1 · 1 · 0.3696 · 0.6494 · 0.4667 · 0.4359 · 0.1035 · 0.6491 · 1 · 82 | a | 7 |
| h | 17,613 | عمود نازل مع عارضة ولفّة لليمين | 1 · 0 · 0.4599 · 1.6154 · 0.2364 · 0.4196 · 0.4107 · 0.5905 · 3 · 8 | I | 7 |
| a | 14,818 | حلقة واحدة بذيل يلتف لأعلى اليمين | 1 · 1 · 0.4524 · 1.3 · 0.2424 · 0.415 · 0.3559 · 0.6252 · 1 · 31 | u | 7 |
| d | 13,215 | حلقتان متراكبتان بلا أي طرف حر | 1 · 2 · 0.4651 · 0.6528 · 0.4364 · 0.3985 · 0.2653 · 0.5472 · 0 · 83 | f | 8 |
| c | 13,087 | قوس عريض مفتوح مع عارضة أعلى اليمين | 1 · 0 · 0.4177 · 2.0811 · 0.2242 · 0.3106 · 0.4066 · 0.5785 · 3 · 17 | I | 7 |
| i | 11,872 | شرطة قصيرة مائلة، بلا حلقة ولا تفرّع | 1 · 0 · 0.4072 · 1.0312 · 0.1939 · 0.1895 · 0.1911 · 0.6245 · 2 · 24 | e | 7 |
| k | 10,970 | عمودان متصلان أعلى مع حلقة أعلى اليمين | 1 · 1 · 0.4436 · 0.566 · 0.6386 · 0.2736 · 0.5483 · 0.409 · 3 · 30 | l | 7 |
| l | 10,658 | حلقة واحدة بذيل قصير لأعلى اليمين | 1 · 1 · 0.401 · 0.5652 · 0.4182 · 0.3824 · 0.2664 · 0.5968 · 3 · 53 | k | 7 |
| r | 7,595 | عارضة أفقية بذيل هابط يلتف لليمين | 1 · 0 · 0.3079 · 0.5652 · 0.5576 · 0.2275 · 0.1869 · 0.4332 · 3 · 58 | c | 7 |
| s | 7,356 | منحنى مفتوح بشكل S، بلا حلقة | 1 · 0 · 0.3418 · 0.5495 · 0.5515 · 0.3371 · 0.2857 · 0.4244 · 2 · 43 | e | 7 |
| t | 6,908 | عمودان متصلان أعلى بحلقتين | 1 · 2 · 0.32 · 0.8273 · 0.6667 · 0.5076 · 0.3884 · 0.3279 · 2 · 80 | d | 8 |
| n | 6,186 | خطّاف مفتوح لليمين، بلا حلقة | 1 · 0 · 0.3569 · 0.7368 · 0.4606 · 0.2502 · 0.3859 · 0.4772 · 2 · 74 | b | 6 |
| q | 5,435 | شكل صليب بعمود وذيل هابط | 1 · 1 · 0.2491 · 0.9125 · 0.4819 · 0.5276 · 0.2196 · 0.547 · 2 · 39 | z | 7 |
| p | 1,643 | عمود طويل بحلقة أعلى اليمين وعارضة | 1 · 3 · 0.3307 · 0.7059 · 0.7212 · 0.2177 · 0.2757 · 0.2906 · 2 · 58 | e | 8 |
| m | 1,071 | حلقة بذيل هابط يلتف ليسار | 1 · 1 · 0.3439 · 0.6136 · 0.5333 · 0.2958 · 0.2295 · 0.5337 · 3 · 129 | k | 7 |
| f | 483 | عمود طويل بحلقة أعلى اليمين وعارضة، أرفع من p | 1 · 2 · 0.2836 · 0.6341 · 0.7455 · 0.1805 · 0.2969 · 0.3274 · 3 · 26 | c | 8 |
| g | 154 | حلقتان بذيل هابط يلتف ليسار | 1 · 2 · 0.3581 · 0.59 · 0.6061 · 0.2995 · 0.1978 · 0.5605 · 1 · 111 | j | 7 |
| x | 41 | قطران متقاطعان مع عارضة | 1 · 0 · 0.4427 · 1.1333 · 0.2711 · 0.7353 · 0.2764 · 0.5741 · 4 · 30 | c | 8 |
| v | 15 | زاوية على شكل ^: سطران يلتقيان أعلى | 1 · 0 · 0.4379 · 1.4828 · 0.1758 · 0.8109 · 0.1895 · 0.6107 · 2 · 14 | e | 7 |
| b | 15 | حلقة أسفل وعمود يصعد لأعلى اليسار | 1 · 0 · 0.3952 · 0.6842 · 0.4606 · 0.3678 · 0.3996 · 0.5002 · 2 · 71 | n | 6 |
| j | 14 | حلقتان بخطّاف صاعد لأعلى اليمين | 1 · 2 · 0.4772 · 0.7846 · 0.3939 · 0.2491 · 0.5234 · 0.5303 · 1 · 92 | g | 7 |
| u | 9 | حلقة صغيرة بلفّة لليسار | 1 · 1 · 0.384 · 0.88 · 0.4545 · 0.228 · 0.2827 · 0.5214 · 1 · 58 | a | 7 |
| z | 9 | حلقة بخط مائل | 1 · 1 · 0.4168 · 0.9636 · 0.3416 · 0.1599 · 0.3721 · 0.5593 · 2 · 27 | q | 7 |
| I | 1 | الشكل الكبير: عارضة أعلى بعمود قصير ولفّة | 1 · 0 · 0.4556 · 1.3421 · 0.2303 · 0.5684 · 0.3399 · 0.5686 · 3 · 10 | c | 7 |

الخصائص اللي بتفرّق كل زوج:

| الزوج | عدد الخصائص المختلفة | الخصائص |
|---|---:|---|
| o ↔ I | 8 | holes, ink_ratio, aspect, sym_v, sym_h, cent_y, endpoints, branches |
| e ↔ b | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| y ↔ a | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| h ↔ I | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| a ↔ u | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| d ↔ f | 8 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, endpoints, branches |
| c ↔ I | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| i ↔ e | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| k ↔ l | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| l ↔ k | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| r ↔ c | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| s ↔ e | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| t ↔ d | 8 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, endpoints, branches |
| n ↔ b | 6 | ink_ratio, aspect, sym_v, sym_h, cent_y, branches |
| q ↔ z | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| p ↔ e | 8 | holes, ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| m ↔ k | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| f ↔ c | 8 | holes, ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| g ↔ j | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| x ↔ c | 8 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, endpoints, branches |
| v ↔ e | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| b ↔ n | 6 | ink_ratio, aspect, sym_v, sym_h, cent_y, branches |
| j ↔ g | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| u ↔ a | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| z ↔ q | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| I ↔ c | 7 | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |

## ٤) الأرقام القصوى في الجدول

| البند | الرمز | القيمة |
|---|---|---:|
| أعلى نسبة حبر | o | 0.5576 |
| أقل نسبة حبر | q | 0.2491 |
| أعرض شكل | c | 2.0811 |
| أطول شكل | f | 0.7455 |
| أقصر شكل | v | 0.1758 |
| أعلى تماثل رأسي | v | 0.8109 |
| أكثر أطراف | x | 4 |
| أكثر تفرّعًا | m | 129 |

## ٥) حدود مسجلة

* **القياس على رسم EVA المنشور، مش على صورة المخطوط.** الرسم هو تعريف شكل الحرف في نظام EVA؛ أشكال المخطوط نفسها تتنوع، فالأرقام هنا تخص الشكل المرجعي وهي اللي تفرّق الرموز عن بعضها.
* **الخصائص من صورة 600 نقطة/بوصة**؛ التعرّج (anti-aliasing) متسق بين كل الرموز، فالفرق بين رمزين موثوق أكثر من القيمة المطلقة لرمز واحد.
* **وصلات الهيكل** بعد الترقيق تتأثر بسماكة الخط؛ تُقرأ للمقارنة النسبية فقط، مش كعدد وصلات حقيقي في الرسم الأصلي.
* **`I`** ظهر 1 مرة في 193,091 حرفًا؛ شكله مأخوذ من عمود Capitalised EVA في نفس الرسم.
* **التحقق البصري**: كل قصّة راجعتها بصريًا مقابل الرسم المرجعي، والشبكة المجمّعة بعناوينها في `crops/labelled-grid.png`.
* **مفيش رقم من الذاكرة**: الأعداد من `letters.csv`، والخصائص من `glyph-features.csv`، والوصف النوعي من `crops/<char>.png` المرفقة.

## ٦) الإعادة

```
python3 outputs/2026-12-22-4.6-descriptive/scripts/verify_letters.py
python3 outputs/2026-12-22-4.6-descriptive/scripts/shape_features.py --chart <rendered chart png>
python3 outputs/2026-12-22-4.6-descriptive/scripts/make_readme.py
```

الرسم يُصدَّر بـ`pdftoppm -r 600 -png -f 1 -l 1 eva2_reference.pdf` من الرابط المسجل أعلاه. لا مسارات مطلقة في السكربتات؛ ملف المخزون يُبحث عنه صعودًا من مجلد السكربت.

---

# English

**Status: the descriptive column is built and measured for 26 symbols; the graphical column verifies row by row with 0 differences.**

I recomputed the table from `inputs/ZL3b-n.txt` with the normalisation of `letter_inventory.py` and compared it row by row with `outputs/2026-12-22/4.6-letter-table/letters.csv`: 5,376 lines, 38,206 words, 193,091 characters, 26 distinct symbols on both sides, **0 differences** over all rows and fields, and no symbol present on one side only.

Shapes are measured from the published EVA chart (*EVA Alphabet Font Version 2 Reference*, G. Landini 1997-2004, page 1) rendered at 600 dpi: connected components, enclosed loops, ink ratio, aspect, height fraction, vertical and horizontal symmetry (IoU against the mirror and the flip), ink centroid, and skeleton endpoints and branch pixels after Zhang-Suen thinning. Two symbols are separated by the number of the ten features that differ; the result is 26 distinct vectors out of 26 with 0 collisions, closest pair `n`/`b` at distance 6.

Feature order: components · loops · ink ratio · aspect · height fraction · sym_v · sym_h · cent_y · free ends · branch pixels

| symbol | count | written description | the ten features | nearest | features that differ |
|---|---:|---|---|---|---|
| o | 25,619 | small closed loop, no tail, no free end | 1 · 1 · 0.5576 · 1.1053 · 0.2303 · 0.5318 · 0.5478 · 0.5997 · 0 · 34 | I | holes, ink_ratio, aspect, sym_v, sym_h, cent_y, endpoints, branches |
| e | 20,425 | small open curve, no loop | 1 · 0 · 0.4587 · 1.2353 · 0.2048 · 0.3877 · 0.4819 · 0.6308 · 2 · 20 | b | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| y | 17,879 | loop on top with a descender curling left | 1 · 1 · 0.3696 · 0.6494 · 0.4667 · 0.4359 · 0.1035 · 0.6491 · 1 · 82 | a | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| h | 17,613 | descender with a crossbar and a curl to the right | 1 · 0 · 0.4599 · 1.6154 · 0.2364 · 0.4196 · 0.4107 · 0.5905 · 3 · 8 | I | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| a | 14,818 | one loop with a tail curling up to the right | 1 · 1 · 0.4524 · 1.3 · 0.2424 · 0.415 · 0.3559 · 0.6252 · 1 · 31 | u | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| d | 13,215 | two stacked loops with no free end | 1 · 2 · 0.4651 · 0.6528 · 0.4364 · 0.3985 · 0.2653 · 0.5472 · 0 · 83 | f | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, endpoints, branches |
| c | 13,087 | wide open curve with a bar at the top right | 1 · 0 · 0.4177 · 2.0811 · 0.2242 · 0.3106 · 0.4066 · 0.5785 · 3 · 17 | I | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| i | 11,872 | short slanted dash, no loop, no branching | 1 · 0 · 0.4072 · 1.0312 · 0.1939 · 0.1895 · 0.1911 · 0.6245 · 2 · 24 | e | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| k | 10,970 | two verticals joined at the top with a loop at the top right | 1 · 1 · 0.4436 · 0.566 · 0.6386 · 0.2736 · 0.5483 · 0.409 · 3 · 30 | l | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| l | 10,658 | one loop with a short tail up to the right | 1 · 1 · 0.401 · 0.5652 · 0.4182 · 0.3824 · 0.2664 · 0.5968 · 3 · 53 | k | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| r | 7,595 | horizontal bar with a descender curling right | 1 · 0 · 0.3079 · 0.5652 · 0.5576 · 0.2275 · 0.1869 · 0.4332 · 3 · 58 | c | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| s | 7,356 | open S-shaped curve, no loop | 1 · 0 · 0.3418 · 0.5495 · 0.5515 · 0.3371 · 0.2857 · 0.4244 · 2 · 43 | e | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| t | 6,908 | two verticals joined at the top with two loops | 1 · 2 · 0.32 · 0.8273 · 0.6667 · 0.5076 · 0.3884 · 0.3279 · 2 · 80 | d | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, endpoints, branches |
| n | 6,186 | open hook to the right, no loop | 1 · 0 · 0.3569 · 0.7368 · 0.4606 · 0.2502 · 0.3859 · 0.4772 · 2 · 74 | b | ink_ratio, aspect, sym_v, sym_h, cent_y, branches |
| q | 5,435 | cross shape with a stem and a descender | 1 · 1 · 0.2491 · 0.9125 · 0.4819 · 0.5276 · 0.2196 · 0.547 · 2 · 39 | z | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| p | 1,643 | tall stem with a loop at the top right and a bar | 1 · 3 · 0.3307 · 0.7059 · 0.7212 · 0.2177 · 0.2757 · 0.2906 · 2 · 58 | e | holes, ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| m | 1,071 | loop with a descender curling left | 1 · 1 · 0.3439 · 0.6136 · 0.5333 · 0.2958 · 0.2295 · 0.5337 · 3 · 129 | k | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| f | 483 | tall stem with a loop at the top right and a bar, taller than p | 1 · 2 · 0.2836 · 0.6341 · 0.7455 · 0.1805 · 0.2969 · 0.3274 · 3 · 26 | c | holes, ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| g | 154 | two loops with a descender curling left | 1 · 2 · 0.3581 · 0.59 · 0.6061 · 0.2995 · 0.1978 · 0.5605 · 1 · 111 | j | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| x | 41 | two crossing diagonals with a bar | 1 · 0 · 0.4427 · 1.1333 · 0.2711 · 0.7353 · 0.2764 · 0.5741 · 4 · 30 | c | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, endpoints, branches |
| v | 15 | caret: two strokes meeting at the top | 1 · 0 · 0.4379 · 1.4828 · 0.1758 · 0.8109 · 0.1895 · 0.6107 · 2 · 14 | e | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| b | 15 | loop at the bottom with a stem rising to the left | 1 · 0 · 0.3952 · 0.6842 · 0.4606 · 0.3678 · 0.3996 · 0.5002 · 2 · 71 | n | ink_ratio, aspect, sym_v, sym_h, cent_y, branches |
| j | 14 | two loops with a hook up to the right | 1 · 2 · 0.4772 · 0.7846 · 0.3939 · 0.2491 · 0.5234 · 0.5303 · 1 · 92 | g | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| u | 9 | small loop with a curl to the left | 1 · 1 · 0.384 · 0.88 · 0.4545 · 0.228 · 0.2827 · 0.5214 · 1 · 58 | a | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| z | 9 | loop with a slanted stroke | 1 · 1 · 0.4168 · 0.9636 · 0.3416 · 0.1599 · 0.3721 · 0.5593 · 2 · 27 | q | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |
| I | 1 | capital form: top bar with a short stem and a curl | 1 · 0 · 0.4556 · 1.3421 · 0.2303 · 0.5684 · 0.3399 · 0.5686 · 3 · 10 | c | ink_ratio, aspect, height_frac, sym_v, sym_h, cent_y, branches |

Limits: the measurements describe the reference chart, which defines each EVA shape, not a manuscript photograph; the manuscript hand varies. Skeleton branch counts depend on stroke thickness and are used for relative comparison only. `I` occurs 1 times in 193,091 characters and is taken from the Capitalised EVA column of the same chart. Every crop was checked visually against the chart; the labelled grid is `crops/labelled-grid.png`. No number is typed by hand: counts come from `letters.csv`, features from `glyph-features.csv`, both produced by the scripts.

