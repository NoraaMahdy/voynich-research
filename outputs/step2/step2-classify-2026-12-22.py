#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
step2-classify-2026-12-22.py
============================
تصنيف ثلاثي لكل كلمة في متن البار الخامس بقواعد M2 المفروغة (m2-spec-transcribed.md):
  CORRECT     : الكلمة تُقطَّع كاملة إلى بلوكات صحيحة (كل بلوك ينتهي بنهائي، 1-3 عناصر جذر).
  ACCEPTABLE  : تُقطَّع كاملة، وفيها بلوك مقبول واحد على الأقل (بلا نهائي وينتهي بـ s/d، أو 4 عناصر جذر).
  INVALID     : لا يوجد تقطيع كامل (الحالات الثلاث: بداية في غير أول البلوك، بلوك بلا نهائي
                ينتهي بـ core/tail غير s/d، ذيل بلا core).
ثم يقيس «البار الخامس» على أربع مجموعات: CORRECT، CORRECT+ACCEPTABLE، INVALID، ALL.
قياس البار الخامس مستورد من bar5-reimpl-2026-12-22.py (نفس الملف المجاور)، بلا أي تغيير في المعاملات.

المخرجات: step2-classification.csv · step2-redundancy.json · step2-interpretation.md
التشغيل:  python3 step2-classify-2026-12-22.py --manuscript inputs/ZL3b-n.txt
"""
import argparse
import collections
import csv
import functools
import importlib.util
import json
import os
import re
import sys


# ---------------------------------------------------------------- مسارات محمولة
def find_manuscript(arg=None):
    """مسار المخطوط: من --manuscript، وإلا inputs/ZL3b-n.txt صعودًا من مكان السكربت."""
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
    """مسار سكربت مساعد: مجلد السكربت أولًا، ثم ../step2/."""
    d = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(d, filename),
                 os.path.join(d, '..', 'step2', filename),
                 os.path.join(d, '..', '..', 'step2', filename)):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    raise SystemExit('helper not found: %s (looked in script dir and ../step2/)' % filename)


HERE = os.path.dirname(os.path.abspath(__file__))


def load_bar5(path=None):
    path = path or find_module('bar5-reimpl-2026-12-22.py')
    spec = importlib.util.spec_from_file_location('bar5_reimpl', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- مواصفة M2
CORES3 = ('cth', 'ckh', 'cph', 'cfh')
CORES2 = ('ch', 'sh')
GALLOWS = 'ktpf'
CIRCLES = 'oay'
SINGLE = 'dsktpf'
FINAL_RE = re.compile(r'^(?:[oay])?(?:i{0,4})(?:[nrl m])?$'.replace(' ', ''))


def cores_at(s, i):
    out = []
    for c in CORES3:
        if s.startswith(c, i):
            out.append(3)
    for c in CORES2:
        if s.startswith(c, i):
            out.append(2)
    if i + 1 < len(s) and s[i] in CIRCLES and s[i + 1] in GALLOWS:
        out.append(2)
    if s[i] in SINGLE:
        out.append(1)
    if s[i] == 'o' and i + 1 < len(s) and s[i + 1] == 'e':
        out.append(1)
    return out


def root_parses(s):
    res = set()

    def rec(i, ncores):
        if ncores > 4:
            return
        if i == len(s):
            res.add(ncores)
            return
        for L in cores_at(s, i):
            j = i + L
            for t in range(0, 5):
                k = j + t
                if s[j:k] != 'e' * t:
                    break
                rec(k, ncores + 1)

    if s.startswith('q'):
        rec(1, 0)
    rec(0, 0)
    return res


def block_status(s):
    n = len(s)
    for cut in range(n - 1, -1, -1):
        f = s[cut:]
        if not FINAL_RE.match(f):
            continue
        if any(c <= 3 for c in root_parses(s[:cut])):
            return 'valid'
    counts = root_parses(s)
    if counts:
        if 4 in counts:
            return 'acceptable'
        if s and s[-1] in 'sd':
            return 'acceptable'
    return 'invalid'


@functools.lru_cache(maxsize=300000)
def classify(word):
    """'correct' لو فيه تقطيع كل بلوكاته صحيحة، وإلا 'acceptable' لو فيه تقطيع كامل، وإلا 'invalid'."""
    n = len(word)

    @functools.lru_cache(maxsize=None)
    def rec(i, nb, worst):
        if i == n:
            return worst if nb >= 1 else None
        if nb >= 5:
            return None
        best = None
        for j in range(i + 1, n + 1):
            st = block_status(word[i:j])
            if st == 'invalid':
                continue
            w2 = 'acceptable' if (worst == 'acceptable' or st == 'acceptable') else 'valid'
            r = rec(j, nb + 1, w2)
            if r == 'valid':
                return 'valid'
            if r == 'acceptable':
                best = 'acceptable'
        return best

    r = rec(0, 0, 'valid')
    if r == 'valid':
        return 'correct'
    if r == 'acceptable':
        return 'acceptable'
    return 'invalid'


# ---------------------------------------------------------------- التشغيل
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript')
    ap.add_argument('--outdir', default=HERE)
    a = ap.parse_args(argv)
    a.manuscript = find_manuscript(a.manuscript)
    bar5 = load_bar5()

    words = bar5.load_manuscript(a.manuscript)
    counts = collections.Counter(words)
    classes = {w: classify(w) for w in counts}

    # ١) تصنيف كل نوع
    rows = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    with open(os.path.join(a.outdir, 'step2-classification.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['word', 'tokens', 'class'])
        for word, n in rows:
            w.writerow([word, n, classes[word]])

    tok_by_class = collections.Counter()
    typ_by_class = collections.Counter()
    for word, n in counts.items():
        tok_by_class[classes[word]] += n
        typ_by_class[classes[word]] += 1

    correct = [w for w in words if classes[w] == 'correct']
    acceptable = [w for w in words if classes[w] == 'acceptable']
    invalid = [w for w in words if classes[w] == 'invalid']

    subsets = {
        'CORRECT': correct,
        'CORRECT+ACCEPTABLE': correct + acceptable,
        'INVALID': invalid,
        'ALL': words,
    }
    out = {
        'manuscript': a.manuscript,
        'loader': 'bar5 manuscript loader (P loci, first alternative, braces kept, ? words dropped, >=2 words per line)',
        'tokens_total': len(words),
        'types_total': len(counts),
        'tokens_by_class': dict(tok_by_class),
        'types_by_class': dict(typ_by_class),
        'subsets': {},
        'recorded_bar5': bar5.RECORDED,
    }
    for name, ws in subsets.items():
        m = bar5.measure(ws)
        m['n_words'] = len(ws)
        out['subsets'][name] = m

    # ٢) متن @P0/+P0 مع 4 كلمات على الأقل (متن أقدم في الريبو)، كرقم منفصل
    #    نفس التصنيف الثلاثي ونفس القياس لكل subset، ويتكتب في alt_text_P0_4words
    alt_words = load_p0(a.manuscript)
    alt = bar5.measure(alt_words)
    alt['n_words'] = len(alt_words)
    alt['note'] = 'loci @P0/+P0 with >=4 words (analyze.py rule); same bar5 tokenisation'
    alt_classes = {w: classify(w) for w in set(alt_words)}
    alt_correct = [w for w in alt_words if alt_classes[w] == 'correct']
    alt_accept = [w for w in alt_words if alt_classes[w] == 'acceptable']
    alt_invalid = [w for w in alt_words if alt_classes[w] == 'invalid']
    alt['subsets'] = {}
    for name, ws in [('CORRECT', alt_correct),
                     ('CORRECT+ACCEPTABLE', alt_correct + alt_accept),
                     ('INVALID', alt_invalid),
                     ('ALL', alt_words)]:
        m = bar5.measure(ws)
        m['n_words'] = len(ws)
        alt['subsets'][name] = m
    out['alt_text_P0_4words'] = alt

    with open(os.path.join(a.outdir, 'step2-redundancy.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    cols = ['n_words', 'shapes', 'shape_stock', 'H_shape', 'units', 'unit_stock', 'H_unit',
            'ell', 'bits_per_shape', 'delta_frac', 'merges']
    print('%-20s | ' % 'subset' + ' | '.join(cols))
    for name in ['CORRECT', 'CORRECT+ACCEPTABLE', 'INVALID', 'ALL']:
        d = out['subsets'][name]
        print('%-20s | ' % name + ' | '.join('%.6f' % d[c] if isinstance(d[c], float) else str(d[c]) for c in cols))
    print()
    print('tokens by class:', dict(tok_by_class))
    print('types by class :', dict(typ_by_class))
    print('alt text @P0/+P0 >=4 words:', {k: (round(v, 6) if isinstance(v, float) else v) for k, v in alt.items() if k != 'top_units'})
    return 0


def load_p0(path):
    """نفس قاعدة analyze.py: loci بالحالة @P0 أو +P0، وتُهمل السطور التي فيها أقل من 4 كلمات."""
    words = []
    for line in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        m = re.match(r'^<([^>]+)>\s*(.*)$', line)
        if not m:
            continue
        tag, body = m.group(1), m.group(2)
        if '.' not in tag:
            continue
        st = tag.split(',', 1)[1].split(',')[0] if ',' in tag else ''
        if st not in ('@P0', '+P0'):
            continue
        body = re.sub(r'<%>|<\$>', '', body)
        body = re.sub(r'<![^>]*>', '', body)
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = re.sub(r'\{[^}]*\}', '', body)
        ws = [re.sub(r'[^a-z]', '', w) for w in re.split(r'[.,]', body)]
        ws = [w for w in ws if w]
        if len(ws) < 4:
            continue
        words.extend(ws)
    return words


if __name__ == '__main__':
    sys.exit(main())
