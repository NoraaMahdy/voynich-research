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

# Step 1: b_label distribution where a_label=2 on f39r, named pairs
s1rows = [r for r in named if r['a_label'] == '2' and r['page'] == 'f39r']
assert len(s1rows) == 13, len(s1rows)
dist = collections.Counter(r['b_label'] for r in s1rows)
share9 = dist.get('9', 0) / len(s1rows)
step1 = {'n': len(s1rows), 'b_label_distribution': dict(sorted(dist.items())),
         'b_label_9_count': dist.get('9', 0), 'b_label_9_share': round(share9, 4),
         'verdict': 'F39R_SINGLE_TARGET' if share9 >= 0.50 else 'F39R_DIFFUSE'}

# Step 2: reciprocal pair counts, named pairs
forward = sum(1 for r in named if r['a_label'] == '2' and r['b_label'] == '9')
reverse = sum(1 for r in named if r['a_label'] == '9' and r['b_label'] == '2')
assert forward == 8, forward
step2 = {'a2_b9': forward, 'a9_b2': reverse,
         'verdict': 'PAIR_COUNT_SYMMETRIC' if reverse >= 4 else 'PAIR_COUNT_DIRECTIONAL'}

# Step 3: agreement rate on named pairs, f39r vs other three pages pooled
f39 = [r for r in named if r['page'] == 'f39r']
other = [r for r in named if r['page'] != 'f39r']
f39_rate = sum(r['agree'] for r in f39) / len(f39)
other_rate = sum(r['agree'] for r in other) / len(other)
diff = abs(f39_rate - other_rate)
step3 = {'f39r': {'n': len(f39), 'agree': sum(r['agree'] for r in f39),
                  'rate': round(f39_rate, 4)},
         'other_pages': {'n': len(other), 'agree': sum(r['agree'] for r in other),
                         'rate': round(other_rate, 4)},
         'abs_diff': round(diff, 4),
         'verdict': 'F39R_PAGE_EFFECT' if diff > 0.15 else 'LABEL2_SPECIFIC'}

out = {'gate': gate, 'step1': step1, 'step2': step2, 'step3': step3,
       'verdict': ' + '.join([step1['verdict'], step2['verdict'], step3['verdict']])}
text = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
(base/'f39r-0900.json').write_text(text)
(base/'f39r-output-0900.txt').write_text(text)
print(text)
print('sha256', hashlib.sha256(text.encode()).hexdigest())
