#!/usr/bin/env python3
"""Benchmark for the background-estimate choice (full median vs block median).

Writes out/tools-bench.json. Numbers quoted in TOOLS.md come from this file.
"""
import json, os, time
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter, zoom, label as ndlabel, find_objects, binary_closing

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')
OUT = os.path.join(HERE, 'out', 'tools-bench.json')


def otsu(v):
    h, e = np.histogram(v, bins=256)
    t = h.sum()
    if t == 0:
        return 0.0
    c = (e[:-1] + e[1:]) / 2
    w0 = np.cumsum(h); w1 = t - w0
    m0 = np.cumsum(h * c); m1 = (h * c).sum() - m0
    v_ = (w0 > 0) & (w1 > 0)
    var = np.zeros_like(c)
    var[v_] = (m1[v_] / w1[v_] - m0[v_] / w0[v_]) ** 2 * w0[v_] * w1[v_]
    return float(c[int(np.argmax(var))])


def mask(a, mode):
    ab = gaussian_filter(a, 1.2)
    if mode == 'median31':
        bg = median_filter(ab, size=31)
    else:
        bg = zoom(median_filter(ab[::4, ::4], size=9), 4)[:ab.shape[0], :ab.shape[1]]
    diff = bg - ab
    pos = diff[diff > 2]
    thr = otsu(pos) if pos.size else 10.0
    m = binary_closing(diff > max(thr, 8.0), np.ones((2, 2)))
    lab, _ = ndlabel(m)
    n = sum(1 for s in find_objects(lab) if s is not None and int((lab[s] == 1).sum()) >= 0)
    comps = [s for s in find_objects(lab) if s is not None]
    big = sum(1 for s in comps if (s[1].stop - s[1].start) * (s[0].stop - s[0].start) >= 25)
    return thr, big, float(m.mean())


def main():
    img = os.path.join(CACHE, 'f2r.jpg')
    if not os.path.exists(img):
        raise SystemExit('cache/f2r.jpg missing: run pipeline.py run first')
    gray = np.asarray(Image.open(img).convert('L'), dtype=np.float32)
    H, W = gray.shape
    a = gray[int(0.655 * H):int(0.82 * H), int(0.15 * W):int(0.56 * W)]
    res = {'region_px': list(a.shape), 'variants': {}}
    for mode in ('median31', 'block'):
        t0 = time.time()
        thr, comps, cov = mask(a, mode)
        res['variants'][mode] = {'seconds': round(time.time() - t0, 2), 'threshold': round(thr, 1),
                                 'marks_components': comps, 'mark_coverage': round(cov, 4)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, 'w'), indent=2, sort_keys=True)
    print(json.dumps(res, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
