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

def left(r):
    return int(r['a_x0']) - int(r['b_x0'])

def right(r):
    return int(r['a_x1']) - int(r['b_x1'])

def median_diff(cases, la, lb, fn):
    a = [fn(r) for r in cases if r['a_label'] == la and r['b_label'] == lb]
    b = [fn(r) for r in cases if r['a_label'] == lb and r['b_label'] == la]
    return statistics.median(a), statistics.median(b), abs(statistics.median(a) - statistics.median(b)), a, b

# Step 1: right edge by direction within c/o disagreements
pairco = [r for r in dis if unordered(r) == ('c', 'o')]
assert len(pairco) == 30, len(pairco)
med1a, med1b, diff1, vals1a, vals1b = median_diff(pairco, 'c', 'o', right)
assert len(vals1a) == 18 and len(vals1b) == 12
step1 = 'PAIR_CO_RIGHT_EDGE_SPLIT' if diff1 >= 5 else ('PAIR_CO_RIGHT_EDGE_SHARED' if diff1 <= 2 else 'PAIR_CO_RIGHT_EDGE_BETWEEN')

# Step 2: leave-one-out stability of c/o left-edge split
loo2 = []
for i in range(len(pairco)):
    rest = pairco[:i] + pairco[i+1:]
    _, _, d, _, _ = median_diff(rest, 'c', 'o', left)
    loo2.append(d)
step2 = 'PAIR_CO_LEFT_SPLIT_STABLE' if all(d >= 5 for d in loo2) else 'PAIR_CO_LEFT_SPLIT_FRAGILE'

# Step 3: leave-one-out stability of 2/9 right-edge shared verdict
pair29 = [r for r in dis if unordered(r) == ('2', '9')]
assert len(pair29) == 13, len(pair29)
loo3 = []
for i in range(len(pair29)):
    rest = pair29[:i] + pair29[i+1:]
    _, _, d, _, _ = median_diff(rest, '2', '9', right)
    loo3.append(d)
step3 = 'PAIR_29_RIGHT_SHARED_STABLE' if all(d <= 2 for d in loo3) else 'PAIR_29_RIGHT_SHARED_FRAGILE'

out = {
 'gate': gate,
 'pairco_all': len(pairco),
 'step1_direction_c_to_o_cases': len(vals1a),
 'step1_median_right_edge_signed_diff_c_to_o': med1a,
 'step1_right_edge_signed_diffs_c_to_o': sorted(vals1a),
 'step1_direction_o_to_c_cases': len(vals1b),
 'step1_median_right_edge_signed_diff_o_to_c': med1b,
 'step1_right_edge_signed_diffs_o_to_c': sorted(vals1b),
 'step1_median_abs_diff': diff1,
 'step1_verdict': step1,
 'step2_loo_cases': len(loo2),
 'step2_loo_median_abs_diffs': loo2,
 'step2_loo_min': min(loo2),
 'step2_loo_max': max(loo2),
 'step2_loo_below_5_count': sum(1 for d in loo2 if d < 5),
 'step2_verdict': step2,
 'pair29_all': len(pair29),
 'step3_loo_cases': len(loo3),
 'step3_loo_median_abs_diffs': loo3,
 'step3_loo_min': min(loo3),
 'step3_loo_max': max(loo3),
 'step3_loo_above_2_count': sum(1 for d in loo3 if d > 2),
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'costable29-1326.json').write_text(text)
(base/'costable29-output-1326.txt').write_text(text)
print(text, end='')
