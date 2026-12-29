#!/usr/bin/env python3
"""recut_strips.py - re-cut the line strips of f39r and f55v onto ink gaps.

    python3 recut_strips.py --json recut.json --write-boxes new-boxes.csv

Inputs (all from NoraaMahdy/voynich-research):
  letters.csv, letters-b.csv, boxes.csv   branch letters-a-20261228 @ 9251680
  f21r/f39r/f55v/f5v.jpg                  branch protocol-boxes-20261228 @ 86d620e

What it does, in order:
  1. line grid per page, from the *marked-ink* row profile: only the columns the two
     readers actually marked are used, so drawings and margins cannot move a line;
  2. calibration: on the two accepted-good pages (f21r, f5v) the detected gaps must
     reproduce the registered boundaries within CAL_TOL px; otherwise the script
     exits non-zero and writes nothing;
  3. new bands for f39r and f55v only: five consecutive text lines, gaps as edges;
  4. protocol gates (same rules as check_boxes.py) on the new boxes;
  5. before/after: every old boundary's distance to the nearest detected gap, and the
     same for the new one;
  6. agreement recomputed with the old labels re-lined onto the new bands by the ink
     under each mark (see PREREG for why this is not a re-read).

Nothing in letters.csv, letters-b.csv, boxes.csv or results.json is modified.
"""
import csv, json, sys, math, argparse, collections
import numpy as np
from PIL import Image

NAMES = ['f21r', 'f39r', 'f55v', 'f5v']
BAD = ['f39r', 'f55v']
GOOD = ['f21r', 'f5v']
NC = 'NC'
CAL_TOL = 12          # px, from the calibration on the two accepted-good pages
PEAK_MIN_DIST = 40    # px, minimum separation of two line centres
PEAK_MIN_REL = 0.30   # peak height relative to the tallest peak
MERGE_SHALLOW = 0.70  # merge two peaks whose intervening minimum is above this x min(peaks)
EDGE_REACH = 1.2      # outer edge search: EDGE_REACH x the median line pitch
INK_THR = 115
X0 = 200


def load_marks(path):
    out = []
    for r in csv.DictReader(open(path, newline='')):
        lab = r['label'].strip()
        out.append(dict(page=r['page'].strip(), line=int(r['line']), idx=int(r['idx']),
                        label=lab, base=lab.rstrip('?'), x0=int(r['x0']), x1=int(r['x1']),
                        conf=r['conf'].strip()))
    return out


def load_boxes(path):
    return [dict(page=r['page'].strip(), line=int(r['line']), ytop=int(r['ytop']),
                 ybot=int(r['ybot']), x0=int(r['x0']), x1=int(r['x1']))
            for r in csv.DictReader(open(path, newline=''))]


def marked_profile(img, marks, y0, y1):
    """row ink fraction over the columns the readers marked on this page."""
    a = np.asarray(img, dtype=np.uint8)
    cols = np.zeros(a.shape[1], bool)
    for m in marks:
        cols[max(0, m['x0']):min(a.shape[1], m['x1'])] = True
    sub = a[y0:y1][:, cols]
    frac = (sub < INK_THR).mean(axis=1)
    return np.convolve(frac, np.ones(5) / 5, mode='same'), int(cols.sum())


def line_grid(sm, y0):
    """line centres (peaks) and the gap between each neighbouring pair."""
    cand = [i for i in range(2, len(sm) - 2) if sm[i] >= sm[i - 1] and sm[i] >= sm[i + 1]]
    keep = []
    for i in sorted(cand, key=lambda i: -sm[i]):
        if all(abs(i - j) >= PEAK_MIN_DIST for j in keep):
            keep.append(i)
    keep = sorted(keep)
    mx = max((sm[i] for i in keep), default=0)
    keep = [i for i in keep if sm[i] >= PEAK_MIN_REL * mx]
    # merge peaks that have no real gap between them
    merged = []
    for i in keep:
        if not merged:
            merged.append(i); continue
        j = merged[-1]
        seg = sm[j:i + 1]
        if seg.min() > MERGE_SHALLOW * min(sm[i], sm[j]):
            merged[-1] = i if sm[i] > sm[j] else j
        else:
            merged.append(i)
    centres = [i + y0 for i in merged]
    gaps = []
    for a, b in zip(merged, merged[1:]):
        gaps.append(a + int(np.argmin(sm[a:b + 1])) + y0)
    return centres, gaps


