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
pair29_f39r = [r for r in pair29 if r['page'] == 'f39r']
six = [r for r in pair29_f39r if r['line'] in ('0', '3')]
assert len(pair29_f39r) == 9 and len(six) == 6

def centre_diff(r):
    return (int(r['a_x0']) + int(r['a_x1'])) - (int(r['b_x0']) + int(r['b_x1']))

def overlap(r):
    a0, a1, b0, b1 = int(r['a_x0']), int(r['a_x1']), int(r['b_x0']), int(r['b_x1'])
    inter = max(0, min(a1, b1) - max(a0, b0))
    union = max(a1, b1) - min(a0, b0)
    return inter / union if union else 0.0

# Step 1
dir_29 = [r for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9']
dir_92 = [r for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2']
diffs_29 = [centre_diff(r) for r in dir_29]
diffs_92 = [centre_diff(r) for r in dir_92]
pos_29 = sum(1 for d in diffs_29 if d > 0)
pos_92 = sum(1 for d in diffs_92 if d > 0)
share_29 = round(pos_29 / len(diffs_29), 4) if diffs_29 else None
share_92 = round(pos_92 / len(diffs_92), 4) if diffs_92 else None
diff1 = round(abs(share_29 - share_92), 4) if share_29 is not None and share_92 is not None else None
step1 = 'PAIR_29_CENTRE_LABEL_LINKED' if (len(diffs_29) >= 3 and len(diffs_92) >= 3 and diff1 is not None and diff1 >= 0.50) else 'PAIR_29_CENTRE_NOT_LABEL_LINKED'

# Step 2
elsewhere = [r for r in pair29 if r['page'] != 'f39r']
ov_else = [round(overlap(r), 4) for r in elsewhere]
ov_six = [round(overlap(r), 4) for r in six]
med_else = round(statistics.median([overlap(r) for r in elsewhere]), 4) if elsewhere else None
med_six = round(statistics.median([overlap(r) for r in six]), 4)
diff2 = round(abs(med_else - med_six), 4) if med_else is not None else None
step2 = 'PAIR_29_OVERLAP_PAGE_DIFF' if (diff2 is not None and diff2 >= 0.15) else 'PAIR_29_OVERLAP_PAGE_SAME'

# Step 3
def width_ratio(r):
    return (int(r['a_x1']) - int(r['a_x0'])) / (int(r['b_x1']) - int(r['b_x0']))
pos_cases = [r for r in pair29 if centre_diff(r) > 0]
nonpos_cases = [r for r in pair29 if centre_diff(r) <= 0]
ratios_pos = [round(width_ratio(r), 4) for r in pos_cases]
ratios_nonpos = [round(width_ratio(r), 4) for r in nonpos_cases]
med_pos = round(statistics.median([width_ratio(r) for r in pos_cases]), 4) if pos_cases else None
med_nonpos = round(statistics.median([width_ratio(r) for r in nonpos_cases]), 4) if nonpos_cases else None
diff3 = round(abs(med_pos - med_nonpos), 4) if med_pos is not None and med_nonpos is not None else None
step3 = 'PAIR_29_WIDTH_CENTRE_LINKED' if (len(pos_cases) >= 3 and len(nonpos_cases) >= 3 and diff3 is not None and diff3 >= 0.20) else 'PAIR_29_WIDTH_CENTRE_NOT_LINKED'

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'pair29_f39r': len(pair29_f39r),
 'six_lines03': len(six),
 'step1_dir_a2_b9_cases': len(dir_29),
 'step1_dir_a2_b9_centre_diffs': diffs_29,
 'step1_dir_a2_b9_positive': pos_29,
 'step1_dir_a2_b9_share_positive': share_29,
 'step1_dir_a9_b2_cases': len(dir_92),
 'step1_dir_a9_b2_centre_diffs': diffs_92,
 'step1_dir_a9_b2_positive': pos_92,
 'step1_dir_a9_b2_share_positive': share_92,
 'step1_share_abs_diff': diff1,
 'step1_verdict': step1,
 'step2_elsewhere_cases': len(elsewhere),
 'step2_elsewhere_overlaps': ov_else,
 'step2_median_overlap_elsewhere': med_else,
 'step2_six_overlaps': ov_six,
 'step2_median_overlap_six': med_six,
 'step2_median_abs_diff': diff2,
 'step2_verdict': step2,
 'step3_centre_positive_cases': len(pos_cases),
 'step3_width_ratios_positive': ratios_pos,
 'step3_median_width_ratio_positive': med_pos,
 'step3_centre_nonpositive_cases': len(nonpos_cases),
 'step3_width_ratios_nonpositive': ratios_nonpos,
 'step3_median_width_ratio_nonpositive': med_nonpos,
 'step3_median_abs_diff': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'pair29-1126.json').write_text(text)
(base/'pair29-output-1126.txt').write_text(text)
print(text, end='')
