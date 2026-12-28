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
lines03_pair29 = [r for r in pair29_f39r if r['line'] in ('0', '3')]
assert len(pair29_f39r) == 9 and len(lines03_pair29) == 6, (len(pair29_f39r), len(lines03_pair29))

f39r_all = [r for r in rows if r['page'] == 'f39r']
f39r_named = [r for r in named if r['page'] == 'f39r']
f39r_dis = [r for r in dis if r['page'] == 'f39r']
in03 = lambda r: r['line'] in ('0', '3')

# Step 1: lines 0+3 share of all f39r named disagreements vs 6/9 for pair 2/9
dis03 = [r for r in f39r_dis if in03(r)]
share_all_dis = round(len(dis03)/len(f39r_dis), 4)
share_pair29 = round(len(lines03_pair29)/len(pair29_f39r), 4)
diff1 = round(share_pair29 - share_all_dis, 4)
step1 = 'PAIR_29_LINE_SPECIFIC' if diff1 >= 0.15 else 'PAIR_29_LINE_GENERAL_DENSITY'

# Step 2: agreement share among named, lines 0+3 vs rest of f39r
named03 = [r for r in f39r_named if in03(r)]
named_rest = [r for r in f39r_named if not in03(r)]
agree03 = [r for r in named03 if r['agree'] == '1']
agree_rest = [r for r in named_rest if r['agree'] == '1']
share_agree03 = round(len(agree03)/len(named03), 4)
share_agree_rest = round(len(agree_rest)/len(named_rest), 4)
diff2 = round(share_agree_rest - share_agree03, 4)
step2 = 'PAIR_29_LINES_WEAK' if diff2 >= 0.15 else 'PAIR_29_LINES_NOT_WEAK'

# Step 3: NC-involved share of all pairs, lines 0+3 vs rest of f39r
all03 = [r for r in f39r_all if in03(r)]
all_rest = [r for r in f39r_all if not in03(r)]
nc = lambda sub: [r for r in sub if r['a_label'] == 'NC' or r['b_label'] == 'NC']
nc03, nc_rest = nc(all03), nc(all_rest)
share_nc03 = round(len(nc03)/len(all03), 4)
share_nc_rest = round(len(nc_rest)/len(all_rest), 4)
diff3 = round(share_nc03 - share_nc_rest, 4)
step3 = 'PAIR_29_LINES_NC_HEAVY' if diff3 >= 0.15 else 'PAIR_29_LINES_NC_SIMILAR'

out = {
 'gate': gate,
 'f39r_all_pairs': len(f39r_all),
 'f39r_named': len(f39r_named),
 'f39r_named_disagree': len(f39r_dis),
 'step1_lines03_disagree': len(dis03),
 'step1_share_all_disagree': share_all_dis,
 'step1_pair29_lines03': len(lines03_pair29),
 'step1_pair29_f39r': len(pair29_f39r),
 'step1_share_pair29': share_pair29,
 'step1_diff': diff1,
 'step1_verdict': step1,
 'step2_named_lines03': len(named03),
 'step2_agree_lines03': len(agree03),
 'step2_share_agree_lines03': share_agree03,
 'step2_named_rest': len(named_rest),
 'step2_agree_rest': len(agree_rest),
 'step2_share_agree_rest': share_agree_rest,
 'step2_diff_rest_minus_lines03': diff2,
 'step2_verdict': step2,
 'step3_all_lines03': len(all03),
 'step3_nc_lines03': len(nc03),
 'step3_share_nc_lines03': share_nc03,
 'step3_all_rest': len(all_rest),
 'step3_nc_rest': len(nc_rest),
 'step3_share_nc_rest': share_nc_rest,
 'step3_diff_lines03_minus_rest': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'lines03-1026.json').write_text(text)
(base/'lines03-output-1026.txt').write_text(text)
print(text, end='')
