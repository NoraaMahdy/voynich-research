#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
h1_local_constraint.py — H1: is the constraint in the text local?

DEFINITION, written before the run (the same text is in README.md, Arabic and English):
  words   : the tokenisation of the line-template run (2026-12-22): a line is a P-locus
            running-text line of ZL3b-n; <...> removed, [a:b] -> a, {} removed, split on
            [.,;=\\s]+; a token needs >= 2 units; a unit is one EVA letter with
            ch, sh, ee, ii folded to one unit each. A word is the token's unit sequence.
  split   : per language group (A, B), lines in file order; the first 80% train, the
            last 20% test. The split uses no random numbers; its seed is not applicable
            and is recorded as null. Generation seed 20261222.
  model   : first-order Markov model over words, estimated on the training lines only.
            States are word types plus START and END; each training line is the sequence
            START w1 ... wn END, and each transition is counted once per occurrence.
  generate: as many lines as the test set holds; each line starts at START and draws the
            next word from the state's estimated distribution until END or until 40
            tokens (cap recorded, and how many lines hit it).
  metrics , each computed by the same function on any set of lines:
    M1 length distribution : TVD (half the sum of absolute differences) between the
                             word-length histogram of the text and that of the held-out
                             test set. Length is in units, bucketed 2..20 and ">=21".
    M2 top-50 type coverage: the share of word tokens that belong to the 50 most
                             frequent word types of the text itself.
    M3 top-50 bigram coverage: the share of bigram tokens that belong to the 50 most
                             frequent bigrams of the text itself. A bigram is an ordered
                             adjacent pair inside a line, with START before the first
                             word and END after the last.
  control : bootstrap on the held-out lines -- 1000 resamples of the test lines with
            replacement, same line count, seed 20261222; M1, M2, M3 recomputed on each
            resample, giving the natural spread of the book's own statistic. The range is
            the central 95% interval [p2.5, p97.5], with the median recorded.
            The 200 within-line word shuffles of the earlier run are kept in the file as
            a secondary diagnostic only: shuffling words inside a line keeps every word,
            so M1 and M2 are constant there and cannot separate any text from the book.
  tolerance , fixed before this run:
            a metric is MATCHED when both hold:
              (i)  the generator's value lies inside the central 95% bootstrap interval;
              (ii) its gap from the book's own value is within tolerance -- relative gap
                   <= 10% for M2 and M3, and absolute gap <= 0.05 for M1, whose book
                   value is 0 by construction.
            overall: matching iff all three metrics are matched; otherwise not matching,
            with the failing metrics named.

