#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
h3_controls.py — two controls on the M3 signal (lag-1 correlation of word values).

PRE-REGISTRATION, written before the run (the same text is in README.md).
Purpose, stated in advance: these controls exist to SEPARATE the M3 signal from a
general property of text and from a word-length artifact. They are not a confirmation
run, and a positive result here is not evidence for the signal itself.

  Book side, unchanged from H3: word = the H1 tokenisation (P-locus lines of ZL3b-n,
    <...> removed, [a:b] -> a, {} removed, split on [.,;=\\s]+, tokens of >= 2 units,
    ch/sh/ee/ii folded); value = number of digit-units (o=6 y=5 e=4 ch=3 i=2 a=1 d=0,
    6 = six or more, none -> 0); length = number of units in the word. Statistics are on
    the held-out 20% of each group, in file order.
  Dante side, equivalent definition: inputs/dante_clean_v1.txt, one line per line of the
    file, words split on whitespace with non-letters dropped; value = number of vowel
    letters (a, e, i, o, u) in the word; length = number of letters. Sample, fixed here:
    the first 1000 lines of the file, and the word count is recorded.
  Measures, each over the adjacent pairs inside lines:
    raw      : Spearman lag-1 correlation between v(i) and v(i+1).
    partial  : Spearman partial correlation between v(i) and v(i+1) controlling for both
               lengths l(i) and l(i+1), computed on ranks with the standard two-control
               recursion:
                 r_ab.z1 = (r_ab - r_az1*r_bz1) / sqrt((1-r_az1^2)(1-r_bz1^2))
                 r_xy.z1z2 = (r_xy.z1 - r_xz2.z1*r_yz2.z1)
                             / sqrt((1-r_xz2.z1^2)(1-r_yz2.z1^2))
    length   : Spearman lag-1 correlation between l(i) and l(i+1).
  Nulls: 2000 shuffles inside each line. Value measures shuffle the values (lengths stay
    in place); the length measure shuffles the lengths (values stay in place). Seeds
    20261222 for values, 20261224 for lengths.
  Statistic and correction: two-sided rank p, min(1, 2*min(p_low, p_high));
    alpha = 0.00625 (Bonferroni 0.05/8, carried over from the replication).
    Tolerance: a correlation counts only if its gap from the null median is at least
    0.05 absolute.
  Cells: C1 book A raw, C2 book B raw, C3 Dante raw, C4 book A partial, C5 book B partial,
    C6 Dante partial, C7 book A length, C8 book B length, C9 Dante length.

  Verdict rule, fixed before the run, applied in this order:
    length effect   : C1 passes and C4 fails, and C2 passes and C5 fails.
    general property: C6 passes alpha and |C6| >= 0.5 * min(C4, C5).
    distinctive     : C4 and C5 both pass alpha with tolerance, and (C6 fails alpha or
                      |C6| < 0.5 * min(C4, C5)).
    otherwise mixed, with every flag printed.

Outputs (../results/): h3-controls.json, h3-controls.csv
Run: python3 h3_controls.py [--manuscript PATH] [--dante PATH]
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
VOWELS = set('aeiou')
CAP = 6
TRAIN_SHARE = 0.80
SHUF_REPS = 2000
SEED_VAL = 20261222
SEED_LEN = 20261224
ALPHA = 0.05 / 8.0
TOL = 0.05
DANTE_LINES = 1000


def find_upward(rel, arg, name):
    if arg:
        return arg
    d = HERE
    while True:
        cand = os.path.join(d, rel)
        if os.path.exists(cand):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    cand = os.path.join(os.getcwd(), rel)
    if os.path.exists(cand):
        return cand
    raise SystemExit('%s not found: pass --%s PATH (default: %s)' % (name, name, rel))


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


def book_value(us):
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


def load_book(path):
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
        vs, ls = [], []
        for w in re.split(r'[.,;=\s]+', body):
            if not w:
                continue
            us = units(w)
            if len(us) < 2:
                continue
            vs.append(book_value(us))
            ls.append(len(us))
        if vs:
            rows.append({'tag': tag, 'folio': tag.split('.', 1)[0],
                         'lang': lang.get(tag.split('.', 1)[0]), 'v': vs, 'l': ls})
    return rows