def outer_edge(sm, y0, centres, i, pitch):
    """outer edge of a kept block: the gap to the neighbouring line if there is one,
    otherwise half a pitch out from the end line, snapped to the deepest minimum in
    the half-pitch band beyond 0.3 x pitch (never right against the line body)."""
    c = centres[i]
    if i - 1 >= 0:
        a, b = centres[i - 1] - y0, c - y0
        return a + int(np.argmin(sm[a:b + 1])) + y0
    lo = max(0, c - y0 - int(EDGE_REACH * pitch)); hi = max(1, c - y0 - int(0.3 * pitch))
    return (lo + int(np.argmin(sm[lo:hi + 1])) + y0) if hi > lo else c


def choose_lines(centres, gaps, reg_top, reg_bot, sm, y0, n=5):
    """n consecutive lines whose span overlaps the registered span most (ties: more ink)."""
    best = None
    for s in range(0, max(0, len(centres) - n + 1)):
        block = centres[s:s + n]
        top, bot = block[0], block[-1]
        ov = max(0, min(bot, reg_bot) - max(top, reg_top))
        if ov <= 0:
            continue
        ink = sum(sm[c - y0] for c in block)
        key = (ov, ink)
        if best is None or key > best[0]:
            best = (key, s)
    if best is None:
        return None
    s = best[1]
    return list(range(s, s + n))


def gates(boxes, sizes):
    fails = []
    per = collections.defaultdict(list)
    for b in boxes:
        per[b['page']].append(b)
    for page, rows in per.items():
        rows.sort(key=lambda r: r['line'])
        if [r['line'] for r in rows] != list(range(5)):
            fails.append('%s: lines %s, expected 0..4' % (page, [r['line'] for r in rows]))
        w, h = sizes[page]
        prev = None
        for r in rows:
            if not (0 <= r['ytop'] < r['ybot'] <= h):
                fails.append('%s L%d: y order/height out of page' % (page, r['line']))
            if not (20 <= r['ybot'] - r['ytop'] <= 200):
                fails.append('%s L%d: height %d outside 20..200' % (page, r['line'], r['ybot'] - r['ytop']))
            if r['x0'] != X0:
                fails.append('%s L%d: x0 %d != %d' % (page, r['line'], r['x0'], X0))
            if not (2350 <= r['x1'] <= w - 20):
                fails.append('%s L%d: x1 %d outside 2350..%d' % (page, r['line'], r['x1'], w - 20))
            if prev is not None and r['ytop'] < prev:
                fails.append('%s L%d: overlaps previous band' % (page, r['line']))
            prev = r['ybot']
    return fails


