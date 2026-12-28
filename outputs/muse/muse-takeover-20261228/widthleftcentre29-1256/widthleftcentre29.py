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

# Step 1: agreed width per label 9 / 2 / c, both readers pooled
def agreed_widths(label):
    sel = [r for r in agree if r['a_label'] == label and r['b_label'] == label]
    widths = []
    for r in sel:
        widths.append(int(r['a_x1']) - int(r['a_x0']))
        widths.append(int(r['b_x1']) - int(r['b_x0']))
    return sel, widths

sel9, w9 = agreed_widths('9')
sel2, w2 = agreed_widths('2')
selc, wc = agreed_widths('c')
if min(len(sel9), len(sel2), len(selc)) < 3:
    step1 = 'AGREED_WIDTH_INSUFFICIENT'
    med9 = med2 = medc = ratio_9_2 = ratio_9_c = None
else:
    med9 = statistics.median(w9)
    med2 = statistics.median(w2)
    medc = statistics.median(wc)
    ratio_9_2 = med9 / med2
    ratio_9_c = med9 / medc
    step1 = 'AGREED_9_WIDER_THAN_2_AND_C' if (ratio_9_2 >= 1.20 and ratio_9_c >= 1.20) else 'AGREED_WIDTH_PROPERTY_NOT_SHOWN'

# Step 2: left edge by direction within 9/c comparator
dir_9_c = [r for r in pair9c if r['a_label'] == '9' and r['b_label'] == 'c']
dir_c_9 = [r for r in pair9c if r['a_label'] == 'c' and r['b_label'] == '9']
assert len(dir_9_c) == 11 and len(dir_c_9) == 20
med_l_9_c = statistics.median([left(r) for r in dir_9_c])
med_l_c_9 = statistics.median([left(r) for r in dir_c_9])
diff2 = abs(med_l_9_c - med_l_c_9)
if diff2 >= 5:
    step2 = 'PAIR_29_9C_LEFT_EDGE_SPLIT'
elif diff2 <= 2:
    step2 = 'PAIR_29_9C_LEFT_EDGE_SHARED'
else:
    step2 = 'PAIR_29_9C_LEFT_EDGE_BETWEEN'

# Step 3: leave-one-out sensitivity of centre between-zone within 2/9
dir_2_9 = [r for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9']
dir_9_2 = [r for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2']
assert len(dir_2_9) == 8 and len(dir_9_2) == 5
loo = []
for i in range(len(pair29)):
    rest = pair29[:i] + pair29[i+1:]
    a = [centre(r) for r in rest if r['a_label'] == '2' and r['b_label'] == '9']
    b = [centre(r) for r in rest if r['a_label'] == '9' and r['b_label'] == '2']
    loo.append(abs(statistics.median(a) - statistics.median(b)))
step3 = 'PAIR_29_CENTRE_BETWEEN_STABLE' if all(2 < x < 5 for x in loo) else 'PAIR_29_CENTRE_BETWEEN_FRAGILE'

out = {
 'gate': gate,
 'pair29_all': len(pair29),
 'pair9c_all': len(pair9c),
 'step1_agreed_pairs_9': len(sel9),
 'step1_agreed_widths_9': sorted(w9),
 'step1_median_agreed_width_9': med9,
 'step1_agreed_pairs_2': len(sel2),
 'step1_agreed_widths_2': sorted(w2),
 'step1_median_agreed_width_2': med2,
 'step1_agreed_pairs_c': len(selc),
 'step1_agreed_widths_c': sorted(wc),
 'step1_median_agreed_width_c': medc,
 'step1_ratio_median_9_to_2': round(ratio_9_2, 6) if ratio_9_2 is not None else None,
 'step1_ratio_median_9_to_c': round(ratio_9_c, 6) if ratio_9_c is not None else None,
 'step1_verdict': step1,
 'step2_direction_9_to_c_cases': len(dir_9_c),
 'step2_median_left_edge_signed_diff_9_to_c': med_l_9_c,
 'step2_left_edge_signed_diffs_9_to_c': sorted(left(r) for r in dir_9_c),
 'step2_direction_c_to_9_cases': len(dir_c_9),
 'step2_median_left_edge_signed_diff_c_to_9': med_l_c_9,
 'step2_left_edge_signed_diffs_c_to_9': sorted(left(r) for r in dir_c_9),
 'step2_median_abs_diff': diff2,
 'step2_verdict': step2,
 'step3_loo_centre_median_abs_diffs': loo,
 'step3_loo_min': min(loo),
 'step3_loo_max': max(loo),
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'widthleftcentre29-1256.json').write_text(text)
(base/'widthleftcentre29-output-1256.txt').write_text(text)
print(text, end='')
