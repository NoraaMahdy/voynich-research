AUTHOR: Instinct

# إحصاء وصفي للتفريغ حسب الصفحة والقسم

تاريخ التشغيل المسجل: 2026-12-23. لا يتضمن هذا الملف اختبار فرضية أو تفسيرًا.

## الملفات والبصمات

| الملف | SHA-256 |
|---|---|
| `inputs/ZL3b-n.txt` | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| `inputs/section-map.csv` | 7cd79ad3118b2c458104ba9b0ffa7c21f649137a18399f692818a584112d8963 |
| `inputs/section-map-pages.csv` | 937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d |
| `scripts/invariants.py` | 49a62e1c02d615f7487a75bfa2f6cc608b23cb653f725fb7d05615a3b3c41dd0 |
| سكربت إعادة العدّ المضمّن أدناه | 68f0562837d009cbc21931ffcbc3c10e429a6275261f14d69f97d36da4e4ea59 |

سجل الطريقة قبل التشغيل هو السكربت المضمّن تحت في نفس الملف. مفيش كوميت prereg منفصل لهذا التشغيل؛ الملف اتدفع مرة واحدة بعد التشغيل.

## تدقيق إسناد الصفحات

| البند | العدد |
|---|---|
| صفوف `section-map-pages.csv` | 227 |
| صفحات التفريغ ذات محدد موضع | 227 |
| صفحات التفريغ بلا تطابق في خريطة الصفحة | 0 |
| صفوف الخريطة بلا خانة قسم | 0 |
| صفوف خريطة لها قسم ولا تظهر في التفريغ | 0 |
| الأسطر الفارغة في التفريغ الخام | 0 |

صفحة الخريطة الموجودة بلا نص في التفريغ: لا يوجد.
التصنيف `unclassified` قيمة قسم صريحة في الخريطة، وليس خانة قسم فارغة.

## الفوليوهات حسب label في `section-map.csv`

الصفحات المختلطة مفصولة في التحليل أدناه حسب `section-map-pages.csv`. الجدول التالي يحفظ labels الفوليوهات كما وردت في ملف الفوليو، ويحدد التركيب من وجود `+`.

| label الفوليو | عدد الفوليوهات | الحالة |
|---|---|---|
| `astronomical+cosmological` | 2 | مركب |
| `biological` | 9 | نقي |
| `biological+text-only` | 1 | مركب |
| `cosmological` | 1 | نقي |
| `cosmological+text-only` | 2 | مركب |
| `cosmological+zodiac` | 1 | مركب |
| `herbal` | 61 | نقي |
| `herbal+cosmological` | 1 | مركب |
| `herbal+text-only` | 2 | مركب |
| `pharmaceutical` | 6 | نقي |
| `recipes` | 12 | نقي |
| `recipes+unclassified` | 1 | مركب |
| `zodiac` | 3 | نقي |

## تعريف العدّ ومحدوديته

تعريف التوكن الحرفي «وحدة مفصولة بمسافة في الملف الخام» لا يصلح كحدّ كلمة في `ZL3b-n.txt`: كلمات EVA في السطور مفصولة بعلامات ترقيم مثل النقطة، لا بمسافة. لذلك عدد التوكنات وفق هذا التعريف الحرفي غير قابل للاستخراج من المصدر كما هو. الجدولان أدناه بديلان تشغيليان معلّمان، مستندان إلى قواعد التطبيع في `scripts/invariants.py::load_zl`، ولا يُقدمان على أنهما تطبيق حرفي لتعريف المسافة الخام.

قواعد التطبيع من `load_zl`: في `[...:...]` يؤخذ الجانب الأول؛ يُحذف محتوى `{...}` و`<...>`؛ تُحذف `@` المتبوعة بأرقام والأرقام؛ `.`, `,`, `-` تُحوّل إلى فواصل؛ ثم تُحذف علامات الترقيم المتبقية وتُطوى المسافات. كل وحدة ناتجة تُحسب توكنًا، والنوع هو سلسلة التوكن كما هي حرفيًا بعد التطبيع. لا يوجد تحويل لحالة الأحرف.

- **أ، كامل النص:** تطبيع كل سطر تفريغ ذي محدد موضع، بلا مرشح `@P0`/`+P0` وبلا شرط أربعة كلمات.
- **ب، عينة البنية:** التطبيع نفسه، لكن فقط لأسطر `@P0` أو `+P0`، وبلا شرط أربعة كلمات.

