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
n = len(pair29)
assert n > 0, n

# Step 1: f39r share of unordered 2/9 named disagreements
by_page = collections.Counter(r['page'] for r in pair29)
share1 = round(by_page.get('f39r', 0)/n, 4)
step1 = 'PAIR_29_F39R_CONCENTRATED' if share1 >= 0.60 else 'PAIR_29_GENERAL'

# Step 2: direction (a=2,b=9) vs (a=9,b=2)
dir_a2b9 = sum(1 for r in pair29 if r['a_label'] == '2' and r['b_label'] == '9')
dir_a9b2 = sum(1 for r in pair29 if r['a_label'] == '9' and r['b_label'] == '2')
assert dir_a2b9 + dir_a9b2 == n
share2 = round(max(dir_a2b9, dir_a9b2)/n, 4)
step2 = 'PAIR_29_DIRECTIONAL' if share2 >= 0.75 else 'PAIR_29_SYMMETRIC'

# Step 3: weak pages f39r+f5v share of 2/9 disagreements vs 136/304 among all named
weak = ('f39r', 'f5v')
weak_n = sum(1 for r in pair29 if r['page'] in weak)
share_weak = round(weak_n/n, 4)
named_weak = [r for r in named if r['page'] in weak]
share_named_weak = round(len(named_weak)/len(named), 4)
assert (len(named_weak), len(named), share_named_weak) == (136, 304, 0.4474)
diff3 = round(share_weak - share_named_weak, 4)
step3 = 'PAIR_29_WEAK_PAGES' if diff3 >= 0.15 else 'PAIR_29_ALL_PAGES'

out = {
 'gate': gate,
 'pair_29_disagree': n,
 'pair_29_by_page': dict(sorted(by_page.items())),
 'step1_f39r_n': by_page.get('f39r', 0),
 'step1_f39r_share': share1,
 'step1_verdict': step1,
 'step2_a2_b9': dir_a2b9,
 'step2_a9_b2': dir_a9b2,
 'step2_larger_share': share2,
 'step2_verdict': step2,
 'step3_weak_pages_n': weak_n,
 'step3_weak_share': share_weak,
 'step3_named_weak_pages': len(named_weak),
 'step3_named_total': len(named),
 'step3_share_named_weak': share_named_weak,
 'step3_diff': diff3,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'pair29-0956.json').write_text(text)
(base/'pair29-output-0956.txt').write_text(text)
print(text, end='')
