#!/usr/bin/env python3
"""Tuning harness: compares segmentation methods on the TRAIN lines only.

The split in split.json is frozen before this runs. Nothing here looks at the test
lines; the test score is produced by pipeline.py gate --split test.
"""
import csv, json, os, sys
import numpy as np
from PIL import Image
import pipeline as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')


def load():
    man = json.load(open(os.path.join(HERE, 'inputs', 'pages.json')))
    split = json.load(open(os.path.join(HERE, 'split.json')))
    lines, ref_bands = P.manual_table()
    return man, split, lines, ref_bands


def prep(man):
    cache = {}
    for e in man['pages']:
        gray = np.asarray(Image.open(os.path.join(HERE, 'cache', e['page'] + '.jpg')).convert('L'), dtype=np.float32)
        X0, Y0, X1, Y1 = e['region']
        a = gray[Y0:Y1, X0:X1]
        p0 = P.load_params()
        m, _ = P.marks_mask(a, p0)
        bands, _ = P.line_bands(m, p0)
        cache[e['page']] = (m, bands, X0, Y0)
    return cache


def score(cache, lines, ref_bands, keys, p):
    rows = []
    for (page, line) in keys:
        if (page, line) not in ref_bands or page not in cache:
            continue
        m, bands, X0, Y0 = cache[page]
        ry0, ry1 = ref_bands[(page, line)]
        best, bestov = None, 0
        for i, b in enumerate(bands):
            ov = P.overlap(ry0, ry1, b[0] + Y0, b[1] + Y0)
            if ov > bestov:
                best, bestov = i, ov
        rh = ry1 - ry0
        if best is None or bestov < 0.6 * rh or bestov < 0.6 * (bands[best][1] - bands[best][0]):
            continue
        units = P.band_units(m, bands[best], p, Y0, best)
        chars = lines[(page, line)]
        xmin = min(c[0] for c in chars) - 5
        xmax = max(c[1] for c in chars) + 5
        sel = [u for u in units if xmin <= (u['x0'] + X0 + u['x1'] + X0) / 2.0 <= xmax]
        man_b = sorted([c[0] for c in chars] + [max(c[1] for c in chars)])
        aut_b = sorted([u['x0'] + X0 for u in sel] + [max(u['x1'] + X0 for u in sel)]) if sel else []
        hm = sum(1 for b in man_b if any(abs(b - a) <= 6 for a in aut_b))
        ha = sum(1 for a in aut_b if any(abs(b - a) <= 6 for b in man_b))
        rec = hm / float(len(man_b)) if man_b else 0.0
        pre = ha / float(len(aut_b)) if aut_b else 0.0
        f1 = (2 * pre * rec / (pre + rec)) if (pre + rec) else 0.0
        rows.append({'page': page, 'line': line, 'manual': len(chars), 'auto': len(sel),
                     'exact': int(len(sel) == len(chars)), 'f1': f1})
    matched = len(rows)
    acc = (sum(r['exact'] for r in rows) / matched) if matched else 0.0
    return {'matched': matched, 'accuracy': acc,
            'f1': (sum(r['f1'] for r in rows) / matched) if matched else 0.0,
            'signed_delta': (sum(r['auto'] - r['manual'] for r in rows) / matched) if matched else 0.0,
            'rows': rows}


def main():
    man, split, lines, ref_bands = load()
    cache = prep(man)
    train = [tuple(x) for x in split['train']]
    grid = []
    for neck in (0.16, 0.26, 0.36):
        for thin in (0.26, 0.38):
            grid.append({'method': 'neck', 'neck': neck, 'thin': thin})
    for f in (0.2, 0.4, 0.6):
        grid.append({'method': 'valley', 'valley_factor': f, 'valley_smooth': 5})
    for gap in (2, 6):
        for ov in (0.3, 0.6):
            grid.append({'method': 'comps', 'merge_gap': gap, 'merge_ov': ov})
    base = P.load_params()
    expanded = []
    for g in grid:
        for sh in (0.0, 0.5, 0.7):
            h = dict(g); h['small_h'] = sh
            expanded.append(h)
    grid = expanded
    results = []
    for g in grid:
        p = dict(base); p.update(g)
        s = score(cache, lines, ref_bands, train, p)
        results.append({'config': g, 'train': {k: s[k] for k in ('matched', 'accuracy', 'f1', 'signed_delta')}})
        print('%-8s %-42s train acc %.3f f1 %.3f delta %+.2f n=%d'
              % (g['method'], json.dumps({k: v for k, v in g.items() if k != 'method'}),
                 s['accuracy'], s['f1'], s['signed_delta'], s['matched']))
    best = {}
    for r in results:
        mname = r['config']['method']
        if mname not in best or (r['train']['accuracy'], r['train']['f1']) > (best[mname]['train']['accuracy'], best[mname]['train']['f1']):
            best[mname] = r
    os.makedirs(OUT, exist_ok=True)
    P.write_json(os.path.join(OUT, 'tuning.json'), {
        'split_sha256': P.sha256_file(os.path.join(HERE, 'split.json')),
        'train_lines': len(train),
        'results': results,
        'best_per_method': best,
        'note': 'all numbers here are TRAIN only; the test number comes from pipeline.py gate --split test',
    })
    print('best per method:')
    for k, v in best.items():
        print('  %-7s %s -> train acc %.3f f1 %.3f' % (k, v['config'], v['train']['accuracy'], v['train']['f1']))


if __name__ == '__main__':
    main()
