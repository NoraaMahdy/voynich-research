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
pair29_f39r = [r for r in dis if unordered(r) == ('2', '9') and r['page'] == 'f39r']
six = [r for r in pair29_f39r if r['line'] in ('0', '3')]
assert len(pair29_f39r) == 9 and len(six) == 6

def overlap(r):
    a0, a1, b0, b1 = int(r['a_x0']), int(r['a_x1']), int(r['b_x0']), int(r['b_x1'])
    inter = max(0, min(a1, b1) - max(a0, b0))
    union = max(a1, b1) - min(a0, b0)
    return inter / union if union else 0.0

# Step 1
six_ov = [round(overlap(r), 4) for r in six]
comp = [r for r in dis if r['page'] == 'f39r' and r['line'] in ('0', '3') and unordered(r) != ('2', '9')]
comp_ov = [overlap(r) for r in comp]
med_six = round(statistics.median([overlap(r) for r in six]), 4)
med_comp = round(statistics.median(comp_ov), 4)
diff1 = round(med_comp - med_six, 4)
step1 = 'PAIR_29_OVERLAP_LOW' if diff1 >= 0.15 else 'PAIR_29_OVERLAP_NOT_LOW'

# Step 2
elsewhere = [r for r in dis if unordered(r) == ('2', '9') and r['page'] != 'f39r']
diffs = [(int(r['a_x0']) + int(r['a_x1'])) - (int(r['b_x0']) + int(r['b_x1'])) for r in elsewhere]
pos = sum(1 for d in diffs if d > 0)
share2 = round(pos / len(diffs), 4) if diffs else None
step2 = 'PAIR_29_CENTRE_ORDERED_ELSEWHERE' if (len(diffs) >= 4 and share2 is not None and (share2 >= 0.75 or share2 <= 0.25)) else 'PAIR_29_CENTRE_NOT_ORDERED_ELSEWHERE'

# Step 3
def is_nc29(r):
    return (r['a_label'] == 'NC' and r['b_label'] in ('2', '9')) or (r['b_label'] == 'NC' and r['a_label'] in ('2', '9'))
lines03 = [r for r in rows if r['page'] == 'f39r' and r['line'] in ('0', '3')]
rest = [r for r in rows if r['page'] == 'f39r' and r['line'] not in ('0', '3')]
nc03 = sum(1 for r in lines03 if is_nc29(r))
ncrest = sum(1 for r in rest if is_nc29(r))
share03 = round(nc03 / len(lines03), 4) if lines03 else None
share_rest = round(ncrest / len(rest), 4) if rest else None
diff3 = round(share03 - share_rest, 4)
step3 = 'PAIR_29_NC_BOUNDARY_LINES03' if diff3 >= 0.10 else 'PAIR_29_NC_BOUNDARY_NOT_LINES03'

out = {
 'gate': gate,
 'pair29_f39r': len(pair29_f39r),
 'six_lines03': len(six),
 'step1_six_overlaps': six_ov,
 'step1_median_overlap_six': med_six,
 'step1_comparison_cases': len(comp),
 'step1_median_overlap_comparison': med_comp,
 'step1_median_diff_comp_minus_six': diff1,
 'step1_verdict': step1,
 'step2_elsewhere_cases': len(elsewhere),
 'step2_centre_diffs_a_minus_b': diffs,
 'step2_positive': pos,
 'step2_share_positive': share2,
 'step2_verdict': step2,
 'step3_lines03_pairs': len(lines03),
 'step3_lines03_nc29': nc03,
 'step3_share_lines03': share03,
 'step3_rest_pairs': len(rest),
 'step3_rest_nc29': ncrest,
 'step3_share_rest': share_rest,
 'step3_share_diff': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'lines03d-1111.json').write_text(text)
(base/'lines03d-output-1111.txt').write_text(text)
print(text, end='')
