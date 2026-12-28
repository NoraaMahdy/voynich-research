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

# Step 1: centre of reader A piece minus centre of reader B piece, six cases
centre_diffs = [(int(r['a_x0']) + int(r['a_x1'])) - (int(r['b_x0']) + int(r['b_x1'])) for r in six]
positive = sum(1 for d in centre_diffs if d > 0)
share_positive = round(positive / len(centre_diffs), 4)
step1 = 'PAIR_29_CENTRE_ORDERED' if share_positive >= 0.75 or share_positive <= 0.25 else 'PAIR_29_CENTRE_MIXED'

# Step 2: named f39r disagreements except unordered 2/9, share a_label < b_label, line 0 vs line 3
others = [r for r in dis if r['page'] == 'f39r' and unordered(r) != ('2', '9')]
o0 = [r for r in others if r['line'] == '0']
o3 = [r for r in others if r['line'] == '3']
lt0 = sum(1 for r in o0 if r['a_label'] < r['b_label'])
lt3 = sum(1 for r in o3 if r['a_label'] < r['b_label'])
share0 = round(lt0 / len(o0), 4) if o0 else None
share3 = round(lt3 / len(o3), 4) if o3 else None
diff2 = round(abs(share0 - share3), 4)
step2 = 'PAIR_29_FLIP_GENERAL' if diff2 >= 0.30 else 'PAIR_29_FLIP_NOT_GENERAL'

# Step 3: a_idx of the six vs median a_idx of named f39r disagreements in lines 0+3 pooled
pool = [r for r in dis if r['page'] == 'f39r' and r['line'] in ('0', '3')]
median_a_idx = statistics.median(int(r['a_idx']) for r in pool)
six_a_idx = [int(r['a_idx']) for r in six]
at_or_below = sum(1 for v in six_a_idx if v <= median_a_idx)
share_below = round(at_or_below / len(six_a_idx), 4)
step3 = 'PAIR_29_POSITION_CLUSTERED' if share_below >= 0.75 or share_below <= 0.25 else 'PAIR_29_POSITION_MIXED'

out = {
 'gate': gate,
 'pair29_f39r': len(pair29_f39r),
 'six_lines03': len(six),
 'step1_centre_diffs_a_minus_b': centre_diffs,
 'step1_positive': positive,
 'step1_cases': len(centre_diffs),
 'step1_share_positive': share_positive,
 'step1_verdict': step1,
 'step2_others_line0': len(o0),
 'step2_a_lt_b_line0': lt0,
 'step2_share_a_lt_b_line0': share0,
 'step2_others_line3': len(o3),
 'step2_a_lt_b_line3': lt3,
 'step2_share_a_lt_b_line3': share3,
 'step2_abs_diff': diff2,
 'step2_verdict': step2,
 'step3_pool_lines03_named_disagree_f39r': len(pool),
 'step3_median_a_idx_pool': median_a_idx,
 'step3_six_a_idx': six_a_idx,
 'step3_at_or_below_median': at_or_below,
 'step3_cases': len(six_a_idx),
 'step3_share_at_or_below': share_below,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'lines03c-1056.json').write_text(text)
(base/'lines03c-output-1056.txt').write_text(text)
print(text, end='')
