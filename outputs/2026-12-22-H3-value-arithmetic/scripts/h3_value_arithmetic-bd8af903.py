#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
h3_value_arithmetic.py — H3: is there an arithmetic relation between consecutive values?

DEFINITION, written before the run (the same text is in README.md, Arabic and English):
  word   : the tokenisation of H1, unchanged: a line is a P-locus running-text line of
           ZL3b-n; <...> removed, [a:b] -> a, {} removed, split on [.,;=\\s]+; a token
           needs >= 2 units; a unit is one EVA letter with ch, sh, ee, ii folded.
  value  : the number of digit-units in the word, digits o=6 y=5 e=4 ch=3 i=2 a=1 d=0,
           with 6 meaning six or more, and a word with no digit-unit having value 0.
  split  : per language group (A, B) in file order, the first 80% train and the last 20%
           test. The split uses no random numbers. The statistics below are measured on
           the held-out test set.
  M1a    : the number of distinct line sums (sum of the values of the line's words).
  M1b    : top-5 sum coverage: the share of lines whose sum is one of the five most
           frequent sums.
  M2     : mean |v(i) - v(i+1)| over all adjacent pairs inside a line.
  M3     : Spearman rank correlation (lag 1) over the pooled adjacent pairs (v(i), v(i+1))
           inside lines, ties given average ranks.
  null   : 200 shuffles that destroy the relation and keep the marginals, with the shuffle
           chosen per metric:
             M1a, M1b -- words shuffled ACROSS lines (line lengths and the global word
                         multiset kept; the per-line sum is destroyed). A within-line
                         shuffle keeps every sum and cannot test this metric.
             M2, M3   -- values shuffled WITHIN each line (each line's sum kept, the order
                         destroyed).
  bootstrap: 1000 resamples of the held-out lines with replacement at the same line count,
           seed 20261222, giving the sampling band [p2.5, p97.5] of each observed statistic.
           It sizes sampling noise; it is not the decision null, because the observed value
           is by construction the centre of its own bootstrap distribution and therefore
           always inside it.
  tolerance, fixed before the run: a metric counts as showing a relation only when all
           three hold:
             (i)  the observed value lies outside the null band [p2.5, p97.5] of its 200
                  shuffles;
             (ii) the observed value's own bootstrap band does not overlap the null band;
             (iii) the gap between the observed value and the null median is at least the
                  tolerance: 10% relative for M1a, M1b and M2, and 0.05 absolute for M3,
                  whose scale is a correlation.
  verdict: no metric shows a relation -> no arithmetic relation between consecutive values.
           One or more -> there is, with the metric, the direction and the number named.

Outputs (../results/): h3-results.json, h3-metrics.csv, h3-value-histograms.csv
Run: python3 h3_value_arithmetic.py [--manuscript PATH]
"""
import argparse
import collections
import csv
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.normpath(os.path.join(HERE, '..', 'results'))
COMPOUNDS = ('ch', 'sh', 'ee', 'ii')
DIGIT = {'o': 6, 'y': 5, 'e': 4, 'ch': 3, 'i': 2, 'a': 1, 'd': 0}
CAP = 6
TRAIN_SHARE = 0.80
SHUF_REPS = 200
BOOT_REPS = 1000
SHUF_SEED = 20261222
BOOT_SEED = 20261222
TOL_REL = 0.10
TOL_ABS_M3 = 0.05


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


def value(us):
    n = sum(1 for u in us if u in DIGIT)
    return n if n < CAP else CAP


def page_languages(path):
    lang = {}
    for ln in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
        if not m or ',' in m.group(1):
            continue
        lm = re.search(r'\$L=([A-Za-z?])', m.group(2))
        lang[m.group(1)] = lm.group(1) if lm else None
    return lang


def load(path):
    rows, lang = [], page_languages(path)
    for ln in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        if ln.startswith('#'):
            continue
        m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
        if not m or ',' not in m.group(1):
            continue
        tag, body = m.group(1), m.group(2)
        code = tag.split(',', 1)[1].split(',')[0]
        if code[1:2] != 'P':
            continue
        body = re.sub(r'<[^>]*>', '', body)
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = re.sub(r'[{}]', '', body)
        vals = []
        for w in re.split(r'[.,;=\s]+', body):
            if not w:
                continue
            us = units(w)
            if len(us) < 2:
                continue
            vals.append(value(us))
        if vals:
            rows.append({'tag': tag, 'folio': tag.split('.', 1)[0],
                         'lang': lang.get(tag.split('.', 1)[0]), 'vals': vals})
    return rows


def line_sums(lines):
    return [sum(l) for l in lines]


def m1a(lines):
    return len(set(line_sums(lines)))


def m1b(lines):
    s = line_sums(lines)
    c = collections.Counter(s)
    top = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    keep = {k for k, _ in top}
    return sum(1 for x in s if x in keep) / len(s) if s else 0.0


def diffs(lines):
    out = []
    for l in lines:
        for i in range(len(l) - 1):
            out.append(abs(l[i] - l[i + 1]))
    return out


def m2(lines):
    d = diffs(lines)
    return sum(d) / len(d) if d else 0.0


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(pairs):
    if len(pairs) < 3:
        return 0.0
    a = [p[0] for p in pairs]
    b = [p[1] for p in pairs]
    ra, rb = ranks(a), ranks(b)
    n = len(ra)
    ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    da = sum((x - ma) ** 2 for x in ra) ** 0.5
    db = sum((y - mb) ** 2 for y in rb) ** 0.5
    return num / (da * db) if da and db else 0.0


def pairs_of(lines):
    out = []
    for l in lines:
        for i in range(len(l) - 1):
            out.append((l[i], l[i + 1]))
    return out


def m3(lines):
    return spearman(pairs_of(lines))


def all_metrics(lines):
    return {'M1a_distinct_sums': m1a(lines), 'M1b_top5_sum_coverage': m1b(lines),
            'M2_mean_abs_diff': m2(lines), 'M3_spearman_lag1': m3(lines)}


def pct(vals, p):
    v = sorted(vals)
    return v[min(len(v) - 1, int(p * len(v)))] if v else 0.0


def shuffle_across(lines, rnd):
    pool = [v for l in lines for v in l]
    lens = [len(l) for l in lines]
    rnd.shuffle(pool)
    out, i = [], 0
    for L in lens:
        out.append(pool[i:i + L])
        i += L
    return out


def shuffle_within(lines, rnd):
    out = []
    for l in lines:
        x = l[:]
        rnd.shuffle(x)
        out.append(x)
    return out


def run_group(name, rows):
    lines = [r['vals'] for r in rows]
    n = len(lines)
    cut = int(TRAIN_SHARE * n)
    test = lines[cut:]
    obs = all_metrics(test)

    rnd_a = random.Random(SHUF_SEED)
    rnd_w = random.Random(SHUF_SEED + 1)
    null = {'M1a_distinct_sums': [], 'M1b_top5_sum_coverage': [],
            'M2_mean_abs_diff': [], 'M3_spearman_lag1': []}
    for _ in range(SHUF_REPS):
        ma = all_metrics(shuffle_across(test, rnd_a))
        mw = all_metrics(shuffle_within(test, rnd_w))
        null['M1a_distinct_sums'].append(ma['M1a_distinct_sums'])
        null['M1b_top5_sum_coverage'].append(ma['M1b_top5_sum_coverage'])
        null['M2_mean_abs_diff'].append(mw['M2_mean_abs_diff'])
        null['M3_spearman_lag1'].append(mw['M3_spearman_lag1'])

    rb = random.Random(BOOT_SEED)
    boot = {k: [] for k in obs}
    for _ in range(BOOT_REPS):
        sample = [test[rb.randrange(len(test))] for _ in range(len(test))]
        mm = all_metrics(sample)
        for k in boot:
            boot[k].append(mm[k])

    tol = {'M1a_distinct_sums': ('relative', TOL_REL), 'M1b_top5_sum_coverage': ('relative', TOL_REL),
           'M2_mean_abs_diff': ('relative', TOL_REL), 'M3_spearman_lag1': ('absolute', TOL_ABS_M3)}
    res = {}
    for k in obs:
        nv = null[k]
        nlo, nhi, nmed = pct(nv, 0.025), pct(nv, 0.975), pct(nv, 0.50)
        blo, bhi = pct(boot[k], 0.025), pct(boot[k], 0.975)
        outside = obs[k] < nlo or obs[k] > nhi
        overlap = not (bhi < nlo or blo > nhi)
        gap = abs(obs[k] - nmed)
        kind, tv = tol[k]
        gap_ok = (gap >= tv * abs(nmed)) if kind == 'relative' else (gap >= tv)
        res[k] = {'observed': obs[k], 'null_p2_5': nlo, 'null_median': nmed,
                  'null_p97_5': nhi, 'null_min': min(nv), 'null_max': max(nv),
                  'bootstrap_p2_5': blo, 'bootstrap_median': pct(boot[k], 0.50),
                  'bootstrap_p97_5': bhi, 'outside_null_band': outside,
                  'bootstrap_overlaps_null_band': overlap, 'gap_from_null_median': gap,
                  'tolerance_kind': kind, 'tolerance_value': tv,
                  'gap_within_tolerance': gap_ok,
                  'relation': bool(outside and not overlap and gap_ok),
                  'direction': ('above' if obs[k] > nmed else 'below') if outside else 'inside'}
    showing = [k for k in obs if res[k]['relation']]
    verdict = ('no arithmetic relation between consecutive values (no metric shows one)'
               if not showing else
               'arithmetic relation present: %s' % ', '.join(
                   '%s %s (observed %.6f vs null median %.6f)' % (
                       k, res[k]['direction'], res[k]['observed'], res[k]['null_median'])
                   for k in showing))
    return {'lines_total': n, 'train_lines': cut, 'test_lines': len(test),
            'test_tokens': sum(len(l) for l in test),
            'value_histogram_test': {str(k): v for k, v in sorted(
                collections.Counter(v for l in test for v in l).items())},
            'line_sum_histogram_test': {str(k): v for k, v in sorted(
                collections.Counter(line_sums(test)).items())},
            'abs_diff_histogram_test': {str(k): v for k, v in sorted(
                collections.Counter(diffs(test)).items())},
            'metrics': res, 'verdict': verdict, 'metrics_showing_relation': showing}, test


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript', default=None)
    args = ap.parse_args()
    rows = load(find_manuscript(args.manuscript))
    groups = {g: [r for r in rows if r['lang'] == g] for g in ('A', 'B')}
    res = {'definition': {'split': '80/20 in file order per language group; statistics on the held-out 20%',
                          'shuffle_reps': SHUF_REPS, 'shuffle_seed': SHUF_SEED,
                          'bootstrap_reps': BOOT_REPS, 'bootstrap_seed': BOOT_SEED,
                          'tolerance_relative': TOL_REL, 'tolerance_absolute_M3': TOL_ABS_M3},
           'groups': {}}
    os.makedirs(OUTDIR, exist_ok=True)
    for g in ('A', 'B'):
        d, _ = run_group(g, groups[g])
        res['groups'][g] = d
        print('%-2s lines=%d test=%d tokens=%d -> %s' % (g, d['lines_total'], d['test_lines'],
                                                         d['test_tokens'], d['verdict']))
        for k, v in d['metrics'].items():
            print('   %-22s obs %8.4f | null [%8.4f, %8.4f] med %8.4f | boot [%8.4f, %8.4f] | '
                  'outside=%s overlap=%s gap=%8.4f tol_ok=%s relation=%s'
                  % (k, v['observed'], v['null_p2_5'], v['null_p97_5'], v['null_median'],
                     v['bootstrap_p2_5'], v['bootstrap_p97_5'], v['outside_null_band'],
                     v['bootstrap_overlaps_null_band'], v['gap_from_null_median'],
                     v['gap_within_tolerance'], v['relation']))
    with open(os.path.join(OUTDIR, 'h3-results.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(OUTDIR, 'h3-metrics.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['group', 'metric', 'observed', 'null_p2.5', 'null_median', 'null_p97.5',
                    'boot_p2.5', 'boot_median', 'boot_p97.5', 'outside_null_band',
                    'bootstrap_overlaps_null', 'gap_from_null_median', 'gap_within_tolerance',
                    'relation', 'direction'])
        for g in ('A', 'B'):
            for k in ('M1a_distinct_sums', 'M1b_top5_sum_coverage', 'M2_mean_abs_diff',
                      'M3_spearman_lag1'):
                v = res['groups'][g]['metrics'][k]
                w.writerow([g, k, round(v['observed'], 6), round(v['null_p2_5'], 6),
                            round(v['null_median'], 6), round(v['null_p97_5'], 6),
                            round(v['bootstrap_p2_5'], 6), round(v['bootstrap_median'], 6),
                            round(v['bootstrap_p97_5'], 6), v['outside_null_band'],
                            v['bootstrap_overlaps_null_band'], round(v['gap_from_null_median'], 6),
                            v['gap_within_tolerance'], v['relation'], v['direction']])
    with open(os.path.join(OUTDIR, 'h3-value-histograms.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['group', 'kind', 'value', 'lines_or_pairs'])
        for g in ('A', 'B'):
            for kind, key in (('value', 'value_histogram_test'),
                              ('line_sum', 'line_sum_histogram_test'),
                              ('abs_diff', 'abs_diff_histogram_test')):
                for v, c in res['groups'][g][key].items():
                    w.writerow([g, kind, v, c])
    print('written to %s' % OUTDIR)


if __name__ == '__main__':
    main()
