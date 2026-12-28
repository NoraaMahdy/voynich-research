import csv, json, hashlib, collections, pathlib
base = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(base/'inputs/pairs-final-0711.csv', newline='')))
for r in rows:
    r['a_idx'] = int(r['a_idx']); r['agree'] = int(r['agree'])
named = [r for r in rows if r['a_label'] != 'NC' and r['b_label'] != 'NC']
gate = {'pairs': len(rows), 'named': len(named),
        'agree': sum(r['agree'] for r in named),
        'disagree': sum(1 - r['agree'] for r in named)}
assert gate == {'pairs': 662, 'named': 304, 'agree': 115, 'disagree': 189}, gate

# Step 1: b_label distribution where a_label=2 among named pairs
s1rows = [r for r in named if r['a_label'] == '2']
dist = collections.Counter(r['b_label'] for r in s1rows)
top_label, top_count = sorted(dist.items(), key=lambda kv: (-kv[1], kv[0]))[0]
top_share = top_count / len(s1rows)
step1 = {'n': len(s1rows), 'b_label_distribution': dict(sorted(dist.items())),
         'top_label': top_label, 'top_count': top_count, 'top_share': round(top_share, 4),
         'verdict': 'SINGLE_CONFUSION_TARGET' if top_share >= 0.50 else 'DIFFUSE_CONFUSION'}

# Step 2: NC asymmetry direction per page, all pairs
pages = sorted({r['page'] for r in rows})
per_page = {}
a_higher = 0
for p in pages:
    pr = [r for r in rows if r['page'] == p]
    a_nc = sum(1 for r in pr if r['a_label'] == 'NC' and r['b_label'] != 'NC')
    b_nc = sum(1 for r in pr if r['a_label'] != 'NC' and r['b_label'] == 'NC')
    per_page[p] = {'pairs': len(pr), 'a_nc_b_named': a_nc, 'a_named_b_nc': b_nc,
                   'a_higher': a_nc > b_nc}
    a_higher += a_nc > b_nc
step2 = {'per_page': per_page, 'a_higher_pages': a_higher, 'pages': len(pages),
         'verdict': 'READER_A_NC_GLOBAL' if a_higher == len(pages) else 'NC_PAGE_SPECIFIC'}

# Step 3: a_label=NC rate by position, all pairs
lo = [r for r in rows if r['a_idx'] <= 24]
hi = [r for r in rows if r['a_idx'] > 24]
lo_rate = sum(1 for r in lo if r['a_label'] == 'NC') / len(lo)
hi_rate = sum(1 for r in hi if r['a_label'] == 'NC') / len(hi)
diff = abs(lo_rate - hi_rate)
step3 = {'le24': {'n': len(lo), 'a_nc': sum(1 for r in lo if r['a_label'] == 'NC'),
                  'rate': round(lo_rate, 4)},
         'gt24': {'n': len(hi), 'a_nc': sum(1 for r in hi if r['a_label'] == 'NC'),
                  'rate': round(hi_rate, 4)},
         'abs_diff': round(diff, 4),
         'verdict': 'NC_POSITION_LINKED' if diff > 0.15 else 'NC_NOT_POSITION_LINKED'}

out = {'gate': gate, 'step1': step1, 'step2': step2, 'step3': step3,
       'verdict': ' + '.join([step1['verdict'], step2['verdict'], step3['verdict']])}
text = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
(base/'confusion-0841.json').write_text(text)
(base/'confusion-output-0841.txt').write_text(text)
print(text)
print('sha256', hashlib.sha256(text.encode()).hexdigest())
