# -*- coding: utf-8 -*-
"""4.4 — plate geometry + body angles + cell-offset search. stdlib + numpy + PIL only.
Method (fixed before the run, see PROTOCOL-GEOMETRY.md):
 1. ink mask = pixels darker than a fixed threshold
 2. centre = centroid of ink inside the central half, refined by minimising the variance
    of the outer-boundary radius over a +/-25 px grid
 3. ring radii = peaks of the radial ink profile
 4. body angles = peaks of the angular ink profile inside each ring band
 5. cell offset = the 1-degree offset that minimises bodies sitting on a cell boundary
"""
import sys, json, math
import numpy as np
from PIL import Image

THRESH = 150          # ink = grey level below this
NBAND = 3             # three rings
CELLS_PER_RING = 10   # 30 cells / 3 rings
BOUNDARY_TOL = 0.5    # degrees

def load(path):
    im = Image.open(path).convert('L')
    a = np.asarray(im, dtype=np.uint8)
    return a

def ink_mask(a):
    return (a < THRESH)

def centre_estimate(mask):
    ys, xs = np.nonzero(mask)
    h, w = mask.shape
    # keep the central 60% box to avoid page edges
    kx = (xs > 0.2 * w) & (xs < 0.8 * w) & (ys > 0.2 * h) & (ys < 0.8 * h)
    return xs[kx].mean(), ys[kx].mean()

def radial_profile(mask, cx, cy, rmax):
    ys, xs = np.nonzero(mask)
    r = np.hypot(xs - cx, ys - cy).astype(int)
    prof = np.bincount(r, minlength=rmax + 1)[:rmax + 1].astype(float)
    rr = np.arange(rmax + 1)
    area = np.maximum(2 * math.pi * np.maximum(rr, 1), 1)
    return prof / area

def smooth(x, k=5):
    ker = np.ones(k) / k
    return np.convolve(x, ker, mode='same')

def spike_score(prof, w=8):
    """narrow line responses: value above the local baseline"""
    base = (np.roll(prof, w) + np.roll(prof, -w)) / 2.0
    return prof - base

def find_rings(prof, lo, hi, sep=40):
    sc = spike_score(smooth(prof, 3), w=8)
    sc[:lo] = -1e9; sc[hi:] = -1e9
    idx = [i for i in range(lo, hi) if sc[i] > 0]
    idx.sort(key=lambda i: -sc[i])
    chosen = []
    for i in idx:
        if all(abs(i - c) >= sep for c in chosen):
            chosen.append(i)
        if len(chosen) == NBAND:
            break
    return sorted(chosen)

def refine_centre(mask, cx0, cy0, rmax, span=40, step=4):
    best = (-1e9, cx0, cy0)
    h, w = mask.shape
    for dx in range(-span, span + 1, step):
        for dy in range(-span, span + 1, step):
            cx, cy = cx0 + dx, cy0 + dy
            if not (10 < cx < w - 10 and 10 < cy < h - 10):
                continue
            prof = radial_profile(mask, cx, cy, rmax)
            sc = spike_score(smooth(prof, 3), w=8)
            lo, hi = int(0.45 * rmax), int(0.95 * rmax)
            v = float(sc[lo:hi].max())
            if v > best[0]:
                best = (v, cx, cy)
    return best[1], best[2]

def angular_profile(mask, cx, cy, r0, r1, nbins=720):
    ys, xs = np.nonzero(mask)
    r = np.hypot(xs - cx, ys - cy)
    sel = (r >= r0) & (r <= r1)
    ang = (np.degrees(np.arctan2(xs[sel] - cx, -(ys[sel] - cy)))) % 360.0
    h, _ = np.histogram(ang, bins=nbins, range=(0, 360))
    return h.astype(float), nbins

def peaks(hist, nbins, min_sep_deg=12.0, rel=0.35):
    h = smooth(hist, 9)
    sep = int(min_sep_deg / (360.0 / nbins))
    thr = rel * h.max() if h.max() > 0 else 1
    cand = [i for i in range(1, nbins - 1) if h[i] >= h[i-1] and h[i] >= h[i+1] and h[i] >= thr]
    cand.sort(key=lambda i: -h[i])
    chosen = []
    for i in cand:
        if all(min(abs(i - c), nbins - abs(i - c)) > sep for c in chosen):
            chosen.append(i)
    return sorted(chosen), h