عدد الصفحات هو عدد صفوف الصفحة في الخريطة، ويظهر معه عدد صفحات التفريغ الفعلية. التوكنات والأنواع لا تُنسب إلى صفحة خريطة لا نص لها.

## أ، كامل النص

| القسم | صفحات بالخريطة | صفحات بها توكنات | التوكنات | الأنواع | أنواع تظهر بقسم آخر | نسبة العبور |
|---|---|---|---|---|---|---|
| `astronomical` | 7 | 7 | 778 | 559 | 345 | 61.72% |
| `biological` | 19 | 19 | 6326 | 1471 | 848 | 57.65% |
| `cosmological` | 12 | 12 | 2324 | 1136 | 678 | 59.68% |
| `herbal` | 129 | 129 | 10905 | 3539 | 1393 | 39.36% |
| `pharmaceutical` | 16 | 16 | 2561 | 1138 | 665 | 58.44% |
| `recipes` | 25 | 25 | 11642 | 3277 | 1472 | 44.92% |
| `text-only` | 6 | 6 | 2354 | 977 | 686 | 70.21% |
| `unclassified` | 1 | 1 | 2 | 2 | 2 | 100.00% |
| `zodiac` | 12 | 12 | 1314 | 764 | 424 | 55.50% |

## ب، أسطر `@P0` / `+P0` فقط

| القسم | صفحات بالخريطة | صفحات بها توكنات | التوكنات | الأنواع | أنواع تظهر بقسم آخر | نسبة العبور |
|---|---|---|---|---|---|---|
| `astronomical` | 7 | 5 | 183 | 152 | 113 | 74.34% |
| `biological` | 19 | 19 | 5835 | 1362 | 777 | 57.05% |
| `cosmological` | 12 | 4 | 179 | 140 | 113 | 80.71% |
| `herbal` | 129 | 127 | 10566 | 3438 | 1256 | 36.53% |
| `pharmaceutical` | 16 | 16 | 2304 | 946 | 579 | 61.21% |
| `recipes` | 25 | 25 | 11585 | 3256 | 1318 | 40.48% |
| `text-only` | 6 | 6 | 2126 | 903 | 627 | 69.44% |
| `unclassified` | 1 | 0 | 0 | 0 | 0 | غير متاح (0 نوع) |
| `zodiac` | 12 | 0 | 0 | 0 | 0 | غير متاح (0 نوع) |

## الفرق الوصفي، أ ناقص ب

لا توجد عتبة محددة لتعريف «قريب»؛ لذلك يُعرض الفرق العددي فقط. فرق النسبة بالنقاط المئوية.

| القسم | فرق التوكنات | فرق الأنواع | فرق الأنواع العابرة | فرق نسبة العبور، نقطة مئوية |
|---|---|---|---|---|
| `astronomical` | 595 | 407 | 232 | -12.62 |
| `biological` | 491 | 109 | 71 | 0.60 |
| `cosmological` | 2145 | 996 | 565 | -21.03 |
| `herbal` | 339 | 101 | 137 | 2.83 |
| `pharmaceutical` | 257 | 192 | 86 | -2.77 |
| `recipes` | 57 | 21 | 154 | 4.44 |
| `text-only` | 228 | 74 | 59 | 0.78 |
| `unclassified` | 2 | 2 | 2 | غير متاح |
| `zodiac` | 1314 | 764 | 424 | غير متاح |

## ظهور الأنواع عند حجز قسم واحد في كل مرة

لا تعيّن ملفات الخرائط مجموعة حجز مسبقة. لذلك يعرض هذا الجدول، على نحو وصفي فقط، كل label صفحة كقسم محجوز مرة واحدة، مع استخدام كل الأقسام الأخرى تدريبًا. الظاهر = النوع موجود في قسم تدريب واحد على الأقل؛ غير الظاهر = غير موجود في أي قسم تدريب.

| القسم المحجوز افتراضيًا | أ ظاهر | أ غير ظاهر | ب ظاهر | ب غير ظاهر |
|---|---|---|---|---|
| `astronomical` | 345 | 214 | 113 | 39 |
| `biological` | 848 | 623 | 777 | 585 |
| `cosmological` | 678 | 458 | 113 | 27 |
| `herbal` | 1393 | 2146 | 1256 | 2182 |
| `pharmaceutical` | 665 | 473 | 579 | 367 |
| `recipes` | 1472 | 1805 | 1318 | 1938 |
| `text-only` | 686 | 291 | 627 | 276 |
| `unclassified` | 2 | 0 | 0 | 0 |
| `zodiac` | 424 | 340 | 0 | 0 |

