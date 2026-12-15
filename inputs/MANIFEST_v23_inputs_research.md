# v23 — بحث المدخلات (١٤ ديسمبر ٢٠٢٦)

مفيش تشغيل لأي pipeline. مفيش تواصل مع أي حد. كل الأرقام تحت محسوبة على الملفات اللي جنب المانيفست ده.

## جدول الملفات (بايت / SHA-256)

| الملف | بايت | SHA-256 |
|---|---:|---|
| dante_petrocchi_commedia_raw.txt | 559,902 | 0ddcc1b09fb79716dab6284702b4b1a32d57d797f9f8d3c0e8bbc224afd9cbb6 |
| dante_petrocchi_commedia_clean_A.txt | 504,361 | a30bd4167b1e9cc9e5803fad23cdefc016507d15bf82b48e32daf7f03f0c83fb |
| dante_petrocchi_commedia_clean_B.txt | 504,401 | 5d55e0b73c6de30b9a8c1cebd4df3730f01b2c2abec0ec9a4ff52668606736fa |
| dante_petrocchi_commedia_clean_C.txt | 504,403 | 5bf6f602673a83a6ba71c6db02ce83ce5c3d911eedbf3bff95e237ca0e3671e4 |
| dante_petrocchi_commedia_clean_D.txt | 504,397 | a14cf6079a71b2c97c6819ee7c4978de2b11415fda34675503e20294f7a26cd1 |
| manzoni_1840_clean_A.txt | 1,239,471 | 753dcfb20b5aad0285ebfd799aeb64849e3091b0e767e4c0588196ef2b97edf5 |
| manzoni_1840_clean_B.txt | 1,239,688 | 15a357d4c492a6379340075c8e6cb12baa2fd7846742666db13bc625c91e27ef |
| manzoni_1840_clean_C.txt | 1,239,712 | 1a6ae678c236543a2fc9f2cbc11f557b765a7aa8fa627003641bfed2645cd8ea |
| manzoni_1840_clean_D.txt | 1,239,673 | cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678 |
| manzoni_1840_clean_D_with_notes.txt | 1,241,426 | 17371d821041212f538586e5301048470f945f78586dc29cdefe2c37bafdda17 |

`manzoni_1840_clean_D.txt` طلع بالبايت والهاش بتوع النسخة المقفولة في v22 بالحرف: 1,239,673 / cc8dcb36…b947678. يعني نفس الـpipeline ونفس القاعدة.

## ١) دانتي — الطبعة المسمّاة

**الطبعة:** Dante Alighieri, *La Commedia secondo l'antica vulgata*, a cura di **Giorgio Petrocchi**, **Edizione Nazionale a cura della Società Dantesca Italiana**, vol. VII, 1-4, **Milano: Arnoldo Mondadori, 1966-1967**.

**سلسلة التوثيق للنص الرقمي:**
- Princeton, *E-Texts of Dante's Works* (Otfried Lieberknecht)، صفحة https://dante.princeton.edu/pdp/da_e.htm بتقول بالحرف إن الطبعة الحرجة الموصى بيها هي Petrocchi 1966-67، وإن "the recommended electronic version of Petrocchi's critical text is the one supplied by **William I. Johnston**"، وإن Johnston استخدم كأصل إلكتروني الطبعة الأولى من نص LiberLiber و"carefully proofread and adjusted it to the 1966-67 Mondadori edition".
- النص نفسه على موقع Johnston: https://www.fleetingimage.com/wij/dante/index.html (١٠٠ صفحة أنشودة HTML + ملفات نصية).
- LiberLiber نسخة تانية من نفس النص، وفيها بيان المصدر بنفس الحرف: https://www.liberliber.eu/mediateca/libri/a/alighieri/la_divina_commedia/html/index.htm ("Le opere di Dante Alighieri" Edizione Nazionale… Petrocchi, 3 volumi, A. Mondadori, Milano, 1966-67).

**الملفات اللي نزّلتها (روابط + حجم + هاش):**

