#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
step7-recalc-2026-12-22.py — إعادة حساب الطبقة الصارمة عند حجم A (46,465) وحجم B (102,346).

الغرض: هل قيمة Δ/H_shape تتحدد بحجم النص وحده، أم أن فرق A/B حقيقي بعد توحيد الحجم؟

أربع كتل، كل واحدة 100 سحب (أو أكثر) بحسب --draws:
  whole_46465   : سحب من الكوربس كله (A+B) بحجم 46,465 شكلًا
  whole_102346  : سحب من الكوربس كله (A+B) بحجم 102,346 شكلًا
  B_to_46465    : سحب من B فقط بحجم 46,465 (مقارنة بـ A كامل)
  A_to_102346   : سحب من A فقط بحجم 102,346 (مقارنة بـ B كامل)

السحب: كلمات كاملة مع الإرجاع (bootstrap) حتى بلوغ الحجم المستهدف أو تجاوزه بكلمة واحدة،
ويُسجَّل الحجم الفعلي لكل سحب. القياس بنفس bar5.measure ونفس المعاملات.

قابل للاستئناف: كل كتلة تُحفظ في ملف JSON بعد إتمامها، وإعادة التشغيل تتخطى المكتمل.
"""
import argparse, collections, importlib.util, json, os, random, re, statistics, sys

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


def summarize(vals):
    n = len(vals)
    m = statistics.fmean(vals)
    sd = statistics.pstdev(vals) if n > 1 else 0.0
    s = sorted(vals)
    def pct(p):
        k = (len(s) - 1) * p
        lo = int(k)
        hi = min(lo + 1, len(s) - 1)
        return s[lo] + (s[hi] - s[lo]) * (k - lo)
    return {'n_draws': n, 'mean': m, 'sd': sd, 'cv': (sd / m if m else 0.0),
            'min': s[0], 'p05': pct(0.05), 'p25': pct(0.25), 'p50': pct(0.50),
            'p75': pct(0.75), 'p95': pct(0.95), 'max': s[-1]}


def draw(words, target, shapes_of, rng):
    out = []
    total = 0
    while total < target:
        w = words[rng.randrange(len(words))]
        out.append(w)
        total += shapes_of[w]
    return out, total


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript')
    ap.add_argument('--outdir', default=HERE)
    ap.add_argument('--draws', type=int, default=100)
    ap.add_argument('--budget-seconds', type=float, default=100.0)
    a = ap.parse_args(argv)
    path = find_manuscript(a.manuscript)
    bar5 = load_mod('bar5-reimpl-2026-12-22.py', 'bar5_reimpl')

    rows = load_words_with_folio(path)
    ref = bar5.load_manuscript(path)
    if [w for w, _ in rows] != ref:
        raise SystemExit('STOP: word list differs from the bar5 manuscript')

    A = [w for w, lg in rows if lg == 'A']
    B = [w for w, lg in rows if lg == 'B']
    AB = A + B
    shapes_of = {}
    for w in set(rows_w for rows_w, _ in rows):
        shapes_of[w] = len(bar5.tokenize(w))

    state_path = os.path.join(a.outdir, 'step7-recalc.json')
    state = json.load(open(state_path, encoding='utf-8')) if os.path.exists(state_path) else {}

    base = {'manuscript': path,
            'corpus': {'A_words': len(A), 'B_words': len(B), 'AB_words': len(AB),
                       'A_shapes': sum(shapes_of[w] for w in A),
                       'B_shapes': sum(shapes_of[w] for w in B),
                       'AB_shapes': sum(shapes_of[w] for w in AB)},
            'actual': {'A': bar5.measure(A)['delta_frac'], 'B': bar5.measure(B)['delta_frac'],
                       'AB': bar5.measure(AB)['delta_frac']},
            'blocks': state.get('blocks', {})}
    state = base

    blocks = [('whole_46465', AB, 46465, 101),
              ('whole_102346', AB, 102346, 202),
              ('B_to_46465', B, 46465, 303),
              ('A_to_102346', A, 102346, 404)]

    import time
    t0 = time.time()
    for name, words, target, seed in blocks:
        blk = state['blocks'].get(name)
        if blk and len(blk['values']) >= a.draws:
            continue
        vals = blk['values'] if blk else []
        sizes = blk['sizes'] if blk else []
        rng = random.Random(seed + len(vals))
        while len(vals) < a.draws:
            ws, actual = draw(words, target, shapes_of, rng)
            m = bar5.measure(ws)
            vals.append(m['delta_frac'])
            sizes.append(actual)
            state['blocks'][name] = {'target': target, 'values': vals, 'sizes': sizes,
                                     'mean_size': statistics.fmean(sizes), 'summary': summarize(vals)}
            json.dump(state, open(state_path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
            if time.time() - t0 > a.budget_seconds:
                print('budget reached; %s has %d/%d draws' % (name, len(vals), a.draws))
                return 0
        print('block %s done: %d draws, mean %.6f' % (name, len(vals), summarize(vals)['mean']))
    print('all blocks complete')
    return 0


if __name__ == '__main__':
    sys.exit(main())
