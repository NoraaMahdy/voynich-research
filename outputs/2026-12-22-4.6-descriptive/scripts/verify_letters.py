#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_letters.py — 4.6 verification: recompute the repo's graphical column from ZL3b with the
repo's own normalisation and compare it row by row with outputs/2026-12-22/4.6-letter-table/letters.csv.

The normalisation below is copied from outputs/2026-12-22/4.6-letter-table/letter_inventory.py
(line for line) so that any difference is a difference in the data, not in the cleaning.

Outputs: results/verify-diff.json
Run: python3 verify_letters.py [--manuscript PATH] [--letters PATH]
"""
import argparse
import csv
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
OUTDIR = os.path.join(ROOT, 'results')


def find_upward(rel, arg):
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
    raise SystemExit('%s not found: pass the path explicitly' % rel)


def rows(path):
    out = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        if ln.startswith('#'):
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", ln)
        if not m:
            continue
        b = m.group(2)
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", b)
        b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b)
        b = re.sub(r"@\d+;?", "", b)
        b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b)
        b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        t = b.split()
        if t:
            out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript', default=None)
    ap.add_argument('--letters', default=None)
    args = ap.parse_args()
    R = rows(find_upward(os.path.join('inputs', 'ZL3b-n.txt'), args.manuscript))
    ref_path = find_upward(os.path.join('outputs', '2026-12-22', '4.6-letter-table', 'letters.csv'),
                           args.letters)
    ref = {r['char']: r for r in csv.DictReader(open(ref_path, encoding='utf-8'))}

    cnt, init, med, fin = Counter(), Counter(), Counter(), Counter()
    for line in R:
        for w in line:
            for i, ch in enumerate(w):
                cnt[ch] += 1
                if len(w) == 1:
                    med[ch] += 1
                elif i == 0:
                    init[ch] += 1
                elif i == len(w) - 1:
                    fin[ch] += 1
                else:
                    med[ch] += 1
    total = sum(cnt.values())
    mine = {}
    for ch, c in cnt.items():
        mine[ch] = {'char': ch, 'count': c, 'share': round(c / total, 6),
                    'word_initial': init[ch], 'word_medial': med[ch], 'word_final': fin[ch],
                    'p_initial': round(init[ch] / c, 4), 'p_medial': round(med[ch] / c, 4),
                    'p_final': round(fin[ch] / c, 4)}
    diffs = []
    for ch in sorted(set(mine) | set(ref)):
        a, b = mine.get(ch), ref.get(ch)
        if a is None:
            diffs.append({'char': ch, 'issue': 'in the repo table, absent from my recount'})
            continue
        if b is None:
            diffs.append({'char': ch, 'issue': 'in my recount, absent from the repo table'})
            continue
        for k in ('count', 'share', 'word_initial', 'word_medial', 'word_final',
                  'p_initial', 'p_medial', 'p_final'):
            av = a[k]
            bv = float(b[k]) if k != 'count' else int(b[k])
            if isinstance(av, float):
                if abs(av - bv) > 1e-9:
                    diffs.append({'char': ch, 'field': k, 'mine': av, 'repo': bv})
            elif av != bv:
                diffs.append({'char': ch, 'field': k, 'mine': av, 'repo': bv})
    res = {'lines': len(R), 'words': sum(len(l) for l in R), 'chars_total': total,
           'distinct': len(cnt), 'repo_distinct': len(ref),
           'repo_total': sum(int(r['count']) for r in ref.values()),
           'symbols_only_in_mine': sorted(set(mine) - set(ref)),
           'symbols_only_in_repo': sorted(set(ref) - set(mine)),
           'n_differences': len(diffs), 'differences': diffs,
           'symbols': ''.join(sorted(mine)),
           'repo_symbols': ''.join(sorted(ref))}
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, 'verify-diff.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'differences'}, ensure_ascii=False, indent=1))
    print('first differences:', diffs[:5])


if __name__ == '__main__':
    main()
