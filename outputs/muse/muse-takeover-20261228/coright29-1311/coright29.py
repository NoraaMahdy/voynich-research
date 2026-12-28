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

def judge(diff, prefix):
    if diff >= 5:
        return prefix + '_SPLIT'
    if diff <= 2:
        return prefix + '_SHARED'
    return prefix + '_BETWEEN'

# Step 1: left edge by direction within c/o disagreements
pairco = [r for r in dis if unordered(r) == ('c', 'o')]
assert len(pairco) == 30, len(pairco)
dir_c_o = [r for r in pairco if r['a_label'] == 'c' and r['b_label'] == 'o']
dir_o_c = [r for r in pairco if r['a_label'] == 'o' and r['b_label'] == 'c']
if min(len(dir_c_o), len(dir_o_c)) < 3:
    med1a = med1b = diff1 = None
    step1 = 'PAIR_CO_LEFT_EDGE_INSUFFICIENT'
else:
    med1a = statistics.median([left(r) for r in dir_c_o])
    med1b = statistics.median([left(r) for r in dir_o_c])
    diff1 = abs(med1a - med1b)
    step1 = judge(diff1, 'PAIR_CO_LEFT_EDGE')

# Step 2: right edge by direction within 2/9 disagreements
pair29 = [r for r in dis if unordered(r) == ('2', '9')]
assert len(pair29) == 13, len(pair29)
dir_2_9 = [r for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9']
dir_9_2 = [r for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2']
assert len(dir_2_9) == 8 and len(dir_9_2) == 5
med2a = statistics.median([right(r) for r in dir_2_9])
med2b = statistics.median([right(r) for r in dir_9_2])
diff2 = abs(med2a - med2b)
step2 = judge(diff2, 'PAIR_29_RIGHT_EDGE')

# Step 3: right edge by direction within 9/c disagreements
pair9c = [r for r in dis if unordered(r) == ('9', 'c')]
assert len(pair9c) == 31, len(pair9c)
dir_9_c = [r for r in pair9c if r['a_label'] == '9' and r['b_label'] == 'c']
dir_c_9 = [r for r in pair9c if r['a_label'] == 'c' and r['b_label'] == '9']
assert len(dir_9_c) == 11 and len(dir_c_9) == 20
med3a = statistics.median([right(r) for r in dir_9_c])
med3b = statistics.median([right(r) for r in dir_c_9])
diff3 = abs(med3a - med3b)
step3 = judge(diff3, 'PAIR_9C_RIGHT_EDGE')

out = {
 'gate': gate,
 'pairco_all': len(pairco),
 'step1_direction_c_to_o_cases': len(dir_c_o),
 'step1_median_left_edge_signed_diff_c_to_o': med1a,
 'step1_left_edge_signed_diffs_c_to_o': sorted(left(r) for r in dir_c_o),
 'step1_direction_o_to_c_cases': len(dir_o_c),
 'step1_median_left_edge_signed_diff_o_to_c': med1b,
 'step1_left_edge_signed_diffs_o_to_c': sorted(left(r) for r in dir_o_c),
 'step1_median_abs_diff': diff1,
 'step1_verdict': step1,
 'pair29_all': len(pair29),
 'step2_direction_2_to_9_cases': len(dir_2_9),
 'step2_median_right_edge_signed_diff_2_to_9': med2a,
 'step2_right_edge_signed_diffs_2_to_9': sorted(right(r) for r in dir_2_9),
 'step2_direction_9_to_2_cases': len(dir_9_2),
 'step2_median_right_edge_signed_diff_9_to_2': med2b,
 'step2_right_edge_signed_diffs_9_to_2': sorted(right(r) for r in dir_9_2),
 'step2_median_abs_diff': diff2,
 'step2_verdict': step2,
 'pair9c_all': len(pair9c),
 'step3_direction_9_to_c_cases': len(dir_9_c),
 'step3_median_right_edge_signed_diff_9_to_c': med3a,
 'step3_right_edge_signed_diffs_9_to_c': sorted(right(r) for r in dir_9_c),
 'step3_direction_c_to_9_cases': len(dir_c_9),
 'step3_median_right_edge_signed_diff_c_to_9': med3b,
 'step3_right_edge_signed_diffs_c_to_9': sorted(right(r) for r in dir_c_9),
 'step3_median_abs_diff': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'coright29-1311.json').write_text(text)
(base/'coright29-output-1311.txt').write_text(text)
print(text, end='')
