import csv, json, collections, pathlib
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
line0 = [r for r in six if r['line'] == '0']
line3 = [r for r in six if r['line'] == '3']
assert len(pair29_f39r) == 9 and len(six) == 6 and len(line0) == 3 and len(line3) == 3

# Step 1: majority direction (a_label,b_label) in line 0 vs line 3
def majority(sub):
    counts = collections.Counter((r['a_label'], r['b_label']) for r in sub)
    direction, n = counts.most_common(1)[0]
    return direction, n, {f"{a}/{b}": c for (a, b), c in sorted(counts.items())}

maj0_dir, maj0_n, counts0 = majority(line0)
maj3_dir, maj3_n, counts3 = majority(line3)
step1 = 'PAIR_29_LINES03_SAME_MAJORITY' if maj0_dir == maj3_dir else 'PAIR_29_LINES03_OPPOSITE_MAJORITY'

# Step 2: width of the piece labelled 2 minus width of the piece labelled 9, six cases
width_diffs = []
for r in six:
    if r['a_label'] == '2':
        w2 = int(r['a_x1']) - int(r['a_x0'])
        w9 = int(r['b_x1']) - int(r['b_x0'])
    else:
        w2 = int(r['b_x1']) - int(r['b_x0'])
        w9 = int(r['a_x1']) - int(r['a_x0'])
    width_diffs.append(w2 - w9)
positive = sum(1 for d in width_diffs if d > 0)
share_positive = round(positive / len(width_diffs), 4)
step2 = 'PAIR_29_WIDTH_ORDERED' if share_positive >= 0.75 or share_positive <= 0.25 else 'PAIR_29_WIDTH_MIXED'

# Step 3: agreement share among named f39r pairs with both labels in {2,9},
# lines 0+3 vs rest of f39r
subset = [r for r in named if r['page'] == 'f39r' and r['a_label'] in ('2', '9') and r['b_label'] in ('2', '9')]
sub03 = [r for r in subset if r['line'] in ('0', '3')]
sub_rest = [r for r in subset if r['line'] not in ('0', '3')]
agree03 = [r for r in sub03 if r['agree'] == '1']
agree_rest = [r for r in sub_rest if r['agree'] == '1']
share03 = round(len(agree03) / len(sub03), 4) if sub03 else None
share_rest = round(len(agree_rest) / len(sub_rest), 4) if sub_rest else None
diff3 = round(share_rest - share03, 4)
step3 = 'PAIR_29_LINES03_BOUNDARY_WEAK' if diff3 >= 0.15 else 'PAIR_29_LINES03_BOUNDARY_NOT_WEAK'

out = {
 'gate': gate,
 'pair29_f39r': len(pair29_f39r),
 'six_lines03': len(six),
 'step1_line0_counts': counts0,
 'step1_line0_majority': f"{maj0_dir[0]}/{maj0_dir[1]}",
 'step1_line0_majority_n': maj0_n,
 'step1_line3_counts': counts3,
 'step1_line3_majority': f"{maj3_dir[0]}/{maj3_dir[1]}",
 'step1_line3_majority_n': maj3_n,
 'step1_verdict': step1,
 'step2_width_diffs_2_minus_9': width_diffs,
 'step2_positive': positive,
 'step2_cases': len(width_diffs),
 'step2_share_positive': share_positive,
 'step2_verdict': step2,
 'step3_subset_lines03': len(sub03),
 'step3_agree_lines03': len(agree03),
 'step3_share_agree_lines03': share03,
 'step3_subset_rest': len(sub_rest),
 'step3_agree_rest': len(agree_rest),
 'step3_share_agree_rest': share_rest,
 'step3_diff_rest_minus_lines03': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'lines03b-1041.json').write_text(text)
(base/'lines03b-output-1041.txt').write_text(text)
print(text, end='')