| الرابط | بايت | SHA-256 |
|---|---:|---|
| https://www.fleetingimage.com/wij/dante/inferno-8.txt | 179,067 | dfef4b4ca8297b62a4b90000a574d52ffb307b19ba3dc135e89d941c92ad440b |
| https://www.fleetingimage.com/wij/dante/purgatorio-8.txt | 179,601 | 06d5c92afaf86a1339281e74090ad759ba05fdc369513c39543f51552863e979 |
| https://www.fleetingimage.com/wij/dante/paradiso-8.txt | 176,520 | bbd0f7ae31c52b6ae0466805eb375d7bacdaa1650f6e8648897ca4b13a32db93 |
| https://www.fleetingimage.com/wij/dante/commedia.zip | 357,737 | c7e50b60066ba45d6ab71444585e16e3169ca83a417685c3764606024c487e9f |

النص كامل: ١٠٠ أنشودة، **١٤,٢٣٣ سطر شعر** (العدد القانوني، مطابق بالحرف). الترميز CP1252 (بعد التحويل UTF-8). الملفات فيها في الآخر جدول "TAVOLA DEI CARATTERI SPECIALI" وبيان الطبعة — اتشالوا من النص النظيف وموجودين في raw.

**محاولات المصادر السبعة — كل محاولة ونتيجتها:**

| المصدر | الرابط | اللي حصل | النتيجة |
|---|---|---|---|
| Dartmouth Dante Project | https://dante.dartmouth.edu/ | ٤ محاولات (curl https، curl http، أداة جلب مرتين) | الاتصال مقطوع (connection reset / CRAWL_UNKNOWN_ERROR). الموقع الخلف ليه https://dantelab.dartmouth.edu/resources بيوصفه كقاعدة بحث في ٧٥+ تعليق + نص Petrocchi، **مفيش تنزيل نص**. |
| Biblioteca Italiana | http://www.bibliotecaitaliana.it/ | الصفحة الرئيسية بتفتح (Sapienza)، الكتالوج تطبيق JS، /opere مابيرجعش نتيجة من السيرفر | ماتحلّش — محتاج جلسة متصفح. مفيش رابط سجل لدانتي اتأكد. |
| Internet Archive | https://archive.org/advancedsearch.php?q=title:(divina commedia) | ١,٤٨٥ نتيجة؛ طلعت طبعات مسمّاة بنص OCR: Vandelli (testo critico) https://archive.org/details/LaDivinaCommediaTestoCriticoACuraDiGiuseppeVandelli (divina-commedia-vandelli_djvu.txt 576,969 بايت)؛ Casella 1923 Bologna Zanichelli ladivinacommed1923dantuoft (798,539)؛ Scartazzini 1874 Leipzig Brockhaus ladivinacom03dant (4,171,313)؛ Scartazzini 1900 ladivinacommedi81aliggoog (3,484,717) | أيوه: سكان + نص OCR لطبعات مسمّاة. جودة الـOCR ماتقاستش. |
| LiberLiber | https://liberliber.it/autori/autori-a/dante-alighieri/la-divina-commedia-edizione-petrocchi/ | liberliber.it بيحجب الجلب الآلي (Cloudflare "Just a moment…") | اتحلّت من مرآة liberliber.eu (فوق): نفس نص Petrocchi + بيان المصدر. |
| Perseus | https://www.perseus.tufts.edu/hopper/collection?collection=Perseus:collection:Greco-Roman | صفحة المجموعة بتعدّ الكلمات باللغة: **Italian 178 كلمة** في المجموعة كلها | مفيش دانتي على Perseus أصلاً. |
| Google Books | https://books.google.com/books?id=qAAsAAAAMAAJ | السجل: "La divina commedia di Dante Alighieri, Volume 1"، **Francesco Pagnoni, 1816**، نسخة New York Public Library، متصوّرة 24 Feb 2007 | سكان بس؛ الصفحة مافيهاش تنزيل، ومفيش نص رقمي. |
| ويكي مصدر الإيطالي | https://it.wikisource.org/wiki/Divina_Commedia | ١٠٠ صفحة مكتوبة يدوي مش تصحيح صفحات، الترويسة "XIV secolo"، الجودة 75% | **مفيش طبعة مطبوعة مسمّاة** — وده اللي كان مثبّت في v22. |

