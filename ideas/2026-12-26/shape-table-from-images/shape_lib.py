"""shape_lib.py - descriptors, clustering and contact sheets for segmented units.

No transcription and no EVA is used anywhere: the only input is the pixel crops
written by seg2.py.
"""
import os, csv, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label as ndlabel, binary_fill_holes


def crop_mask(path):
    a = np.asarray(Image.open(path).convert('L'), dtype=np.float32)
    # ink = darker than the crop's own background estimate (90th percentile)
    bg = np.percentile(a, 90)
    thr = bg - max(10.0, 0.30 * (bg - np.percentile(a, 5)))
    m = a < thr
    if m.sum() < 5:
        m = a < np.percentile(a, 25)
    return a, m


def norm_grid(m, n=20):
    """Resize binary mask to n x n keeping aspect ratio (pad with 0)."""
    ys, xs = np.nonzero(m)
    if ys.size == 0:
        return np.zeros((n, n), dtype=bool)
    sub = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = sub.shape
    s = max(h, w)
    canvas = np.zeros((s, s), dtype=bool)
    img = Image.fromarray((sub * 255).astype(np.uint8)).resize((n, n), Image.BILINEAR)
    return np.asarray(img) > 127


def features(path):
    a, m = crop_mask(path)
    ys, xs = np.nonzero(m)
    if ys.size == 0:
        return None
    h = ys.max() - ys.min() + 1
    w = xs.max() - xs.min() + 1
    g = norm_grid(m, 20)
    bits = 0
    for i, v in enumerate(g.flatten()):
        if v:
            bits |= (1 << i)
    ink = float(m.sum())
    # holes: background components fully enclosed
    filled = binary_fill_holes(m)
    holes = int(ndlabel(filled & ~m)[1])
    # symmetry
    def iou(x, y):
        u = (x | y).sum()
        return float((x & y).sum()) / u if u else 1.0
    sym_v = iou(m, m[::-1, :])
    sym_h = iou(m, m[:, ::-1])
    # ink centroid (relative)
    cy = float(ys.mean() - ys.min()) / max(1, h - 1)
    cx = float(xs.mean() - xs.min()) / max(1, w - 1)
    return {'bits': bits, 'g': g, 'nbits': g.size, 'h': h, 'w': w, 'ink': ink,
            'aspect': w / max(1, h), 'fill': ink / float(h * w), 'holes': holes,
            'sym_v': sym_v, 'sym_h': sym_h, 'cy': cy, 'cx': cx}


def dist(f1, f2):
    ham = bin(f1['bits'] ^ f2['bits']).count('1') / float(f1['nbits'])
    d = ham
    d += 0.6 * min(1.0, abs(math.log(max(0.05, f1['aspect']) / max(0.05, f2['aspect']))))
    d += 0.5 * min(1.0, abs(f1['fill'] - f2['fill']))
    d += 0.5 * min(1.0, abs(f1['sym_v'] - f2['sym_v']))
    d += 0.3 * min(1.0, abs(f1['cy'] - f2['cy']))
    if f1['holes'] != f2['holes']:
        d += 0.25 * min(3, abs(f1['holes'] - f2['holes']))
    return d / 3.15


def cluster(items, thr=0.42):
    """Average-link (UPGMA) agglomerative clustering with a distance threshold."""
    n = len(items)
    D = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(i + 1, n):
            D[i, j] = D[j, i] = dist(items[i], items[j])
    np.fill_diagonal(D, 9.0)
    members = {i: [i] for i in range(n)}
    active = list(range(n))
    while len(active) > 1:
        sub = D[np.ix_(active, active)]
        k = int(np.argmin(sub))
        a_i, b_i = divmod(k, len(active))
        a, b = active[a_i], active[b_i]
        if a == b or D[a, b] >= thr:
            break
        na, nb = len(members[a]), len(members[b])
        for c in active:
            if c in (a, b):
                continue
            D[a, c] = D[c, a] = (D[a, c] * na + D[b, c] * nb) / (na + nb)
        members[a] = members[a] + members[b]
        del members[b]
        active.remove(b)
    return [members[i] for i in active]


def medoid(members, items):
    if len(members) == 1:
        return members[0]
    best = None; bestsum = 1e9
    for i in members:
        s = sum(dist(items[i], items[j]) for j in members if j != i)
        if s < bestsum:
            bestsum = s; best = i
    return best


def sheet(rows, out_png, title, cols=12, cell=64):
    rows = [r for r in rows]
    W = cols * cell
    Hh = len(rows) * (cell + 14)
    im = Image.new('RGB', (max(W, 700), Hh + 20), 'white')
    d = ImageDraw.Draw(im)
    d.text((4, 2), title, fill='black')
    for ri, r in enumerate(rows):
        y = 20 + ri * (cell + 14)
        for ci, (path, lab) in enumerate(r):
            x = ci * cell
            try:
                c = Image.open(path).convert('L')
                c.thumbnail((cell - 4, cell - 4))
                im.paste(c.convert('RGB'), (x + 2, y + 10))
            except Exception:
                pass
            d.text((x + 2, y), lab, fill='red')
        d.line([(0, y + cell + 8), (im.size[0], y + cell + 8)], fill=(200, 200, 200))
    im.save(out_png)
    return out_png
