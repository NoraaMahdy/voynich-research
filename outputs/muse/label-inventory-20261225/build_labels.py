#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جرد كامل لتوكنات اللافتات في ZL3b — وصف فقط، بلا تفسير ولا حكم.

التعريف: نفس تعريف outputs/instinct/label_vs_text_census.py
(هاش e0604bfe875c968f33e2d63fd2d4542737641b77d60d93d57355f0aa3a882b81):
سطر موضع حرفه L، والتطبيع قواعد load_zl نفسها.
القسم من inputs/section-map-pages.csv.
التشغيل من جذر المستودع:
    python3 outputs/muse/label-inventory-20261225/build_labels.py
المخرج: outputs/muse/label-inventory-20261225/labels.csv
"""
import csv
import hashlib
import os
import re
from collections import Counter, defaultdict

ZL = 'inputs/ZL3b-n.txt'
MAP = 'inputs/section-map-pages.csv'
OUT = 'outputs/muse/label-inventory-20261225/labels.csv'
EXPECTED = {
    ZL: 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    MAP: '937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d',
}

RE_TAG = re.compile(r"^<([^>]+)>\s*(.*)$")
RE_OPT = re.compile(r"\[([^:\]]*):[^\]]*\]")
RE_BRACE = re.compile(r"\{[^}]*\}")
RE_ANGLE = re.compile(r"<[^>]*>")
RE_ATNUM = re.compile(r"@\d+;?")
RE_DIGIT = re.compile(r"\d+")
RE_SEP = re.compile(r"[.,\-]")
RE_PUNCT = re.compile(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]")
FAMILY = {'P': 'running', 'L': 'label', 'C': 'circular', 'R': 'radial'}


def norm_tokens(body):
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
    for path, want in EXPECTED.items():
        got = sha256(path)
        if got != want:
            raise SystemExit(f'hash mismatch {path}: {got} != {want}')

    page_section = {}
    with open(MAP, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            page_section[row['page'].strip()] = row['section'].strip()

    # كل أسطر المواضع بترتيب الملف: (سطر الملف، الصفحة، الموضع، الكود، العائلة، التوكنات)
    lines = []
    with open(ZL, encoding='utf-8', errors='replace') as f:
        for lineno, line in enumerate(f, 1):
            m = RE_TAG.match(line.rstrip('\n'))
            if not m:
                continue
            tag, body = m.groups()
            if ',' not in tag:
                continue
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

    # تسلسل التوكنات على كل صفحة (كل العائلات) لعمود «الكلمة اللي بعدها على الصفحة»
    page_tokens = defaultdict(list)  # page -> [(token, locus_id, family)]
    for lineno, page, locus_id, code, family, toks in lines:
        for tok in toks:
            page_tokens[page].append((tok, locus_id, family))
    page_pos = {}  # (locus_id, index_in_locus) -> position in page_tokens[page]
    counters = Counter()
    for lineno, page, locus_id, code, family, toks in lines:
        for i, tok in enumerate(toks):
            page_pos[(locus_id, i)] = counters[page]
            counters[page] += 1

    # تكرار كل توكن لافتة في الكتاب كله
    occ = Counter()
    token_pages = defaultdict(list)
    for lineno, page, locus_id, code, family, toks in lines:
        if family != 'label':
            continue
        for tok in toks:
            occ[tok] += 1
            if page not in token_pages[tok]:
                token_pages[tok].append(page)

    rows = []
    label_order = Counter()
    zero_token_label_loci = 0
    for lineno, page, locus_id, code, family, toks in lines:
        if family != 'label':
            continue
        if not toks:
            zero_token_label_loci += 1
            continue
        for i, tok in enumerate(toks):
            label_order[page] += 1
            pos = page_pos[(locus_id, i)]
            nxt_page = page_tokens[page][pos + 1] if pos + 1 < len(page_tokens[page]) else ('', '', '')
            others = [p for p in token_pages[tok] if p != page]
            rows.append({
                'label_token': tok,
                'page': page,
                'section': page_section.get(page, ''),
                'label_order_on_page': label_order[page],
                'locus_id': locus_id,
                'locus_code': code,
                'token_order_in_locus': i + 1,
                'tokens_in_locus': len(toks),
                'alone_on_line': 'yes' if len(toks) == 1 else 'no',
                'next_token_same_locus': toks[i + 1] if i + 1 < len(toks) else '',
                'next_token_on_page': nxt_page[0],
                'next_token_locus_id': nxt_page[1],
                'next_token_family': nxt_page[2],
                'occurrences_as_label_book': occ[tok],
                'pages_with_token': ';'.join(token_pages[tok]),
                'repeats_on_other_pages': 'yes' if others else 'no',
                'other_pages': ';'.join(others),
                'source': f'{ZL}:{lineno} <{locus_id},{code}>',
            })

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

    print(f'label_tokens={len(rows)} types={len(occ)} '
          f'pages={len({r["page"] for r in rows})} '
          f'alone={sum(1 for r in rows if r["alone_on_line"] == "yes")} '
          f'repeats_other_pages={sum(1 for r in rows if r["repeats_on_other_pages"] == "yes")} '
          f'zero_token_label_loci={zero_token_label_loci}')
    print(f'out={OUT} sha256={sha256(OUT)}')


if __name__ == '__main__':
    main()