Outputs (../results/): h1-results.json, h1-metrics.csv, generated-A.txt, generated-B.txt
Run: python3 h1_local_constraint.py [--manuscript PATH]
"""
import argparse
import collections
import csv
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.normpath(os.path.join(HERE, '..', 'results'))
COMPOUNDS = ('ch', 'sh', 'ee', 'ii')
SEED = 20261222
REPS = 200
BOOT_REPS = 1000
BOOT_SEED = 20261222
TOL_M1 = 0.05
TOL_REL = 0.10
TRAIN_SHARE = 0.80
CAP = 40
TOP = 50
START, END = '^', '$'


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
        words = []
        for w in re.split(r'[.,;=\s]+', body):
            if not w:
                continue
            us = units(w)
            if len(us) < 2:
                continue
            words.append(tuple(us))
        if words:
            rows.append({'tag': tag, 'folio': tag.split('.', 1)[0],
                         'lang': lang.get(tag.split('.', 1)[0]), 'words': words})
    return rows


def key(w):
    return ''.join(w)


def len_bucket(n):
    return str(n) if n <= 20 else '>=21'


def seqs(rows):
    return [[tuple(w) for w in r['words']] for r in rows]


def length_hist(lines):
    c = collections.Counter()
    for ln in lines:
        for w in ln:
            c[len_bucket(len(w))] += 1
    return c


def type_cov(lines):
    c = collections.Counter(w for ln in lines for w in ln)
    n = sum(c.values())
    top = sum(v for _, v in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))[:TOP])
    return (top / n if n else 0.0), len(c)


def bigrams(lines):
    out = []
    for ln in lines:
        prev = START
        for w in ln:
            out.append((prev, w))
            prev = w
        out.append((prev, END))
    return out


def bigram_cov(lines):
    c = collections.Counter(bigrams(lines))
    n = sum(c.values())
    top = sum(v for _, v in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))[:TOP])
    return (top / n if n else 0.0), len(c)


def tvd(a, b):
    keys = set(a) | set(b)
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 0.0
    return 0.5 * sum(abs(a.get(k, 0) / na - b.get(k, 0) / nb) for k in keys)


def metrics(lines, ref_hist):
    cov_t, ntypes = type_cov(lines)
    cov_b, nbig = bigram_cov(lines)
    return {'M1_length_tvd_vs_test': tvd(length_hist(lines), ref_hist),
            'M2_top50_type_coverage': cov_t, 'M2_types': ntypes,
            'M3_top50_bigram_coverage': cov_b, 'M3_bigrams': nbig,
            'lines': len(lines), 'tokens': sum(len(l) for l in lines)}


def build_model(lines):
    m = collections.defaultdict(collections.Counter)
    for ln in lines:
        prev = START
        for w in ln:
            m[prev][w] += 1
            prev = w
        m[prev][END] += 1
    return m


def generate(model, n_lines, rng):
    out, hits = [], 0
    states = list(model)
    for _ in range(n_lines):
        prev, ln = START, []
        while True:
            if prev not in model:
                prev = START
            c = model[prev]
            tot = sum(c.values())
            r = rng.random() * tot
            acc, pick = 0, None
            for w, v in c.items():
                acc += v
                if r < acc:
                    pick = w
                    break
            if pick is None:
                pick = next(iter(c))
            if pick == END:
                break
            ln.append(pick)
            prev = pick
            if len(ln) >= CAP:
                hits += 1
                break
        out.append(ln)
    return out, hits


def bootstrap_null(test, ref):
    rnd = random.Random(BOOT_SEED)
    n = len(test)
    out = {'M1_length_tvd_vs_test': [], 'M2_top50_type_coverage': [],
           'M3_top50_bigram_coverage': []}
    for _ in range(BOOT_REPS):
        sample = [test[rnd.randrange(n)] for _ in range(n)]
        mm = metrics(sample, ref)
        for k in out:
            out[k].append(mm[k])
    return out


def pct(vals, p):
    v = sorted(vals)
    return v[min(len(v) - 1, int(p * len(v)))] if v else 0.0


def inside(v, lo, hi):
    return lo <= v <= hi


def run_group(name, rows):
    lines = seqs(rows)
    n = len(lines)
    cut = int(TRAIN_SHARE * n)
    train, test = lines[:cut], lines[cut:]
    model = build_model(train)
    rng = random.Random(SEED)
    gen, hits = generate(model, len(test), rng)
    ref = length_hist(test)
    book = metrics(test, ref)
    book['M1_length_tvd_vs_test'] = 0.0
    gm = metrics(gen, ref)
    rnd = random.Random(SEED + 7)
    null = {'M1_length_tvd_vs_test': [], 'M2_top50_type_coverage': [],
            'M3_top50_bigram_coverage': []}
    for _ in range(REPS):
        sh = []
        for ln in test:
            x = ln[:]
            rnd.shuffle(x)
            sh.append(x)
        mm = metrics(sh, ref)
        for k in null:
            null[k].append(mm[k])
    rngs = {}
    for k, vals in null.items():
        lo, hi = pct(vals, 0.05), pct(vals, 0.95)
        rngs[k] = {'shuffle_p5': lo, 'shuffle_median': pct(vals, 0.50),
                   'shuffle_p95': hi, 'shuffle_min': min(vals), 'shuffle_max': max(vals),
                   'generator': gm[k], 'inside': inside(gm[k], lo, hi)}
    boot = bootstrap_null(test, ref)
    bootr = {}
    for k, vals in boot.items():
        lo, hi = pct(vals, 0.025), pct(vals, 0.975)
        g = gm[k]
        if k == 'M1_length_tvd_vs_test':
            gap_ok = g <= TOL_M1
            gap = g
        else:
            gap_ok = abs(g - book[k]) <= TOL_REL * book[k]
            gap = abs(g - book[k])
        bootr[k] = {'bootstrap_p2_5': lo, 'bootstrap_median': pct(vals, 0.50),
                    'bootstrap_p97_5': hi, 'bootstrap_min': min(vals),
                    'bootstrap_max': max(vals), 'generator': g, 'book': book[k],
                    'inside_95': inside(g, lo, hi), 'gap': gap, 'gap_within_tolerance': gap_ok,
                    'matched': inside(g, lo, hi) and gap_ok}
    names = ('M1_length_tvd_vs_test', 'M2_top50_type_coverage', 'M3_top50_bigram_coverage')
    matched = [bootr[k]['matched'] for k in names]
    if all(matched):
        verdict = 'matching (all three metrics matched)'
    else:
        verdict = 'not matching (failing: %s)' % ', '.join(
            k.split('_')[0] for k, m in zip(names, matched) if not m)
    checks = [rngs[k]['inside'] for k in names]
    shuffle_verdict = ('inside on all three' if all(checks)
                       else 'outside on all three' if not any(checks)
                       else 'inside on %s' % ', '.join(k.split('_')[0] for k, c in
                                                       zip(names, checks) if c))
    return {'lines_total': n, 'train_lines': len(train), 'test_lines': len(test),
            'train_tokens': sum(len(l) for l in train), 'test_tokens': sum(len(l) for l in test),
            'vocab_train': len({w for l in train for w in l}),
            'transitions_states': len(model), 'transitions_edges': sum(len(c) for c in model.values()),
            'generated_lines': len(gen), 'generated_tokens': sum(len(l) for l in gen),
            'generated_cap_hits': hits, 'cap': CAP, 'seed': SEED,
            'book_test': book, 'generator': gm,
            'bootstrap': bootr, 'metrics_vs_shuffle_secondary': rngs,
            'verdict': verdict, 'shuffle_verdict_secondary': shuffle_verdict,
            'tolerance': {'M1_absolute': TOL_M1, 'M2_M3_relative': TOL_REL,
                          'bootstrap': 'central 95%% of %d resamples, seed %d' % (BOOT_REPS, BOOT_SEED)}}, gen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript', default=None)
    args = ap.parse_args()
    rows = load(find_manuscript(args.manuscript))
    groups = collections.OrderedDict((g, [r for r in rows if r['lang'] == g]) for g in ('A', 'B'))
    res = {'definition': {'split': '80/20 in file order per language group',
                          'seed_generation': SEED, 'seed_split': None,
                          'control': '200 within-line word shuffles of the held-out test set',
                          'top': TOP, 'cap': CAP, 'reps': REPS},
           'groups': {}}
    os.makedirs(OUTDIR, exist_ok=True)
    for g in ('A', 'B'):
        d, gen = run_group(g, groups[g])
        res['groups'][g] = d
        with open(os.path.join(OUTDIR, 'generated-%s.txt' % g), 'w', encoding='utf-8') as f:
            for ln in gen[:200]:
                f.write('.'.join(key(w) for w in ln) + '\n')
        b = d['bootstrap']
        print('%-2s train=%d test=%d | gen lines=%d tokens=%d | '
              'M1 %.6f book 0 boot[%.6f,%.6f] matched=%s | '
              'M2 %.6f book %.6f boot[%.6f,%.6f] matched=%s | '
              'M3 %.6f book %.6f boot[%.6f,%.6f] matched=%s -> %s'
              % (g, d['train_lines'], d['test_lines'], d['generated_lines'],
                 d['generated_tokens'],
                 b['M1_length_tvd_vs_test']['generator'],
                 b['M1_length_tvd_vs_test']['bootstrap_p2_5'],
                 b['M1_length_tvd_vs_test']['bootstrap_p97_5'],
                 b['M1_length_tvd_vs_test']['matched'],
                 b['M2_top50_type_coverage']['generator'],
                 b['M2_top50_type_coverage']['book'],
                 b['M2_top50_type_coverage']['bootstrap_p2_5'],
                 b['M2_top50_type_coverage']['bootstrap_p97_5'],
                 b['M2_top50_type_coverage']['matched'],
                 b['M3_top50_bigram_coverage']['generator'],
                 b['M3_top50_bigram_coverage']['book'],
                 b['M3_top50_bigram_coverage']['bootstrap_p2_5'],
                 b['M3_top50_bigram_coverage']['bootstrap_p97_5'],
                 b['M3_top50_bigram_coverage']['matched'],
                 d['verdict']))
    with open(os.path.join(OUTDIR, 'h1-results.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(OUTDIR, 'h1-metrics.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['group', 'metric', 'book_test', 'generator', 'boot_p2.5', 'boot_median',
                    'boot_p97.5', 'inside_95', 'gap', 'gap_within_tolerance', 'matched'])
        for g in ('A', 'B'):
            for k in ('M1_length_tvd_vs_test', 'M2_top50_type_coverage', 'M3_top50_bigram_coverage'):
                b = res['groups'][g]['bootstrap'][k]
                w.writerow([g, k, round(b['book'], 6), round(b['generator'], 6),
                            round(b['bootstrap_p2_5'], 6), round(b['bootstrap_median'], 6),
                            round(b['bootstrap_p97_5'], 6), b['inside_95'],
                            round(b['gap'], 6), b['gap_within_tolerance'], b['matched']])
    print('written to %s' % OUTDIR)


if __name__ == '__main__':
    main()
