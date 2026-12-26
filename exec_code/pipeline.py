#!/usr/bin/env python3
"""Executable pipeline for the Voynich pages: page image -> visual units -> neutral symbol sequence.

Stages
  0  inputs   : download/verify each page image by sha256, take the region from the manifest
  1  marks    : dark-pixel mask against a local background
  2  bands    : line bands from the row profile of the marks
  3  units    : per-band column necks split the band into units with box coordinates
  4  symbols  : each unit gets an integer symbol id (greedy nearest-prototype over shape features)
  5  gate     : units vs the manual reference table (manual.csv + bands.csv) -> one accuracy number
  6  compare  : downstream language comparison; refuses while the gate has not passed

No transcription, no EVA, no Latin letters in any output. Symbol ids are integers.

Usage
  python3 exec_code/pipeline.py run        # everything: inputs, 1-4, gate, fingerprints
  python3 exec_code/pipeline.py gate       # gate only (needs a finished run)
  python3 exec_code/pipeline.py compare    # guarded downstream stage
  python3 exec_code/pipeline.py selftest   # synthetic known-answer check
"""
import argparse, csv, hashlib, json, os, sys, urllib.request
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter, zoom, label as ndlabel, find_objects, binary_closing, binary_fill_holes
from scipy.signal import find_peaks

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REF_DIR = os.path.join(ROOT, 'ideas', '2026-12-26', 'shape-table-from-images')
MANUAL = os.path.join(REF_DIR, 'manual.csv')
BANDS = os.path.join(REF_DIR, 'bands.csv')
MANIFEST = os.path.join(HERE, 'inputs', 'pages.json')
PARAMS_FILE = os.path.join(HERE, 'inputs', 'params.json')
CACHE = os.path.join(HERE, 'cache')

DEFAULT_PARAMS = {
    "blur": 1.2, "bg_step": 4, "bg_median": 9, "thr_floor": 8.0,
    "min_mark": 25, "min_unit": 40, "neck": 0.36, "thin": 0.26,
    "grid": 20, "cluster_thr": 0.26,
    "gate_thr": 0.80, "gate_min_band_coverage": 0.80,
}


# ---------------------------------------------------------------- helpers
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write('\n')


def load_params(overrides=None):
    p = dict(DEFAULT_PARAMS)
    if os.path.exists(PARAMS_FILE):
        p.update(json.load(open(PARAMS_FILE)))
    if overrides:
        p.update({k: v for k, v in overrides.items() if v is not None})
    return p


# ---------------------------------------------------------------- stage 1
def otsu(vals):
    hist, edges = np.histogram(vals, bins=256)
    total = hist.sum()
    if total == 0:
        return 0.0
    centers = (edges[:-1] + edges[1:]) / 2
    w0 = np.cumsum(hist); w1 = total - w0
    m0 = np.cumsum(hist * centers); m1 = (hist * centers).sum() - m0
    valid = (w0 > 0) & (w1 > 0)
    var = np.zeros_like(centers)
    var[valid] = (m1[valid] / w1[valid] - m0[valid] / w0[valid]) ** 2 * w0[valid] * w1[valid]
    return float(centers[int(np.argmax(var))])


def marks_mask(a, p):
    """Dark-pixel mask. Background = median of a 1/bg_step subsample, upscaled."""
    ab = gaussian_filter(a, p['blur'])
    s = ab[::p['bg_step'], ::p['bg_step']]
    bs = median_filter(s, size=p['bg_median'])
    bg = zoom(bs, p['bg_step'])[:ab.shape[0], :ab.shape[1]]
    diff = bg - ab
    pos = diff[diff > 2]
    thr = otsu(pos) if pos.size else 10.0
    m = diff > max(thr, p['thr_floor'])
    return binary_closing(m, np.ones((2, 2))), thr


# ---------------------------------------------------------------- stage 2
def line_bands(m, p):
    lab, n = ndlabel(m)
    comps = []
    for i, sl in enumerate(find_objects(lab), start=1):
        if sl is None:
            continue
        area = int((lab[sl] == i).sum())
        if area < p['min_mark']:
            continue
        comps.append((sl[1].start, sl[1].stop, sl[0].start, sl[0].stop, area))
    if not comps:
        return [], []
    heights = [c[3] - c[2] for c in comps if (c[1] - c[0]) * (c[3] - c[2]) >= 300] or [c[3] - c[2] for c in comps]
    medh = float(np.median(heights))
    rowink = np.zeros(m.shape[0])
    for c in comps:
        rowink[c[2]:c[3]] += 1
    k = max(3, int(0.25 * medh)) | 1
    sm = np.convolve(rowink, np.ones(k) / k, mode='same')
    peaks, _ = find_peaks(sm, distance=max(3, int(0.55 * medh)), prominence=0.15 * sm.max())
    bands = []
    for i, pk in enumerate(peaks):
        top = 0 if i == 0 else int((peaks[i - 1] + pk) / 2)
        bot = len(rowink) if i == len(peaks) - 1 else int((pk + peaks[i + 1]) / 2)
        bands.append((top, bot))
    return bands, comps


