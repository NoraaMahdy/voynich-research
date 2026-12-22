#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
line_template.py — قالب السطر: هل للسطر قالب أصناف، وهل الأشكال مشتركة بين الأقسام؟

DEFINITION, written before the run (see README for the same text in both languages):
  unit   : one EVA letter; the digraphs ch, sh, ee, ii are one unit each
           (same folding as the bar5 tokenizer used in steps 2-7, and the
           unit definition of register entries 5.2 and 5.4).
  line   : a running-text line of ZL3b-n, i.e. a locus whose code field
           starts with P. Text only: <...> tags removed, [a:b] -> a,
           braces {} removed, then split on [.,;=\\s]+.
  token  : a split piece with >= 2 units. Pieces with fewer units are dropped.
  class  : the number of digit-units in the token, digits being
           o=6 y=5 e=4 ch=3 i=2 a=1 d=0. 6 means "6 or more".
           A token with zero digit-units is class 0.
           A token containing an unreadable unit ('?') is class X (no value).
  shape  : the sequence of classes of a line, in order.
  metric : number of distinct shapes; top-5 coverage and top-10 coverage =
           share of lines whose shape is one of the 5 (10) most frequent shapes.
  control: 200 shuffles of the token pool inside the language group, re-cut by
           the original line lengths (token multiset and line lengths kept).
  verdict: template exists (Standing) iff observed top-5 coverage is strictly
           above the 95th percentile of the 200 shuffles; otherwise Failed.
  fixed/variable: inside the length group of a top shape, a position is fixed
           if its class entropy is below 1.0 bit, variable otherwise.
  sections: the section names of the file's page comments, mapped exactly as
           outputs/2026-12-16/scripts/context_test-c51d36e4.py maps them.
  section control: 200 shuffles of section labels across lines, keeping the
           section sizes; same metrics recomputed.