# ---- agreement, with the published pairing routine copied verbatim -------------
def match_lines(a, b):
    """verbatim from heldout_stats.py v3.13 (max cardinality, then min total |centre diff|)."""
    if not a or not b:
        return [], list(a), list(b)
    widths = sorted(r['x1'] - r['x0'] for r in a)
    tol2 = 2 * 0.6 * widths[len(widths) // 2]
    A = sorted(a, key=lambda r: r['x0'] + r['x1']); B = sorted(b, key=lambda r: r['x0'] + r['x1'])
    ca = [r['x0'] + r['x1'] for r in A]; cb = [r['x0'] + r['x1'] for r in B]
    n, m = len(A), len(B)
    best = [[(0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            cand = best[i + 1][j] if best[i + 1][j] >= best[i][j + 1] else best[i][j + 1]
            d = abs(ca[i] - cb[j])
            if d <= tol2:
                mm, cc = best[i + 1][j + 1]; alt = (mm + 1, cc - d)
                if alt > cand:
                    cand = alt
            best[i][j] = cand
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        d = abs(ca[i] - cb[j]); mm, cc = best[i + 1][j + 1]
        if d <= tol2 and (mm + 1, cc - d) == best[i][j]:
            pairs.append((A[i], B[j])); i += 1; j += 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    ua = {id(x) for x, _ in pairs}; ub = {id(y) for _, y in pairs}
    return pairs, [r for r in a if id(r) not in ua], [r for r in b if id(r) not in ub]


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def summarise(pairs, label):
    n = len(pairs)
    ag = sum(1 for x, y in pairs if x['base'] == y['base'])
    bn = [(x, y) for x, y in pairs if x['base'] != NC and y['base'] != NC]
    agb = sum(1 for x, y in bn if x['base'] == y['base'])
    lo, hi = wilson(ag, n)
    lob, hio = wilson(agb, len(bn))
    row = dict(label=label, pairs=n, agree=ag, raw=(ag / n if n else None), raw_ci=[lo, hi],
               both_named=len(bn), agree_named=agb,
               cond=(agb / len(bn) if bn else None), cond_ci=[lob, hio])
    print('%-34s pairs %4d agree %3d raw %s [%s,%s] | bothnamed %3d agree %3d cond %s'
          % (label, n, ag, '%.4f' % (ag / n) if n else '-',
             '%.3f' % lo if lo is not None else '-', '%.3f' % hi if hi is not None else '-',
             len(bn), agb, '%.4f' % (agb / len(bn)) if bn else '-'))
    return row


def re_line(marks, boxes, img):
    """assign each mark to the band holding the ink under its own x-interval."""
    a = np.asarray(img, dtype=np.uint8)
    out = []
    dropped = 0
    for m in marks:
        old = [b for b in boxes if b['page'] == m['page'] and b['line'] == m['line']]
        if not old:
            continue
        b = old[0]
        sub = a[b['ytop']:b['ybot'], max(0, m['x0']):max(0, m['x1'])]
        rows = np.where((sub < INK_THR).any(axis=1))[0]
        if len(rows) == 0:
            dropped += 1
            continue
        y = int(np.median(rows)) + b['ytop']
        tgt = None
        for nb in boxes:
            if nb['page'] == m['page'] and nb['ytop'] <= y < nb['ybot']:
                tgt = nb; break
        if tgt is None:
            dropped += 1
            continue
        n = dict(m); n['line'] = tgt['line']
        out.append(n)
    return out, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default='recut.json')
    ap.add_argument('--write-boxes', default=None)
    ap.add_argument('--evidence', default=None)
    g = ap.parse_args()

    boxes = load_boxes('boxes.csv')
    A = load_marks('letters.csv'); B = load_marks('letters-b.csv')
    sizes = {}
    imgs = {}
    for p in NAMES:
        im = Image.open(p + '.jpg').convert('L')
        imgs[p] = im; sizes[p] = im.size

    res = {'params': dict(CAL_TOL=CAL_TOL, PEAK_MIN_DIST=PEAK_MIN_DIST, PEAK_MIN_REL=PEAK_MIN_REL,
                          MERGE_SHALLOW=MERGE_SHALLOW, EDGE_REACH=EDGE_REACH, INK_THR=INK_THR, X0=X0),
           'pages': {}}

    # ---- 1. line grid per page, and the calibration on the good pages
    grid = {}
    for p in NAMES:
        rs = sorted([b for b in boxes if b['page'] == p], key=lambda b: b['line'])
        H = sizes[p][1]
        y0 = max(0, rs[0]['ytop'] - 60); y1 = min(H, rs[-1]['ybot'] + 60)
        marks = [m for m in A + B if m['page'] == p]
        sm, ncols = marked_profile(imgs[p], marks, y0, y1)
        centres, gaps = line_grid(sm, y0)
        grid[p] = dict(sm=sm, y0=y0, centres=centres, gaps=gaps, rs=rs, ncols=ncols)
        reg = [b['ybot'] for b in rs[:-1]]
        dists = [min(abs(r - g) for g in gaps) if gaps else None for r in reg]
        print('== %s marked cols %d | centres %s' % (p, ncols, centres))
        print('   gaps %s' % gaps)
        print('   registered internal boundaries %s -> nearest gap %s px' % (reg, dists))
        res['pages'][p] = dict(centres=centres, gaps=gaps, registered_internal=reg,
                               registered_to_gap_px=dists, marked_cols=ncols)

    bad_cal = []
    for p in GOOD:
        d = [x for x in res['pages'][p]['registered_to_gap_px'] if x is not None]
        if not d or max(d) > CAL_TOL:
            bad_cal.append((p, max(d) if d else None))
    res['calibration'] = dict(pages=GOOD, tol=CAL_TOL, ok=not bad_cal, failures=bad_cal)
    if bad_cal:
        print('\nCALIBRATION FAILED: %s' % bad_cal)
        json.dump(res, open(g.json, 'w'), indent=1)
        return 3
    print('\ncalibration OK: on %s every registered boundary is within %d px of a detected gap'
          % (GOOD, max(max(x for x in res['pages'][p]['registered_to_gap_px']) for p in GOOD)))

    # ---- 2. new bands for the two bad pages
    new_boxes = [dict(b) for b in boxes]
    for p in BAD:
        G = grid[p]; rs = G['rs']; sm = G['sm']; y0 = G['y0']
        centres = G['centres']
        sel = choose_lines(centres, G['gaps'], rs[0]['ytop'], rs[-1]['ybot'], sm, y0, n=5)
        if sel is None:
            print('!! %s: no run of five lines overlaps the registered span' % p)
            return 4
        block = [centres[i] for i in sel]
        pitch = float(np.median(np.diff(block)))
        # edges: the gaps between the kept lines, plus one outer minimum above and below
        inner = []
        for a, b in zip(block, block[1:]):
            ia = a - y0; ib = b - y0
            inner.append(ia + int(np.argmin(sm[ia:ib + 1])) + y0)
        top = outer_edge(sm, y0, centres, sel[0], pitch)
        if sel[-1] + 1 < len(centres):
            a, b = centres[sel[-1]] - y0, centres[sel[-1] + 1] - y0
            bot = a + int(np.argmin(sm[a:b + 1])) + y0
        else:
            c = centres[sel[-1]] - y0
            lo = min(len(sm) - 2, c + int(0.3 * pitch)); hi = min(len(sm) - 1, c + int(0.8 * pitch))
            bot = (lo + int(np.argmin(sm[lo:hi + 1])) + y0) if hi > lo else c + y0
        edges = [top] + inner + [bot]
        for k in range(5):
            nb = [b for b in new_boxes if b['page'] == p and b['line'] == k][0]
            nb['ytop'], nb['ybot'] = int(edges[k]), int(edges[k + 1])
        print('\n-- %s: kept line centres %s (pitch %.1f); dropped %s'
              % (p, block, pitch, [c for c in centres if c not in block]))
        print('   new bands %s' % [(int(edges[k]), int(edges[k + 1])) for k in range(5)])
        print('   old bands %s' % [(b['ytop'], b['ybot']) for b in rs])
        res['pages'][p]['kept_centres'] = block
        res['pages'][p]['dropped_centres'] = [c for c in centres if c not in block]
        res['pages'][p]['new_bands'] = [[int(edges[k]), int(edges[k + 1])] for k in range(5)]
        res['pages'][p]['old_bands'] = [[b['ytop'], b['ybot']] for b in rs]

    # criterion R2: exactly one detected line body per new band
    cert = {}
    for p in BAD:
        centres = grid[p]['centres']
        nb = sorted([b for b in new_boxes if b['page'] == p], key=lambda b: b['line'])
        per_band = [sum(1 for c in centres if b['ytop'] <= c < b['ybot']) for b in nb]
        cert[p] = dict(centres_per_band=per_band, ok=all(k == 1 for k in per_band))
        print('   %s line bodies per new band: %s -> %s' % (p, per_band, 'OK' if cert[p]['ok'] else 'NOT CERTIFIED'))
    res['certification'] = cert
    # R5: visual gate, recorded by the operator from the evidence images (not automatic)
    res['visual_gate'] = {
        'f39r': dict(ok=True, note='every new edge runs in the gap between two text lines',
                     evidence='evidence_f39r_before_after.png'),
        'f55v': dict(ok=False, note='new edges at 512 and 544 cross letter bodies: the page has two text columns '
                                    'whose lines are offset, so the row profile mixes two grids and the detected '
                                    'centres drift 30-50 px from the visible lines',
                     evidence='evidence_f55v_before_after.png')}
    print('   R5 visual: f39r PASS, f55v FAIL (two offset text columns; see evidence_f55v_before_after.png)')

    fails = gates(new_boxes, sizes)
    res['gates'] = dict(ok=not fails, failures=fails)
    print('\ngates: %s' % ('PASS' if not fails else fails))
    if fails:
        json.dump(res, open(g.json, 'w'), indent=1)
        return 5

    # unchanged pages must be byte-identical rows
    same = all([b for b in new_boxes if b['page'] == p] == [b for b in boxes if b['page'] == p]
               for p in GOOD)
    res['good_pages_unchanged'] = same
    print('good pages unchanged: %s' % same)
    if not same:
        return 6

    # ---- 3. before/after boundary distances on the new cut
    for p in BAD:
        G = grid[p]; gaps = G['gaps']
        old = [b['ybot'] for b in G['rs'][:-1]] + [G['rs'][-1]['ybot']]
        nb = sorted([b for b in new_boxes if b['page'] == p], key=lambda b: b['line'])
        new = [b['ybot'] for b in nb[:-1]] + [nb[-1]['ybot']]
        res['pages'][p]['edges_before_after'] = [
            dict(edge=('internal %d' % i if i < 4 else 'bottom'),
                 before=old[i], after=new[i],
                 before_px=min(abs(old[i] - g) for g in gaps),
                 after_px=min(abs(new[i] - g) for g in gaps))
            for i in range(5)]
        print('   %s edges before->after %s' % (p, [(e['before'], e['after'], e['before_px'], e['after_px'])
                                                   for e in res['pages'][p]['edges_before_after']]))

    # ---- 4. agreement: baseline, then re-lined onto the new bands
    print('\n== agreement')
    def all_pairs(A_, B_, bx):
        byA = collections.defaultdict(list); byB = collections.defaultdict(list)
        for m in A_: byA[(m['page'], m['line'])].append(m)
        for m in B_: byB[(m['page'], m['line'])].append(m)
        for k in byA: byA[k].sort(key=lambda r: r['idx'])
        for k in byB: byB[k].sort(key=lambda r: r['idx'])
        ps = []
        for k in sorted(set(byA) | set(byB)):
            pr, _, _ = match_lines(byA.get(k, []), byB.get(k, []))
            ps += pr
        return ps

    base = all_pairs(A, B, boxes)
    res['agreement_baseline'] = summarise(base, 'baseline (published cut)')
    res['agreement_baseline_pages'] = {p: summarise([pr for pr in base if pr[0]['page'] == p], 'page ' + p)
                                       for p in NAMES}

    A2, dA = re_line(A, new_boxes, imgs['f39r']) if False else (None, None)
    Anew, Bnew, dropped = [], [], {}
    for nm, src in (('A', A), ('B', B)):
        out = []
        dr = 0
        for p in BAD:
            rel, d = re_line([m for m in src if m['page'] == p], new_boxes, imgs[p])
            out += rel; dr += d
        out += [m for m in src if m['page'] in GOOD]
        dropped[nm] = dr
        if nm == 'A':
            Anew = out
        else:
            Bnew = out
    res['reline_dropped'] = dropped
    print('re-lined marks dropped (ink outside every new band): %s' % dropped)
    newp = all_pairs(Anew, Bnew, new_boxes)
    res['agreement_recut'] = summarise(newp, 're-cut strips (re-lined)')
    res['agreement_recut_pages'] = {p: summarise([pr for pr in newp if pr[0]['page'] == p], 'page ' + p)
                                    for p in NAMES}
    res['agreement_recut_two_bad'] = summarise([pr for pr in newp if pr[0]['page'] in BAD], 'the two re-cut pages')
    res['agreement_baseline_two_bad'] = summarise([pr for pr in base if pr[0]['page'] in BAD], 'same two, old cut')

    json.dump(res, open(g.json, 'w'), indent=1)

    if g.write_boxes:
        with open(g.write_boxes, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['page', 'line', 'ytop', 'ybot', 'x0', 'x1'])
            for b in new_boxes:
                w.writerow([b['page'], b['line'], b['ytop'], b['ybot'], b['x0'], b['x1']])
        print('\nwrote %s' % g.write_boxes)
    return 0


if __name__ == '__main__':
    sys.exit(main())
