import csv, json, hashlib, collections, pathlib
base = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(base/'inputs/pairs-final-0711.csv', newline='')))
for r in rows:
    r['agree'] = int(r['agree'])
named = [r for r in rows if r['a_label'] != 'NC' and r['b_label'] != 'NC']
gate = {'pairs': len(rows), 'named': len(named),
        'agree': sum(r['agree'] for r in named),
        'disagree': sum(1 - r['agree'] for r in named)}
assert gate == {'pairs': 662, 'named': 304, 'agree': 115, 'disagree': 189}, gate

# Step 1: a_label distribution where b_label=9 among named pairs
s1rows = [r for r in named if r['b_label'] == '9']
dist = collections.Counter(r['a_label'] for r in s1rows)
share2 = dist.get('2', 0) / len(s1rows) if s1rows else 0
step1 = {'n': len(s1rows), 'a_label_distribution': dict(sorted(dist.items())),
         'a_label_2_count': dist.get('2', 0), 'a_label_2_share': round(share2, 4),
         'verdict': 'RECIPROCAL_2_9' if share2 >= 0.50 else 'ONE_SIDED_2_TO_9'}

# Step 2: NC asymmetry strength per page, all pairs
pages = sorted({r['page'] for r in rows})
per_page = {}
for p in pages:
    pr = [r for r in rows if r['page'] == p]
    a_nc = sum(1 for r in pr if r['a_label'] == 'NC' and r['b_label'] != 'NC')
    b_nc = sum(1 for r in pr if r['a_label'] != 'NC' and r['b_label'] == 'NC')
    total = a_nc + b_nc
    per_page[p] = {'a_nc_b_named': a_nc, 'a_named_b_nc': b_nc, 'total': total,
                   'a_share': round(a_nc / total, 4) if total else None}
min_share = min(v['a_share'] for v in per_page.values())
step2 = {'per_page': per_page, 'min_a_share': min_share,
         'verdict': 'NC_ASYMMETRY_UNIFORM' if min_share >= 0.60 else 'NC_ASYMMETRY_VARIABLE'}

# Step 3: page distribution of named pairs with a_label=2
s3rows = [r for r in named if r['a_label'] == '2']
pdist = collections.Counter(r['page'] for r in s3rows)
top_page, top_count = sorted(pdist.items(), key=lambda kv: (-kv[1], kv[0]))[0]
top_share = top_count / len(s3rows)
step3 = {'n': len(s3rows), 'page_distribution': dict(sorted(pdist.items())),
         'top_page': top_page, 'top_count': top_count, 'top_share': round(top_share, 4),
         'verdict': 'LABEL2_PAGE_CONCENTRATED' if top_share > 0.50 else 'LABEL2_SPREAD'}

out = {'gate': gate, 'step1': step1, 'step2': step2, 'step3': step3,
       'verdict': ' + '.join([step1['verdict'], step2['verdict'], step3['verdict']])}
text = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
(base/'reciprocal-0856.json').write_text(text)
(base/'reciprocal-output-0856.txt').write_text(text)
print(text)
print('sha256', hashlib.sha256(text.encode()).hexdigest())
