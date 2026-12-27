#!/usr/bin/env python3
"""heldout_select.py - mechanical, seeded sample selection for the held-out shape test.

Nothing here is chosen by hand. The eligible pages and the eligible lines are
built from stated rules, published as CSVs with their hashes, and frozen before
any run. The draw is generated from a seed that is the sha256 of Nora's own
decision text in the group (no seed is invented here).

usage:
  python3 heldout_select.py --manual M --manifest F --build-lists
  python3 heldout_select.py --manual M --manifest F --check
  python3 heldout_select.py --manual M --manifest F --seed-file SEED.txt --out boxes.csv
"""
import argparse, csv, hashlib, os, random, re, sys

N_PAGES = 4
N_LINES = 5
# Pages opened in the v2 sample (line bands measured, strips generated) before this
# selection rule existed. They are excluded by name so they can never be drawn again.
EXCLUDE_OPENED = ['f13r', 'f20r', 'f43r', 'f50r']
PART = re.compile(r'^f\d+[rv]\d+$')
LISTS = ('eligible-pages.csv', 'eligible-lines.csv')


def load_manifest(path):
    out = {}
    for r in csv.DictReader(open(path, newline='')):
        covers = (r.get('covers') or '').strip()
        if not covers or ';' in covers:
            continue
        if PART.match(covers) or covers == 'f89v':
            continue
        if 'foldout' in (r.get('note') or '').lower():
            continue
        out[covers] = dict(iiif_id=r['iiif_id'], width=r['width'], height=r['height'])
    return out


def burned(manual_path):
    return sorted({r['page'].strip() for r in csv.DictReader(open(manual_path, newline=''))})


def build(manual, manifest):
    man = load_manifest(manifest)
    el = sorted(set(man) - set(burned(manual)) - set(EXCLUDE_OPENED))
    pages = [[p, man[p]['iiif_id'], man[p]['width'], man[p]['height']] for p in el]
    lines = [[p, k] for p in el for k in range(N_LINES)]
    with open('eligible-pages.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'iiif_id', 'w2000', 'h2000']); w.writerows(pages)
    with open('eligible-lines.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line']); w.writerows(lines)
    return el, pages, lines


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def guard(pages, brn, what):
    """Refuse any list or sample that still carries an excluded page."""
    bad = sorted({p for p in pages} & (set(EXCLUDE_OPENED) | set(brn)))
    if bad:
        print('REFUSING: %s carries excluded page(s): %s' % (what, ' '.join(bad)))
        raise SystemExit(4)
    print('guard ok: %s clean (%d pages)' % (what, len(set(pages))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manual', required=True)
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--seed-file')
    ap.add_argument('--out', default='boxes.csv')
    ap.add_argument('--build-lists', action='store_true')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()

    if a.build_lists:
        el, pages, lines = build(a.manual, a.manifest)
        print('eligible pages %d   eligible lines %d' % (len(pages), len(lines)))
        for f in LISTS:
            print('%-22s %s  %s' % (f, sha(f), os.path.getsize(f)))
        return 0

    if not os.path.exists(LISTS[0]) or not os.path.exists(LISTS[1]):
        print('eligible lists missing; run --build-lists first')
        return 2
    el = [r['page'] for r in csv.DictReader(open(LISTS[0]))]
    lmap = {}
    for r in csv.DictReader(open(LISTS[1])):
        lmap.setdefault(r['page'], []).append(int(r['line']))
    brn = burned(a.manual)
    guard(el, brn, 'eligible-pages.csv')
    guard(list(lmap), brn, 'eligible-lines.csv')
    print('eligible pages %d   eligible lines %d' % (len(el), sum(len(v) for v in lmap.values())))
    print('eligible-pages.csv %s' % sha(LISTS[0]))
    print('eligible-lines.csv %s' % sha(LISTS[1]))
    if a.check:
        print('check only: no draw, no seed used')
        return 0
    if not a.seed_file or not os.path.exists(a.seed_file):
        print('refusing: no seed file. The seed is the sha256 of Nora\'s decision text.')
        return 3
    raw = open(a.seed_file, 'rb').read()
    if not raw.strip():
        print('refusing: seed file is empty')
        return 3
    seed_hex = hashlib.sha256(raw).hexdigest()
    seed_int = int(seed_hex, 16)
    rng = random.Random(seed_int)
    draw = sorted(rng.sample(el, N_PAGES))
    rows = [[p, k] for p in draw for k in sorted(lmap[p])]
    guard([p for p, _ in rows], brn, 'sample')
    with open(a.out, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line']); w.writerows(rows)
    ref = {}
    for r in csv.DictReader(open(a.manual)):
        ref[(r['page'], r['line'])] = ref.get((r['page'], r['line']), 0) + 1
    c = sorted(ref.values())
    print('SEED sha256(text) = %s' % seed_hex)
    print('SEED as int      = %d' % seed_int)
    print('draw (%d pages): %s' % (N_PAGES, ' '.join(draw)))
    print('sample (%d lines): %s' % (len(rows), ' '.join('%s_L%d' % (p, k) for p, k in rows)))
    print('expected letters: %d (median %d per line in the 50-line reference; per-line range %d-%d)'
          % (len(rows) * c[len(c) // 2], c[len(c) // 2], c[0], c[-1]))
    print('wrote %s  %s' % (a.out, sha(a.out)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