هذه نتيجة عدّ شرطية لكل قسم على حدة، وليست تأكيدًا لقائمة أقسام حجز معتمدة في بروتوكول لاحق.

## إعادة الإنتاج

السكربت يستخدم Python من المكتبة القياسية فقط. أمر التشغيل بعد استخراج السكربت المضمّن إلى `section-census.py`: `python3 section-census.py --repo <clean-clone> --output <result.md>`. يضم الملف طريقة العدّ والمصدر القابل لإعادة التشغيل؛ نتيجة مقارنة بايتات الإعادة من كلون نظيف وبصمة ملف النتيجة تُرفقان في تسليم المهمة.

### مصدر السكربت

انسخ هذا المقطع كاملًا إلى `section-census.py` لإعادة التشغيل.

````python
#!/usr/bin/env python3
"""Deterministic descriptive census of ZL3b words by manuscript page section."""
import argparse
import csv
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

DATE = "2026-12-23"
PRE_REG_COMMIT = None


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalise(body):
    # Same transformations used in scripts/invariants.py::load_zl.
    body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    body = re.sub(r"\{[^}]*\}", "", body)
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"@\d+;?", "", body)
    body = re.sub(r"\d+", "", body)
    body = re.sub(r"[.,\-]", " ", body)
    body = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", body)
    return " ".join(body.split()).split()


def read_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def parse_dump(path, page_sections):
    all_rows = []
    p0_rows = []
    dump_pages = set()
    empty_lines = 0
    for lineno, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            empty_lines += 1
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m:
            continue
        tag, body = m.groups()
        # Page headers have no locus number; only transcription loci are rows.
        locus = tag.split(",", 1)[0]
        if "." not in locus:
            continue
        page = locus.split(".", 1)[0]
        dump_pages.add(page)
        if page not in page_sections:
            raise ValueError(f"transcription page missing from page map at line {lineno}: {page}")
        row = (page, tag, body)
        all_rows.append(row)
        if re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)", tag):
            p0_rows.append(row)
    return all_rows, p0_rows, dump_pages, empty_lines


def make_variant(rows, page_sections):
    tokens = defaultdict(list)
    pages_with_tokens = defaultdict(set)
    for page, tag, body in rows:
        section = page_sections[page]
        words = normalise(body)
        if words:
            pages_with_tokens[section].add(page)
            tokens[section].extend(words)
    sections = sorted(set(page_sections.values()))
    vocabs = {section: set(tokens.get(section, [])) for section in sections}
    result = {}
    for section in sections:
        other = set()
        for other_section in sections:
            if other_section != section:
                other.update(vocabs[other_section])
        shared = vocabs[section] & other
        result[section] = {
            "tokens": len(tokens.get(section, [])),
            "types": len(vocabs[section]),
            "shared": len(shared),
            "shared_pct": (100 * len(shared) / len(vocabs[section])) if vocabs[section] else None,
            "visible": len(shared),
            "unseen": len(vocabs[section] - other),
            "pages_with_tokens": len(pages_with_tokens.get(section, set())),
        }
    return result


def fmt_pct(value):
    return "غير متاح (0 نوع)" if value is None else f"{value:.2f}%"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out.extend("| " + " | ".join(str(x) for x in row) + " |" for row in rows)
    return "\n".join(out)


