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

def centre(r):
    return ((int(r['a_x0']) + int(r['a_x1'])) - (int(r['b_x0']) + int(r['b_x1']))) / 2

def width_ratio(r):
    return (int(r['a_x1']) - int(r['a_x0'])) / (int(r['b_x1']) - int(r['b_x0']))

dir_2_9 = [r for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9']
dir_9_2 = [r for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2']
assert len(dir_2_9) == 8 and len(dir_9_2) == 5

# Step 1: left edge by direction within 2/9
med_l_2_9 = statistics.median([left(r) for r in dir_2_9])
med_l_9_2 = statistics.median([left(r) for r in dir_9_2])
diff1 = abs(med_l_2_9 - med_l_9_2)
if diff1 >= 5:
    step1 = 'PAIR_29_DIRECTION_LEFT_EDGE_SPLIT'
elif diff1 <= 2:
    step1 = 'PAIR_29_DIRECTION_LEFT_EDGE_SHARED'
else:
    step1 = 'PAIR_29_DIRECTION_LEFT_EDGE_BETWEEN'

# Step 2: centre by direction within 2/9
med_c_2_9 = statistics.median([centre(r) for r in dir_2_9])
med_c_9_2 = statistics.median([centre(r) for r in dir_9_2])
diff2 = abs(med_c_2_9 - med_c_9_2)
if diff2 >= 5:
    step2 = 'PAIR_29_DIRECTION_CENTRE_SPLIT'
elif diff2 <= 2:
    step2 = 'PAIR_29_DIRECTION_CENTRE_SHARED'
else:
    step2 = 'PAIR_29_DIRECTION_CENTRE_BETWEEN'

# Step 3: width ratio by direction within 9/c comparator
dir_9_c = [r for r in pair9c if r['a_label'] == '9' and r['b_label'] == 'c']
dir_c_9 = [r for r in pair9c if r['a_label'] == 'c' and r['b_label'] == '9']
assert len(dir_9_c) == 11 and len(dir_c_9) == 20
med_w_9_c = statistics.median([width_ratio(r) for r in dir_9_c])
med_w_c_9 = statistics.median([width_ratio(r) for r in dir_c_9])
diff3 = abs(med_w_9_c - med_w_c_9)
step3 = 'PAIR_29_9C_WIDTH_DIRECTION_LINKED' if diff3 >= 0.20 else 'PAIR_29_9C_WIDTH_DIRECTION_NOT_SHOWN'

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'pair9c_all': len(pair9c),
 'step1_direction_2_to_9_cases': len(dir_2_9),
 'step1_median_left_edge_signed_diff_2_to_9': med_l_2_9,
 'step1_left_edge_signed_diffs_2_to_9': sorted(left(r) for r in dir_2_9),
 'step1_direction_9_to_2_cases': len(dir_9_2),
 'step1_median_left_edge_signed_diff_9_to_2': med_l_9_2,
 'step1_left_edge_signed_diffs_9_to_2': sorted(left(r) for r in dir_9_2),
 'step1_median_abs_diff': diff1,
 'step1_verdict': step1,
 'step2_median_centre_signed_diff_2_to_9': med_c_2_9,
 'step2_centre_signed_diffs_2_to_9': sorted(centre(r) for r in dir_2_9),
 'step2_median_centre_signed_diff_9_to_2': med_c_9_2,
 'step2_centre_signed_diffs_9_to_2': sorted(centre(r) for r in dir_9_2),
 'step2_median_abs_diff': diff2,
 'step2_verdict': step2,
 'step3_direction_9_to_c_cases': len(dir_9_c),
 'step3_median_width_ratio_9_to_c': round(med_w_9_c, 6),
 'step3_width_ratios_9_to_c': [round(x, 6) for x in sorted(width_ratio(r) for r in dir_9_c)],
 'step3_direction_c_to_9_cases': len(dir_c_9),
 'step3_median_width_ratio_c_to_9': round(med_w_c_9, 6),
 'step3_width_ratios_c_to_9': [round(x, 6) for x in sorted(width_ratio(r) for r in dir_c_9)],
 'step3_median_abs_diff': round(diff3, 6),
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'leftcentre29-1241.json').write_text(text)
(base/'leftcentre29-output-1241.txt').write_text(text)
print(text, end='')
