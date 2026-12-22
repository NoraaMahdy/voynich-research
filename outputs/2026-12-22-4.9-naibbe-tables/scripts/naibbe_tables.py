#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
naibbe_tables.py — 4.9: build the 414 Naibbe assignments from the published source and check them.

Source (see PREREG.md): Greshko, Cryptologia, DOI 10.1080/01611194.2025.2566408, tables 1-3,
taken from the article's own "Download CSV" endpoints (retrieved 2026-12-22 17:56 EET through
the cloud browser, HTTP 200). data/ holds the three CSVs verbatim.

Rules, fixed in PREREG.md before extraction:
  * one assignment = one cell of (table, letter, state)
  * symbol_raw keeps <...>, symbol is the same string without < and >
  * an empty cell is recorded as "not in the source" and never guessed
  * a cell that is not a plain EVA string is recorded as ambiguous with its text
Checks:
  * count of non-empty assignments must be 414
  * conflicts: one symbol on more than one (letter, table, state); one (letter, table, state)
    with more than one symbol
  * applicability to ZL3b, with the H1 tokenisation (P-loci only, tags stripped, EVA letters):
    a unigram symbol must occur as a complete word; a bigram-start symbol must be the start of
    some word; a bigram-end symbol must be the end of some word
Outputs: data/naibbe_414.csv, results/naibbe-checks.json
Run: python3 naibbe_tables.py [--manuscript PATH]
"""
import argparse
import collections
import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
OUTDIR = os.path.join(ROOT, 'results')
DATADIR = os.path.join(ROOT, 'data')
TABLES = [('table1-alpha-beta1.csv', 'Table 1', ['alpha', 'beta1']),
          ('table2-beta2-beta3.csv', 'Table 2', ['beta2', 'beta3']),
          ('table3-gamma1-gamma2.csv', 'Table 3', ['gamma1', 'gamma2'])]
STATES = ['unigram', 'bigram_start', 'bigram_end']
DOI = '10.1080/01611194.2025.2566408'
EVA_OK = re.compile(r'^[a-z]+$')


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
    raise SystemExit('manuscript not found: pass --manuscript PATH')


def build():
    rows = []
    for fname, paper_table, two in TABLES:
        with open(os.path.join(DATADIR, fname), encoding='utf-8') as f:
            rd = list(csv.reader(f))
        header, sub = rd[0], rd[1]
        for r in rd[2:]:
            if not r or not r[0].strip():
                continue
            letter = r[0].strip()
            cells = r[1:]
            for ti, tname in enumerate(two):
                for si, state in enumerate(STATES):
                    idx = ti * 3 + si
                    raw = cells[idx].strip() if idx < len(cells) else ''
                    sym = raw.strip('<>').strip()
                    if not raw:
                        status = 'not in the source'
                    elif not EVA_OK.match(sym):
                        status = 'ambiguous'
                    else:
                        status = 'ok'
                    rows.append({'paper_table': paper_table, 'table': tname, 'letter': letter,
                                 'state': state, 'symbol_raw': raw, 'symbol': sym,
                                 'status': status,
                                 'source': 'Greshko 2025, Cryptologia, DOI %s, %s, column "%s"' % (DOI, paper_table, state)})
    return rows


def zl3b_words(path):
    words = []
    for ln in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        if ln.startswith('#'):
            continue
        m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
        if not m or ',' not in m.group(1):
            continue
        code = m.group(1).split(',', 1)[1].split(',')[0]
        if code[1:2] != 'P':
            continue
        body = re.sub(r'<[^>]*>', '', m.group(2))
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = re.sub(r'[{}]', '', body)
        for w in re.split(r'[.,;=\s]+', body):
            w2 = re.sub(r'[^a-z]', '', w.lower())
            if w2:
                words.append(w2)
    return words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript', default=None)
    args = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    rows = build()
    words = zl3b_words(find_manuscript(args.manuscript))
    wset = set(words)
    starts = {w[:k] for w in words for k in range(1, min(13, len(w)) + 1)}
    ends = {w[-k:] for w in words for k in range(1, min(13, len(w)) + 1)}

    for r in rows:
        s = r['symbol']
        if not s or r['status'] != 'ok':
            r['in_zl3b'] = None
        elif r['state'] == 'unigram':
            r['in_zl3b'] = s in wset
        elif r['state'] == 'bigram_start':
            r['in_zl3b'] = s in starts
        else:
            r['in_zl3b'] = s in ends

    nonempty = [r for r in rows if r['symbol']]
    by_status = collections.Counter(r['status'] for r in rows)
    sym_to_keys = collections.defaultdict(set)
    key_to_syms = collections.defaultdict(set)
    for r in nonempty:
        sym_to_keys[r['symbol']].add((r['table'], r['letter'], r['state']))
        key_to_syms[(r['table'], r['letter'], r['state'])].add(r['symbol'])
    dup_symbols = {s: sorted(k) for s, k in sym_to_keys.items() if len(k) > 1}
    dup_keys = {str(k): sorted(v) for k, v in key_to_syms.items() if len(v) > 1}

    per_state = {}
    for st in STATES:
        sub = [r for r in nonempty if r['state'] == st]
        matched = [r for r in sub if r['in_zl3b']]
        per_state[st] = {'assignments': len(sub), 'matched_in_zl3b': len(matched),
                         'share': round(len(matched) / len(sub), 6) if sub else None,
                         'unmatched': [r['symbol'] for r in sub if not r['in_zl3b']]}
    per_table = {}
    for t in ('alpha', 'beta1', 'beta2', 'beta3', 'gamma1', 'gamma2'):
        sub = [r for r in nonempty if r['table'] == t]
        per_table[t] = {'assignments': len(sub),
                        'matched': sum(1 for r in sub if r['in_zl3b'])}

    verdict = ('complete 414' if len(nonempty) == 414 and by_status.get('ok') == 414
               else 'missing %d (status counts: %s)' % (414 - by_status.get('ok', 0), dict(by_status)))
    res = {'source': {'doi': DOI, 'paper': 'Greshko, Cryptologia 2025, pp. 573-609',
                      'retrieved': '2026-12-22T17:56 EET via cloud browser',
                      'files': [t[0] for t in TABLES]},
           'counts': {'rows_letters': len({r['letter'] for r in rows}),
                      'letters': sorted({r['letter'] for r in rows}),
                      'tables': 6, 'states': 3,
                      'assignments_total': len(rows), 'assignments_nonempty': len(nonempty),
                      'status': dict(by_status)},
           'conflicts': {'symbols_on_more_than_one_triple': len(dup_symbols),
                         'details': dup_symbols,
                         'triples_with_more_than_one_symbol': len(dup_keys)},
           'zl3b': {'words': len(words), 'distinct_words': len(wset),
                    'per_state': per_state, 'per_table': per_table},
           'verdict': verdict}
    with open(os.path.join(OUTDIR, 'naibbe-checks.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(DATADIR, 'naibbe_414.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['n', 'paper_table', 'table', 'letter', 'state', 'symbol_raw', 'symbol',
                    'status', 'in_zl3b', 'source'])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r['paper_table'], r['table'], r['letter'], r['state'], r['symbol_raw'],
                        r['symbol'], r['status'], r['in_zl3b'], r['source']])
    print('assignments', len(rows), 'nonempty', len(nonempty), 'status', dict(by_status))
    print('letters', len({r['letter'] for r in rows}))
    print('conflicts: symbols on >1 triple', len(dup_symbols), '| triples with >1 symbol', len(dup_keys))
    for st in STATES:
        print('  %-13s %d assignments, %d matched in ZL3b (%s%%)'
              % (st, per_state[st]['assignments'], per_state[st]['matched_in_zl3b'],
                 round(100 * per_state[st]['share'], 2)))
    print('verdict:', verdict)


if __name__ == '__main__':
    main()
