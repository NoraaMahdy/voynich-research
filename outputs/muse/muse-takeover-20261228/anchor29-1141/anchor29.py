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

def centre_diff(r):
    return (int(r['a_x0']) + int(r['a_x1'])) - (int(r['b_x0']) + int(r['b_x1']))

def width_ratio(r):
    return (int(r['a_x1']) - int(r['a_x0'])) / (int(r['b_x1']) - int(r['b_x0']))

# Step 1: edge anchoring in 2/9 disagreements
left_diffs = [abs(int(r['a_x0']) - int(r['b_x0'])) for r in pair29]
right_diffs = [abs(int(r['a_x1']) - int(r['b_x1'])) for r in pair29]
med_left = statistics.median(left_diffs)
med_right = statistics.median(right_diffs)
if med_right - med_left >= 5:
    step1 = 'PAIR_29_LEFT_ANCHORED'
elif med_left - med_right >= 5:
    step1 = 'PAIR_29_RIGHT_ANCHORED'
else:
    step1 = 'PAIR_29_NO_ANCHOR_DIFF'

# Steps 2 and 3: width-ratio median by centre-diff sign
def width_centre(cases, linked, not_linked):
    pos = [r for r in cases if centre_diff(r) > 0]
    nonpos = [r for r in cases if centre_diff(r) <= 0]
    med_pos = round(statistics.median([width_ratio(r) for r in pos]), 4) if pos else None
    med_nonpos = round(statistics.median([width_ratio(r) for r in nonpos]), 4) if nonpos else None
    diff = round(abs(med_pos - med_nonpos), 4) if med_pos is not None and med_nonpos is not None else None
    verdict = linked if (len(pos) >= 3 and len(nonpos) >= 3 and diff is not None and diff >= 0.20) else not_linked
    return {
        'centre_positive_cases': len(pos),
        'median_width_ratio_positive': med_pos,
        'centre_nonpositive_cases': len(nonpos),
        'median_width_ratio_nonpositive': med_nonpos,
        'median_abs_diff': diff,
        'verdict': verdict,
    }

step2 = width_centre(dis, 'PAIR_29_WIDTH_CENTRE_GENERAL', 'PAIR_29_WIDTH_CENTRE_NOT_GENERAL')
step3 = width_centre(agree, 'PAIR_29_WIDTH_CENTRE_AGREE_LINKED', 'PAIR_29_WIDTH_CENTRE_AGREE_NOT_LINKED')

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'step1_left_edge_abs_diffs': left_diffs,
 'step1_median_left_edge_abs_diff': med_left,
 'step1_right_edge_abs_diffs': right_diffs,
 'step1_median_right_edge_abs_diff': med_right,
 'step1_median_diff_right_minus_left': med_right - med_left,
 'step1_verdict': step1,
 'step2_all_disagreements': step2,
 'step3_all_agreements': step3,
 'verdict': f"{step1} + {step2['verdict']} + {step3['verdict']}",
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'anchor29-1141.json').write_text(text)
(base/'anchor29-output-1141.txt').write_text(text)
print(text, end='')
