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

def loo(cases, la, lb, fn):
    vals = []
    for i in range(len(cases)):
        rest = cases[:i] + cases[i+1:]
        _, _, d, _, _ = median_diff(rest, la, lb, fn)
        vals.append(d)
    return vals

pair9c = [r for r in dis if unordered(r) == ('9', 'c')]
assert len(pair9c) == 31, len(pair9c)
med_r_a, med_r_b, diff_r, vals_r_a, vals_r_b = median_diff(pair9c, '9', 'c', right)
assert len(vals_r_a) == 11 and len(vals_r_b) == 20, (len(vals_r_a), len(vals_r_b))
med_l_a, med_l_b, diff_l, vals_l_a, vals_l_b = median_diff(pair9c, '9', 'c', left)

# Step 1: LOO stability of 9/c right-edge shared verdict
loo1 = loo(pair9c, '9', 'c', right)
step1 = 'PAIR_9C_RIGHT_SHARED_STABLE' if all(d <= 2 for d in loo1) else 'PAIR_9C_RIGHT_SHARED_FRAGILE'

# Step 2: LOO stability of 9/c left-edge split verdict
loo2 = loo(pair9c, '9', 'c', left)
step2 = 'PAIR_9C_LEFT_SPLIT_STABLE' if all(d >= 5 for d in loo2) else 'PAIR_9C_LEFT_SPLIT_FRAGILE'

# Step 3: LOO stability of c/o right-edge between verdict
pairco = [r for r in dis if unordered(r) == ('c', 'o')]
assert len(pairco) == 30, len(pairco)
med_co_a, med_co_b, diff_co, vals_co_a, vals_co_b = median_diff(pairco, 'c', 'o', right)
assert len(vals_co_a) == 18 and len(vals_co_b) == 12
loo3 = loo(pairco, 'c', 'o', right)
step3 = 'PAIR_CO_RIGHT_BETWEEN_STABLE' if all(2 < d < 5 for d in loo3) else 'PAIR_CO_RIGHT_BETWEEN_FRAGILE'

out = {
 'gate': gate,
 'pair9c_all': len(pair9c),
 'pair9c_direction_9_to_c_cases': len(vals_r_a),
 'pair9c_direction_c_to_9_cases': len(vals_r_b),
 'pair9c_median_right_9_to_c': med_r_a,
 'pair9c_median_right_c_to_9': med_r_b,
 'pair9c_median_abs_diff_right': diff_r,
 'pair9c_median_left_9_to_c': med_l_a,
 'pair9c_median_left_c_to_9': med_l_b,
 'pair9c_median_abs_diff_left': diff_l,
 'step1_loo_cases': len(loo1),
 'step1_loo_median_abs_diffs': loo1,
 'step1_loo_min': min(loo1),
 'step1_loo_max': max(loo1),
 'step1_loo_above_2_count': sum(1 for d in loo1 if d > 2),
 'step1_verdict': step1,
 'step2_loo_cases': len(loo2),
 'step2_loo_median_abs_diffs': loo2,
 'step2_loo_min': min(loo2),
 'step2_loo_max': max(loo2),
 'step2_loo_below_5_count': sum(1 for d in loo2 if d < 5),
 'step2_verdict': step2,
 'pairco_all': len(pairco),
 'pairco_median_abs_diff_right': diff_co,
 'step3_loo_cases': len(loo3),
 'step3_loo_median_abs_diffs': loo3,
 'step3_loo_min': min(loo3),
 'step3_loo_max': max(loo3),
 'step3_loo_at_or_below_2_count': sum(1 for d in loo3 if d <= 2),
 'step3_loo_at_or_above_5_count': sum(1 for d in loo3 if d >= 5),
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'edgestable9c-1341.json').write_text(text)
(base/'edgestable9c-output-1341.txt').write_text(text)
print(text, end='')
