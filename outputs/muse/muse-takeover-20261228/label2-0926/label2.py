import csv, json, collections, pathlib
base = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(base/'inputs/pairs-final-0711.csv', newline='')))
named = [r for r in rows if r['a_label'] != 'NC' and r['b_label'] != 'NC']
agree = [r for r in named if r['agree'] == '1']
dis = [r for r in named if r['agree'] != '1']
gate = {'total': len(rows), 'named': len(named), 'agree': len(agree), 'disagree': len(dis)}
assert gate == {'total': 662, 'named': 304, 'agree': 115, 'disagree': 189}, gate

# Step 1: per-label touched named pairs and agreements
labels = sorted({r['a_label'] for r in named} | {r['b_label'] for r in named})
per_label = {}
for lab in labels:
    touched = [r for r in named if r['a_label'] == lab or r['b_label'] == lab]
    ag = sum(1 for r in touched if r['agree'] == '1')
    per_label[lab] = {'touched': len(touched), 'agree': ag,
                      'rate': round(ag/len(touched), 4) if touched else None}
zero_labels = [lab for lab in labels if per_label[lab]['agree'] == 0]
step1 = 'LABEL2_NEVER_AGREES' if per_label.get('2', {}).get('agree') == 0 and zero_labels == ['2'] else 'LABEL2_NOT_UNIQUE'

# Step 2: unordered 9/c disagreements, f39r vs rest
def unordered(r):
    return tuple(sorted([r['a_label'], r['b_label']]))
pair9c = [r for r in dis if unordered(r) == ('9', 'c')]
f39 = [r for r in pair9c if r['page'] == 'f39r']
rest = [r for r in pair9c if r['page'] != 'f39r']
by_page = dict(sorted(collections.Counter(r['page'] for r in pair9c).items()))
share_f39 = round(len(f39)/len(pair9c), 4) if pair9c else None
step2 = 'PAIR_9C_F39R_CONCENTRATED' if share_f39 is not None and share_f39 >= 0.60 else 'PAIR_9C_GENERAL'

# Step 3: largest unordered disagreement pair in f5v
f5v_dis = [r for r in dis if r['page'] == 'f5v']
cnt = collections.Counter(unordered(r) for r in f5v_dis)
top_pair, top_n = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0]
top_share = round(top_n/len(f5v_dis), 4) if f5v_dis else None
step3 = 'F5V_SAME_PAIR' if top_pair == ('9', 'c') and top_share is not None and top_share >= 0.25 else 'F5V_DIFFERENT_CAUSE'

out = {
 'gate': gate,
 'step1_per_label': per_label,
 'step1_zero_agree_labels': zero_labels,
 'step1_verdict': step1,
 'step2_pair_9c_disagree_total': len(pair9c),
 'step2_pair_9c_by_page': by_page,
 'step2_f39r': len(f39), 'step2_rest': len(rest), 'step2_f39r_share': share_f39,
 'step2_verdict': step2,
 'step3_f5v_named_disagree': len(f5v_dis),
 'step3_f5v_top_pair': '/'.join(top_pair), 'step3_f5v_top_n': top_n,
 'step3_f5v_top_share': top_share,
 'step3_f5v_pairs': {'/'.join(k): v for k, v in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))},
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'label2-0926.json').write_text(text)
(base/'label2-output-0926.txt').write_text(text)
print(text, end='')
