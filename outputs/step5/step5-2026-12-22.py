#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
step5-2026-12-22.py — اختبار الاستبدالات القياسية على تصنيف M2 حسب كورييه.

الاستبدالات (قياسية في تحليل زانتبرجن، وليست وصفًا للمخطوط كما هو):
    g→y · j→d · x→s · v→a · z→ch · u→an · b→y

التنفيذ:
  * الكلمة تُقطَّع أولًا إلى أشكال بنفس تقطيع البار الخامس (ch, sh, ee, ii شكل واحد).
  * الاستبدال يُطبَّق على كل شكل مرة واحدة فقط (قاموس واحد، بلا تطبيق متسلسل)،
    فلا يُستبدل حرف داخل ch أو sh، وz تصير ch شكلًا واحدًا، وu تصير an.
  * تُعاد الكلمة من الأشكال الجديدة، ثم تُصنَّف بنفس مصنّف Step 2/3 بالحرف.
  * خريطة الاستبدال محفوظة: كم شكلًا تغيّر لكل حرف، وكم كلمة تغيّرت.

المخرجات: step5-substitution.csv · step5-breakdown.json
"""
import argparse, collections, csv, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUBST = {'g': 'y', 'j': 'd', 'x': 's', 'v': 'a', 'z': 'ch', 'u': 'an', 'b': 'y'}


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
    lang = {}
    for line in lines:
        m = HEADER.match(line)
        if not m:
            continue
        mm = re.search(r'\$L=([A-Za-z?])', m.group(2))
        lang[m.group(1)] = mm.group(1) if mm else None
    return lang


def load_words_with_folio(path):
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
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript')
    ap.add_argument('--outdir', default=HERE)
    a = ap.parse_args(argv)
    path = find_manuscript(a.manuscript)
    bar5 = load_mod('bar5-reimpl-2026-12-22.py', 'bar5_reimpl')
    cls = load_mod('step2-classify-2026-12-22.py', 'cls')

    rows = load_words_with_folio(path)
    ref = bar5.load_manuscript(path)
    if [w for w, _, _ in rows] != ref:
        raise SystemExit('STOP: word list differs from the bar5 manuscript')

    # الاستبدال على مستوى الشكل
    shape_changes = collections.Counter()
    words_changed = 0
    sub_words = []
    for w, folio, lg in rows:
        shapes = bar5.tokenize(w)
        new = []
        changed = False
        for s in shapes:
            if s in SUBST:
                new.append(SUBST[s])
                shape_changes[s] += 1
                changed = True
            else:
                new.append(s)
        if changed:
            words_changed += 1
        sub_words.append((''.join(new), folio, lg))

    classes_before = {w: cls.classify(w) for w in set(w for w, _, _ in rows)}
    classes_after = {w: cls.classify(w) for w in set(w for w, _, _ in sub_words)}

    def stats(ws, classes):
        c = collections.Counter(classes[w] for w in ws)
        n = len(ws)
        ca = c['correct'] + c['acceptable']
        return {'n_words': n, 'correct': c['correct'], 'acceptable': c['acceptable'],
                'correct_acceptable': ca, 'pct_correct_acceptable': 100.0 * ca / n if n else 0.0,
                'invalid': c['invalid'], 'pct_invalid': 100.0 * c['invalid'] / n if n else 0.0}

    groups = collections.defaultdict(lambda: {'before': [], 'after': []})
    for (w, _, lg), (w2, _, _) in zip(rows, sub_words):
        key = lg if lg in ('A', 'B') else 'unspecified'
        groups[key]['before'].append(w)
        groups[key]['after'].append(w2)

    table = {}
    for k, v in groups.items():
        table[k] = {'before': stats(v['before'], classes_before),
                    'after': stats(v['after'], classes_after)}

    gaps = {}
    if 'A' in table and 'B' in table:
        for phase in ('before', 'after'):
            gaps[phase] = {
                'diff_pct_correct_acceptable': abs(table['A'][phase]['pct_correct_acceptable'] - table['B'][phase]['pct_correct_acceptable']),
                'diff_pct_invalid': abs(table['A'][phase]['pct_invalid'] - table['B'][phase]['pct_invalid']),
            }

    # أسباب البطلان بعد الاستبدال لكل كورييه
    def reason(w):
        if set(w) & set('gxjbuvz'):
            return 'حرف خارج الأبجدية'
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

    reasons_after = {}
    for k in ('A', 'B'):
        c = collections.Counter(reason(w) for w in groups[k]['after'] if classes_after[w] == 'invalid')
        reasons_after[k] = dict(c)

    # أبجدية النص بعد الاستبدال
    alpha_after = collections.Counter(s for w, _, _ in sub_words for s in bar5.tokenize(w))
    alpha_before = collections.Counter(s for w, _, _ in rows for s in bar5.tokenize(w))

    out = {'manuscript': path,
           'substitutions': SUBST,
           'note': 'تطبيع افتراضي: هذه استبدالات قياسية في تحليل زانتبرجن، وليست وصفًا للمخطوط كما هو. أبجدية النص تتغيّر فعليًا بعدها.',
           'shape_changes': dict(shape_changes),
           'shapes_changed_total': sum(shape_changes.values()),
           'words_changed': words_changed,
           'alphabet_before': dict(alpha_before),
           'alphabet_after': dict(alpha_after),
           'alphabet_size_before': len(alpha_before),
           'alphabet_size_after': len(alpha_after),
           'table': table, 'gaps': gaps,
           'reasons_after': reasons_after}

    if gaps:
        g = gaps['after']['diff_pct_correct_acceptable']
        out['verdict'] = {'result': 'universal (الفرق كان رسم حروف)' if g < 1 else 'فرق بنيوي باقٍ',
                          'diff_after': g}

    with open(os.path.join(a.outdir, 'step5-substitution.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['language', 'phase', 'n_words', 'correct', 'acceptable', 'correct_acceptable',
                    'pct_correct_acceptable', 'invalid', 'pct_invalid'])
        for k in ('A', 'B', 'unspecified'):
            if k not in table:
                continue
            for phase in ('before', 'after'):
                t = table[k][phase]
                w.writerow([k, phase, t['n_words'], t['correct'], t['acceptable'], t['correct_acceptable'],
                            '%.3f' % t['pct_correct_acceptable'], t['invalid'], '%.3f' % t['pct_invalid']])

    with open(os.path.join(a.outdir, 'step5-breakdown.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    print('substitutions applied: %d shapes in %d words' % (sum(shape_changes.values()), words_changed))
    print('per letter:', dict(shape_changes))
    print('alphabet %d -> %d' % (len(alpha_before), len(alpha_after)))
    for k in ('A', 'B', 'unspecified'):
        if k in table:
            for phase in ('before', 'after'):
                t = table[k][phase]
                print('%-11s %-6s n=%6d  C+A %6d (%.3f%%)  INVALID %5d (%.3f%%)'
                      % (k, phase, t['n_words'], t['correct_acceptable'], t['pct_correct_acceptable'],
                         t['invalid'], t['pct_invalid']))
    if gaps:
        print('gap C+A: before %.3f · after %.3f' % (gaps['before']['diff_pct_correct_acceptable'],
                                                     gaps['after']['diff_pct_correct_acceptable']))
        print('gap INVALID: before %.3f · after %.3f' % (gaps['before']['diff_pct_invalid'],
                                                         gaps['after']['diff_pct_invalid']))
        print('verdict:', out['verdict'])
        print('reasons after:', reasons_after)
    return 0


if __name__ == '__main__':
    sys.exit(main())
