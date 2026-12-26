"""names.py - attach Noraa's shape names to clusters, then tabulate.

Usage: python3 names.py CLUSTERS.csv OUTDIR
"""
import sys, os, csv, json, collections

clusters_csv, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
NAMES = {
    21: 'دايرة', 14: 'دايرة بذيل', 9: '2', 11: 'c', 19: '8', 16: '8',
    20: 'فيونكة', 12: '7 (خطاف)', 26: 'عمود طويل', 28: 'شرطة', 27: 'شرطة قصيرة',
    29: 'شرطة قصيرة', 13: 'شرطة مائلة', 10: 'خطاف صغير', 25: 'خطاف صغير',
    7: 'علامة صغيرة', 15: 'علامة صغيرة', 18: 'علامة صغيرة', 22: 'علامة صغيرة',
    8: 'علامة صغيرة', 24: 'علامة صغيرة', 30: 'علامة صغيرة',
}
rows = list(csv.DictReader(open(clusters_csv)))
pages = sorted({r['page'] for r in rows})
by = collections.defaultdict(list)
for r in rows:
    by[int(r['cluster'])].append(r)

named = collections.OrderedDict()
for c, mem in sorted(by.items(), key=lambda kv: -len(kv[1])):
    nm = NAMES.get(c, 'غير مسمى')
    d = named.setdefault(nm, {'units': 0, 'clusters': [], 'pages': collections.Counter()})
    d['units'] += len(mem)
    d['clusters'].append(c)
    for r in mem:
        d['pages'][r['page']] += 1

total = len(rows)
out = []
for nm, d in sorted(named.items(), key=lambda kv: -kv[1]['units']):
    out.append({'name': nm, 'units': d['units'], 'share': round(100*d['units']/total, 1),
                'clusters': d['clusters'],
                'per_page': {p: d['pages'].get(p, 0) for p in pages}})
json.dump({'total_units': total, 'pages': pages, 'names': out},
          open(os.path.join(outdir, 'named-shapes.json'), 'w'), ensure_ascii=False, indent=1)

with open(os.path.join(outdir, 'named-shapes.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['shape', 'units', 'share%'] + pages + ['clusters'])
    for o in out:
        w.writerow([o['name'], o['units'], o['share']] + [o['per_page'][p] for p in pages] + [','.join(map(str, o['clusters']))])

# top-5 shapes per page
per_page = {}
for p in pages:
    cnt = collections.Counter()
    for r in rows:
        if r['page'] == p:
            cnt[NAMES.get(int(r['cluster']), 'غير مسمى')] += 1
    tot = sum(cnt.values())
    per_page[p] = [{'name': k, 'units': v, 'share': round(100*v/tot, 1)} for k, v in cnt.most_common(5)]
json.dump(per_page, open(os.path.join(outdir, 'top5-per-page.json'), 'w'), ensure_ascii=False, indent=1)

print(json.dumps({'total_units': total, 'names': [(o['name'], o['units'], o['share']) for o in out]}, ensure_ascii=False))
for p in pages:
    print(p, [(x['name'], x['units'], x['share']) for x in per_page[p]])