# ---------------------------------------------------------------- stage 3
def _cores_neck(orig, p):
    h = orig.shape[0]
    prof = orig.sum(axis=0).astype(float)
    ink = prof > 0
    if not ink.any():
        return []
    med = float(np.median(prof[ink]))
    ext = np.zeros(orig.shape[1])
    for x in range(orig.shape[1]):
        idx = np.nonzero(orig[:, x])[0]
        if idx.size:
            ext[x] = idx[-1] - idx[0] + 1
    cut = ink & ((prof < p['neck'] * med) | (ext < p['thin'] * h))
    sub = orig.copy()
    sub[:, cut] = False
    lab, _ = ndlabel(sub)
    cores = []
    for i, sl in enumerate(find_objects(lab), start=1):
        if sl is None:
            continue
        if int((lab[sl] == i).sum()) < p['min_unit']:
            continue
        cores.append((int(sl[1].start), int(sl[1].stop), int(sl[0].start), int(sl[0].stop)))
    return sorted(cores)


def _cores_valley(orig, p):
    prof = orig.sum(axis=0).astype(float)
    if not (prof > 0).any():
        return []
    k = max(3, int(p.get('valley_smooth', 5))) | 1
    sm = np.convolve(prof, np.ones(k) / k, mode='same')
    ink = sm > 0
    med = float(np.median(sm[ink]))
    thr = p.get('valley_factor', 0.4) * med
    splits = []
    for x in range(1, len(sm) - 1):
        if ink[x] and sm[x] <= thr and sm[x] <= sm[x - 1] and sm[x] <= sm[x + 1]:
            splits.append(x)
    bounds = [0] + splits + [orig.shape[1]]
    cores = []
    for a, b in zip(bounds, bounds[1:]):
        if b - a < 1:
            continue
        seg = orig[:, a:b]
        ys, xs = np.nonzero(seg)
        if ys.size < p['min_unit']:
            continue
        cores.append((int(a + xs.min()), int(a + xs.max()) + 1, int(ys.min()), int(ys.max()) + 1))
    return cores


def _cores_comps(orig, p):
    lab, _ = ndlabel(orig)
    comps = []
    for i, sl in enumerate(find_objects(lab), start=1):
        if sl is None:
            continue
        if int((lab[sl] == i).sum()) < 25:
            continue
        comps.append((int(sl[1].start), int(sl[1].stop), int(sl[0].start), int(sl[0].stop)))
    comps.sort()
    merged = []
    for c in comps:
        if merged:
            a = merged[-1]
            gap = c[0] - a[1]
            ov = min(a[3], c[3]) - max(a[2], c[2])
            hmin = min(a[3] - a[2], c[3] - c[2])
            if gap <= p.get('merge_gap', 4) and hmin > 0 and ov >= p.get('merge_ov', 0.5) * hmin:
                merged[-1] = (a[0], max(a[1], c[1]), min(a[2], c[2]), max(a[3], c[3]))
                continue
        merged.append(c)
    return merged


CORES = {'neck': _cores_neck, 'valley': _cores_valley, 'comps': _cores_comps}