def load_dante(path, n_lines):
    out = []
    for i, ln in enumerate(open(path, encoding='utf-8', errors='replace')):
        if i >= n_lines:
            break
        vs, ls = [], []
        for w in ln.split():
            w2 = re.sub(r'[^a-zA-Z]', '', w).lower()
            if len(w2) < 2:
                continue
            vs.append(sum(1 for c in w2 if c in VOWELS))
            ls.append(len(w2))
        if vs:
            out.append({'v': vs, 'l': ls})
    return out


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


def pearson(a, b):
    n = len(a)
    if n < 3:
        return 0.0
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a) ** 0.5
    db = sum((y - mb) ** 2 for y in b) ** 0.5
    return num / (da * db) if da and db else 0.0


def pairs(rows):
    """(v_i, v_i+1, l_i, l_i+1) for adjacent pairs inside each line."""
    out = []
    for r in rows:
        v, l = r['v'], r['l']
        for i in range(len(v) - 1):
            out.append((v[i], v[i + 1], l[i], l[i + 1]))
    return out


def raw_rho(ps):
    return pearson(ranks([p[0] for p in ps]), ranks([p[1] for p in ps])) if len(ps) > 2 else 0.0


def length_rho(ps):
    return pearson(ranks([p[2] for p in ps]), ranks([p[3] for p in ps])) if len(ps) > 2 else 0.0


def partial_rho(ps):
    if len(ps) < 5:
        return 0.0
    x = ranks([p[0] for p in ps])
    y = ranks([p[1] for p in ps])
    z1 = ranks([p[2] for p in ps])
    z2 = ranks([p[3] for p in ps])
    rxy, rxz1, ryz1 = pearson(x, y), pearson(x, z1), pearson(y, z1)
    rxz2, ryz2, rz1z2 = pearson(x, z2), pearson(y, z2), pearson(z1, z2)

    def part1(rab, raz, rbz):
        den = ((1 - raz * raz) * (1 - rbz * rbz)) ** 0.5
        return (rab - raz * rbz) / den if den else 0.0

    r_xy_z1 = part1(rxy, rxz1, ryz1)
    r_xz2_z1 = part1(rxz2, rxz1, rz1z2)
    r_yz2_z1 = part1(ryz2, ryz1, rz1z2)
    den = ((1 - r_xz2_z1 ** 2) * (1 - r_yz2_z1 ** 2)) ** 0.5
    return (r_xy_z1 - r_xz2_z1 * r_yz2_z1) / den if den else 0.0


def p_two(obs, null):
    low = (1 + sum(1 for v in null if v <= obs)) / (1 + len(null))
    high = (1 + sum(1 for v in null if v >= obs)) / (1 + len(null))
    return min(1.0, 2 * min(low, high))


def pct(vals, p):
    v = sorted(vals)
    return v[min(len(v) - 1, int(p * len(v)))] if v else 0.0


def shuffle_within(rows, field, rnd):
    out = []
    for r in rows:
        x = r[field][:]
        rnd.shuffle(x)
        out.append({'v': x if field == 'v' else r['v'],
                    'l': x if field == 'l' else r['l']})
    return out


