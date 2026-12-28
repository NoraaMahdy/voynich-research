import csv, json, pathlib, statistics
base = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(base/'inputs/pairs-final-0711.csv', newline='')))
named = [r for r in rows if r['a_label'] != 'NC' and r['b_label'] != 'NC']
agree = [r for r in named if r['agree'] == '1']
dis = [r for r in named if r['agree'] != '1']
gate = {'total': len(rows), 'named': len(named), 'agree': len(agree), 'disagree': len(dis)}
assert gate == {'total': 662, 'named': 304, 'agree': 115, 'disagree': 189}, gate

def unordered(r):
    return tuple(sorted([r['a_label'], r['b_label']]))

pair29 = [r for r in dis if unordered(r) == ('2', '9')]
assert len(pair29) == 13, len(pair29)
pair9c = [r for r in dis if unordered(r) == ('9', 'c')]
assert len(pair9c) == 31, len(pair9c)

def left(r):
    return int(r['a_x0']) - int(r['b_x0'])

def right(r):
    return int(r['a_x1']) - int(r['b_x1'])

def width_ratio(r):
    return (int(r['a_x1']) - int(r['a_x0'])) / (int(r['b_x1']) - int(r['b_x0']))

# Step 1: leave-one-out sensitivity of the expansion median gap
loo = []
for i in range(len(pair29)):
    rest = pair29[:i] + pair29[i+1:]
    med_left = statistics.median([left(r) for r in rest])
    med_right = statistics.median([right(r) for r in rest])
    loo.append({
        'removed_index': i,
        'removed_page': pair29[i]['page'],
        'removed_line': int(pair29[i]['line']),
        'median_left_edge_signed_diff': med_left,
        'median_right_edge_signed_diff': med_right,
        'median_abs_diff': abs(med_left - med_right),
    })
loo_values = [x['median_abs_diff'] for x in loo]
step1 = 'PAIR_29_EXPANSION_LOO_ROBUST' if all(v >= 5 for v in loo_values) else 'PAIR_29_EXPANSION_LOO_FRAGILE'

# Step 2: label direction within 2/9 disagreements
dir_2_9 = [r for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9']
dir_9_2 = [r for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2']
assert len(dir_2_9) + len(dir_9_2) == 13
med_2_9 = round(statistics.median([width_ratio(r) for r in dir_2_9]), 4) if dir_2_9 else None
med_9_2 = round(statistics.median([width_ratio(r) for r in dir_9_2]), 4) if dir_9_2 else None
dir_diff = round(abs(med_2_9 - med_9_2), 4) if med_2_9 is not None and med_9_2 is not None else None
step2 = 'PAIR_29_DIRECTION_LINKED' if (len(dir_2_9) >= 3 and len(dir_9_2) >= 3 and dir_diff is not None and dir_diff >= 0.20) else 'PAIR_29_DIRECTION_NOT_SHOWN'

# Step 3: right-edge signed median in 9/c disagreements vs 2/9 (-6 px, 11:56 run)
med_right_29 = statistics.median([right(r) for r in pair29])
assert med_right_29 == -6, med_right_29
med_right_9c = statistics.median([right(r) for r in pair9c])
right_diff = abs(med_right_9c - med_right_29)
if right_diff <= 2:
    step3 = 'PAIR_29_RIGHT_EDGE_SHARED_WITH_9'
elif right_diff >= 5:
    step3 = 'PAIR_29_RIGHT_EDGE_29_SPECIFIC'
else:
    step3 = 'PAIR_29_RIGHT_EDGE_BETWEEN'

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'pair9c_all': len(pair9c),
 'step1_loo': loo,
 'step1_loo_median_abs_diff_values': loo_values,
 'step1_loo_min': min(loo_values),
 'step1_loo_max': max(loo_values),
 'step1_loo_below_5_count': sum(1 for v in loo_values if v < 5),
 'step1_verdict': step1,
 'step2_direction_2_to_9_cases': len(dir_2_9),
 'step2_median_width_ratio_2_to_9': med_2_9,
 'step2_direction_9_to_2_cases': len(dir_9_2),
 'step2_median_width_ratio_9_to_2': med_9_2,
 'step2_median_abs_diff': dir_diff,
 'step2_verdict': step2,
 'step3_median_right_edge_signed_diff_29': med_right_29,
 'step3_median_right_edge_signed_diff_9c': med_right_9c,
 'step3_median_abs_diff': right_diff,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'robust29-1211.json').write_text(text)
(base/'robust29-output-1211.txt').write_text(text)
print(text, end='')
