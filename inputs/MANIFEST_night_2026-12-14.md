# MANIFEST — مدخلات ليلة ١٤ ديسمبر

اتولد الملف ده الساعة 12:00 بتوقيت القاهرة يوم 2026-12-15 من البايتات الفعلية للملفات المرفقة (مش من الذاكرة). كل هاش هنا محسوب على الملف المرفق نفسه.

| الملف | المسار المقترح في المستودع | الحجم (بايت) | sha256 | إيه ده | المصدر |
|---|---|---|---|---|---|
| ZL3b-n.txt | inputs/ZL3b-n.txt | 411,671 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` | نص ZL3b (EVA) للمخطوط كامل — المصدر الوحيد لكل أرقام المخطوط | https://www.voynich.nu/data/ZL3b-n.txt |
| dante_clean_v1.txt | inputs/dante_clean_v1.txt | 504,406 | `45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8` | دانتي Divina Commedia بعد clean_v1 (خط الأساس الإيطالي + موديل 4-gram) | main repo inputs/ (هاش مطابق للمذكور في أمر التشغيل) |
| manzoni_promessi_sposi_1840_clean_v1-76233f8f.txt | inputs/manzoni_promessi_sposi_1840_clean_v1.txt | 1,239,673 | `cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678` | مانزوني 1840 بعد clean_v1 (المرجع الصارم 84.30%) | main repo inputs/ (وصل كمرفق) |
| 1000-0.txt | inputs/raw/1000-0.txt | 578,186 | `6c69b19ca238b09d946ae89fa6af8c18cc524093d70d3717e06cd9dcbcd4eb3b` | ملف Gutenberg 1000 الخام (مصدر دانتي قبل التنظيف) | https://www.gutenberg.org/files/1000/1000-0.txt |
| it_50k.txt | inputs/it_50k.txt | 653,205 | `bb96cdcb56d28342c1e909db6b2525448b7767136b7e86a2ccc649a1be66fc19` | قايمة تكرارات إيطالي 50,000 مدخل (hermitdave FrequencyWords) — المرجع اللغوي لكل الفروع | https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/it/it_50k.txt |
| gall1.html | inputs/latin/gall1.html | 67,999 | `01be6f2ca4118d552a83ad55df7e9fb77e91247166a797e534ac29ce845d4d1f` | قيصر، De Bello Gallico 1 (خام HTML من Latin Library) | thelatinlibrary.com |
| gall2.html | inputs/latin/gall2.html | 36,309 | `b8e4aae19e0b479779c693ca8d1fa82714c7bec5325652b1ea97b5edbafe1f01` | قيصر، Gallico 2 | thelatinlibrary.com |
| gall3.html | inputs/latin/gall3.html | 31,961 | `c7dbe5c566c434aa6d2eb6b291d680ede3a6ccbd9cc068f78da2918566aa7558` | قيصر، Gallico 3 | thelatinlibrary.com |
| gall4.html | inputs/latin/gall4.html | 39,830 | `65724fe8f29632506569d3a39119f71e2c9cb787fc333c4f81a37b3d4883fbe3` | قيصر، Gallico 4 | thelatinlibrary.com |
| gall5.html | inputs/latin/gall5.html | 65,242 | `995f2c93124fedb6960a629790cf58bb7777342a7d15c05b562bb7cfbcc05401` | قيصر، Gallico 5 | thelatinlibrary.com |
| gall6.html | inputs/latin/gall6.html | 48,476 | `8545a77f6f6d214f4002f17e5ee085bb7d261ff48eef56799de55425d17dae3c` | قيصر، Gallico 6 | thelatinlibrary.com |
| gall7.html | inputs/latin/gall7.html | 103,089 | `980f8aacea57f31e3305b4ed7bda4868a3f6015fe595b9d0634d98a32ff02832` | قيصر، Gallico 7 | thelatinlibrary.com |
| gall8.html | inputs/latin/gall8.html | 58,391 | `aad4109fcb0a78ca60693ba47fcec7e9e2fbee469bb366b9bfe4eef4638290c2` | قيصر، Gallico 8 | thelatinlibrary.com |
| vergil_aen1.html | inputs/latin/vergil_aen1.html | 59,283 | `53e2e01184ca4474823f4204414e41c48df562ef8f208c31ddec70d61b6b577d` | فيرجيل، Aeneid 1 — متن التدريب ومعايرة polyalphabetic Latin | thelatinlibrary.com |

**الإجمالي:** 14 ملف، 3,897,721 بايت.

## مدخلات مواصفات (مش بيانات)

`inputs/specs/instinct-homophonic-v1b-cb1ff1fe.md` · `inputs/specs/gpt-transposition-v1-23017b95.md` · `inputs/specs/claude-polyalphabetic-latin-v1-fa704310.md` — مواصفات الفروع التلاتة زي ما وصلت من main. هاشاتها في الرسالة المرفقة معاها.

## مش موجود عندي (وما استخدمتهوش)

- **IT2a** — مفيش أي نسخة عندي، ولا استخدمته في أي تشغيل الليلة.
- **section-map.csv** و **section-map-pages.csv** — مش موجودين. تشغيل الليلة كله اتعمل على ZL3b مباشرة بقاعدة قراءة واحدة (loci من نوع @P0 و+P0، ≥4 كلمات في السطر)، من غير أي خريطة أقسام.
- **MANIFEST_v22_inputs.md** — مفيش نسخة أصلية عندي؛ الملف ده هو اللي ولّدته دلوقتي بدلها.

## ملفات فشلت ومش مرفوعة

- `latin/cicero_oratio1.html` و `latin/sallust_catilina.html` — 696 بايت لكل واحد، وصفحة الخطأ «Pagina amissa» من Latin Library. مش مدخلات.
- `latin/la_50k.txt` و `latin/la_full.txt` — 14 بايت لكل واحد، فاضيين. محاولة سحب قايمة تكرارات لاتيني فشلت، فالمعايرة اتعملت على قيصر وفيرجيل مباشرة.