def test(rows, kind, reps=SHUF_REPS):
    """kind: 'raw', 'partial' or 'length'."""
    ps = pairs(rows)
    fn = {'raw': raw_rho, 'partial': partial_rho, 'length': length_rho}[kind]
    obs = fn(ps)
    field = 'l' if kind == 'length' else 'v'
    rnd = random.Random(SEED_LEN if kind == 'length' else SEED_VAL)
    null = []
    for _ in range(reps):
        null.append(fn(pairs(shuffle_within(rows, field, rnd))))
    p = p_two(obs, null)
    med = pct(null, 0.50)
    gap = abs(obs - med)
    return {'kind': kind, 'pairs': len(ps), 'observed': obs,
            'null_median': med, 'null_p2_5': pct(null, 0.025), 'null_p97_5': pct(null, 0.975),
            'p_two_sided': p, 'alpha': ALPHA, 'passes_alpha': p < ALPHA,
            'gap': gap, 'within_tolerance': gap >= TOL,
            'passes': bool(p < ALPHA and gap >= TOL)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript', default=None)
    ap.add_argument('--dante', default=None)
    args = ap.parse_args()
    book = load_book(find_upward(os.path.join('inputs', 'ZL3b-n.txt'), args.manuscript, 'manuscript'))
    dante_rows = load_dante(find_upward(os.path.join('inputs', 'dante_clean_v1.txt'), args.dante, 'dante'),
                            DANTE_LINES)

    groups = {g: [r for r in book if r['lang'] == g] for g in ('A', 'B')}
    test_rows = {g: groups[g][int(TRAIN_SHARE * len(groups[g])):] for g in groups}

    cells = collections.OrderedDict()
    cells['C1_book_A_raw'] = test(test_rows['A'], 'raw')
    cells['C2_book_B_raw'] = test(test_rows['B'], 'raw')
    cells['C3_dante_raw'] = test(dante_rows, 'raw')
    cells['C4_book_A_partial'] = test(test_rows['A'], 'partial')
    cells['C5_book_B_partial'] = test(test_rows['B'], 'partial')
    cells['C6_dante_partial'] = test(dante_rows, 'partial')
    cells['C7_book_A_length'] = test(test_rows['A'], 'length')
    cells['C8_book_B_length'] = test(test_rows['B'], 'length')
    cells['C9_dante_length'] = test(dante_rows, 'length')

    c1, c2, c3 = cells['C1_book_A_raw'], cells['C2_book_B_raw'], cells['C3_dante_raw']
    c4, c5, c6 = cells['C4_book_A_partial'], cells['C5_book_B_partial'], cells['C6_dante_partial']
    c7, c8, c9 = cells['C7_book_A_length'], cells['C8_book_B_length'], cells['C9_dante_length']

    half = 0.5 * min(c4['observed'], c5['observed'])
    flags = {
        'length_effect': bool(c1['passes'] and not c4['passes'] and c2['passes'] and not c5['passes']),
        'general_property': bool(c6['passes_alpha'] and abs(c6['observed']) >= half),
        'distinctive': bool(c4['passes'] and c5['passes']
                            and (not c6['passes_alpha'] or abs(c6['observed']) < half)),
        'book_partial_survives': bool(c4['passes'] and c5['passes']),
        'dante_above_half_of_book_partial': bool(abs(c6['observed']) >= half),
    }
    if flags['length_effect']:
        state = 'length effect (the value correlation is a word-length artifact)'
    elif flags['general_property']:
        state = 'general text property (Dante carries it at the same size)'
    elif flags['distinctive']:
        state = 'distinctive structure (survives the length control, Dante does not carry it)'
    else:
        state = 'mixed (see the flags and the numbers)'

    res = {'preregistration': {'shuffles': SHUF_REPS, 'seed_values': SEED_VAL, 'seed_lengths': SEED_LEN,
                               'alpha': ALPHA, 'tolerance_absolute': TOL,
                               'dante_lines': DANTE_LINES,
                               'dante_definition': 'value = vowel letters a e i o u; length = letters',
                               'purpose': 'separate the signal from a general text property and from a length artifact'},
           'samples': {'book_A': {'lines_total': len(groups['A']), 'test_lines': len(test_rows['A']),
                                  'words_test': sum(len(r['v']) for r in test_rows['A'])},
                       'book_B': {'lines_total': len(groups['B']), 'test_lines': len(test_rows['B']),
                                  'words_test': sum(len(r['v']) for r in test_rows['B'])},
                       'dante': {'lines': len(dante_rows), 'words': sum(len(r['v']) for r in dante_rows)}},
           'cells': cells, 'half_of_min_book_partial': half, 'flags': flags, 'state': state}

    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, 'h3-controls.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(OUTDIR, 'h3-controls.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['cell', 'kind', 'pairs', 'observed', 'null_median', 'null_p2.5', 'null_p97.5',
                    'p_two_sided', 'alpha', 'passes_alpha', 'gap', 'within_tolerance', 'passes'])
        for k, v in cells.items():
            w.writerow([k, v['kind'], v['pairs'], round(v['observed'], 6), round(v['null_median'], 6),
                        round(v['null_p2_5'], 6), round(v['null_p97_5'], 6), round(v['p_two_sided'], 6),
                        round(v['alpha'], 6), v['passes_alpha'], round(v['gap'], 6),
                        v['within_tolerance'], v['passes']])
    for k, v in cells.items():
        print('%-20s %-8s pairs=%-5d rho=%8.4f null med=%8.4f [%7.4f,%7.4f] p=%.5f pass=%s'
              % (k, v['kind'], v['pairs'], v['observed'], v['null_median'], v['null_p2_5'],
                 v['null_p97_5'], v['p_two_sided'], v['passes']))
    print('flags:', flags)
    print('state: %s' % state)
    print('written to %s' % OUTDIR)


if __name__ == '__main__':
    main()
