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

# Step 1: right edge by direction within 2/9
dir_2_9 = [r for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9']
dir_9_2 = [r for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2']
assert len(dir_2_9) == 8 and len(dir_9_2) == 5
med_r_2_9 = statistics.median([right(r) for r in dir_2_9])
med_r_9_2 = statistics.median([right(r) for r in dir_9_2])
diff1 = abs(med_r_2_9 - med_r_9_2)
if diff1 >= 5:
    step1 = 'PAIR_29_DIRECTION_RIGHT_EDGE_SPLIT'
elif diff1 <= 2:
    step1 = 'PAIR_29_DIRECTION_RIGHT_EDGE_SHARED'
else:
    step1 = 'PAIR_29_DIRECTION_RIGHT_EDGE_BETWEEN'

# Step 2: fragility source, case index 4 (f39r line 0) vs medians of remaining 12
case = pair29[4]
assert case['page'] == 'f39r' and int(case['line']) == 0, case
rest = pair29[:4] + pair29[5:]
med_left_rest = statistics.median([left(r) for r in rest])
med_right_rest = statistics.median([right(r) for r in rest])
assert med_left_rest == -1 and med_right_rest == -4, (med_left_rest, med_right_rest)
case_left = left(case)
case_right = right(case)
dev_left = abs(case_left - med_left_rest)
dev_right = abs(case_right - med_right_rest)
step2 = 'PAIR_29_FRAGILITY_SINGLE_CASE' if max(dev_left, dev_right) >= 10 else 'PAIR_29_FRAGILITY_DISTRIBUTED'

# Step 3: right edge by direction within 9/c comparator
dir_9_c = [r for r in pair9c if r['a_label'] == '9' and r['b_label'] == 'c']
dir_c_9 = [r for r in pair9c if r['a_label'] == 'c' and r['b_label'] == '9']
assert len(dir_9_c) + len(dir_c_9) == 31
med_r_9_c = statistics.median([right(r) for r in dir_9_c]) if dir_9_c else None
med_r_c_9 = statistics.median([right(r) for r in dir_c_9]) if dir_c_9 else None
diff3 = abs(med_r_9_c - med_r_c_9) if med_r_9_c is not None and med_r_c_9 is not None else None
step3 = 'PAIR_29_9C_DIRECTION_SPLIT' if (len(dir_9_c) >= 3 and len(dir_c_9) >= 3 and diff3 is not None and diff3 >= 5) else 'PAIR_29_9C_DIRECTION_NOT_SHOWN'

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'pair9c_all': len(pair9c),
 'step1_direction_2_to_9_cases': len(dir_2_9),
 'step1_median_right_edge_signed_diff_2_to_9': med_r_2_9,
 'step1_right_edge_signed_diffs_2_to_9': sorted(right(r) for r in dir_2_9),
 'step1_direction_9_to_2_cases': len(dir_9_2),
 'step1_median_right_edge_signed_diff_9_to_2': med_r_9_2,
 'step1_right_edge_signed_diffs_9_to_2': sorted(right(r) for r in dir_9_2),
 'step1_median_abs_diff': diff1,
 'step1_verdict': step1,
 'step2_case_index': 4,
 'step2_case_page': case['page'],
 'step2_case_line': int(case['line']),
 'step2_case_a_label': case['a_label'],
 'step2_case_b_label': case['b_label'],
 'step2_case_left_edge_signed_diff': case_left,
 'step2_case_right_edge_signed_diff': case_right,
 'step2_median_left_edge_signed_diff_rest12': med_left_rest,
 'step2_median_right_edge_signed_diff_rest12': med_right_rest,
 'step2_abs_deviation_left': dev_left,
 'step2_abs_deviation_right': dev_right,
 'step2_verdict': step2,
 'step3_direction_9_to_c_cases': len(dir_9_c),
 'step3_median_right_edge_signed_diff_9_to_c': med_r_9_c,
 'step3_direction_c_to_9_cases': len(dir_c_9),
 'step3_median_right_edge_signed_diff_c_to_9': med_r_c_9,
 'step3_median_abs_diff': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'dir29-1226.json').write_text(text)
(base/'dir29-output-1226.txt').write_text(text)
print(text, end='')