def quality(angles, cells=CELLS_PER_RING):
    a = np.asarray(angles, dtype=float)
    offs = np.arange(360).reshape(-1, 1)
    width = 360.0 / cells
    rel = (a.reshape(1, -1) - offs) % 360.0
    idx = (rel // width).astype(int)
    onb = (np.minimum(rel % width, width - (rel % width)) <= BOUNDARY_TOL).sum(axis=1)
    ideal = np.zeros(360, dtype=int); crowded = np.zeros(360, dtype=int)
    for o in range(360):
        c = np.bincount(idx[o], minlength=cells)
        ideal[o] = int((c == 1).sum()); crowded[o] = int((c > 1).sum())
    return ideal, crowded, onb

def grid_test(angles, reps=999, seed=20261222):
    a = np.asarray(angles, dtype=float)
    n = len(a)
    if n == 0:
        return None
    ideal, crowded, onb = quality(a)
    score = -onb * 100 + ideal * 2 - crowded
    bo = int(np.argmax(score))
    obs = dict(offset=bo, ideal=int(ideal[bo]), crowded=int(crowded[bo]), on_boundary=int(onb[bo]),
               score=int(score[bo]), score_median=float(np.median(score)))
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(reps):
        r = rng.uniform(0, 360, n)
        i2, c2, b2 = quality(r)
        s2 = -b2 * 100 + i2 * 2 - c2
        null.append(int(s2.max()))
    null = np.array(null)
    obs['null_median'] = float(np.median(null))
    obs['null_q95'] = float(np.quantile(null, 0.95))
    obs['p_better'] = float((null >= obs['score']).mean())
    return obs

def offset_search(angles, cells=CELLS_PER_RING):
    width = 360.0 / cells
    best = None
    rows = []
    for off in range(0, 360, 1):
        idx = [int(((a - off) % 360) // width) for a in angles]
        onb = sum(1 for a in angles if min((a - off) % width, width - (a - off) % width) <= BOUNDARY_TOL)
        counts = np.bincount(idx, minlength=cells)
        occupied = int((counts > 0).sum())
        over = int((counts > 1).sum())
        key = (onb, -occupied, over)
        rows.append(dict(offset=off, on_boundary=onb, occupied=occupied, crowded=over,
                         empty=cells - occupied))
        if best is None or key < best[0]:
            best = (key, dict(offset=off, on_boundary=onb, occupied=occupied,
                              crowded=over, empty=cells - occupied, counts=counts.tolist()))
    return best[1], rows

def analyse(path, name):
    a = load(path)
    m = ink_mask(a)
    h, w = m.shape
    cx, cy = centre_estimate(m)
    rmax = int(min(cx, cy, w - cx, h - cy)) - 2
    cx, cy = refine_centre(m, cx, cy, rmax)
    rmax = int(min(cx, cy, w - cx, h - cy)) - 2
    prof = radial_profile(m, cx, cy, rmax)
    rings = find_rings(prof, int(0.35 * rmax), int(0.97 * rmax))
    out = dict(page=name, shape=[w, h], centre=[round(float(cx), 1), round(float(cy), 1)],
               rmax=rmax, ring_radii=rings, bands=[])
    if len(rings) >= 2:
        edges = [rings[0] - (rings[1] - rings[0]) / 2] + \
                [(rings[i] + rings[i+1]) / 2 for i in range(len(rings) - 1)] + \
                [rings[-1] + (rings[-1] - rings[-2]) / 2]
        for bi in range(len(rings)):
            r0, r1 = edges[bi], edges[bi+1]
            hist, nb = angular_profile(m, cx, cy, r0, r1)
            pk, _ = peaks(hist, nb)
            angles = [round(i * 360.0 / nb, 2) for i in pk]
            best, rows = offset_search(angles)
            gt = grid_test(angles)
            out['bands'].append(dict(band=bi + 1, r0=round(r0, 1), r1=round(r1, 1),
                                     n_bodies=len(angles), angles=angles, best=best, grid=gt))
    return out

if __name__ == '__main__':
    base = sys.argv[1]
    pages = [('f73r', 'f73r.jpg'), ('f73v', 'f73v.jpg'), ('f72v2', 'f72v2.jpg'),
             ('f72v1', 'f72v1.jpg')]
    res = [analyse(f'{base}/{f}', n) for n, f in pages]
    print(json.dumps(res, ensure_ascii=False, indent=1))
