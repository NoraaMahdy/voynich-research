#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
step4-2026-12-22.py — تقسيم تصنيف M2 حسب كورييه A و B.

المصدر الوحيد للكورييه: ملف ZL3b-n.txt نفسه.
  * رأس كل صفحة سطر مثل:  <f1r>   <! $Q=A $P=A $F=a $B=1 $I=T $L=A $H=1 $C=1 $X=V>
    والمفتاح $L هو لغة كورييه (A أو B).
  * كل سطر نص في الصفحة يحمل صفحته في وسمه:  <f1r.1,@P0> ...
  * الصفحات التي ليس فيها $L (أو فيها قيمة أخرى) تُحسب «غير محدد».

التحميل والتصنيف من نفس كود Step 2/3 (bar5-reimpl + step2-classify) بلا أي تغيير.
المخرجات: step4-classification.csv · step4-currier_breakdown.json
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


def page_languages(lines):
    """folio -> 'A'/'B'/None من رؤوس الصفحات ($L=)."""
    lang = {}
    for line in lines:
        m = HEADER.match(line)
        if not m:
            continue
        folio, rest = m.group(1), m.group(2)
        mm = re.search(r'\$L=([A-Za-z?])', rest)
        lang[folio] = mm.group(1) if mm else None
    return lang


def load_words_with_folio(path):
    """نفس فلترة تحميل البار الخامس بالحرف، مع الاحتفاظ بصفحة كل سطر."""
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    lang = page_languages(lines)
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
                out.append((w, folio, lang.get(folio)))
    return out, lang