def render(repo, script_path):
    repo = Path(repo).resolve()
    zpath = repo / "inputs/ZL3b-n.txt"
    folio_path = repo / "inputs/section-map.csv"
    page_path = repo / "inputs/section-map-pages.csv"
    parser_path = repo / "scripts/invariants.py"
    folios = read_csv(folio_path)
    page_rows = read_csv(page_path)
    page_sections = {}
    for row in page_rows:
        page = row["page"].strip()
        if page in page_sections:
            raise ValueError(f"duplicate page in page map: {page}")
        page_sections[page] = row["section"].strip()
    if not page_rows or "section" not in page_rows[0]:
        raise ValueError("page map has no section column")
    all_rows, p0_rows, dump_pages, empty_lines = parse_dump(zpath, page_sections)
    map_pages = set(page_sections)
    dump_unmapped = dump_pages - map_pages
    map_only = map_pages - dump_pages
    if dump_unmapped:
        raise ValueError(f"unmapped transcription pages: {sorted(dump_unmapped)}")
    blank_sections = sum(not r["section"].strip() for r in page_rows)
    page_counts = Counter(r["section"].strip() for r in page_rows)
    folio_counts = Counter(r["section"].strip() for r in folios)
    full = make_variant(all_rows, page_sections)
    p0 = make_variant(p0_rows, page_sections)
    sections = sorted(page_counts)

    output = []
    output.append("AUTHOR: Instinct")
    output.append("")
    output.append("# إحصاء وصفي للتفريغ حسب الصفحة والقسم")
    output.append("")
    output.append(f"تاريخ التشغيل المسجل: {DATE}. لا يتضمن هذا الملف اختبار فرضية أو تفسيرًا.")
    output.append("")
    output.append("## الملفات والبصمات")
    output.append("")
    output.append(md_table(["الملف", "SHA-256"], [
        ("`inputs/ZL3b-n.txt`", sha256(zpath)),
        ("`inputs/section-map.csv`", sha256(folio_path)),
        ("`inputs/section-map-pages.csv`", sha256(page_path)),
        ("`scripts/invariants.py`", sha256(parser_path)),
        ("سكربت إعادة العدّ المضمّن أدناه", sha256(script_path)),
    ]))
    output.append("")
    output.append("سجل الطريقة هو السكربت المضمّن في نفس الملف؛ مفيش كوميت prereg منفصل.")
    output.append("")
    output.append("## تدقيق إسناد الصفحات")
    output.append("")
    output.append(md_table(["البند", "العدد"], [
        ("صفوف `section-map-pages.csv`", len(page_rows)),
        ("صفحات التفريغ ذات محدد موضع", len(dump_pages)),
        ("صفحات التفريغ بلا تطابق في خريطة الصفحة", len(dump_unmapped)),
        ("صفوف الخريطة بلا خانة قسم", blank_sections),
        ("صفوف خريطة لها قسم ولا تظهر في التفريغ", len(map_only)),
        ("الأسطر الفارغة في التفريغ الخام", empty_lines),
    ]))
    output.append("")
    output.append("صفحة الخريطة الموجودة بلا نص في التفريغ: " + (", ".join(f"`{x}`" for x in sorted(map_only)) if map_only else "لا يوجد") + ".")
    output.append("التصنيف `unclassified` قيمة قسم صريحة في الخريطة، وليس خانة قسم فارغة.")
    output.append("")
    output.append("## الفوليوهات حسب label في `section-map.csv`")
    output.append("")
    output.append("الصفحات المختلطة مفصولة في التحليل أدناه حسب `section-map-pages.csv`. الجدول التالي يحفظ labels الفوليوهات كما وردت في ملف الفوليو، ويحدد التركيب من وجود `+`.")
    output.append("")
    output.append(md_table(["label الفوليو", "عدد الفوليوهات", "الحالة"], [
        (f"`{label}`", count, "مركب" if "+" in label else "نقي")
        for label, count in sorted(folio_counts.items())
    ]))
    output.append("")
    output.append("## تعريف العدّ ومحدوديته")
    output.append("")
    output.append("تعريف التوكن الحرفي «وحدة مفصولة بمسافة في الملف الخام» لا يصلح كحدّ كلمة في `ZL3b-n.txt`: كلمات EVA في السطور مفصولة بعلامات ترقيم مثل النقطة، لا بمسافة. لذلك عدد التوكنات وفق هذا التعريف الحرفي غير قابل للاستخراج من المصدر كما هو. الجدولان أدناه بديلان تشغيليان معلّمان، مستندان إلى قواعد التطبيع في `scripts/invariants.py::load_zl`، ولا يُقدمان على أنهما تطبيق حرفي لتعريف المسافة الخام.")
    output.append("")
    output.append("قواعد التطبيع من `load_zl`: في `[...:...]` يؤخذ الجانب الأول؛ يُحذف محتوى `{...}` و`<...>`؛ تُحذف `@` المتبوعة بأرقام والأرقام؛ `.`, `,`, `-` تُحوّل إلى فواصل؛ ثم تُحذف علامات الترقيم المتبقية وتُطوى المسافات. كل وحدة ناتجة تُحسب توكنًا، والنوع هو سلسلة التوكن كما هي حرفيًا بعد التطبيع. لا يوجد تحويل لحالة الأحرف.")
    output.append("")
    output.append("- **أ، كامل النص:** تطبيع كل سطر تفريغ ذي محدد موضع، بلا مرشح `@P0`/`+P0` وبلا شرط أربعة كلمات.")
    output.append("- **ب، عينة البنية:** التطبيع نفسه، لكن فقط لأسطر `@P0` أو `+P0`، وبلا شرط أربعة كلمات.")
    output.append("")
    output.append("عدد الصفحات هو عدد صفوف الصفحة في الخريطة، ويظهر معه عدد صفحات التفريغ الفعلية. التوكنات والأنواع لا تُنسب إلى صفحة خريطة لا نص لها.")
    output.append("")
    output.append("## أ، كامل النص")
    output.append("")
    rows = []
    for s in sections:
        x = full[s]
        rows.append((f"`{s}`", page_counts[s], x["pages_with_tokens"], x["tokens"], x["types"], x["shared"], fmt_pct(x["shared_pct"])))
    output.append(md_table(["القسم", "صفحات بالخريطة", "صفحات بها توكنات", "التوكنات", "الأنواع", "أنواع تظهر بقسم آخر", "نسبة العبور"], rows))
    output.append("")
    output.append("## ب، أسطر `@P0` / `+P0` فقط")
    output.append("")
    rows = []
    for s in sections:
        x = p0[s]
        rows.append((f"`{s}`", page_counts[s], x["pages_with_tokens"], x["tokens"], x["types"], x["shared"], fmt_pct(x["shared_pct"])))
    output.append(md_table(["القسم", "صفحات بالخريطة", "صفحات بها توكنات", "التوكنات", "الأنواع", "أنواع تظهر بقسم آخر", "نسبة العبور"], rows))
    output.append("")
    output.append("## الفرق الوصفي، أ ناقص ب")
    output.append("")
    output.append("لا توجد عتبة محددة لتعريف «قريب»؛ لذلك يُعرض الفرق العددي فقط. فرق النسبة بالنقاط المئوية.")
    output.append("")
    rows = []
    for s in sections:
        a, b = full[s], p0[s]
        if a["shared_pct"] is None or b["shared_pct"] is None:
            dp = "غير متاح"
        else:
            dp = f"{a['shared_pct'] - b['shared_pct']:.2f}"
        rows.append((f"`{s}`", a["tokens"] - b["tokens"], a["types"] - b["types"], a["shared"] - b["shared"], dp))
    output.append(md_table(["القسم", "فرق التوكنات", "فرق الأنواع", "فرق الأنواع العابرة", "فرق نسبة العبور، نقطة مئوية"], rows))
    output.append("")
    output.append("## ظهور الأنواع عند حجز قسم واحد في كل مرة")
    output.append("")
    output.append("لا تعيّن ملفات الخرائط مجموعة حجز مسبقة. لذلك يعرض هذا الجدول، على نحو وصفي فقط، كل label صفحة كقسم محجوز مرة واحدة، مع استخدام كل الأقسام الأخرى تدريبًا. الظاهر = النوع موجود في قسم تدريب واحد على الأقل؛ غير الظاهر = غير موجود في أي قسم تدريب.")
    output.append("")
    rows = []
    for s in sections:
        rows.append((f"`{s}`", full[s]["visible"], full[s]["unseen"], p0[s]["visible"], p0[s]["unseen"]))
    output.append(md_table(["القسم المحجوز افتراضيًا", "أ ظاهر", "أ غير ظاهر", "ب ظاهر", "ب غير ظاهر"], rows))
    output.append("")
    output.append("هذه نتيجة عدّ شرطية لكل قسم على حدة، وليست تأكيدًا لقائمة أقسام حجز معتمدة في بروتوكول لاحق.")
    output.append("")
    output.append("## إعادة الإنتاج")
    output.append("")
    output.append("السكربت يستخدم Python من المكتبة القياسية فقط. أمر التشغيل بعد استخراج السكربت المضمّن إلى `section-census.py`: `python3 section-census.py --repo <clean-clone> --output <result.md>`. يضم الملف طريقة العدّ والمصدر القابل لإعادة التشغيل؛ نتيجة مقارنة بايتات الإعادة من كلون نظيف وبصمة ملف النتيجة تُرفقان في تسليم المهمة.")
    output.append("")
    output.append("### مصدر السكربت")
    output.append("")
    output.append("انسخ هذا المقطع كاملًا إلى `section-census.py` لإعادة التشغيل.")
    output.append("")
    output.append("````python")
    output.append(Path(script_path).read_text(encoding="utf-8"))
    output.append("````")
    output.append("")
    return "\n".join(output).encode("utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    data = render(args.repo, Path(__file__).resolve())
    Path(args.output).write_bytes(data)


if __name__ == "__main__":
    main()

````
