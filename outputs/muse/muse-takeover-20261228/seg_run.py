#!/usr/bin/env python3
"""Step C: seg-proj method (Sauvola win=51 k=0.2, vertical ink projection,
cut columns ink ratio <= tau) inside boxes.csv bands on Yale full/full pages.
tau=0.22 primary (locked in LOCK.md before calculation); 0.10/0.25 sensitivity.
No connected components, no post-merge, no filtering."""
import csv, json, hashlib
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
TAUS = [0.10, 0.22, 0.25]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def ink_binary(gray, win=51, k=0.2):
    img = gray.astype(np.float64)
    mean = cv2.blur(img, (win, win))
    sqmean = cv2.blur(img * img, (win, win))
    std = np.sqrt(np.maximum(sqmean - mean * mean, 0.0))
    thresh = mean * (1.0 + k * (std / 128.0 - 1.0))
    return np.where(img < thresh, 255, 0).astype(np.uint8)

def pieces(binary, x0, x1, yt, yb, tau):
    strip = binary[yt:yb, x0:x1]
    h = yb - yt
    col = (strip > 0).sum(axis=0)
    keep = col > tau * h
    segs, start = [], None
    for i, v in enumerate(keep):
        if v and start is None: start = i
        elif not v and start is not None:
            segs.append((x0 + start, x0 + i)); start = None
    if start is not None: segs.append((x0 + start, x0 + len(keep)))
    ink_cols = int(keep.sum())
    return segs, ink_cols

def main():
    rows = list(csv.DictReader(open(HERE / 'boxes.csv')))
    pages = sorted({r['page'] for r in rows})
    binaries, shapes = {}, {}
    for p in pages:
        gray = cv2.imread(str(HERE / 'img' / f'{p}.jpg'), cv2.IMREAD_GRAYSCALE)
        shapes[p] = gray.shape  # h,w
        binaries[p] = ink_binary(gray)
    out_rows, summary = [], {}
    for tau in TAUS:
        per_line = {}
        for r in rows:
            p, ln = r['page'], int(r['line'])
            x0, x1, yt, yb = int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot'])
            segs, ink_cols = pieces(binaries[p], x0, x1, yt, yb, tau)
            per_line[f'{p}_L{ln}'] = {'pieces': len(segs), 'ink_cols': ink_cols,
                                      'band_w': x1 - x0, 'ink_frac': round(ink_cols / (x1 - x0), 4)}
            if tau == 0.22:
                for idx, (a, b) in enumerate(segs):
                    out_rows.append({'page': p, 'line': ln, 'idx': idx, 'x0': a, 'x1': b, 'width': b - a})
        summary[str(tau)] = {'per_line': per_line,
                             'total_pieces': sum(v['pieces'] for v in per_line.values())}
    with open(HERE / 'pieces-tau022.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['page', 'line', 'idx', 'x0', 'x1', 'width'])
        w.writeheader(); w.writerows(out_rows)
    widths = sorted(r['width'] for r in out_rows)
    result = {'method': 'Sauvola win=51 k=0.2; vertical projection; cut ink ratio <= tau; no merge/filter',
              'boxes_sha256': sha(HERE / 'boxes.csv'),
              'image_sha256': {p: sha(HERE / 'img' / f'{p}.jpg') for p in pages},
              'summary': summary,
              'tau022_widths': {'n': len(widths), 'min': widths[0], 'median': widths[len(widths)//2],
                                'p90': widths[int(len(widths)*0.9)], 'max': widths[-1]}}
    (HERE / 'seg-results.json').write_text(json.dumps(result, indent=1))
    for tau in TAUS:
        s = summary[str(tau)]
        print(f"tau={tau} total_pieces={s['total_pieces']}")
        print('  ' + ' '.join(f"{k}:{v['pieces']}" for k, v in s['per_line'].items()))
    print('widths tau0.22', result['tau022_widths'])
    print('pieces-tau022.csv sha256', sha(HERE / 'pieces-tau022.csv'))

if __name__ == '__main__':
    main()