def invalid_reason(w):
    """سبب بسيط على مستوى الكلمة للكلمات غير الصحيحة (للتقسيم بين A و B)."""
    if set(w) & set('gxjbuvz'):
        return 'حرف خارج الأبجدية (g/x/j/b/u/v/z)'
    if w.startswith('e'):
        return 'يبدأ بذيل'
    if w.endswith('e'):
        return 'ينتهي بذيل بلا نهائي'
    t = w
    for c in ('ch', 'cth', 'ckh', 'cph', 'cfh', 'sh'):
        t = t.replace(c, '')
    if 'c' in t or 'h' in t:
        return 'بقايا c/h'
    return 'بلا نهائي أو بنية أخرى'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript')
    ap.add_argument('--outdir', default=HERE)
    a = ap.parse_args(argv)
    path = find_manuscript(a.manuscript)
    bar5 = load_mod('bar5-reimpl-2026-12-22.py', 'bar5_reimpl')
    cls = load_mod('step2-classify-2026-12-22.py', 'cls')

    rows, lang = load_words_with_folio(path)
    words = [w for w, _, _ in rows]

    # تحقق: نفس متن Step 3 بالعدد
    ref = bar5.load_manuscript(path)
    if len(words) != len(ref) or words != ref:
        raise SystemExit('STOP: word list differs from the bar5 manuscript (%d vs %d)' % (len(words), len(ref)))

    classes = {w: cls.classify(w) for w in set(words)}

    groups = collections.defaultdict(list)
    for w, folio, lg in rows:
        key = lg if lg in ('A', 'B') else 'unspecified'
        groups[key].append(w)

    def stats(ws):
        c = collections.Counter(classes[w] for w in ws)
        n = len(ws)
        ca = c['correct'] + c['acceptable']
        return {'n_words': n, 'correct': c['correct'], 'acceptable': c['acceptable'],
                'invalid': c['invalid'],
                'correct_acceptable': ca,
                'pct_correct_acceptable': 100.0 * ca / n if n else 0.0,
                'pct_invalid': 100.0 * c['invalid'] / n if n else 0.0}

    table = {k: stats(v) for k, v in groups.items()}

    out = {'manuscript': path,
           'language_source': 'page headers in ZL3b-n.txt: <f1r> ... $L=A|B',
           'pages_with_L': sum(1 for v in lang.values() if v),
           'pages_A': sum(1 for v in lang.values() if v == 'A'),
           'pages_B': sum(1 for v in lang.values() if v == 'B'),
           'pages_unspecified': sum(1 for v in lang.values() if not v),
           'tokens_total': len(words),
           'table': table}

    # جدول الحكم: |A% − B%|
    if 'A' in table and 'B' in table:
        d_ca = abs(table['A']['pct_correct_acceptable'] - table['B']['pct_correct_acceptable'])
        d_inv = abs(table['A']['pct_invalid'] - table['B']['pct_invalid'])
        verdict = 'universal' if d_ca < 1 else ('semi-universal' if d_ca < 3 else 'fitted')
        out['verdict'] = {'diff_pct_correct_acceptable': d_ca, 'diff_pct_invalid': d_inv,
                          'rule': '<1 universal · 1-3 semi-universal · >=3 fitted',
                          'result': verdict,
                          'note': 'pct_correct_acceptable and pct_invalid are complements, so the two differences are the same number by construction'}

        # تفصيل ما يكسّر في كل كورييه
        detail = {}
        for k in ('A', 'B'):
            ws = groups[k]
            inv = [w for w in ws if classes[w] == 'invalid']
            reasons = collections.Counter()
            for w in inv:
                reasons[invalid_reason(w)] += 1
            detail[k] = {'n_invalid_tokens': len(inv),
                         'invalid_types': collections.Counter(inv).most_common(15),
                         'reasons': dict(reasons)}
        out['invalid_detail'] = detail

        # الوحدات غير المتوافقة مع M2 (من Step 3) وعددها في كل كورييه
        bad_units = ['e','ee','eey','eedy','edy','ody','h','c','hy','ct','g','x','b','j','u','v','z']
        unit_hits = {}
        for k in ('A', 'B'):
            c = collections.Counter()
            for w, _, lg in rows:
                if lg != k:
                    continue
                t = bar5.tokenize(w)
                for u in t:
                    if u in bad_units:
                        c[u] += 1
            unit_hits[k] = dict(c)
        out['non_m2_units_by_language'] = unit_hits

    with open(os.path.join(a.outdir, 'step4-classification.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['word', 'language', 'tokens', 'class'])
        per = collections.defaultdict(collections.Counter)
        for word, folio, lg in rows:
            key = lg if lg in ('A', 'B') else 'unspecified'
            per[word][key] += 1
        for word in sorted(per, key=lambda x: -sum(per[x].values())):
            c = per[word]
            langs = '/'.join(sorted(k for k in c)) if len(c) > 1 else next(iter(c))
            w.writerow([word, langs, sum(c.values()), classes[word]])

    with open(os.path.join(a.outdir, 'step4-currier_breakdown.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    print('pages: A=%d B=%d unspecified=%d' % (out['pages_A'], out['pages_B'], out['pages_unspecified']))
    print('tokens total %d (matches bar5 manuscript: yes)' % len(words))
    for k in ('A', 'B', 'unspecified'):
        if k in table:
            t = table[k]
            print('%-12s n=%6d  CORRECT+ACCEPTABLE %6d (%.3f%%)  INVALID %5d (%.3f%%)  [C %d · A %d]'
                  % (k, t['n_words'], t['correct_acceptable'], t['pct_correct_acceptable'],
                     t['invalid'], t['pct_invalid'], t['correct'], t['acceptable']))
    if 'verdict' in out:
        print('diff (CORRECT+ACCEPTABLE) = %.3f pp · diff (INVALID) = %.3f pp → %s'
              % (out['verdict']['diff_pct_correct_acceptable'], out['verdict']['diff_pct_invalid'], out['verdict']['result']))
        print('invalid by language:', {k: v['n_invalid_tokens'] for k, v in out['invalid_detail'].items()})
        print('non-M2 units:', out['non_m2_units_by_language'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
