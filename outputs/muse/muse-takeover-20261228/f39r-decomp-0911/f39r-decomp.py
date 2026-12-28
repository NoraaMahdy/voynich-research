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

def rate(rs):
    return {'n': len(rs), 'agree': sum(r['agree'] for r in rs),
            'rate': round(sum(r['agree'] for r in rs) / len(rs), 4) if rs else None}

# Step 1: per-page agreement rate on named pairs
pages = sorted({r['page'] for r in named})
per_page = {p: rate([r for r in named if r['page'] == p]) for p in pages}
ranked = sorted(per_page.items(), key=lambda kv: kv[1]['rate'])
lowest, second = ranked[0], ranked[1]
gap = round(second[1]['rate'] - lowest[1]['rate'], 4)
step1 = {'per_page': per_page,
         'ranking_low_to_high': [p for p, _ in ranked],
         'lowest_page': lowest[0], 'second_lowest_page': second[0],
         'gap_lowest_to_second': gap,
         'verdict': 'F39R_OUTLIER_PAGE' if (lowest[0] == 'f39r' and gap > 0.10) else 'PAGE_GRADIENT'}

# Step 2: f39r vs other pages pooled, excluding any pair touching label 2
no2 = [r for r in named if r['a_label'] != '2' and r['b_label'] != '2']
f39 = rate([r for r in no2 if r['page'] == 'f39r'])
other = rate([r for r in no2 if r['page'] != 'f39r'])
diff = round(abs(f39['rate'] - other['rate']), 4)
step2 = {'f39r_no_label2': f39, 'other_pages_no_label2': other,
         'abs_diff': diff,
         'verdict': 'PAGE_EFFECT_BEYOND_LABEL2' if diff > 0.15 else 'LABEL2_DRIVEN'}

# Step 3: distribution of named disagreements inside f39r over unordered label pairs
dis = [r for r in named if r['page'] == 'f39r' and r['agree'] == 0]
dist = collections.Counter(tuple(sorted((r['a_label'], r['b_label']))) for r in dis)
top_pair, top_count = dist.most_common(1)[0]
share = round(top_count / len(dis), 4)
step3 = {'f39r_named_disagreements': len(dis),
         'distinct_unordered_pairs': len(dist),
         'top_pair': list(top_pair), 'top_count': top_count, 'top_share': share,
         'distribution': {'/'.join(k): v for k, v in sorted(dist.items(), key=lambda kv: (-kv[1], kv[0]))},
         'verdict': 'SINGLE_PAIR_DOMINANT' if share >= 0.25 else 'BROAD_DISAGREEMENT'}

out = {'gate': gate, 'step1': step1, 'step2': step2, 'step3': step3,
       'verdict': ' + '.join([step1['verdict'], step2['verdict'], step3['verdict']])}
text = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
(base/'f39r-decomp-0911.json').write_text(text)
(base/'f39r-decomp-output-0911.txt').write_text(text)
print(text)
print('sha256', hashlib.sha256(text.encode()).hexdigest())
