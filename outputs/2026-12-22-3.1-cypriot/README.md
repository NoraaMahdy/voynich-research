# 3.1 — كوربس قبرصي مقطعي · Cypriot syllabic corpus — 2026-12-22

**الحكم: صالح كضابط — 1,209 كلمة، 4,122 مقطعًا.**

الملفات: `PREREG.md` (القاعدة قبل التشغيل) · `scripts/build_cypriot.py` · `data/cypriot-syllabic.txt` (الكوربس كما في المصدر) · `data/cypriot-syllabic-normalized.txt` (بلا علامات التشكيل) · `data/MANIFEST.json` · `data/igxv-ids.txt` (قائمة النقوش الـ1,509) · `results/cypriot-counts.json`

## المصدر

* **Inscriptiones Graecae XV (Cyprus)، النسخة الرقمية** — Berlin-Brandenburgische Akademie der Wissenschaften، `https://telota.bbaw.de/ig/`، وكل نقش له EpiDoc XML على `https://telota.bbaw.de/ig/api/xml/<IG-Nummer>`.
* **الترخيص: CC BY 4.0** مكتوب في كل ملف، وشرطه الرجوع لصفحة الطبعة.
* الاتنين اتجابوا **٢٢ ديسمبر ٢٠٢٦، ٦:٣٤–٦:٣٦ م EET**: 1,509 نقشًا، 6.5 ميجابايت، ولا ملف فاضي.
* **مصدر مرفوض**: قاعدة **PASP** (Dataverse، DOI 10.18738/T8/GDUFXG، CC0) — فهرس وصفي (رقم، نوع، مكان، تاريخ، مادة) **بلا نصوص**، فمش كوربس. **مجموعة pyaegean** المرفقة (178 نقشًا، 622 كلمة خام) أصغر من الحد، فاتستخدمت **للتحقق المتقاطع** مش كمصدر.

## القاعدة (من PREREG، مكتوبة قبل التشغيل)

النص من `div[@type="edition"]`، سطور عند `<lb>`، كلمات بالمسافات. كلمة مقطعية = فيها شرطة، كل مقاطعها حروف لاتينية (مع علامات النقط)، ومفيش حرف يوناني. المقطع = القطعة بين الشرطتين، والقطع اللي فيها `..` أو `.` أو أقواس **تُسقط** كفجوة. كلمة بعد الإسقاط بقالها أقل من مقطعين تُسقط.

**الترميز**: سطر لكل جزء (fragment)؛ الكلمات بمسافة واحدة؛ المقاطع داخل الكلمة بشرطة `-`، **رمز واحد لكل مقطع**. ملفان منهم الـXML فيهم خطأ تركيبي (mismatched tag) فاتقروا بمسار احتياطي (نص بلوك الـedition بلا وسوم) — ده زوّد نقشًا واحدًا وكلمتين.

## الأرقام

| البند | العدد |
|---|---|
| نقوش IG XV اللي اتجابت | 1,509 |
| نقوش فيها نص مقطعي | 390 |
| أجزاء (سطور) في الكوربس | 452 |
| **كلمات** | **1,209** |
| مقاطع | 4,122 |
| مقاطع مختلفة (كما في المصدر) | 107 |
| مقاطع مختلفة (بلا تشكيل) | **57** |
| أقل/أكثر كلمات في نقش | 1 / 47 |

أكثر المقاطع تكرارًا بعد إزالة التشكيل: se 278 · i 237 · ti 174 · ta 171 · o 169 · to 164 · ko 164 · a 160.
الـ57 مقطعًا المختلفة بعد إزالة التشكيل مطابقة لحجم الأبجدية المقطعية القبرصية المعتاد (~55–57 علامة)؛ الـ107 قبل الإزالة سببها تنويعات النقط (ọ ẹ) في الطبعة.

**تحقق متقاطع**: من 252 كلمة مختلفة في مجموعة pyaegean المرفقة، **210 (83.3%)** موجودة في كوربسي. الـ42 الباقية معظمها فيها أقواس تحريرية (`ku-pa-<ra>-ko-ra-se`، `[e-mi]`) بتسقط بقاعدتي، والباقي فروق في قراءات الأجزاء.

## الحكم

**صالح كضابط** (≥1000 كلمة): 1,209 كلمة، 4,122 مقطعًا، 57 مقطعًا مختلفًا. المصدر منشور ومرخّص (CC BY 4.0) ومسجل بالرابط والتاريخ والعدد والبصمة في `MANIFEST.json`.