def _post_merge(cores, p):
    """Merge cores that are too short to be a whole mark into the nearest neighbour."""
    f = p.get('small_h', 0.0)
    if not f or len(cores) < 2:
        return cores
    hs = sorted(c[3] - c[2] for c in cores)
    med = hs[len(hs) // 2]
    cores = sorted(cores)
    changed = True
    while changed and len(cores) > 1:
        changed = False
        for i, c in enumerate(cores):
            if (c[3] - c[2]) >= f * med:
                continue
            left = cores[i - 1] if i > 0 else None
            right = cores[i + 1] if i + 1 < len(cores) else None
            gl = c[0] - left[1] if left else 10 ** 9
            gr = right[0] - c[1] if right else 10 ** 9
            j = i - 1 if gl <= gr else i + 1
            if j < 0 or j >= len(cores):
                continue
            o = cores[j]
            cores[j] = (min(o[0], c[0]), max(o[1], c[1]), min(o[2], c[2]), max(o[3], c[3]))
            del cores[i]
            changed = True
            break
    return cores


def band_units(m, band, p, y_offset, line_index):
    y0, y1 = band
    orig = m[y0:y1].copy()
    if orig.shape[0] < 4:
        return []
    cores = CORES[p.get('method', 'neck')](orig, p)
    if not cores:
        return []
    cores = _post_merge(cores, p)
    bounds = [0]
    for a, b in zip(cores, cores[1:]):
        bounds.append((a[1] + b[0]) // 2)
    bounds.append(orig.shape[1])
    out = []
    for k, (c0, c1, cy0, cy1) in enumerate(cores):
        x0, x1 = min(bounds[k], c0), max(bounds[k + 1], c1)
        pad = int(0.15 * max(1, cy1 - cy0))
        ry0, ry1 = max(0, cy0 - pad), min(orig.shape[0], cy1 + pad)
        part = np.zeros_like(orig)
        part[ry0:ry1, x0:x1] = orig[ry0:ry1, x0:x1]
        ys, xs = np.nonzero(part)
        if ys.size == 0:
            continue
        out.append({
            'line': line_index,
            'x0': int(xs.min()), 'x1': int(xs.max()) + 1,
            'y0': int(ys.min()) + y0 + y_offset, 'y1': int(ys.max()) + y0 + y_offset + 1,
            'marks_px': int(part.sum()),
            'mask': part[ys.min():ys.max() + 1, xs.min():xs.max() + 1],
        })
    out.sort(key=lambda u: u['x0'])
    return out


# ---------------------------------------------------------------- stage 4
def unit_features(part, grid):
    ys, xs = np.nonzero(part)
    if ys.size == 0:
        return None
    sub = part[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = sub.shape
    g = np.asarray(Image.fromarray((sub * 255).astype(np.uint8)).resize((grid, grid), Image.BILINEAR)) > 127
    ink = float(part.sum())
    holes = int(ndlabel(binary_fill_holes(sub) & ~sub)[1])

    def iou(x, y):
        u = (x | y).sum()
        return float((x & y).sum()) / u if u else 1.0
    return {
        'g': g, 'bits': int(''.join('1' if v else '0' for v in g.flatten()), 2), 'nbits': int(g.size),
        'aspect': w / max(1, h), 'fill': ink / float(max(1, h * w)), 'holes': holes,
        'sym_v': iou(sub, sub[::-1, :]), 'sym_h': iou(sub, sub[:, ::-1]),
        'cy': float(ys.mean() - ys.min()) / max(1, h - 1), 'cx': float(xs.mean() - xs.min()) / max(1, w - 1),
    }


def feature_dist(f1, f2):
    ham = bin(f1['bits'] ^ f2['bits']).count('1') / float(f1['nbits'])
    d = ham
    d += 0.6 * min(1.0, abs(np.log(max(0.05, f1['aspect']) / max(0.05, f2['aspect']))))
    d += 0.5 * min(1.0, abs(f1['fill'] - f2['fill']))
    d += 0.5 * min(1.0, abs(f1['sym_v'] - f2['sym_v']))
    d += 0.3 * min(1.0, abs(f1['cy'] - f2['cy']))
    if f1['holes'] != f2['holes']:
        d += 0.25 * min(3, abs(f1['holes'] - f2['holes']))
    return d / 3.15


def assign_symbols(units, p):
    """Greedy nearest-prototype assignment in reading order. Integer ids, 1..K."""
    protos = []
    for u in units:
        f = u['features']
        best, bestd = None, None
        for sid, pf in protos:
            d = feature_dist(f, pf)
            if bestd is None or d < bestd:
                best, bestd = sid, d
        if best is None or bestd >= p['cluster_thr']:
            protos.append((len(protos) + 1, f))
            u['symbol'] = len(protos)
        else:
            u['symbol'] = best
    return len(protos)


# ---------------------------------------------------------------- page driver
def segment_page(image_path, region, p, page):
    gray = np.asarray(Image.open(image_path).convert('L'), dtype=np.float32)
    H, W = gray.shape
    X0, Y0, X1, Y1 = region
    X0, Y0 = max(0, X0), max(0, Y0)
    X1, Y1 = min(W, X1), min(H, Y1)
    a = gray[Y0:Y1, X0:X1]
    m, thr = marks_mask(a, p)
    bands, _ = line_bands(m, p)
    units, band_rows = [], []
    for li, band in enumerate(bands):
        band_rows.append({'page': page, 'band': li, 'y0': band[0] + Y0, 'y1': band[1] + Y0})
        for u in band_units(m, band, p, Y0, li):
            u['page'] = page
            u['abs_x0'] = u['x0'] + X0
            u['abs_x1'] = u['x1'] + X0
            units.append(u)
    for u in units:
        u['features'] = unit_features(u['mask'], p['grid'])
    units = [u for u in units if u['features'] is not None]
    n_sym = assign_symbols(units, p)
    return {'page': page, 'thr': thr, 'region': [X0, Y0, X1, Y1],
            'bands': band_rows, 'units': units, 'symbols': n_sym}


def ensure_image(entry):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, entry['page'] + '.jpg')
    if not os.path.exists(path):
        url = 'https://collections.library.yale.edu/iiif/2/%s/full/full/0/default.jpg' % entry['iiif']
        urllib.request.urlretrieve(url, path)
    got = sha256_file(path)
    if got != entry['sha256']:
        raise SystemExit('input hash mismatch for %s: manifest %s, file %s' % (entry['page'], entry['sha256'], got))
    return path


def cmd_run(args):
    p = load_params()
    outdir = args.out
    manifest = json.load(open(MANIFEST))
    pages = manifest['pages']
    if args.pages:
        want = set(args.pages.split(','))
        pages = [e for e in pages if e['page'] in want]
    run = {'params': p, 'pages': []}
    for entry in pages:
        path = ensure_image(entry)
        res = segment_page(path, entry['region'], p, entry['page'])
        units = res['units']
        write_csv(os.path.join(outdir, 'bands', entry['page'] + '.csv'), res['bands'], ['page', 'band', 'y0', 'y1'])
        write_csv(os.path.join(outdir, 'units', entry['page'] + '.csv'),
                  [{'page': u['page'], 'line': u['line'], 'unit': i, 'abs_x0': u['abs_x0'], 'abs_y0': u['y0'],
                    'abs_x1': u['abs_x1'], 'abs_y1': u['y1'], 'w': u['abs_x1'] - u['abs_x0'],
                    'h': u['y1'] - u['y0'], 'marks_px': u['marks_px']} for i, u in enumerate(units)],
                  ['page', 'line', 'unit', 'abs_x0', 'abs_y0', 'abs_x1', 'abs_y1', 'w', 'h', 'marks_px'])
        write_csv(os.path.join(outdir, 'symbols', entry['page'] + '.csv'),
                  [{'page': u['page'], 'line': u['line'], 'pos': i, 'symbol_id': u['symbol'],
                    'abs_x0': u['abs_x0'], 'abs_y0': u['y0'], 'abs_x1': u['abs_x1'], 'abs_y1': u['y1']}
                   for i, u in enumerate(units)],
                  ['page', 'line', 'pos', 'symbol_id', 'abs_x0', 'abs_y0', 'abs_x1', 'abs_y1'])
        run['pages'].append({'page': entry['page'], 'region': res['region'], 'bands': len(res['bands']),
                             'units': len(units), 'symbols': res['symbols'],
                             'units_sha256': sha256_file(os.path.join(outdir, 'units', entry['page'] + '.csv')),
                             'symbols_sha256': sha256_file(os.path.join(outdir, 'symbols', entry['page'] + '.csv'))})
        print('%s: %d bands, %d units, %d symbols' % (entry['page'], len(res['bands']), len(units), res['symbols']))
    gate = run_gate(outdir, p, manifest)
    run['gate'] = {'accuracy': gate['accuracy'], 'verdict': gate['verdict'],
                   'matched_lines': gate['matched_lines'], 'reference_lines': gate['reference_lines']}
    split_path = os.path.join(HERE, 'split.json')
    run['splits'] = {}
    if os.path.exists(split_path):
        split = json.load(open(split_path))
        for name in ('train', 'test'):
            only = set(tuple(x) for x in split[name])
            g = run_gate(outdir, p, manifest, only, outname='gate-%s.json' % name)
            g['split'] = name
            g['split_sha256'] = sha256_file(split_path)
            write_json(os.path.join(outdir, 'gate-%s.json' % name), g)
            run['splits'][name] = {'accuracy': g['accuracy'], 'matched_lines': g['matched_lines'],
                                   'exact_lines': g['exact_lines'], 'verdict': g['verdict'],
                                   'boundary_f1_micro': g['boundary_f1_micro']}
    write_json(os.path.join(outdir, 'run.json'), run)
    compare_code = cmd_compare(argparse.Namespace(out=outdir))
    blind_code = cmd_blind(argparse.Namespace(out=outdir))
    write_chain(outdir, pages, gate)
    write_fingerprints(outdir, manifest, pages)
    run['stages'] = {'compare_exit': compare_code, 'blind_exit': blind_code}
    write_json(os.path.join(outdir, 'run.json'), run)
    write_fingerprints(outdir, manifest, pages)
    print('gate: accuracy %.4f over %d matched lines -> %s' % (gate['accuracy'], gate['matched_lines'], gate['verdict']))
    return 0


# ---------------------------------------------------------------- stage 5
def manual_table():
    rows = read_csv(MANUAL)
    lines = {}
    for r in rows:
        key = (r['page'], int(r['line']))
        lines.setdefault(key, []).append((int(r['x0']), int(r['x1'])))
    bands = {}
    for r in read_csv(BANDS):
        if r['ytop'] and r['ybot']:
            bands[(r['page'], int(r['line']))] = (int(r['ytop']), int(r['ybot']))
    return lines, bands


def overlap(a0, a1, b0, b1):
    return max(0, min(a1, b1) - max(a0, b0))


def gate_summary(rows, ref_band_total, p):
    """One accuracy number: share of matched reference lines whose unit count is exact."""
    matched = len(rows)
    exact = sum(r['exact'] for r in rows)
    accuracy = (exact / matched) if matched else 0.0
    coverage = (matched / float(ref_band_total)) if ref_band_total else 0.0
    verdict = 'PASS' if (accuracy >= p['gate_thr'] and coverage >= p['gate_min_band_coverage']) else 'FAIL'
    return {
        'accuracy': accuracy, 'verdict': verdict, 'matched_lines': matched, 'exact_lines': exact,
        'band_coverage': coverage,
        'mean_abs_delta': (sum(abs(r['delta']) for r in rows) / matched) if matched else None,
        'mean_signed_delta': (sum(r['delta'] for r in rows) / matched) if matched else None,
    }


def run_gate(outdir, p, manifest, only=None, outname='gate.json'):
    lines, ref_bands = manual_table()
    if only is not None:
        lines = {k: v for k, v in lines.items() if k in only}
        ref_bands = {k: v for k, v in ref_bands.items() if k in only}
    rows, unmatched = [], []
    per_page = {}
    for (page, line), chars in sorted(lines.items()):
        band_path = os.path.join(outdir, 'bands', page + '.csv')
        unit_path = os.path.join(outdir, 'units', page + '.csv')
        if (page, line) not in ref_bands:
            unmatched.append({'page': page, 'line': line, 'reason': 'no reference band in bands.csv'})
            continue
        if not (os.path.exists(band_path) and os.path.exists(unit_path)):
            unmatched.append({'page': page, 'line': line, 'reason': 'page not in this run'})
            continue
        if page not in per_page:
            per_page[page] = (read_csv(band_path), read_csv(unit_path))
        auto_bands, auto_units = per_page[page]
        ry0, ry1 = ref_bands[(page, line)]
        best, bestov = None, 0
        for b in auto_bands:
            ov = overlap(ry0, ry1, int(b['y0']), int(b['y1']))
            if ov > bestov:
                best, bestov = b, ov
        rh = ry1 - ry0
        if best is None or bestov < 0.6 * rh or bestov < 0.6 * (int(best['y1']) - int(best['y0'])):
            unmatched.append({'page': page, 'line': line, 'reason': 'no auto band overlaps the reference band'})
            continue
        xmin = min(c[0] for c in chars) - 5
        xmax = max(c[1] for c in chars) + 5
        sel = [u for u in auto_units if int(u['line']) == int(best['band'])
               and xmin <= (int(u['abs_x0']) + int(u['abs_x1'])) / 2.0 <= xmax]
        count = len(sel)
        # boundary diagnostic: manual boundaries vs unit boundaries, 6 px tolerance
        man_b = sorted([c[0] for c in chars] + [max(c[1] for c in chars)])
        aut_b = sorted([int(u['abs_x0']) for u in sel] + [max(int(u['abs_x1']) for u in sel)]) if sel else []
        tol = 6
        hit_man = sum(1 for b in man_b if any(abs(b - a) <= tol for a in aut_b))
        hit_aut = sum(1 for a in aut_b if any(abs(b - a) <= tol for b in man_b))
        rec = hit_man / float(len(man_b)) if man_b else 0.0
        pre = hit_aut / float(len(aut_b)) if aut_b else 0.0
        f1 = (2 * pre * rec / (pre + rec)) if (pre + rec) else 0.0
        rows.append({'page': page, 'line': line, 'manual_band': [ry0, ry1],
                     'auto_band': [int(best['y0']), int(best['y1'])],
                     'manual_count': len(chars), 'auto_count': count,
                     'delta': count - len(chars), 'exact': int(count == len(chars)),
                     'boundary_f1': f1})
    summary = gate_summary(rows, len(ref_bands), p)
    gate = {
        'accuracy': summary['accuracy'], 'verdict': summary['verdict'], 'threshold': p['gate_thr'],
        'matched_lines': summary['matched_lines'], 'exact_lines': summary['exact_lines'],
        'reference_lines': len(lines), 'reference_lines_with_band': len(ref_bands),
        'band_coverage': summary['band_coverage'], 'min_band_coverage': p['gate_min_band_coverage'],
        'mean_abs_delta': summary['mean_abs_delta'], 'mean_signed_delta': summary['mean_signed_delta'],
        'boundary_f1_micro': (sum(r['boundary_f1'] for r in rows) / len(rows)) if rows else None,
        'boundary_f1_note': 'diagnostic only, not used for the verdict',
        'rows': rows, 'unmatched': unmatched, 'params': p,
        'reference': {'manual_csv': MANUAL, 'manual_csv_sha256': sha256_file(MANUAL),
                      'bands_csv': BANDS, 'bands_csv_sha256': sha256_file(BANDS)},
    }
    write_json(os.path.join(outdir, outname), gate)
    return gate


def cmd_gate(args):
    p = load_params()
    manifest = json.load(open(MANIFEST))
    only = None
    name = getattr(args, 'split', 'all') or 'all'
    if name != 'all':
        split = json.load(open(os.path.join(HERE, 'split.json')))
        only = set(tuple(x) for x in split[name])
    gate = run_gate(args.out, p, manifest, only, outname=('gate.json' if name == 'all' else 'gate-%s.json' % name))
    if name != 'all':
        gate['split'] = name
        gate['split_sha256'] = sha256_file(os.path.join(HERE, 'split.json'))
        write_json(os.path.join(args.out, 'gate-%s.json' % name), gate)
    print('accuracy %.4f (%d/%d lines exact) over %d matched lines -> %s'
          % (gate['accuracy'], gate['exact_lines'], gate['matched_lines'], gate['matched_lines'], gate['verdict']))
    return 0


# ---------------------------------------------------------------- stage 6
def cmd_compare(args):
    gate_path = os.path.join(args.out, 'gate.json')
    if not os.path.exists(gate_path):
        print('compare: no gate.json, run the pipeline first', file=sys.stderr)
        return 2
    gate = json.load(open(gate_path))
    if gate['verdict'] != 'PASS':
        refusal = {'status': 'refused', 'stage': 'compare',
                   'reason': 'segmentation gate has not passed',
                   'accuracy': gate['accuracy'], 'threshold': gate['threshold'],
                   'matched_lines': gate['matched_lines'], 'gate': 'out/gate.json'}
        write_json(os.path.join(args.out, 'refusal.json'), refusal)
        print('REFUSED: segmentation accuracy %.4f is below the gate threshold %.2f. '
              'No language comparison is produced.' % (gate['accuracy'], gate['threshold']), file=sys.stderr)
        return 3
    print('gate PASS: comparison stage enabled (not part of this delivery)')
    return 0



# ---------------------------------------------------------------- stage 5b: human review
def cmd_review(args):
    """Build the human-review artifacts. Never marks the review as done itself."""
    from PIL import ImageDraw
    outdir = args.out
    manifest = json.load(open(MANIFEST))
    review_dir = os.path.join(outdir, 'review')
    os.makedirs(review_dir, exist_ok=True)
    rows, total_units = [], 0
    for entry in manifest['pages']:
        sym_path = os.path.join(outdir, 'symbols', entry['page'] + '.csv')
        if not os.path.exists(sym_path):
            continue
        syms = read_csv(sym_path)
        if not syms:
            continue
        img = Image.open(os.path.join(CACHE, entry['page'] + '.jpg')).convert('L')
        X0, Y0, X1, Y1 = entry['region']
        crop = img.crop((X0, Y0, X1, Y1)).convert('RGB')
        d = ImageDraw.Draw(crop)
        for s in syms:
            x0, y0 = int(s['abs_x0']) - X0, int(s['abs_y0']) - Y0
            x1, y1 = int(s['abs_x1']) - X0, int(s['abs_y1']) - Y0
            d.rectangle([x0, y0, x1, y1], outline=(255, 0, 0))
            d.text((x0, max(0, y0 - 10)), s['symbol_id'], fill=(0, 0, 255))
        crop.save(os.path.join(review_dir, 'overlay-' + entry['page'] + '.jpg'), quality=88)
        by_band = {}
        for s in syms:
            by_band.setdefault(s['line'], []).append(s)
        for band in sorted(by_band, key=int):
            rows.append({'page': entry['page'], 'band': band, 'units': len(by_band[band]),
                         'verdict': '', 'reviewer': '', 'note': ''})
            total_units += len(by_band[band])
    write_csv(os.path.join(review_dir, 'review.csv'), rows,
              ['page', 'band', 'units', 'verdict', 'reviewer', 'note'])
    status = {'stage': 'human_review', 'status': 'pending', 'bands': len(rows),
              'units': total_units, 'verdicts_filled': 0,
              'instruction': 'fill review.csv (verdict per band: one mark / split / merged) and set status complete'}
    write_json(os.path.join(review_dir, 'status.json'), status)
    print('review: %d bands, %d units, overlay per page in %s -- status pending (human step, not done here)'
          % (len(rows), total_units, review_dir))
    return 0


# ---------------------------------------------------------------- stage 5c: blind comparison
def cmd_blind(args):
    """Blind comparison stage. Refuses until the gate passes and the human review is complete."""
    outdir = args.out
    gate_path = os.path.join(outdir, 'gate.json')
    status_path = os.path.join(outdir, 'review', 'status.json')
    blind_dir = os.path.join(outdir, 'blind')
    os.makedirs(blind_dir, exist_ok=True)
    reasons = []
    if not os.path.exists(gate_path):
        reasons.append('no gate.json: pipeline has not run')
    else:
        gate = json.load(open(gate_path))
        if gate['verdict'] != 'PASS':
            reasons.append('segmentation gate verdict is %s (accuracy %.4f, threshold %.2f)'
                           % (gate['verdict'], gate['accuracy'], gate['threshold']))
    if not os.path.exists(status_path):
        reasons.append('human review has not started (no review/status.json)')
    else:
        st = json.load(open(status_path))
        if st.get('status') != 'complete':
            reasons.append('human review status is %s' % st.get('status'))
    if reasons:
        write_json(os.path.join(blind_dir, 'refusal.json'),
                   {'status': 'refused', 'stage': 'blind_comparison', 'reasons': reasons,
                    'gate': 'out/gate.json', 'review': 'out/review/status.json'})
        print('REFUSED (blind comparison): ' + '; '.join(reasons), file=sys.stderr)
        return 3
    print('blind comparison enabled (not part of this delivery)')
    return 0


# ---------------------------------------------------------------- chain
def write_chain(outdir, pages, gate):
    review_status = os.path.join(outdir, 'review', 'status.json')
    steps = [
        {'step': 1, 'name': 'inputs', 'status': 'done',
         'inputs': ['inputs/pages.json'], 'outputs': ['cache/<page>.jpg (sha256 verified)']},
        {'step': 2, 'name': 'marks + bands + units', 'status': 'done',
         'inputs': ['cache/<page>.jpg'], 'outputs': ['out/bands/<page>.csv', 'out/units/<page>.csv']},
        {'step': 3, 'name': 'symbols', 'status': 'done',
         'inputs': ['out/units/<page>.csv'], 'outputs': ['out/symbols/<page>.csv']},
        {'step': 4, 'name': 'segmentation gate', 'status': 'done',
         'inputs': ['out/units/<page>.csv', 'reference manual.csv', 'reference bands.csv'],
         'outputs': ['out/gate.json'], 'verdict': gate['verdict'], 'accuracy': gate['accuracy']},
        {'step': 5, 'name': 'human review',
         'status': (json.load(open(review_status)).get('status') if os.path.exists(review_status) else 'not started'),
         'inputs': ['out/symbols/<page>.csv', 'cache/<page>.jpg'],
         'outputs': ['out/review/review.csv', 'out/review/status.json', 'out/review/overlay-<page>.png']},
        {'step': 6, 'name': 'blind comparison',
         'status': 'refused' if gate['verdict'] != 'PASS' else 'not implemented',
         'inputs': ['out/gate.json', 'out/review/status.json'], 'outputs': ['out/blind/refusal.json']},
        {'step': 7, 'name': 'language comparison',
         'status': 'refused' if gate['verdict'] != 'PASS' else 'not implemented',
         'inputs': ['out/gate.json'], 'outputs': ['out/refusal.json']},
    ]
    write_json(os.path.join(outdir, 'chain.json'), {'steps': steps, 'pages': [e['page'] for e in pages]})
    return steps


# ---------------------------------------------------------------- fingerprints
def write_fingerprints(outdir, manifest, pages):
    fp = {'inputs': {}, 'outputs': {}}
    for e in pages:
        path = os.path.join(CACHE, e['page'] + '.jpg')
        fp['inputs'][e['page'] + '.jpg'] = sha256_file(path)
    fp['inputs']['manual.csv'] = sha256_file(MANUAL)
    fp['inputs']['bands.csv'] = sha256_file(BANDS)
    fp['inputs']['pages.json'] = sha256_file(MANIFEST)
    fp['inputs']['params.json'] = sha256_file(PARAMS_FILE) if os.path.exists(PARAMS_FILE) else None
    for sub in ('bands', 'units', 'symbols'):
        d = os.path.join(outdir, sub)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if e_page_in(name, pages):
                fp['outputs'][sub + '/' + name] = sha256_file(os.path.join(d, name))
    for name in sorted(os.listdir(outdir)):
        path = os.path.join(outdir, name)
        if os.path.isfile(path) and name.endswith('.json'):
            fp['outputs'][name] = sha256_file(path)
    for sub in ('review', 'blind'):
        d = os.path.join(outdir, sub)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            path = os.path.join(d, name)
            if os.path.isfile(path):
                fp['outputs'][sub + '/' + name] = sha256_file(path)
    write_json(os.path.join(outdir, 'fingerprints.json'), fp)
    return fp


def e_page_in(name, pages):
    return any(name.startswith(e['page'] + '.') for e in pages)


# ---------------------------------------------------------------- verify
def cmd_verify(args):
    """Every file in out/ must come from the same run. Fails loudly on any stale file."""
    outdir = args.out
    problems, checks = [], []

    def check(name, ok, detail=''):
        checks.append({'check': name, 'ok': bool(ok), 'detail': detail})
        if not ok:
            problems.append('%s: %s' % (name, detail))

    gate_path = os.path.join(outdir, 'gate.json')
    if not os.path.exists(gate_path):
        print('verify: no gate.json', file=sys.stderr)
        return 2
    gate = json.load(open(gate_path))
    acc, verdict = gate['accuracy'], gate['verdict']

    run_path = os.path.join(outdir, 'run.json')
    run = json.load(open(run_path)) if os.path.exists(run_path) else {}
    check('run.json gate accuracy', run.get('gate', {}).get('accuracy') == acc,
          'run %s vs gate %s' % (run.get('gate', {}).get('accuracy'), acc))
    check('run.json gate verdict', run.get('gate', {}).get('verdict') == verdict,
          'run %s vs gate %s' % (run.get('gate', {}).get('verdict'), verdict))

    ref_path = os.path.join(outdir, 'refusal.json')
    if os.path.exists(ref_path):
        ref = json.load(open(ref_path))
        check('refusal.json accuracy', ref.get('accuracy') == acc,
              'refusal %s vs gate %s' % (ref.get('accuracy'), acc))
        check('refusal.json status', ref.get('status') == 'refused', str(ref.get('status')))

    blind_path = os.path.join(outdir, 'blind', 'refusal.json')
    if os.path.exists(blind_path):
        blind = json.load(open(blind_path))
        joined = ' '.join(blind.get('reasons', []))
        check('blind refusal cites current accuracy', ('%.4f' % acc) in joined, joined[:120])
        check('blind refusal status', blind.get('status') == 'refused', str(blind.get('status')))

    for name in ('train', 'test'):
        p = os.path.join(outdir, 'gate-%s.json' % name)
        if os.path.exists(p):
            g = json.load(open(p))
            check('gate-%s in run.json' % name, run.get('splits', {}).get(name, {}).get('accuracy') == g['accuracy'],
                  'run %s vs file %s' % (run.get('splits', {}).get(name, {}).get('accuracy'), g['accuracy']))

    status_path = os.path.join(outdir, 'review', 'status.json')
    review_csv = os.path.join(outdir, 'review', 'review.csv')
    if os.path.exists(status_path):
        st = json.load(open(status_path))
        rows = read_csv(review_csv) if os.path.exists(review_csv) else []
        check('review rows match status', st.get('bands') == len(rows),
              'status %s vs csv %s' % (st.get('bands'), len(rows)))
        check('review status is honest', st.get('status') in ('pending', 'complete'), str(st.get('status')))
        filled = sum(1 for r in rows if r.get('verdict'))
        check('review verdicts filled', filled == st.get('verdicts_filled', 0),
              'csv %s vs status %s' % (filled, st.get('verdicts_filled')))

    fp_path = os.path.join(outdir, 'fingerprints.json')
    if os.path.exists(fp_path):
        fp = json.load(open(fp_path))
        listed = fp['outputs']
        for sub in ('bands', 'units', 'symbols', 'review', 'blind'):
            d = os.path.join(outdir, sub)
            if not os.path.isdir(d):
                continue
            for name in sorted(os.listdir(d)):
                key = sub + '/' + name
                path = os.path.join(d, name)
                if not os.path.isfile(path):
                    continue
                check('listed ' + key, key in listed, 'missing from fingerprints.json')
                if key in listed:
                    check('hash ' + key, sha256_file(path) == listed[key], 'file changed after the run')
        for name in sorted(os.listdir(outdir)):
            if not name.endswith('.json') or name in ('fingerprints.json', 'verify.json'):
                continue
            if name in listed:
                check('hash ' + name, sha256_file(os.path.join(outdir, name)) == listed[name], 'file changed after the run')

    ok = not problems
    write_json(os.path.join(outdir, 'verify.json'), {'ok': ok, 'gate_accuracy': acc,
                                                     'gate_verdict': verdict, 'checks': checks,
                                                     'problems': problems})
    print('verify: %s (%d checks, %d problems)' % ('OK' if ok else 'FAILED', len(checks), len(problems)))
    for p in problems:
        print('  - ' + p)
    return 0 if ok else 1


# ---------------------------------------------------------------- selftest
def make_synthetic(path):
    """3 bands x 5 marks, two shapes. Known answer: 3 bands, 15 units, 2 symbol ids."""
    from PIL import ImageDraw
    W, H = 300, 210
    im = Image.new('L', (W, H), 255)
    d = ImageDraw.Draw(im)
    for row in range(3):
        y = 30 + row * 60
        for col in range(5):
            x = 20 + col * 55
            if (row + col) % 2 == 0:
                d.rectangle([x, y, x + 16, y + 26], fill=20)
            else:
                d.rectangle([x + 6, y, x + 11, y + 26], fill=20)
    im.save(path)
    return {'bands': 3, 'units': 15}


def cmd_selftest(args):
    import tempfile
    tmp = tempfile.mkdtemp()
    img = os.path.join(tmp, 'syn.png')
    truth = make_synthetic(img)
    p = load_params()
    res = segment_page(img, [0, 0, 300, 210], p, 'syn')
    ok = (len(res['bands']) == truth['bands'] and len(res['units']) == truth['units'])
    print(json.dumps({'bands': len(res['bands']), 'units': len(res['units']),
                      'symbols': res['symbols'], 'expected': truth, 'ok': ok}))
    return 0 if ok else 1


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description='page image -> visual units -> neutral symbols -> segmentation gate')
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run'); r.add_argument('--pages', default=None)
    g = sub.add_parser('gate'); g.add_argument('--split', default='all')
    sub.add_parser('compare')
    sub.add_parser('review')
    sub.add_parser('blind')
    sub.add_parser('selftest')
    sub.add_parser('verify')
    args = ap.parse_args(argv)
    return {'run': cmd_run, 'gate': cmd_gate, 'compare': cmd_compare, 'selftest': cmd_selftest,
            'review': cmd_review, 'blind': cmd_blind, 'verify': cmd_verify}[args.cmd](args)


if __name__ == '__main__':
    sys.exit(main())
