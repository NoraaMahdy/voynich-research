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

pair29 = [r for r in dis if unordered(r) == ('2', '9')]
by_page = collections.Counter(r['page'] for r in pair29)
assert len(pair29) == 13 and by_page.get('f39r') == 9 and by_page.get('f21r') == 4, (len(pair29), dict(by_page))

def direction(sub):
    a2b9 = sum(1 for r in sub if r['a_label'] == '2' and r['b_label'] == '9')
    a9b2 = sum(1 for r in sub if r['a_label'] == '9' and r['b_label'] == '2')
    assert a2b9 + a9b2 == len(sub)
    return a2b9, a9b2

f39r = [r for r in pair29 if r['page'] == 'f39r']
f21r = [r for r in pair29 if r['page'] == 'f21r']

# Step 1: direction inside f39r only
f39_a2b9, f39_a9b2 = direction(f39r)
share1 = round(max(f39_a2b9, f39_a9b2)/len(f39r), 4)
step1 = 'PAIR_29_F39R_DIRECTIONAL' if share1 >= 0.75 else 'PAIR_29_F39R_SYMMETRIC'

# Step 2: majority direction f39r vs f21r
f21_a2b9, f21_a9b2 = direction(f21r)
def majority(a2b9, a9b2):
    if a2b9 == a9b2:
        return 'tie'
    return 'a2_b9' if a2b9 > a9b2 else 'a9_b2'
maj39, maj21 = majority(f39_a2b9, f39_a9b2), majority(f21_a2b9, f21_a9b2)
if 'tie' in (maj39, maj21):
    step2 = 'PAIR_29_PAGE_TIE'
elif maj39 == maj21:
    step2 = 'PAIR_29_SAME_MAJORITY'
else:
    step2 = 'PAIR_29_OPPOSITE_MAJORITY'

# Step 3: largest line in f39r among its 9
by_line = collections.Counter(r['line'] for r in f39r)
top_line, top_n = max(sorted(by_line.items()), key=lambda kv: kv[1])
share3 = round(top_n/len(f39r), 4)
step3 = 'PAIR_29_LINE_CLUSTERED' if share3 >= 0.3333 else 'PAIR_29_LINE_SPREAD'

out = {
 'gate': gate,
 'pair_29_disagree': len(pair29),
 'pair_29_by_page': dict(sorted(by_page.items())),
 'step1_f39r_n': len(f39r),
 'step1_f39r_a2_b9': f39_a2b9,
 'step1_f39r_a9_b2': f39_a9b2,
 'step1_larger_share': share1,
 'step1_verdict': step1,
 'step2_f39r_majority': maj39,
 'step2_f21r_n': len(f21r),
 'step2_f21r_a2_b9': f21_a2b9,
 'step2_f21r_a9_b2': f21_a9b2,
 'step2_f21r_majority': maj21,
 'step2_verdict': step2,
 'step3_f39r_by_line': dict(sorted(by_line.items(), key=lambda kv: int(kv[0]))),
 'step3_top_line': top_line,
 'step3_top_line_n': top_n,
 'step3_top_line_share': share3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'pair29b-1011.json').write_text(text)
(base/'pair29b-output-1011.txt').write_text(text)
print(text, end='')
