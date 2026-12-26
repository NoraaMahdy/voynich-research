"""seg2.py - line + unit segmentation from ink only (no transcription, no EVA).

Region -> ink mask -> components -> line bands -> per-line column necks -> units.
A unit keeps only the components that mostly fall inside its column span, so a
crop never carries a neighbour's ink.

Usage:
  python3 seg2.py IMAGE OUTDIR X0 Y0 X1 Y1 --name TAG [--neck .16] [--thin .38] [--minink 40] [--lineh N]
Fractions are relative to the full image.
"""
import sys, os, csv, json
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import median_filter, gaussian_filter, label as ndlabel, find_objects, binary_closing
from scipy.signal import find_peaks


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
    return float(centers[np.argmax(var)])


def ink_mask(a):
    ab = gaussian_filter(a, 1.2)
    bg = median_filter(ab, size=31)
    diff = bg - ab
    pos = diff[diff > 2]
    thr = otsu(pos) if pos.size else 10.0
    m = diff > max(thr, 8.0)
    return binary_closing(m, np.ones((2, 2))), thr


def main():
    path, outdir = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[3:7]]

    def opt(name, default):
        return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default

    tag = sys.argv[sys.argv.index('--name') + 1] if '--name' in sys.argv else os.path.basename(path).split('.')[0]
    NECK, THIN, MININK = opt('--neck', 0.16), opt('--thin', 0.38), opt('--minink', 40.0)

    os.makedirs(os.path.join(outdir, 'units'), exist_ok=True)
    af = np.asarray(Image.open(path).convert('L'), dtype=np.float32)
    H, W = af.shape
    X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
    a = af[Y0:Y1, X0:X1]

    m, thr = ink_mask(a)
    if '--thr' in sys.argv:
        thr = float(sys.argv[sys.argv.index('--thr') + 1])
        from scipy.ndimage import gaussian_filter as _gf, median_filter as _mf, binary_closing as _bc
        ab = _gf(a, 1.2); bg = _mf(ab, size=31)
        m = _bc((bg - ab) > thr, np.ones((2, 2)))
    lab, n = ndlabel(m)
    sl = find_objects(lab)
    comps = []
    for i, s in enumerate(sl, start=1):
        if s is None:
            continue
        area = int((lab[s] == i).sum())
        if area < 25:
            continue
        comps.append({'id': i, 'x0': s[1].start, 'x1': s[1].stop, 'y0': s[0].start, 'y1': s[0].stop, 'area': area})
    if not comps:
        print(json.dumps({'units': 0, 'note': 'no comps'})); return

    hh = [c['y1'] - c['y0'] for c in comps if (c['x1'] - c['x0']) * (c['y1'] - c['y0']) >= 300]
    medh0 = float(np.median(hh)) if hh else float(np.median([c['y1'] - c['y0'] for c in comps]))
    if '--lineh' in sys.argv:
        medh0 = float(sys.argv[sys.argv.index('--lineh') + 1])

    # line bands: peaks of smoothed row-ink profile
    rowink = np.zeros(a.shape[0])
    for c in comps:
        rowink[c['y0']:c['y1']] += 1
    k = max(3, int(0.25 * medh0)) | 1
    sm = np.convolve(rowink, np.ones(k) / k, mode='same')
    pk, _ = find_peaks(sm, distance=max(3, int(0.55 * medh0)), prominence=0.15 * sm.max())
    if pk.size == 0:
        print(json.dumps({'units': 0, 'note': 'no lines'})); return
    lines = []
    for i, p in enumerate(pk):
        top = 0 if i == 0 else int((pk[i - 1] + p) / 2)
        bot = len(rowink) if i == len(pk) - 1 else int((p + pk[i + 1]) / 2)
        lines.append((top, bot))

    units = []
    for li, (ly0, ly1) in enumerate(lines):
        band = m[ly0:ly1].copy()
        lc = [c for c in comps if ly0 <= (c['y0'] + c['y1']) / 2 < ly1]
        if not lc:
            continue
        h = ly1 - ly0
        prof = np.zeros(a.shape[1])
        for c in lc:
            prof[c['x0']:c['x1']] += 1
        ink_cols = prof > 0
        if not ink_cols.any():
            continue
        med_prof = float(np.median(prof[ink_cols]))
        ext = np.zeros(band.shape[1])
        for x in range(band.shape[1]):
            idx = np.nonzero(band[:, x])[0]
            if idx.size:
                ext[x] = idx[-1] - idx[0] + 1
        cut = ink_cols & ((prof < NECK * med_prof) | (ext < THIN * h))
        band[:, cut] = False                      # sever the neck columns
        blab, bn = ndlabel(band)
        for i, s2 in enumerate(find_objects(blab), start=1):
            if s2 is None:
                continue
            sub = (blab[s2] == i)
            area = int(sub.sum())
            if area < MININK:
                continue
            by0, by1 = s2[0].start + ly0, s2[0].stop + ly0
            bx0, bx1 = s2[1].start, s2[1].stop
            units.append({'line': li, 'x0': bx0, 'x1': bx1, 'y0': by0, 'y1': by1,
                          'ink': area, 'i': i, 'ly0': ly0, 'band': band, 'blab': blab})
    data = []
    for kk, u in enumerate(units):
        pad = 0
        ly0 = u['ly0']
        bx0 = max(0, u['x0'] - pad); bx1 = min(a.shape[1], u['x1'] + pad)
        by0 = max(0, u['y0'] - pad); by1 = min(a.shape[0], u['y1'] + pad)
        ys0 = by0 - ly0; ys1 = by1 - ly0
        mask = (u['blab'][ys0:ys1, bx0:bx1] == u['i'])
        crop = a[by0:by1, bx0:bx1]
        out = np.where(mask, crop, 255).astype(np.uint8)
        fn = f"{tag}_L{u['line']:02d}_U{kk:05d}.png"
        Image.fromarray(out).save(os.path.join(outdir, 'units', fn))
        data.append({'page': tag, 'line': u['line'], 'idx': kk, 'file': fn,
                     'abs_x0': X0 + bx0, 'abs_y0': Y0 + by0, 'abs_x1': X0 + bx1, 'abs_y1': Y0 + by1,
                     'w': bx1 - bx0, 'h': by1 - by0, 'ink': u['ink'], 'ncomp': 1})
    if not data:
        print(json.dumps({'units': 0})); return
    with open(os.path.join(outdir, 'units.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    vis = Image.fromarray(a.astype(np.uint8)).convert('RGB')
    d = ImageDraw.Draw(vis)
    for u in units:
        d.rectangle([u['x0'], u['y0'], u['x1'], u['y1']], outline=(255, 0, 0))
    vis.save(os.path.join(outdir, 'overlay.png'))

    per_line = {}
    for u in units:
        per_line[u['line']] = per_line.get(u['line'], 0) + 1
    print(json.dumps({'page': tag, 'region': [X0, Y0, X1, Y1], 'thr': round(thr, 1),
                      'lines': len(lines), 'units': len(units), 'per_line': per_line,
                      'medh': medh0, 'ncomp': len(comps)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
