#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""وصف فقط: إحصاء أسطر الـlabel مقابل أسطر النص المتصل، لكل قسم موضوعي.
لا اختبار فرضية، ولا تفسير. كل رقم في التقرير يطلع من السكربت ده.

المدخلات: inputs/ZL3b-n.txt ، inputs/section-map-pages.csv
التطبيع: نفس قواعد scripts/invariants.py::load_zl (المستخدمة في
outputs/instinct/section-census-2026-12-23.md)، مطبقة على كل سطر ذي محدد موضع،
بلا مرشح @P0/+P0 وبلا شرط أربع كلمات.

التشغيل من جذر المستودع:
    python3 outputs/instinct/label_vs_text_census.py
المخرجات (بايتات ثابتة: بلا وقت تشغيل وبلا مسارات مطلقة، مفاتيح مرتّبة):
    outputs/instinct/runs/2026-12-24-label-vs-text/summary.json
    outputs/instinct/runs/2026-12-24-label-vs-text/label-vs-text.csv
    outputs/instinct/runs/2026-12-24-label-vs-text/type-codes.csv
"""
import csv
import hashlib
import json
import os
import re
from collections import Counter, defaultdict

ZL = 'inputs/ZL3b-n.txt'
MAP = 'inputs/section-map-pages.csv'
OUTDIR = 'outputs/instinct/runs/2026-12-24-label-vs-text'

# نفس تعبيرات load_zl بالحرف
RE_TAG = re.compile(r"^<([^>]+)>\s*(.*)$")
RE_OPT = re.compile(r"\[([^:\]]*):[^\]]*\]")
RE_BRACE = re.compile(r"\{[^}]*\}")
RE_ANGLE = re.compile(r"<[^>]*>")
RE_ATNUM = re.compile(r"@\d+;?")
RE_DIGIT = re.compile(r"\d+")
RE_SEP = re.compile(r"[.,\-]")
RE_PUNCT = re.compile(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]")

# عائلة النص المتصل / عائلة الـlabel / عائلات تانية، من حرف نوع الموضع
FAMILY = {'P': 'running', 'L': 'label', 'C': 'circular', 'R': 'radial'}
FAMILIES = ('label', 'running', 'circular', 'radial')

# الأرقام المنشورة في التقرير السابق (عمود «أ، كامل النص»)، للمطابقة الحسابية فقط
PREV_CENSUS_TOKENS = {
    'astronomical': 778, 'biological': 6326, 'cosmological': 2324, 'herbal': 10905,
    'pharmaceutical': 2561, 'recipes': 11642, 'text-only': 2354,
    'unclassified': 2, 'zodiac': 1314,
}


def norm_tokens(body):
    """نفس تطبيع load_zl، بلا شرط عدد الكلمات."""
    b = RE_OPT.sub(r"\1", body)
    b = RE_BRACE.sub("", b)
    b = RE_ANGLE.sub("", b)
    b = RE_ATNUM.sub("", b)
    b = RE_DIGIT.sub("", b)
    b = RE_SEP.sub(" ", b)
    b = RE_PUNCT.sub("", b)
    return " ".join(b.split()).split()


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    # ---------- خريطة الصفحة -> القسم ----------
    page_section = {}
    with open(MAP, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            page_section[row['page'].strip()] = row['section'].strip()

    # ---------- قراءة التفريغ ----------
    # (رقم السطر، الصفحة، محدد الموضع، كود النوع، العائلة، التوكنات)
    lines = []
    with open(ZL, encoding='utf-8', errors='replace') as f:
        for lineno, line in enumerate(f, 1):
            m = RE_TAG.match(line.rstrip('\n'))
            if not m:
                continue
            tag, body = m.groups()
            if ',' not in tag:
                continue  # سطر صفحة زي <f1r> ، مش موضع
            locus_id, code = tag.rsplit(',', 1)
            code = code.strip()
            mm = re.match(r"^[@+*=~&/]([A-Za-z])", code)
            if not mm:
                continue
            letter = mm.group(1).upper()
            if letter not in FAMILY:
                continue
            lines.append((lineno, locus_id.split('.')[0], locus_id,
                          code, FAMILY[letter], norm_tokens(body)))

    # ---------- تدقيق الإسناد ----------
    pages_with_locus = {l[1] for l in lines}
    map_pages = set(page_section)
    audit = {
        'map_rows': len(page_section),
        'pages_with_locus': len(pages_with_locus),
        'pages_in_transcription_not_in_map': sorted(pages_with_locus - map_pages),
        'pages_in_map_not_in_transcription': sorted(map_pages - pages_with_locus),
    }

    # ---------- تجميع ----------
    agg = defaultdict(lambda: {'lines': 0, 'lines_ge1': 0, 'tokens': 0,
                               'tokens_ge2': 0, 'types': Counter()})
    code_counts = Counter()
    code_by_family = defaultdict(Counter)
    first_example = {}
    zero_token_labels = []
    global_types = defaultdict(Counter)
    for lineno, page, locus_id, code, family, toks in lines:
        sec = page_section.get(page)
        if sec is None:
            continue
        cell = agg[(sec, family)]
        cell['lines'] += 1
        cell['lines_ge1'] += 1 if toks else 0
        cell['tokens'] += len(toks)
        cell['tokens_ge2'] += sum(1 for t in toks if len(t) >= 2)
        cell['types'].update(toks)
        global_types[family].update(toks)
        code_counts[code] += 1
        code_by_family[family][code] += 1
        if code not in first_example:
            first_example[code] = (lineno, locus_id)
        if family == 'label' and not toks:
            zero_token_labels.append({'line': lineno, 'locus': locus_id, 'code': code})

    sections = sorted({s for (s, _f) in agg})
    rows = []
    for sec in sections:
        r = {'section': sec}
        for fam in FAMILIES:
            cell = agg.get((sec, fam), {'lines': 0, 'lines_ge1': 0, 'tokens': 0,
                                        'tokens_ge2': 0, 'types': Counter()})
            r[fam + '_lines'] = cell['lines']
            r[fam + '_lines_with_tokens'] = cell['lines_ge1']
            r[fam + '_tokens'] = cell['tokens']
            r[fam + '_tokens_ge2chars'] = cell['tokens_ge2']
            r[fam + '_types'] = len(cell['types'])
        rows.append(r)

    totals = {'section': 'ALL'}
    for fam in FAMILIES:
        for key in ('_lines', '_lines_with_tokens', '_tokens', '_tokens_ge2chars'):
            totals[fam + key] = sum(r[fam + key] for r in rows)
    # مجموع الأنواع عبر الأقسام مش مجموع الأنواع الفريدة على مستوى الكتاب، فمش بيتجمع هنا

    # ---------- مطابقة حسابية مع التقرير السابق ----------
    recon = {'source': 'outputs/instinct/section-census-2026-12-23.md (جدول أ، عمود التوكنات)',
             'expected': PREV_CENSUS_TOKENS, 'computed': {}, 'mismatch': {}}
    for r in rows:
        computed = sum(r[f + '_tokens'] for f in FAMILIES)
        recon['computed'][r['section']] = computed
        exp = PREV_CENSUS_TOKENS.get(r['section'])
        if exp is not None and exp != computed:
            recon['mismatch'][r['section']] = {'expected': exp, 'computed': computed}

    # ---------- مقارنة الأرقام المتناقش عليها ----------
    by_sec = {r['section']: r for r in rows}
    compare = {}
    for sec, claimed in (('herbal', 27), ('pharmaceutical', 247)):
        r = by_sec.get(sec, {})
        compare[sec] = {
            'claimed': claimed,
            'label_lines': r.get('label_lines'),
            'label_lines_with_tokens': r.get('label_lines_with_tokens'),
            'label_tokens': r.get('label_tokens'),
            'label_tokens_ge2chars': r.get('label_tokens_ge2chars'),
            'label_types': r.get('label_types'),
            'matches': sorted(k for k in ('label_lines', 'label_lines_with_tokens',
                                          'label_tokens', 'label_tokens_ge2chars',
                                          'label_types')
                              if r.get(k) == claimed),
        }

    # ---------- أقسام تحت 30 label ----------
    thin = [{'section': r['section'], 'label_lines': r['label_lines']}
            for r in rows if r['label_lines'] < 30]

    summary = {
        'inputs': {ZL: sha256(ZL), MAP: sha256(MAP)},
        'normalization': 'scripts/invariants.py::load_zl rules, applied to every locus line '
                         '(no @P0/+P0 filter, no >=4-word condition)',
        'family_rule': 'locus code letter after the prefix: P=running, L=label, C=circular, R=radial',
        'audit': audit,
        'locus_lines_parsed': len(lines),
        'code_counts': dict(sorted(code_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        'code_counts_by_family': {k: dict(sorted(v.items(), key=lambda kv: (-kv[1], kv[0])))
                                  for k, v in code_by_family.items()},
        'first_example': {k: {'line': v[0], 'locus': v[1]} for k, v in first_example.items()},
        'label_lines_without_tokens': zero_token_labels,
        'sections': rows,
        'totals': totals,
        'book_wide_types': {fam: len(global_types[fam]) for fam in FAMILIES},
        'reconciliation_with_previous_census': recon,
        'compare_claims': compare,
        'sections_below_30_labels': thin,
    }

    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')

    cols = ['section']
    for fam in FAMILIES:
        cols += [fam + '_lines', fam + '_lines_with_tokens', fam + '_tokens',
                 fam + '_tokens_ge2chars', fam + '_types']
    with open(os.path.join(OUTDIR, 'label-vs-text.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows + [totals]:
            w.writerow({c: r.get(c, '') for c in cols})

    with open(os.path.join(OUTDIR, 'type-codes.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['code', 'family', 'lines', 'first_line', 'first_locus'])
        for code, n in sorted(code_counts.items(), key=lambda kv: (-kv[1], kv[0])):
            fam = [k for k, v in code_by_family.items() if code in v][0]
            w.writerow([code, fam, n, first_example[code][0], first_example[code][1]])

    # ملخص للطرفية
    print('inputs:', json.dumps(summary['inputs'], indent=1))
    print('audit:', json.dumps(audit, indent=1))
    print('locus lines parsed:', len(lines))
    print('reconciliation mismatch:', json.dumps(recon['mismatch'], ensure_ascii=False))
    print('compare:', json.dumps(compare, ensure_ascii=False, indent=1))
    print('label family totals:', json.dumps({k: v for k, v in totals.items() if 'label' in k}))
    print('running family totals:', json.dumps({k: v for k, v in totals.items() if 'running' in k}))
    print('circular lines:', totals['circular_lines'], 'radial lines:', totals['radial_lines'])
    print('label lines without tokens:', len(zero_token_labels))
    print('sections <30 labels:', thin)
    for p in ('summary.json', 'label-vs-text.csv', 'type-codes.csv'):
        print('out', os.path.join(OUTDIR, p), sha256(os.path.join(OUTDIR, p)))


if __name__ == '__main__':
    main()
