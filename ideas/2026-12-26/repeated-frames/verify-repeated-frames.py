#!/usr/bin/env python3
"""verify-repeated-frames.py — عدّ "الإطارات المكررة" في تفريغ ZL3b-n.

التعريف (اقتراح ميوز v2، بالحرف): تسلسلان من رموز التفريغ، بنفس الطول، لا يقل
الطول عن ١٠ رموز، يتطابقان في كل المواضع إلا موضعًا واحدًا على الأكثر، ويقعان
داخل وحدة نصية واحدة (سطر locus واحد).

كل قرارات التنسيق وقرارات أنواع الـloci مكتوبة في DEFINITION-repeated-frames.md
ومطبَّقة هنا بالحرف. مفيش رقم مكتوب بالإيد: كل الأرقام بتتحسب من ملف الدخل.
"""

import hashlib
import re
import sys
from collections import Counter

DEFAULT_INPUT = 'inputs/ZL3b-n.txt'
MIN_LEN = 10
TAG = re.compile(r'^<([^>]*)>(.*)$')
# أنواع الـloci المسموحة: عائلة P (فقرة) · L (سطر) · C (حلقة/دائري)
ALLOWED_CATEGORIES = ('P', 'L', 'C')


def read_loci(path):
    """يرجّع (المسموح, المحصي_بأنواع_مرفوضة, مرفوض_بلا_نوع)."""
    kept = []
    dropped_type = Counter()
    dropped_no_type = 0
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh.read().split('\n'):
            m = TAG.match(line)
            if not m:
                continue
            inner, rest = m.group(1), m.group(2)
            if inner.startswith('!'):          # سطر تحكم، مش locus
                continue
            fields = inner.split(',')
            if len(fields) < 2:                # ترويسة صفحة بلا نوع locus
                dropped_no_type += 1
                continue
            locus_id, locus_type = fields[0], fields[1]
            category = locus_type[1] if len(locus_type) > 1 else ''
            if category not in ALLOWED_CATEGORIES:
                dropped_type[locus_type] += 1
                continue
            body = rest.strip()                # ← شيل مسافات المحاذاة البادئة
            kept.append((locus_id, locus_type, body))
    return kept, dropped_type, dropped_no_type


def symbols(body, keep_word_boundary=False):
    """تحويل جسم السطر إلى سلسلة رموز، بقرارات التنسيق المسجلة."""
    s = re.sub(r'<[^>]*>', '', body)                  # تاجات التحكم والرموز الموضعية (<%> …)
    s = re.sub(r'\{[^}]*\}', '', s)                   # {..} تتشال
    s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)     # [a:b] -> a (البديل الأول)
    s = re.sub(r'@\d+;', '\u00a7', s)                 # @169; = رمز واحد
    s = re.sub(r'\d+', '', s)                         # الأرقام تتشال
    s = re.sub(r'[.,\-]', '|' if keep_word_boundary else '', s)
    s = re.sub(r'\s+', '', s)                         # مسافات المحاذاة مش رموز
    return s


def maximal_pairs(s, minlen=MIN_LEN):
    """أزواج التسلسلات القصوى: غير متداخلة، وما ينفعش تتمدّ يسار باختلاف واحد."""
    n = len(s)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            mism = 0
            k = 0
            while i + k < n and j + k < n:
                if s[i + k] != s[j + k]:
                    if mism == 1:
                        break
                    mism = 1
                k += 1
            L = k
            if L < minlen or j - i < L:
                continue
            run_mism = sum(1 for t in range(L) if s[i + t] != s[j + t])
            if i > 0 and j > 0 and run_mism + (1 if s[i - 1] != s[j - 1] else 0) <= 1:
                continue
            out.append((i, j, L, run_mism))
    return out


def literal_pairs(s, minlen=MIN_LEN):
    """القراءة الحرفية بلا شرط القصوى: كل نافذتين بنفس الطول (>=10) باختلاف واحد على الأكثر."""
    n = len(s)
    c = 0
    for i in range(n):
        for j in range(i + 1, n):
            mism = 0
            k = 0
            while i + k < n and j + k < n:
                if s[i + k] != s[j + k]:
                    if mism == 1:
                        break
                    mism = 1
                k += 1
            if k >= minlen:
                c += k - minlen + 1
    return c


def run(loci, keep_word_boundary, label):
    total = inside = literal = literal_inside = 0
    lengths = Counter()
    hit_loci = set()
    for locus_id, _t, body in loci:
        s = symbols(body, keep_word_boundary)
        ps = maximal_pairs(s)
        total += len(ps)
        lengths.update(p[2] for p in ps)
        if locus_id == 'f57v.3':
            inside += len(ps)
        if ps:
            hit_loci.add(locus_id)
        lp = literal_pairs(s)
        literal += lp
        if locus_id == 'f57v.3':
            literal_inside += lp
    print(f'[{label}]')
    print(f'  maximal_pairs_total={total} inside_f57v3={inside} outside={total - inside}')
    print(f'  literal_pairs_total={literal} inside_f57v3={literal_inside} '
          f'outside={literal - literal_inside}')
    print(f'  loci_with_at_least_one_pair={len(hit_loci)} of {len(loci)} kept locus lines')
    print('  maximal_length_distribution=' +
          ','.join(f'{k}:{v}' for k, v in sorted(lengths.items())))
    return total, inside, len(hit_loci), literal


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT
    with open(path, 'rb') as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    loci, dropped_type, dropped_no_type = read_loci(path)
    print('verify-repeated-frames.py — repeated frames in ZL3b-n')
    print(f'input={path}')
    print(f'input_sha256={digest}')
    print(f'locus_lines_total={len(loci) + sum(dropped_type.values()) + dropped_no_type}')
    print(f'locus_lines_kept={len(loci)}')
    print(f'dropped_no_locus_type={dropped_no_type} (page-header lines)')
    print('dropped_locus_type_outside_PLC=' +
          ','.join(f'{k}:{v}' for k, v in sorted(dropped_type.items())))
    print(f'allowed_locus_categories={"/".join(ALLOWED_CATEGORIES)}')
    print(f'definition= symbols | length>={MIN_LEN} | <=1 differing position | same locus '
          f'| non-overlapping | maximal')
    print()
    t1, i1, l1, lit1 = run(loci, False, 'symbols, word boundaries dropped (PRIMARY)')
    print()
    t2, i2, l2, lit2 = run(loci, True, 'symbols, word boundaries kept as one symbol (SENSITIVITY)')
    print()
    print('SUMMARY')
    print(f'primary_maximal_pairs={t1}')
    print(f'primary_inside_f57v3={i1}')
    print(f'primary_outside={t1 - i1}')
    print(f'primary_loci={l1}')
    print(f'primary_literal_pairs={lit1}')
    print(f'sensitivity_maximal_pairs={t2}')
    print(f'sensitivity_inside_f57v3={i2}')
    print(f'sensitivity_outside={t2 - i2}')
    print(f'sensitivity_loci={l2}')
    print(f'sensitivity_literal_pairs={lit2}')


if __name__ == '__main__':
    main()
