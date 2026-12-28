import csv, json, pathlib, statistics
from collections import Counter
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
pair29_f39r = [r for r in pair29 if r['page'] == 'f39r']
assert len(pair29_f39r) == 9, len(pair29_f39r)

def centre_diff(r):
    return (int(r['a_x0']) + int(r['a_x1'])) - (int(r['b_x0']) + int(r['b_x1']))

def width_ratio(r):
    return (int(r['a_x1']) - int(r['a_x0'])) / (int(r['b_x1']) - int(r['b_x0']))

# Step 1: signed edge medians in 2/9 disagreements
left_signed = [int(r['a_x0']) - int(r['b_x0']) for r in pair29]
right_signed = [int(r['a_x1']) - int(r['b_x1']) for r in pair29]
med_left = statistics.median(left_signed)
med_right = statistics.median(right_signed)
med_abs_diff = abs(med_left - med_right)
if med_abs_diff <= 2:
    step1 = 'PAIR_29_SIGNED_TRANSLATION'
elif med_abs_diff >= 5:
    step1 = 'PAIR_29_SIGNED_EXPANSION'
else:
    step1 = 'PAIR_29_SIGNED_BETWEEN'

def width_centre(cases, linked, not_linked):
    pos = [r for r in cases if centre_diff(r) > 0]
    nonpos = [r for r in cases if centre_diff(r) <= 0]
    med_pos = round(statistics.median([width_ratio(r) for r in pos]), 4) if pos else None
    med_nonpos = round(statistics.median([width_ratio(r) for r in nonpos]), 4) if nonpos else None
    diff = round(abs(med_pos - med_nonpos), 4) if med_pos is not None and med_nonpos is not None else None
    verdict = linked if (len(pos) >= 3 and len(nonpos) >= 3 and diff is not None and diff >= 0.20) else not_linked
    return {
        'cases': len(cases),
        'centre_positive_cases': len(pos),
        'median_width_ratio_positive': med_pos,
        'centre_nonpositive_cases': len(nonpos),
        'median_width_ratio_nonpositive': med_nonpos,
        'median_abs_diff': diff,
        'verdict': verdict,
    }

# Step 2: most frequent other unordered label pair in named disagreements,
# tie broken by alphabetical pair order (locked criterion)
counts = Counter(unordered(r) for r in dis if unordered(r) != ('2', '9'))
max_count = max(counts.values())
other_pair = sorted(p for p, c in counts.items() if c == max_count)[0]
other_cases = [r for r in dis if unordered(r) == other_pair]
assert len(other_cases) == max_count
step2 = width_centre(other_cases, 'PAIR_29_WIDTH_CENTRE_OTHER_PAIR', 'PAIR_29_WIDTH_CENTRE_29_SPECIFIC')
step2['other_pair'] = list(other_pair)
step2['other_pair_count'] = max_count
step2['pairs_at_max_count'] = [list(p) for p in sorted(p for p, c in counts.items() if c == max_count)]

# Step 3: 2/9 disagreements inside f39r only
step3 = width_centre(pair29_f39r, 'PAIR_29_WIDTH_CENTRE_F39R_HOLDS', 'PAIR_29_WIDTH_CENTRE_F39R_NOT_SHOWN')

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'pair29_f39r': len(pair29_f39r),
 'step1_left_edge_signed_diffs': left_signed,
 'step1_median_left_edge_signed_diff': med_left,
 'step1_right_edge_signed_diffs': right_signed,
 'step1_median_right_edge_signed_diff': med_right,
 'step1_median_abs_diff': med_abs_diff,
 'step1_verdict': step1,
 'step2_other_pair': step2,
 'step3_pair29_f39r': step3,
 'verdict': f"{step1} + {step2['verdict']} + {step3['verdict']}",
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'specific29-1156.json').write_text(text)
(base/'specific29-output-1156.txt').write_text(text)
print(text, end='')
