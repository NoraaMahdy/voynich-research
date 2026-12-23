#!/usr/bin/env python3
"""Idea 4 / test (b) step 1: record the facing pairs BEFORE any measurement.

Writes results/facing-manifest.csv (page, facing_page, quire, leaf, source URL, file, bytes,
sha256, dimensions). Reads only inputs/ZL3b-n.txt and the Yale IIIF manifest.
"""
import csv, json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zlparse

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'facing-manifest.csv')
IIIF = 'https://collections.library.yale.edu/iiif/2/%s/full/full/0/default.jpg'

recs = zlparse.parse()
leaves = []
seen = set()
hdr = {}
for r in recs:
    hdr.setdefault(r['folio'], r)
for u in sorted(hdr, key=zlparse.folio_key):
    n = zlparse.folio_key(u)[0]
    if n in seen:
        continue
    seen.add(n)
    leaves.append(dict(num=n, Q=hdr[u]['quire'], F=hdr[u]['leafpos']))

# sample of facing pairs: verso of leaf i faces recto of leaf i+1 inside the same quire
PAIRS = [(1, 2), (17, 18), (25, 26), (49, 50), (75, 76), (79, 80), (103, 104), (113, 114)]
bynum = {l['num']: l for l in leaves}
mp = json.load(open(os.path.join(os.path.dirname(OUT), 'iiif_map.json'))) if os.path.exists(
    os.path.join(os.path.dirname(OUT), 'iiif_map.json')) else {}
rows = []
for a, b in PAIRS:
    la, lb = bynum[a], bynum[b]
    assert la['Q'] == lb['Q'], (a, b, la['Q'], lb['Q'])
    for page, other in ((f'{a}v', f'{b}r'), (f'{b}r', f'{a}v')):
        pid = mp.get(page, {}).get('id')
        rows.append(dict(page=page, facing_page=other, quire=la['Q'], leaf=la['F'],
                         iiif_id=pid, url=IIIF % pid if pid else '', facing_url=IIIF % mp[other]['id']))
with open(OUT, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print('wrote', OUT, len(rows), 'rows')
for r in rows[:4]:
    print(r['page'], 'faces', r['facing_page'], r['url'])
