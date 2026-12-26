"""tuned.py - names for the tuned run, simple/composite ratio, neighbours."""
import csv, json, collections, os
import numpy as np
import shape_lib as S

CL = 'res_N/clusters-N.csv'
NAMES = {11: 'c', 13: 'شرطة', 12: 'علامة صغيرة', 9: 'خطاف', 19: 'دايرة', 7: '2',
         20: '8', 4: '7', 2: 'خطاف', 8: 'شرطة', 22: 'فيونكة', 15: 'شرطة قصيرة',
         27: 'شرطة قصيرة', 14: 'شرطة قصيرة', 1: 'قوس', 3: 'قوس', 17: '8', 21: 'دايرة بذيل'}
CONFIRMED = ['دايرة', '8', '2', 'c', 'فيونكة', '7']

rows = list(csv.DictReader(open(CL)))
for r in rows:
    r['name'] = NAMES.get(int(r['cluster']), 'أخرى')

# simple vs composite over ALL units (all sizes) of the tuned run
allu = []
for p in ['f2r', 'f17r', 'f66r', 'f78r', 'f100r']:
    for r in csv.DictReader(open(f'outN_{p}/units.csv')):
        r['path'] = os.path.join(f'outN_{p}/units', r['file'])
        allu.append(r)
simple = comp = 0
for r in allu:
    f = S.features(r['path'])
    if f is None:
        continue
    w, h = int(r['w']), int(r['h'])
    if f['holes'] == 0 and w < 0.6 * h and f['fill'] < 0.45:
        simple += 1
    else:
        comp += 1
ratio = {'units_all': len(allu), 'simple': simple, 'composite': comp,
         'simple_pct': round(100*simple/max(1, simple+comp), 1)}

# per page counts of the tuned run
per_page_units = {p: sum(1 for r in allu if r['page'] == p) for p in ['f2r', 'f17r', 'f66r', 'f78r', 'f100r']}
lines = {'f2r': 6, 'f17r': 5, 'f66r': 20, 'f78r': 12, 'f100r': 8}

# neighbours
by_line = collections.defaultdict(list)
for r in rows:
    by_line[(r['page'], int(r['line']))].append(r)
for k in by_line:
    by_line[k].sort(key=lambda r: int(r['abs_x0']))

prev = collections.defaultdict(collections.Counter)
nxt = collections.defaultdict(collections.Counter)
where = collections.defaultdict(collections.Counter)
for (p, ln), seq in by_line.items():
    for i, r in enumerate(seq):
        if r['name'] not in CONFIRMED:
            continue
        where[r['name']][f'{p}:L{ln}'] += 1
        if i > 0:
            prev[r['name']][seq[i-1]['name']] += 1
        if i < len(seq) - 1:
            nxt[r['name']][seq[i+1]['name']] += 1

out = {'simple_vs_composite': ratio, 'per_page_units': per_page_units, 'lines': lines,
       'units_per_line': {p: round(per_page_units[p]/lines[p], 1) for p in lines},
       'names': {}}
for nm in CONFIRMED:
    tot = sum(1 for r in rows if r['name'] == nm)
    out['names'][nm] = {'units': tot,
                        'lines': len(where[nm]),
                        'top_lines': where[nm].most_common(5),
                        'before': prev[nm].most_common(4),
                        'after': nxt[nm].most_common(4)}
json.dump(out, open('tuned-report.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
