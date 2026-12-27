#!/usr/bin/env python3
"""run_chain.py - run the whole chain twice on synthetic data, compare byte-for-byte.

usage: python3 run_chain.py --workdir DIR [--python PYTHON]

Builds synthetic inputs (4 page images, a 50-line/2132-row reference, a decision
message), runs seed_pin -> select -> strips -> stats in two separate directories,
and compares every output byte-for-byte. Exits 3 if anything differs.
Synthetic data only: never touches the manuscript.
"""
import argparse, csv, hashlib, os, random, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ['c', '9', 'o', '8', '4', 'a', 'H', '2', 'w', 'u', 'd']
# names the locked visual key gives no cue for: in a read they are recorded NC, not named
UNCOVERED = ('a', 'w', 'u', 'd')
WEIGHTS = [.25, .16, .15, .11, .10, .08, .07, .05, .02, .005, .005]
PAGES = ['t1r', 't2r', 't3r', 't4r']
REF_PAGES = ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7']
REF_LINES = [3, 4, 12, 8, 3, 5, 15]


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def build_inputs(d):
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    for i, p in enumerate(PAGES):
        im = Image.new('L', (2600, 3800), 250 - i * 18)
        dr = ImageDraw.Draw(im)
        for k in range(8):
            y = 400 + k * 90
            dr.rectangle([300, y, 2300, y + 30], fill=60)
        im.save(os.path.join(d, 'img', p + '.jpg'))
    with open(os.path.join(d, 'MANIFEST.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['file', 'covers', 'iiif_id', 'canvas_label', 'bytes', 'sha256', 'width', 'height', 'source_url', 'fetched', 'note'])
        for i, p in enumerate(PAGES):
            w.writerow([p + '.jpg', p, str(900000 + i), p, '1', 'x', '2600', '3800', 'synthetic', '2026-12-27', ''])
    r = random.Random(3)
    counts = [42] * 50
    for i in range(2132 - 42 * 50):
        counts[i] += 1
    rows, k = [], 0
    for pi, p in enumerate(REF_PAGES):
        for L in range(REF_LINES[pi]):
            for i in range(counts[k]):
                rows.append([p, L, i, r.choices(NAMES, WEIGHTS)[0], 100 + i * 30, 130 + i * 30, 'c'])
            k += 1
    with open(os.path.join(d, 'manual.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line', 'idx', 'label', 'x0', 'x1', 'conf']); w.writerows(rows)
    with open(os.path.join(d, 'msg.txt'), 'wb') as fh:
        fh.write('synthetic decision message for the chain test'.encode('utf-8'))


def step(cmd, cwd, expect=0):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode != expect:
        print('STEP FAILED (%d) %s\n%s\n%s' % (p.returncode, ' '.join(cmd[-3:]), p.stdout[-800:], p.stderr[-800:]))
        raise SystemExit(4)
    return p.stdout


def run_once(d, py):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    build_inputs(d)
    sel = os.path.join(HERE, 'heldout_select.py')
    step([py, sel, '--manual', 'manual.csv', '--manifest', 'MANIFEST.csv', '--build-lists'], d)
    step([py, os.path.join(HERE, 'seed_pin.py'), '--message-file', 'msg.txt', '--seq', '1439',
          '--channel', 'Pachat', '--author', 'Nora'], d)
    step([py, sel, '--manual', 'manual.csv', '--manifest', 'MANIFEST.csv', '--seed-file', 'seed.txt', '--out', 'sample.csv'], d)
    sample = list(csv.DictReader(open(os.path.join(d, 'sample.csv'))))
    with open(os.path.join(d, 'boxes.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['page', 'line', 'ytop', 'ybot', 'x0', 'x1'])
        for r in sample:
            k = int(r['line'])
            w.writerow([r['page'], k, 400 + k * 90 - 20, 400 + k * 90 + 70, 200, 2350])
    step([py, os.path.join(HERE, 'heldout_strips.py'), 'boxes.csv', 'img', 'strips'], d)
    r = random.Random(11)
    # marks whose name the key does not cover are recorded NC, exactly as the reading rule
    # says, so the chain exercises the NC path end to end: registered label, conf=u, counted
    A = []
    for row in sample:
        for i in range(40):
            lab = r.choices(NAMES, WEIGHTS)[0]
            if lab in UNCOVERED:
                lab = 'NC'
            A.append([row['page'], row['line'], i, lab, 300 + i * 40, 320 + i * 40,
                      'u' if lab == 'NC' else 'c'])
    B = []
    for j, row in enumerate(A):
        if j == 7:
            continue
        lab = 'd' if j == 11 else row[3]
        B.append([row[0], row[1], row[2], lab, row[4] + 3, row[5] + 2,
                  'u' if lab == 'NC' else 'c'])
    from collections import defaultdict
    for name, rows in (('letters.csv', A), ('letters-b.csv', B)):
        cnt = defaultdict(int)
        for row in rows:
            row[2] = cnt[(row[0], row[1])]; cnt[(row[0], row[1])] += 1
        with open(os.path.join(d, name), 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['page', 'line', 'idx', 'label', 'x0', 'x1', 'conf']); w.writerows(rows)
    with open(os.path.join(d, 'new-shapes.csv'), 'w', newline='') as fh:
        csv.writer(fh).writerow(['name', 'page', 'line', 'idx', 'x0', 'x1', 'description'])
    out = step([py, os.path.join(HERE, 'heldout_stats.py'), 'letters.csv', 'manual.csv',
                'new-shapes.csv', 'boxes.csv', 'letters-b.csv'], d)
    import json
    res = json.load(open(os.path.join(d, 'results.json')))
    if res.get('gate') != 'PASS':
        print('STEP FAILED stats gate %s %s' % (res.get('gate'), res.get('failures')))
        raise SystemExit(4)
    v1 = res['V1']
    if v1['n_out_nc'] == 0 or v1['n_covered'] == 0:
        print('STEP FAILED synthetic data did not exercise NC: %s' % v1)
        raise SystemExit(4)
    print('  NC exercised: n_total %d, n_out_nc %d, n_out_new %d, n_covered %d, verdict %s'
          % (v1['n_total'], v1['n_out_nc'], v1['n_out_new'], v1['n_covered'], v1['verdict']))
    named = {r['label'] for r in csv.DictReader(open(os.path.join(d, 'letters.csv'), newline=''))}
    leaked = sorted(named & set(UNCOVERED))
    if leaked:
        print('STEP FAILED uncovered names still named in letters.csv: %s' % leaked)
        raise SystemExit(4)
    v2 = res['V2']
    print('  V2 basis %s | ref excluded %s | tvd %.4f -> %s'
          % (v2['tvd_support'], v2['excluded_from_ref'], v2['observed_tvd'], v2['verdict']))


def walk(d):
    out = {}
    for root, _, files in os.walk(d):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, d)] = sha(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workdir', required=True)
    ap.add_argument('--python', default=sys.executable)
    a = ap.parse_args()
    d1, d2 = os.path.join(a.workdir, 'run1'), os.path.join(a.workdir, 'run2')
    os.makedirs(a.workdir, exist_ok=True)
    print('run 1'); run_once(d1, a.python)
    print('run 2'); run_once(d2, a.python)
    f1, f2 = walk(d1), walk(d2)
    skip = {'MANIFEST.csv', 'manual.csv', 'msg.txt'}
    common = sorted((set(f1) & set(f2)) - skip)
    only1 = sorted(set(f1) - set(f2) - skip); only2 = sorted(set(f2) - set(f1) - skip)
    diff = [f for f in common if f1[f] != f2[f]]
    print('files compared %d, identical %d, different %d, only in run1 %d, only in run2 %d'
          % (len(common), len(common) - len(diff), len(diff), len(only1), len(only2)))
    for f in diff[:10]:
        print('  DIFF %s %s %s' % (f, f1[f][:12], f2[f][:12]))
    for f in (only1 + only2)[:10]:
        print('  ONLY %s' % f)
    if diff or only1 or only2:
        print('CHAIN_NOT_REPRODUCIBLE'); return 3
    print('CHAIN_REPRODUCIBLE %d files byte-identical' % len(common))
    return 0


if __name__ == '__main__':
    sys.exit(main())