Outputs (next to this script, in ../results/): line_template-results.json,
line-shapes.csv, line-shape-top.csv, section-sharing.csv
Run: python3 line_template.py [--manuscript PATH]
"""
import argparse
import collections
import csv
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.normpath(os.path.join(HERE, '..', 'results'))

COMPOUNDS = ('ch', 'sh', 'ee', 'ii')
DIGIT = {'o': 6, 'y': 5, 'e': 4, 'ch': 3, 'i': 2, 'a': 1, 'd': 0}
CAP = 6
REPS = 200
SEED = 20261222
FIXED_BITS = 1.0

SECMAP = {'herbal': 'herbal', 'biological': 'biological', 'pharmaceutical': 'pharmaceutical',
          'phamaceutical': 'pharmaceutical', 'cosmological': 'cosmological',
          'astronomical': 'astronomical', 'text only / stars': 'text-only',
          'text only/ stars': 'text-only', 'text only  / stars': 'text-only',
          'text only': 'text-only'}
ZODIAC = {'pisces', 'aries (dark)', 'aries (light)', 'taurus (light)', 'taurus (dark)', 'gemini',
          'cancer', 'leo', 'virgo', 'libra', 'scorpius', 'sagittarius'}


def find_manuscript(arg=None):
    if arg:
        return arg
    d = HERE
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


def units(word):
    """EVA -> units, ch/sh/ee/ii folded; '?' kept as a unit; other chars ignored."""
    out, i = [], 0
    while i < len(word):
        for c in COMPOUNDS:
            if word.startswith(c, i):
                out.append(c)
                i += len(c)
                break
        else:
            ch = word[i]
            if ('a' <= ch <= 'z') or ch == '?':
                out.append(ch)
            i += 1
    return out


def classify(us):
    if '?' in us:
        return 'X'
    n = sum(1 for u in us if u in DIGIT)
    if n == 0:
        return '0'
    return str(n if n < CAP else CAP)


def page_languages(path):
    """page tag -> $L value, from the page header lines (no comma in the tag)."""
    lang = {}
    for ln in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
        if not m or ',' in m.group(1):
            continue
        lm = re.search(r'\$L=([A-Za-z?])', m.group(2))
        lang[m.group(1)] = lm.group(1) if lm else None
    return lang


def load(path):
    """-> list of lines: {tag, folio, lang, section, tokens, shape}"""
    rows = []
    section = None
    pend = False
    lang = page_languages(path)
    for ln in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        if ln.startswith('#'):
            s = ln[1:].strip()
            if re.match(r'^page\s+\d+', s, re.I):
                pend = True
                continue
            if pend:
                low = s.lower()
                if low in SECMAP:
                    section = SECMAP[low]
                elif low in ZODIAC:
                    section = 'astronomical'
                pend = False
            continue
        pend = False
        m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
        if not m:
            continue
        tag, body = m.group(1), m.group(2)
        if ',' not in tag:
            continue
        code = tag.split(',', 1)[1].split(',')[0]
        if code[1:2] != 'P':
            continue
        body = re.sub(r'<[^>]*>', '', body)
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = re.sub(r'[{}]', '', body)
        toks, classes = [], []
        for w in re.split(r'[.,;=\s]+', body):
            if not w:
                continue
            us = units(w)
            if len(us) < 2:
                continue
            toks.append(w)
            classes.append(classify(us))
        folio = tag.split('.', 1)[0]
        rows.append({'tag': tag, 'folio': folio, 'lang': lang.get(folio),
                     'section': section, 'tokens': toks, 'shape': tuple(classes)})
    return rows


def entropy(counts):
    n = sum(counts)
    if n == 0:
        return 0.0
    return -sum((c / n) * math.log2(c / n) for c in counts if c)


def metrics(shapes):
    n = len(shapes)
    cnt = collections.Counter(shapes)
    order = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
    top5 = sum(v for _, v in order[:5]) / n if n else 0.0
    top10 = sum(v for _, v in order[:10]) / n if n else 0.0
    return {'lines': n, 'distinct_shapes': len(cnt),
            'top5_coverage': top5, 'top10_coverage': top10,
            'top': [{'shape': '-'.join(s), 'lines': v, 'share': v / n} for s, v in order[:10]]}


def p95(vals):
    v = sorted(vals)
    return v[int(0.95 * len(v))] if v else 0.0


def shuffle_group(rows):
    """200 shuffles of the token pool, re-cut by original line lengths."""
    pool = [t for r in rows for t in r['tokens']]
    lens = [len(r['tokens']) for r in rows]
    rnd = random.Random(SEED)
    out = {'distinct_shapes': [], 'top5_coverage': [], 'top10_coverage': []}
    for _ in range(REPS):
        rnd.shuffle(pool)
        shapes, i = [], 0
        for L in lens:
            shapes.append(tuple(classify(units(t)) for t in pool[i:i + L]))
            i += L
        m = metrics(shapes)
        for k in out:
            out[k].append(m[k])
    return out


def pos_profile(rows, shape):
    """per-position entropy inside the length group of a shape."""
    L = len(shape)
    grp = [r['shape'] for r in rows if len(r['shape']) == L]
    prof = []
    for p in range(L):
        cnt = collections.Counter(s[p] for s in grp)
        h = entropy(list(cnt.values()))
        mode, mv = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        prof.append({'position': p + 1, 'entropy_bits': h,
                     'fixed': h < FIXED_BITS, 'modal_class': mode,
                     'modal_share': mv / len(grp),
                     'top_shape_class': shape[p],
                     'classes': dict(sorted(cnt.items()))})
    return {'length_group_lines': len(grp), 'positions': prof}


def section_stats(rows):
    bys = collections.defaultdict(list)
    for r in rows:
        if r['section']:
            bys[r['section']].append(r['shape'])
    secs = sorted(bys)
    sets = {s: set(bys[s]) for s in secs}
    shared_types = {}
    for s in secs:
        others = set()
        for t in secs:
            if t != s:
                others |= sets[t]
        shared_types[s] = len(sets[s] & others)
    line_shared = {}
    for s in secs:
        others = set()
        for t in secs:
            if t != s:
                others |= sets[t]
        n = len(bys[s])
        line_shared[s] = sum(1 for sh in bys[s] if sh in others) / n if n else 0.0
    pairs = {}
    for a in range(len(secs)):
        for b in range(a + 1, len(secs)):
            A, B = sets[secs[a]], sets[secs[b]]
            pairs['%s|%s' % (secs[a], secs[b])] = len(A & B) / len(A | B) if (A | B) else 0.0
    allshapes = collections.Counter()
    for s in secs:
        for sh in sets[s]:
            allshapes[sh] += 1
    n_sections_of_shape = collections.Counter(allshapes.values())
    return {'sections': secs,
            'per_section': {s: {'lines': len(bys[s]), 'distinct_shapes': len(sets[s]),
                                'shapes_shared_with_other_sections': shared_types[s],
                                'share_of_lines_whose_shape_occurs_elsewhere': line_shared[s]}
                            for s in secs},
            'pairwise_jaccard': pairs,
            'shape_section_counts': {str(k): v for k, v in sorted(n_sections_of_shape.items())},
            'mean_pairwise_jaccard': (sum(pairs.values()) / len(pairs)) if pairs else 0.0,
            'line_share_global': (sum(line_shared[s] * len(bys[s]) for s in secs)
                                  / sum(len(bys[s]) for s in secs)) if secs else 0.0}


def section_control(rows):
    """200 shuffles of section labels across lines, section sizes kept."""
    tagged = [r for r in rows if r['section']]
    labels = [r['section'] for r in tagged]
    shapes = [r['shape'] for r in tagged]
    rnd = random.Random(SEED + 1)
    jac, share = [], []
    for _ in range(REPS):
        lab = labels[:]
        rnd.shuffle(lab)
        fake = [{'section': l, 'shape': s} for l, s in zip(lab, shapes)]
        st = section_stats(fake)
        jac.append(st['mean_pairwise_jaccard'])
        share.append(st['line_share_global'])
    return {'mean_pairwise_jaccard': jac, 'line_share_global': share}


def r6(x):
    return round(x, 6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript', default=None)
    args = ap.parse_args()
    path = find_manuscript(args.manuscript)
    rows = load(path)

    groups = collections.OrderedDict()
    groups['A'] = [r for r in rows if r['lang'] == 'A']
    groups['B'] = [r for r in rows if r['lang'] == 'B']
    groups['ALL'] = rows

    res = {'definition': {
        'unit': 'one EVA letter; ch, sh, ee, ii are one unit each',
        'line': 'P-locus running-text line; tags removed, [a:b]->a, {} removed, split on [.,;=space]',
        'token': 'split piece with >= 2 units',
        'class': 'number of digit-units (o=6 y=5 e=4 ch=3 i=2 a=1 d=0), 6 = 6 or more, '
                 '0 digit-units -> 0, token with ? -> X',
        'shape': 'sequence of classes of the line',
        'control': '200 shuffles of the token pool inside the group, re-cut by original line lengths',
        'verdict_rule': 'top-5 coverage strictly above the 95th percentile of the 200 shuffles -> Standing',
        'fixed_bits': FIXED_BITS, 'reps': REPS, 'seed': SEED},
        'corpus': {'lines_total': len(rows),
                   'lines_with_tokens': sum(1 for r in rows if r['tokens']),
                   'lines_one_token': sum(1 for r in rows if len(r['tokens']) == 1),
                   'lines_no_token': sum(1 for r in rows if not r['tokens']),
                   'tokens_total': sum(len(r['tokens']) for r in rows),
                   'tokens_class_X': sum(1 for r in rows for c in r['shape'] if c == 'X'),
                   'tokens_class_0': sum(1 for r in rows for c in r['shape'] if c == '0'),
                   'lines_A': len(groups['A']), 'lines_B': len(groups['B']),
                   'lines_no_lang': len(rows) - len(groups['A']) - len(groups['B']),
                   'pages_A': len({r['folio'] for r in groups['A']}),
                   'pages_B': len({r['folio'] for r in groups['B']}),
                   'pages_no_lang': len({r['folio'] for r in rows}) - len({r['folio'] for r in groups['A']}) - len({r['folio'] for r in groups['B']})},
        'groups': {}}

    for g, grows in groups.items():
        grows = [r for r in grows if r['tokens']]
        obs = metrics([r['shape'] for r in grows])
        null = shuffle_group(grows)
        p95s = {k: p95(v) for k, v in null.items()}
        med = {k: sorted(v)[len(v) // 2] for k, v in null.items()}
        pv = (1 + sum(1 for v in null['top5_coverage'] if v >= obs['top5_coverage'])) / (1 + REPS)
        pv_low = (1 + sum(1 for v in null['top5_coverage'] if v <= obs['top5_coverage'])) / (1 + REPS)
        verdict = 'Standing' if obs['top5_coverage'] > p95s['top5_coverage'] else 'Failed'
        gd = {'observed': obs,
              'shuffle_median': med, 'shuffle_p95': p95s,
              'shuffle_min': {k: min(v) for k, v in null.items()},
              'shuffle_max': {k: max(v) for k, v in null.items()},
              'p_top5': pv, 'p_top5_low': pv_low, 'verdict': verdict,
              'class_histogram': dict(sorted(collections.Counter(
                  c for r in grows for c in r['shape']).items())),
              'shape_length_histogram': {str(k): v for k, v in sorted(collections.Counter(
                  len(r['shape']) for r in grows).items())},
              'positions': {t['shape']: pos_profile(grows, tuple(t['shape'].split('-')))
                            for t in obs['top'][:5]}}
        res['groups'][g] = gd

    # variant: drop tokens containing '?' instead of classing them X
    variant = {}
    for g, grows in groups.items():
        shp = [tuple(c for c in r['shape'] if c != 'X') for r in grows if r['tokens']]
        shp = [s for s in shp if s]
        m = metrics(shp)
        variant[g] = {'lines': m['lines'], 'distinct_shapes': m['distinct_shapes'],
                      'top5_coverage': r6(m['top5_coverage']), 'top10_coverage': r6(m['top10_coverage'])}
    res['variant_drop_X_tokens'] = variant

    sec = section_stats(rows)
    ctl = section_control(rows)
    sec['control'] = {'mean_pairwise_jaccard_median': sorted(ctl['mean_pairwise_jaccard'])[REPS // 2],
                      'mean_pairwise_jaccard_p95': p95(ctl['mean_pairwise_jaccard']),
                      'line_share_global_median': sorted(ctl['line_share_global'])[REPS // 2],
                      'line_share_global_p95': p95(ctl['line_share_global']),
                      'line_share_global_max': max(ctl['line_share_global']),
                      'p_high': (1 + sum(1 for v in ctl['line_share_global'] if v >= sec['line_share_global'])) / (1 + REPS),
                      'p_low': (1 + sum(1 for v in ctl['line_share_global'] if v <= sec['line_share_global'])) / (1 + REPS),
                      'mean_pairwise_jaccard_p_low': (1 + sum(1 for v in ctl['mean_pairwise_jaccard'] if v <= sec['mean_pairwise_jaccard'])) / (1 + REPS)}
    sec['verdict'] = ('Standing (shapes are shared across sections more than chance)'
                      if sec['line_share_global'] > sec['control']['line_share_global_p95']
                      else 'Failed (shapes are not shared across sections more than chance)')
    res['sections'] = sec

    def clean(o):
        if isinstance(o, float):
            return round(o, 6)
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in sorted(o.items())}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        return o

    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, 'line_template-results.json'), 'w', encoding='utf-8') as f:
        json.dump(clean(res), f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')

    with open(os.path.join(OUTDIR, 'line-shapes.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lang', 'section', 'tag', 'n_tokens', 'shape'])
        for r in sorted(rows, key=lambda r: r['tag']):
            w.writerow([r['lang'] or '', r['section'] or '', r['tag'],
                        len(r['shape']), '-'.join(r['shape'])])

    with open(os.path.join(OUTDIR, 'line-shape-top.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['group', 'rank', 'shape', 'lines', 'share'])
        for g in ('A', 'B', 'ALL'):
            for i, t in enumerate(res['groups'][g]['observed']['top'], 1):
                w.writerow([g, i, t['shape'], t['lines'], round(t['share'], 6)])

    with open(os.path.join(OUTDIR, 'section-sharing.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['section', 'lines', 'distinct_shapes', 'shapes_shared_with_other_sections',
                    'share_of_lines_whose_shape_occurs_elsewhere'])
        for s in sec['sections']:
            d = sec['per_section'][s]
            w.writerow([s, d['lines'], d['distinct_shapes'],
                        d['shapes_shared_with_other_sections'],
                        round(d['share_of_lines_whose_shape_occurs_elsewhere'], 6)])

    for g in ('A', 'B', 'ALL'):
        d = res['groups'][g]
        o = d['observed']
        print('%-4s lines=%d distinct=%d top5=%.4f (null med %.4f p95 %.4f) '
              'top10=%.4f (null p95 %.4f) p=%.4f -> %s'
              % (g, o['lines'], o['distinct_shapes'], o['top5_coverage'],
                 d['shuffle_median']['top5_coverage'], d['shuffle_p95']['top5_coverage'],
                 o['top10_coverage'], d['shuffle_p95']['top10_coverage'], d['p_top5'], d['verdict']))
    print('sections: line_share_global=%.4f (null med %.4f p95 %.4f) -> %s'
          % (sec['line_share_global'], sec['control']['line_share_global_median'],
             sec['control']['line_share_global_p95'], sec['verdict']))
    print('written to %s' % OUTDIR)


if __name__ == '__main__':
    main()
