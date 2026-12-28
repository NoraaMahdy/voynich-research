import csv, json, collections, pathlib
base = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(base/'inputs/pairs-final-0711.csv', newline='')))
named = [r for r in rows if r['a_label'] != 'NC' and r['b_label'] != 'NC']
agree = [r for r in named if r['agree'] == '1']
dis = [r for r in named if r['agree'] != '1']
gate = {'total': len(rows), 'named': len(named), 'agree': len(agree), 'disagree': len(dis)}
assert gate == {'total': 662, 'named': 304, 'agree': 115, 'disagree': 189}, gate

def unordered(r):
    return tuple(sorted([r['a_label'], r['b_label']]))

# Step 1: unordered 2/H disagreements, share of named pairs touching 2 or H
touch = [r for r in named if '2' in (r['a_label'], r['b_label']) or 'H' in (r['a_label'], r['b_label'])]
pair2h = [r for r in dis if unordered(r) == ('2', 'H')]
share1 = round(len(pair2h)/len(touch), 4) if touch else None
step1 = 'PAIR_2H_SYSTEMATIC' if share1 is not None and share1 >= 0.25 else 'PAIR_2H_NOT_SYSTEMATIC'

# Step 2: largest counterpart per label in its named disagreements
per_label = {}
for lab in ('2', 'H'):
    lab_dis = [r for r in dis if lab in (r['a_label'], r['b_label'])]
    cnt = collections.Counter(r['b_label'] if r['a_label'] == lab else r['a_label'] for r in lab_dis)
    top, top_n = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    per_label[lab] = {
        'disagree': len(lab_dis),
        'counterparts': dict(sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))),
        'top_counterpart': top, 'top_n': top_n,
        'top_share': round(top_n/len(lab_dis), 4) if lab_dis else None,
    }
step2 = 'COUNTERPART_CONCENTRATED' if any(v['top_share'] is not None and v['top_share'] >= 0.40 for v in per_label.values()) else 'COUNTERPART_DIFFUSE'

# Step 3: weak pages f39r+f5v share among 2/H-touching named vs among all named
weak = ('f39r', 'f5v')
touch_weak = [r for r in touch if r['page'] in weak]
named_weak = [r for r in named if r['page'] in weak]
share_touch_weak = round(len(touch_weak)/len(touch), 4) if touch else None
share_named_weak = round(len(named_weak)/len(named), 4) if named else None
diff3 = round(share_touch_weak - share_named_weak, 4)
step3 = 'ZERO_LABELS_WEAK_PAGES' if diff3 >= 0.15 else 'ZERO_LABELS_GENERAL'

out = {
 'gate': gate,
 'step1_touch_2_or_H_named': len(touch),
 'step1_pair_2H_disagree': len(pair2h),
 'step1_pair_2H_by_page': dict(sorted(collections.Counter(r['page'] for r in pair2h).items())),
 'step1_share': share1,
 'step1_verdict': step1,
 'step2_per_label': per_label,
 'step2_verdict': step2,
 'step3_touch_weak_pages': len(touch_weak),
 'step3_touch_by_page': dict(sorted(collections.Counter(r['page'] for r in touch).items())),
 'step3_share_touch_weak': share_touch_weak,
 'step3_named_weak_pages': len(named_weak),
 'step3_named_by_page': dict(sorted(collections.Counter(r['page'] for r in named).items())),
 'step3_share_named_weak': share_named_weak,
 'step3_diff': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'pair2h-0941.json').write_text(text)
(base/'pair2h-output-0941.txt').write_text(text)
print(text, end='')