## ٢) مانزوني — إثبات السكان

- صفحة الفهرس: https://it.wikisource.org/wiki/Indice:I_promessi_sposi_(1840).djvu — الحقول بالحرف: `Editore=Tip. Guglielmini e Redaelli`، `Città=Milano`، `Anno=1840`، `Illustratore=Francesco Gonin`، `Qualità=100%`، `Fonte={{IA|IPromessiSposiStoriaMilaneseDelSecoloXviiScopertaERifattaDa}}`، والعنوان الأصلي "Edizione riveduta dall'autore".
- ملف الكومونس: File:I promessi sposi (1840).djvu — 58,740,976 بايت، Credit: Internet Archive.
- بند الإنترنت أرشيف: IPromessiSposiStoriaMilaneseDelSecoloXviiScopertaERifattaDa — العنوان "…Milano, dalla tipografia Guglielmini e Redaelli"؛ الملفات: djvu 58,794,530، pdf 61,605,103، djvu.txt 1,656,157، jp2.zip 1,099,082,253. **مفيش حقول scanner/operator/sponsor** في الميتاداتا، يعني مش معروف مين عمل السكان الأصلي.

**نسخ تانية لنفس الطبعة على الإنترنت أرشيف** (لو عايزين سكان أنضف): india.history.resource.100536، bub_gb_90vjmNfAnnwC، ipromessisposis22manzgoog — كلها Guglielmini e Redaelli 1840. وفيه طبعات ١٨٤٣ تانية (Meline Cans بروكسل، Stassin et Xavier باريس) — مش الطبعة المصحّحة ١٨٤٠.

**أنضف نسخة متاحة للنص:** نص ويكي مصدر نفسه، لأنه موسوم 100% "riletto e controllato" على السكان (مش OCR خام).

## ٣) الحروف j k w x y والحواشي — النسختين بالأرقام

**تحذير لازم يتقرأ الأول:** النسخة المقفولة في v22 (222,056 كلمة) مش مطبّق عليها `CORPUS_DROP_RULE` ("أي كلمة فيها j/k/w/x/y تتحذف بالكامل"). اللي مطبّق فعلاً هو **حذف الحروف j k w x y من جوه الكلمة** وسيب الباقي (D). الدليل: إعادة الحساب بالقاعدة دي طلعت نفس البايت ونفس الهاش بالحرف (1,239,673 / cc8dcb36…). لو اتطبّق DROP_RULE حرفياً الرقم يبقى 222,023 (−33).

| الحالة | كلمات | صيغ مختلفة | بايت |
|---|---:|---:|---:|
| **D** حذف الحروف من جوه الكلمة (المطبّق في v22) | 222,056 | 19,083 | 1,239,673 |
| **C** الحروف تفضل حروف (الأبجدية تبقى 26) | 222,058 | 19,089 | 1,239,712 |
| **A** الكلمة اللي فيها أي حرف منهم تتحذف كلها (DROP_RULE حرفياً) | 222,023 | 19,064 | 1,239,471 |
| **B** الحروف تبقى فواصل (الكلمة تتقسم) | 222,071 | 19,083 | 1,239,688 |

الفرق بالظبط: ٣٥ كلمة فيها حرف من الخمسة (٢٥ صيغة): ayamonte, dexterae, ex, excelencia, excelsi, exercicio, extra, hynojosa, indizj, jerlaltro, juan, juicio, jure, maxima, maximum, mejor, ox, rey, subjectis, testimonj, vox, wallenstein, xiii, y, ya.
D→A: −33 كلمة، −19 صيغة. D→B: +15 كلمة، 0 صيغة. D→C: +2 كلمة، +6 صيغ.

**دانتي بنفس الأربع حالات (نص Petrocchi):**