**ملاحظة على حجم اللغة نفسها**: من 1,509 نقشًا في IG XV، 390 بس فيها نص مقطعي — الباقي يوناني أبجدي. يعني القبرصي المقطعي بطبيعته محدود (النقوش الباقية قليلة)، والـ1,209 كلمة دي هي المتاح من الطبعة الرقمية كلها، مش عيّنة منها.

## الإعادة

```
python3 outputs/2026-12-22-3.1-cypriot/scripts/build_cypriot.py --xml-dir DIR
```
`DIR` مجلد فيه XMLs النقوش بأسماء `<IG-Nummer>.xml` (القائمة في `data/igxv-ids.txt`، والتحميل من `https://telota.bbaw.de/ig/api/xml/<IG-Nummer>`). الكوربس الناتج والمانيفست في `data/`. لا مسارات مطلقة، والمسارين (جذر الريبو / جوّه scripts/) بيعطوا نفس البايتات.

---

# English

**Verdict: valid as a control — 1,209 words, 4,122 syllables.**

Files: `PREREG.md` (rules fixed before the run), `scripts/build_cypriot.py`, `data/cypriot-syllabic.txt` (as published), `data/cypriot-syllabic-normalized.txt` (diacritics stripped), `data/MANIFEST.json`, `data/igxv-ids.txt`, `results/cypriot-counts.json`.

## Source

* **Inscriptiones Graecae XV (Cyprus), digital edition**, Berlin-Brandenburgische Akademie der Wissenschaften, `https://telota.bbaw.de/ig/`; each inscription has an EpiDoc XML at `https://telota.bbaw.de/ig/api/xml/<IG-Nummer>`.
* **Licence CC BY 4.0**, stated in every file, with the requirement to link back to the edition.
* Harvested **22 Dec 2026, 18:34-18:36 EET**: 1,509 inscriptions, 6.5 MB, no empty files.
* **Rejected source**: the **PASP database** (Dataverse, DOI 10.18738/T8/GDUFXG, CC0) is a descriptive catalogue (number, type, place, date, material) with **no texts**, so not a corpus. The **pyaegean** bundled subset (178 inscriptions, 622 raw words) is below the threshold and was used as a **cross-check** instead.

## Rules (from PREREG, fixed before the run)

Text from `div[@type="edition"]`, lines at `<lb>`, words at whitespace. A syllabic word has at least one hyphen, all syllables are Latin letters with diacritics, and no Greek character. A syllable is a hyphen-separated piece; pieces with `..`, `.` or brackets are dropped as lacunae; a word left with fewer than two syllables is dropped. Encoding: one line per fragment, words separated by one space, syllables joined by `-`, one symbol per syllable. Two files carry malformed XML (mismatched tag) and were read through a fallback that strips the edition block; that added one inscription and two words.

## Numbers

| Item | Count |
|---|---|
| IG XV inscriptions harvested | 1,509 |
| inscriptions with syllabic text | 390 |
| fragments (lines) in the corpus | 452 |
| **words** | **1,209** |
| syllables | 4,122 |
| distinct syllables as published | 107 |
| distinct syllables without diacritics | **57** |
| fewest/most words in one inscription | 1 / 47 |

Most frequent syllables after stripping diacritics: se 278, i 237, ti 174, ta 171, o 169, to 164, ko 164, a 160. The 57 distinct signs after stripping diacritics match the usual size of the Cypriot syllabary (about 55-57 signs); the 107 before stripping come from the edition's dotted variants (o-dot, e-dot).

**Cross-check**: of the 252 distinct words in the bundled pyaegean subset, **210 (83.3%)** occur in this corpus. Most of the remaining 42 carry editorial brackets (`ku-pa-<ra>-ko-ra-se`, `[e-mi]`) that the rules drop; the rest are reading differences.

## Verdict

**Valid as a control** (>= 1000 words): 1,209 words, 4,122 syllables, 57 distinct signs. The source is published and licensed (CC BY 4.0) and recorded with URL, date, counts and hash in `MANIFEST.json`.

**Note on the size of the language itself**: of the 1,509 inscriptions in IG XV only 390 carry syllabic text, the rest being alphabetic Greek. Cypriot syllabic is inherently small, and these 1,209 words are everything the digital edition holds, not a sample of it.

## Reproducing

```
python3 outputs/2026-12-22-3.1-cypriot/scripts/build_cypriot.py --xml-dir DIR
```
`DIR` holds the inscription XMLs named `<IG-Nummer>.xml` (the list is in `data/igxv-ids.txt`; download from `https://telota.bbaw.de/ig/api/xml/<IG-Nummer>`). The corpus and manifest land in `data/`. No absolute paths; the two invocation paths (repo root, inside `scripts/`) give the same bytes.
