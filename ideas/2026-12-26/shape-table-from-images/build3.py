"""build3.py - vectorised version of the shape distance used in shape_lib.dist().

d = ( hamming/256 + 0.6*|log aspect ratio| + 0.5*|fill diff| + 0.5*|sym_v diff|
      + 0.3*|cy diff| + 0.25*|holes diff| ) / 3.15
Average-link clustering (scipy), threshold on d.

Usage: python3 build3.py OUTDIR units1.csv [...] --thr 0.26 --tag NAME [--min 3]
"""
import sys, os, csv, json
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
import shape_lib as S

outdir = sys.argv[1]
csvs = [a for a in sys.argv[2:] if a.endswith('.csv')]
def opt(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
THR = opt('--thr', 0.26)
MIN = int(opt('--min', 3))
TAG = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else 'run'
os.makedirs(outdir, exist_ok=True)

rows = []
for c in csvs:
    base = os.path.dirname(c)
    for r in csv.DictReader(open(c)):
        r['path'] = os.path.join(base, 'units', r['file'])
        rows.append(r)

MINH = opt('--minh', 0.0); MINW = opt('--minw', 0.0); MININK = opt('--minink', 0.0)
feats, keep = [], []
for r in rows:
    if int(r['h']) < MINH or int(r['w']) < MINW or int(r['ink']) < MININK:
        continue
    f = S.features(r['path'])
    if f is None:
        continue
    feats.append(f); keep.append(r)
n = len(keep)
G = np.array([f['g'].flatten() for f in feats], dtype=np.float32)
asp = np.log(np.clip([f['aspect'] for f in feats], 0.05, 20))
fill = np.array([f['fill'] for f in feats])
sv = np.array([f['sym_v'] for f in feats])
cy = np.array([f['cy'] for f in feats])
hl = np.array([f['holes'] for f in feats], dtype=np.float32)
print('units', n)

D = np.zeros((n, n), dtype=np.float32)
step = 256
for i in range(0, n, step):
    j = slice(0, n)
    ham = (G[i:i+step, None, :] != G[None, j, :]).mean(axis=2)
    d = ham
    d += 0.6 * np.minimum(1.0, np.abs(asp[i:i+step, None] - asp[None, j]))
    d += 0.5 * np.minimum(1.0, np.abs(fill[i:i+step, None] - fill[None, j]))
    d += 0.5 * np.minimum(1.0, np.abs(sv[i:i+step, None] - sv[None, j]))
    d += 0.3 * np.minimum(1.0, np.abs(cy[i:i+step, None] - cy[None, j]))
    d += 0.25 * np.minimum(3.0, np.abs(hl[i:i+step, None] - hl[None, j]))
    D[i:i+step, :] = d / 3.15
D = (D + D.T) / 2
np.fill_diagonal(D, 0.0)
from scipy.spatial.distance import squareform
Z = linkage(squareform(D, checks=False), method='average')
labels = fcluster(Z, t=THR, criterion='distance')
clusters = {}
for i, l in enumerate(labels):
    clusters.setdefault(int(l), []).append(i)
order = sorted(clusters.items(), key=lambda kv: -len(kv[1]))

out = []
for i, r in enumerate(keep):
    r2 = dict(r); r2['cluster'] = int(labels[i]); out.append(r2)
with open(os.path.join(outdir, f'clusters-{TAG}.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

pages = sorted({r['page'] for r in out})
summary = {
    'tag': TAG, 'threshold': THR, 'units': n, 'clusters': len(order),
    'clusters_ge_min': sum(1 for _, m in order if len(m) >= MIN),
    'pages': pages,
    'per_page_units': {p: sum(1 for r in out if r['page'] == p) for p in pages},
    'per_page_clusters': {p: len({r['cluster'] for r in out if r['page'] == p}) for p in pages},
    'top': [{'cluster': c, 'n': len(m),
             'pages': sorted({keep[i]['page'] for i in m}),
             'page_counts': {p: sum(1 for i in m if keep[i]['page'] == p) for p in pages}}
            for c, m in order[:40]],
}
json.dump(summary, open(os.path.join(outdir, f'summary-{TAG}.json'), 'w'), ensure_ascii=False, indent=1)

sheetrows, k = [], 0
for c, mem in order:
    if len(mem) < MIN:
        continue
    med = S.medoid(mem, feats)
    order2 = [med] + [i for i in mem if i != med]
    sheetrows.append([(keep[i]['path'], f"c{c}") for i in order2[:12]])
    if len(sheetrows) == 6:
        k += 1
        S.sheet(sheetrows, os.path.join(outdir, f'sheet-{TAG}-{k}.png'),
                f'{TAG} thr={THR} — one row per shape (medoid first)', cols=12, cell=80)
        sheetrows = []
if sheetrows:
    k += 1
    S.sheet(sheetrows, os.path.join(outdir, f'sheet-{TAG}-{k}.png'),
            f'{TAG} thr={THR} — one row per shape (medoid first)', cols=12, cell=80)
print(json.dumps({k2: v for k2, v in summary.items() if k2 != 'top'}, ensure_ascii=False))
print('top:', [(t['cluster'], t['n'], len(t['pages'])) for t in summary['top'][:12]])
