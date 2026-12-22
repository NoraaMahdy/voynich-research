#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
m2-coverage-2026-12-22.py
=========================
اختبار تغطية نموذج M2 (زانتبرجن، voynich.nu/wmod) لكلمات المخطوط، ثم حساب «البار الخامس»
على ثلاث مجموعات: المغطى، غير المغطى، والأصل كاملًا.

مواصفة M2 المفروغة: m2-spec-transcribed.md
نموذج M2 كما طُبّق هنا:
  * الكلمة = 1 إلى 5 بلوكات.
  * البلوك الصحيح = [q]? (core tail?){0..3} نهائي، والنهائي إلزامي.
  * core = واحد من 13: d, ch, k, t, sh, s, p, cth, ckh, f, oe, cph, cfh
           والمشنقة k,t,p,f قد تُسبق بدائرة o/a/y.
  * tail = e, ee, eee, eeee (0 إلى 4).
  * نهائي = [دائرة o/a/y]? [i]{0..4} [سائل n/r/l/m]?  (ليس كله فارغًا) = 99 صيغة ممكنة.
  * مقبول: بلا نهائي وينتهي بـ s أو d (نمط {m})، أو أربعة عناصر جذر.
  * الكلمة مغطاة لو أمكن تقطيعها كاملًا إلى بلوكات صحيحة أو مقبولة.
هذا تقطيع شامل (DP) يقبل أي تقسيم صحيح ممكن، لا قاعدة o الحتمية فقط.

قياس البار الخامس يُستورد من bar5-reimpl-2026-12-22.py (نفس الملف المجاور)، لا يُعاد كتابته هنا.

التشغيل:
    python3 m2-coverage-2026-12-22.py --manuscript inputs/ZL3b-n.txt
    python3 m2-coverage-2026-12-22.py --json
"""
import argparse
import collections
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
BAR5_PATH = os.path.join(HERE, 'bar5-reimpl-2026-12-22.py')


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
SINGLE = 'dsk tpf'.replace(' ', '')
FINAL_RE = re.compile(r'^(?:[oay])?(?:i{0,4})(?:[nrl m])?$'.replace(' ', ''))


def cores_at(s, i):
    """كل الحروف الجذرية الممكنة عند الموضع i، مع طولها."""
    out = []
    for c in CORES3:
        if s.startswith(c, i):
            out.append(3)
    for c in CORES2:
        if s.startswith(c, i):
            out.append(2)
    if i + 1 < len(s) and s[i] in CIRCLES and s[i + 1] in GALLOWS:
        out.append(2)                       # دائرة + مشنقة
    if s[i] in SINGLE:
        out.append(1)
    if s[i] == 'o' and i + 1 < len(s) and s[i + 1] == 'e':
        out.append(1)                       # core «oe»: الـ o جذر والـ e ذيل
    return out


def root_parses(s):
    """هل s = q? (core tail?)* ؟ يعيد مجموعة أعداد عناصر الجذر الممكنة."""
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
    """'valid' أو 'acceptable' أو 'invalid' لبلوك واحد."""
    n = len(s)
    for cut in range(n - 1, -1, -1):        # نهائي غير فارغ في النهاية
        f = s[cut:]
        if not FINAL_RE.match(f):
            continue
        if any(c <= 3 for c in root_parses(s[:cut])):
            return 'valid'
    counts = root_parses(s)                 # مقبول: بلا نهائي
    if counts:
        if 4 in counts:
            return 'acceptable'
        if s and s[-1] in 'sd':
            return 'acceptable'
    return 'invalid'


@functools.lru_cache(maxsize=200000)
def word_covered(word):
    """هل يمكن تقطيع الكلمة إلى 1..5 بلوكات، كلها صحيحة أو مقبولة؟"""
    n = len(word)

    @functools.lru_cache(maxsize=None)
    def rec(i, nb):
        if i == n:
            return nb >= 1
        if nb >= 5:
            return False
        for j in range(i + 1, n + 1):
            if block_status(word[i:j]) in ('valid', 'acceptable') and rec(j, nb + 1):
                return True
        return False

    return rec(0, 0)


# ---------------------------------------------------------------- التشغيل
def run(path):
    bar5 = load_bar5()
    words = bar5.load_manuscript(path)
    types = collections.Counter(words)
    covered = [w for w in words if word_covered(w)]
    uncovered = [w for w in words if not word_covered(w)]
    types_covered = sum(1 for w in types if word_covered(w))

    out = {
        'manuscript': path,
        'tokens_total': len(words),
        'types_total': len(types),
        'tokens_covered': len(covered),
        'tokens_uncovered': len(uncovered),
        'types_covered': types_covered,
        'types_uncovered': len(types) - types_covered,
        'token_coverage': len(covered) / len(words),
        'type_coverage': types_covered / len(types),
        'bar5': {
            'covered': bar5.measure(covered),
            'uncovered': bar5.measure(uncovered),
            'original': bar5.measure(words),
        },
        'recorded_original': bar5.RECORDED,
    }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='تغطية M2 + البار الخامس على المغطى/غير المغطى/الأصل')
    ap.add_argument('--manuscript')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    r = run(find_manuscript(a.manuscript))

    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
        return 0

    print('manuscript: %s' % r['manuscript'])
    print('tokens %d · types %d' % (r['tokens_total'], r['types_total']))
    print('covered tokens %d (%.4f) · covered types %d (%.4f)'
          % (r['tokens_covered'], r['token_coverage'], r['types_covered'], r['type_coverage']))
    print('uncovered tokens %d (%.4f) · uncovered types %d (%.4f)'
          % (r['tokens_uncovered'], 1 - r['token_coverage'],
             r['types_uncovered'], 1 - r['type_coverage']))
    cols = ['shapes', 'shape_stock', 'H_shape', 'units', 'unit_stock',
            'H_unit', 'ell', 'bits_per_shape', 'delta_frac', 'merges']
    print()
    print('%-10s | ' % 'text' + ' | '.join(cols))
    for k in ['covered', 'uncovered', 'original']:
        d = r['bar5'][k]
        print('%-10s | ' % k + ' | '.join('%.6f' % d[c] if isinstance(d[c], float) else str(d[c]) for c in cols))
    d = r['recorded_original']
    print('%-10s | ' % 'recorded' + ' | '.join('%.6f' % d[c] if isinstance(d[c], float) else str(d[c]) for c in cols))
    return 0


if __name__ == '__main__':
    sys.exit(main())