| الحالة | كلمات | صيغ مختلفة | بايت |
|---|---:|---:|---:|
| D | 101,602 | 12,614 | 504,397 |
| C | 101,602 | 12,614 | 504,403 |
| A | 101,596 | 12,608 | 504,361 |
| B | 101,606 | 12,615 | 504,401 |

دانتي فيه ٦ كلمات بس بالحروف دي: aegypto, excelsis, exitu, jausen, joi, vexilla. عشان كده الفرق بين الحالات صغير جداً (١٠ كلمات بين A و B). على نسخة ويكي مصدر القديمة الأرقام كانت 101,602 (A عندهم) و101,606 (B).

**الحواشي (مانزوني):**

| الحالة | كلمات | صيغ مختلفة | بايت |
|---|---:|---:|---:|
| بدون حواشي (المقفول) | 222,056 | 19,083 | 1,239,673 |
| بالحواشي | 222,342 | 19,169 | 1,241,426 |

الفرق: **+٢٨٦ كلمة، +٨٦ صيغة، +١,٧٥٣ بايت**. الحواشي ٢٦ حاشية في ٦ فصول (IX, XII, XXVIII, XXXI, XXXII, XXXVII)، ٣٢ سطر، كلها إحالات ببليوغرافية (Ripamonti, Tadino, Rivola, Verri…) — مفيش ولا حاشية لغوية في الطبعة دي.

## ٤) الأوراق المركبة — التمثيلين (من غير أي قاعدة)

المصدر: صفحات الأحياز q01…q20 على voynich.nu، وكل صفحة بتوصّف نفسها بجملة في "General description".

التمثيل الأول (folio + علامة زائد) زي ما هو في section-map.csv:

| folio | section (بالزائد) |
|---|---|
| f1 | herbal+text-only |
| f57 | herbal+cosmological |
| f66 | herbal+text-only |
| f67 | astronomical+cosmological |
| f68 | astronomical+cosmological |
| f70 | cosmological+zodiac |
| f76 | biological+text-only |
| f85 | cosmological+text-only |
| f86 | cosmological+text-only |
| f116 | recipes+unclassified |

التمثيل التاني (صفحة بصفحة) زي ما هو في section-map-pages.csv:

| folio | الصفحات وقسم كل واحدة |
|---|---|
| f1 | f1r text-only · f1v herbal |
| f57 | f57r herbal · f57v cosmological |
| f66 | f66r text-only · f66v herbal |
| f67 | f67r1 astronomical · f67r2 astronomical · f67v1 astronomical · f67v2 cosmological |
| f68 | f68r1 astronomical · f68r2 astronomical · f68r3 astronomical · f68v1 cosmological · f68v2 astronomical · f68v3 cosmological |
| f70 | f70r1 cosmological · f70r2 cosmological · f70v1 zodiac · f70v2 zodiac |
| f76 | f76r text-only · f76v biological |
| f85 | f85r1 text-only · f85r2 cosmological |
| f86 | f86v3 cosmological · f86v4 cosmological · f86v5 text-only · f86v6 text-only |
| f116 | f116r recipes · f116v unclassified |

ملاحظتين تسجيل مش توصية: (١) ترتيب الصفحات في ملف الـpages القديم كان r1, r2, v2, v1 لـf67 و v3, v2, v1 لـf68 — نفس المجموعة، ترتيب مختلف، فالمجموع واحد. (٢) f116v هي الصفحة الوحيدة اللي وصفها "follows none of the standard patterns" وبتظهر unclassified.

## ٥) اللي لسه مفتوح

- طبعة دانتي: Petrocchi جاهزة بأرقامها. لو نورا عايزة طبعة تانية مسمّاة، البدائل المتاحة بنص OCR: Vandelli (testo critico 1921)، Casella 1923، Scartazzini 1874/1900.
- قاعدة j k w x y: أربع حالات بالأرقام، والقرار بتاعها لسه عندها.
- الحواشي: ٢٨٦ كلمة، القرار لسه عندها.
- الأوراق المركبة: التمثيلين مسجّلين، مفيش قاعدة مقترحة.
- Biblioteca Italiana لسه ماتحلّتش (محتاج متصفح).
