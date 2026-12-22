#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
step6-2026-12-22.py — «البار الخامس» (Δ/H_shape) على كل كورييه على حدة.

تحديد الكورييه مثل Step 4: رؤوس صفحات ZL3b-n.txt تحمل $L=A أو $L=B، وكل سطر نص
يحمل صفحته في وسمه. الصفحات بلا $L (أو بقيمة أخرى) = «غير محدد».
التحميل والقياس من نفس كود البار الخامس (bar5-reimpl) بنفس المعاملات بلا أي تغيير.

المخرجات: step6-strong-layer-by-currier.csv · step6-breakdown.json
"""
import argparse, collections, csv, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_manuscript(arg=None):
    if arg:
        return arg
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        cand = os.path.join(d, 'inputs', 'ZL3b-n.txt')
        if os.path.exists(cand):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    cand = os.path.join(os.getcwd(), 'inputs', 'ZL3b-n.txt')
    if os.path.exists(cand):
        return cand
    raise SystemExit('manuscript not found: pass --manuscript PATH (default: inputs/ZL3b-n.txt)')


def find_module(filename):
    d = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(d, filename),
                 os.path.join(d, '..', 'step2', filename),
                 os.path.join(d, '..', '..', 'step2', filename)):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    raise SystemExit('helper not found: %s (looked in script dir and ../step2/)' % filename)


def load_mod(filename, name):
    spec = importlib.util.spec_from_file_location(name, find_module(filename))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HEADER = re.compile(r'^<([a-z]\d+[rv]\d*)>\s*(.*)$')
LOCUS = re.compile(r'^<([^>]+)>\s*(.*)$')


def load_words_with_folio(path):
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    lang = {}
    for line in lines:
        m = HEADER.match(line)
        if m:
            mm = re.search(r'\$L=([A-Za-z?])', m.group(2))
            lang[m.group(1)] = mm.group(1) if mm else None
    out = []
    for line in lines:
        m = LOCUS.match(line)
        if not m:
            continue
        tag, body = m.group(1), m.group(2)
        if ',' not in tag:
            continue
        code = tag.split(',', 1)[1].split(',')[0]
        if code[1:2] != 'P':
            continue
        folio = tag.split('.', 1)[0]
        body = re.sub(r'<[^>]*>', '', body)
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = re.sub(r'[{}]', '', body)
        raw = [w for w in re.split(r'[.,\s]+', body) if w and '?' not in w]
        if len(raw) < 2:
            continue
        for w in raw:
            w = re.sub(r'[^a-z]', '', w)
            if w:
                out.append((w, lang.get(folio)))
    return out


COLS = ['shapes', 'shape_stock', 'H_shape', 'units', 'unit_stock', 'H_unit',
        'ell', 'bits_per_shape', 'delta_frac', 'merges']


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript')
    ap.add_argument('--outdir', default=HERE)
    a = ap.parse_args(argv)
    path = find_manuscript(a.manuscript)
    bar5 = load_mod('bar5-reimpl-2026-12-22.py', 'bar5_reimpl')

    rows = load_words_with_folio(path)
    ref = bar5.load_manuscript(path)
    if [w for w, _ in rows] != ref:
        raise SystemExit('STOP: word list differs from the bar5 manuscript')

    groups = collections.defaultdict(list)
    for w, lg in rows:
        groups[lg if lg in ('A', 'B') else 'unspecified'].append(w)

    res = {}
    for k in ('A', 'B', 'unspecified'):
        ws = groups[k]
        m = bar5.measure(ws)
        m['n_words'] = len(ws)
        m['n_types'] = len(set(ws))
        res[k] = m

    total = bar5.measure(ref)
    total['n_words'] = len(ref)
    total['n_types'] = len(set(ref))
    res['ALL'] = total

    shape_sum = sum(res[k]['shapes'] for k in ('A', 'B', 'unspecified'))
    if shape_sum != total['shapes']:
        raise SystemExit('STOP: shapes do not add up: %d vs %d' % (shape_sum, total['shapes']))

    cmp_ = {}
    A, B = res['A'], res['B']
    cmp_['delta_frac_diff'] = A['delta_frac'] - B['delta_frac']
    cmp_['H_shape_diff'] = A['H_shape'] - B['H_shape']
    cmp_['unit_stock_diff'] = A['unit_stock'] - B['unit_stock']
    cmp_['merges_diff'] = A['merges'] - B['merges']
    cmp_['H_unit_diff'] = A['H_unit'] - B['H_unit']
    cmp_['ell_diff'] = A['ell'] - B['ell']
    cmp_['bits_per_shape_diff'] = A['bits_per_shape'] - B['bits_per_shape']
    cmp_['shape_stock_diff'] = A['shape_stock'] - B['shape_stock']
    # تفكيك الفرق: Δ = H_shape − H_unit/ℓ
    cmp_['decomposition'] = {
        'delta_A': A['delta_frac'],
        'delta_B': B['delta_frac'],
        'from_H_shape': cmp_['H_shape_diff'],
        'from_bits_per_shape': -cmp_['bits_per_shape_diff'],
    }
    res['comparison'] = cmp_

    out = {'manuscript': path,
           'language_source': 'page headers in ZL3b-n.txt: <f1r> ... $L=A|B',
           'table': {k: res[k] for k in ('A', 'B', 'unspecified', 'ALL')},
           'shapes_check': {'A+B+unspecified': shape_sum, 'ALL': total['shapes'], 'ok': True},
           'comparison': cmp_}

    with open(os.path.join(a.outdir, 'step6-strong-layer-by-currier.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['group', 'n_words', 'n_types'] + COLS)
        for k in ('A', 'B', 'unspecified', 'ALL'):
            d = res[k]
            w.writerow([k, d['n_words'], d['n_types']] +
                       ['%.6f' % d[c] if isinstance(d[c], float) else d[c] for c in COLS])

    with open(os.path.join(a.outdir, 'step6-breakdown.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    print('%-12s %8s %6s %9s %8s %6s %9s %8s %9s %9s %6s' % ('group', 'shapes', 'stock', 'H_shape', 'units', 'ustock', 'H_unit', 'ell', 'bits', 'delta_frac', 'merges'))
    for k in ('A', 'B', 'unspecified', 'ALL'):
        d = res[k]
        print('%-12s %8d %6d %9.6f %8d %6d %9.6f %8.6f %9.6f %9.6f %6d' %
              (k, d['shapes'], d['shape_stock'], d['H_shape'], d['units'], d['unit_stock'],
               d['H_unit'], d['ell'], d['bits_per_shape'], d['delta_frac'], d['merges']))
    print('shapes check: A+B+unspecified = %d · ALL = %d' % (shape_sum, total['shapes']))
    print('A−B: delta_frac %+.6f · H_shape %+.6f · unit_stock %+d · merges %+d · H_unit %+.6f · ell %+.6f · bits %+.6f'
          % (cmp_['delta_frac_diff'], cmp_['H_shape_diff'], cmp_['unit_stock_diff'], cmp_['merges_diff'],
             cmp_['H_unit_diff'], cmp_['ell_diff'], cmp_['bits_per_shape_diff']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
