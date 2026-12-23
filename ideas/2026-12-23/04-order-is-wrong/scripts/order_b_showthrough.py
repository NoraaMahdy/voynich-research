#!/usr/bin/env python3
"""Idea 4 / test (b): ink/paint transfer between facing pages, from the Yale IIIF images.

PREREG committed before this run in ideas/2026-12-23/04-order-is-wrong/README.md.
Step 1 (done first, separately): scripts/order_b_manifest.py writes results/facing-manifest.csv.
Step 2 (this script): download each page at full resolution, record bytes+sha256+size in the
manifest, then measure.

Signal: the ink response of a page = grey level with the local illumination gradient removed
(minus a box-blurred copy, divided by its local standard deviation). The facing page is
mirrored horizontally (ink offset onto a facing page lands mirrored) and the best translation
inside +/-40 px at 900 px width is taken. Statistic: max normalised cross-correlation NCC.
Null: NCC over 200 random NON-facing page pairs, seed 20261223.
Calibrated: mean NCC of the true facing pairs above the null's 97.5th percentile.

Writes results/order_b_showthrough.json
"""
import csv, hashlib, io, json, os, random, sys, urllib.request
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')
W = 900
SHIFT = 40
SEED = 20261223
NULL_PAIRS = 200

def fetch(url, path):
    if os.path.exists(path):
        data = open(path, 'rb').read()
    else:
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        open(path, 'wb').write(data)
    return data

def ink(path):
    im = Image.open(path).convert('L')
    h = int(im.height * W / im.width)
    im = im.resize((W, h), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float64)
    k = 15
    box = np.ones(k) / k
    blur = np.apply_along_axis(lambda m: np.convolve(m, box, mode='same'), 0, a)
    blur = np.apply_along_axis(lambda m: np.convolve(m, box, mode='same'), 1, blur)
    hi = blur - a                      # ink is darker than its surround
    sd = hi.std() + 1e-9
    return (hi - hi.mean()) / sd

def ncc(a, b, shift=SHIFT):
    """max normalised cross-correlation of a with b over translations within +/-shift."""
    c = fftconvolve(a, b[::-1, ::-1], mode='same')
    h, w = a.shape
    cy, cx = h // 2, w // 2
    win = c[cy - shift:cy + shift, cx - shift:cx + shift]
    return float(win.max() / (a.size * a.std() * b.std() + 1e-9))

rows = list(csv.DictReader(open(os.path.join(RES, 'facing-manifest.csv'))))
os.makedirs('/tmp/iiif', exist_ok=True)
imgs, meta = {}, {}
for r in rows:
    p = r['page']
    if p in imgs:
        continue
    path = '/tmp/iiif/%s.jpg' % p
    data = fetch(r['url'], path)
    im = Image.open(io.BytesIO(data))
    meta[p] = dict(url=r['url'], bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                   width=im.width, height=im.height)
    imgs[p] = ink(path)
print('downloaded', len(imgs), 'pages at full resolution')

# record the image facts into the manifest before any NCC is computed
for r in rows:
    m = meta[r['page']]
    r.update(bytes=m['bytes'], sha256=m['sha256'], width=m['width'], height=m['height'], url=m['url'])
with open(os.path.join(RES, 'facing-manifest.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print('manifest updated with bytes/sha256/size before measuring')

def mirrored(p):
    return imgs[p][:, ::-1]

obs = []
seen_pairs = set()
for r in rows:
    a, b = r['page'], r['facing_page']
    key = tuple(sorted((a, b)))
    if key in seen_pairs:
        continue
    seen_pairs.add(key)
    v = ncc(imgs[a], mirrored(b))
    obs.append(dict(page=a, facing=b, ncc=v))
print('facing pairs:', [(o['page'], o['facing'], round(o['ncc'], 4)) for o in obs])

pages = sorted(imgs)
rng = random.Random(SEED)
null = []
facing = {tuple(sorted((r['page'], r['facing_page']))) for r in rows}
tries = 0
while len(null) < NULL_PAIRS and tries < 20000:
    tries += 1
    a, b = rng.sample(pages, 2)
    if tuple(sorted((a, b))) in facing:
        continue
    null.append(ncc(imgs[a], mirrored(b)))
null = np.array(null)
obs_arr = np.array([o['ncc'] for o in obs])
p975 = float(np.percentile(null, 97.5))

res = dict(prereg=dict(width=W, shift=SHIFT, seed=SEED, null_pairs=NULL_PAIRS),
           images=meta, facing_pairs=obs,
           null=dict(n=len(null), mean=float(null.mean()), sd=float(null.std()), p97_5=p975),
           facing_mean=float(obs_arr.mean()), facing_median=float(np.median(obs_arr)),
           calibrated=bool(obs_arr.mean() > p975))
json.dump(res, open(os.path.join(RES, 'order_b_showthrough.json'), 'w'), indent=1,
          ensure_ascii=False, sort_keys=True)
print('null mean %.4f sd %.4f p97.5 %.4f' % (null.mean(), null.std(), p975))
print('facing mean %.4f median %.4f' % (obs_arr.mean(), np.median(obs_arr)))
print('calibrated:', res['calibrated'])
