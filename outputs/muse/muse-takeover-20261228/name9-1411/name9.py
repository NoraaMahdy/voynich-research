import csv, json, pathlib, statistics
base = pathlib.Path(__file__).parent
rows = list(csv.DictReader(open(base/'inputs/pairs-final-0711.csv', newline='')))
named = [r for r in rows if r['a_label'] != 'NC' and r['b_label'] != 'NC']
agree = [r for r in named if r['agree'] == '1']
dis = [r for r in named if r['agree'] != '1']
gate = {'total': len(rows), 'named': len(named), 'agree': len(agree), 'disagree': len(dis)}
assert gate == {'total': 662, 'named': 304, 'agree': 115, 'disagree': 189}, gate

def left(r): return int(r['a_x0']) - int(r['b_x0'])
def right(r): return int(r['a_x1']) - int(r['b_x1'])
def median_abs_diff(a, b):
    return None if not a or not b else abs(statistics.median(a) - statistics.median(b))

def name_cases(name, exclude=()):
    return [r for r in dis if (r['a_label'] == name and r['b_label'] != name and r['b_label'] not in exclude)
            or (r['b_label'] == name and r['a_label'] != name and r['a_label'] not in exclude)]

def pattern(cases, name):
    first = [r for r in cases if r['a_label'] == name]
    second = [r for r in cases if r['b_label'] == name]
    ld = median_abs_diff([left(r) for r in first], [left(r) for r in second])
    rd = median_abs_diff([right(r) for r in first], [right(r) for r in second])
    return {'cases': len(cases), 'name_first': len(first), 'name_second': len(second),
            'left_median_abs_diff': ld, 'right_median_abs_diff': rd,
            'pattern': bool(ld is not None and ld >= 5 and rd is not None and rd <= 2)}

cases9 = name_cases('9', exclude=('c',))
assert len(cases9) == 55, len(cases9)
full9 = pattern(cases9, '9')
assert full9['name_first'] == 27 and full9['name_second'] == 28, full9

# Step 1: leave-one-page-out
pages = sorted({r['page'] for r in cases9})
lopo = []
for p in pages:
    rest = [r for r in cases9 if r['page'] != p]
    d = pattern(rest, '9')
    d = {'page_removed': p, 'cases_removed': len(cases9) - len(rest), **d}
    lopo.append(d)
step1_ok = all(x['pattern'] for x in lopo)
step1 = 'NAME9_PAGE_GENERAL' if step1_ok else 'NAME9_PAGE_DEPENDENT'

# Step 2: per-case left sign
first_vals = [left(r) for r in cases9 if r['a_label'] == '9']
second_vals = [left(r) for r in cases9 if r['b_label'] == '9']
match_first = sum(1 for v in first_vals if v < 0)
match_second = sum(1 for v in second_vals if v > 0)
rate_first = match_first / len(first_vals)
rate_second = match_second / len(second_vals)
step2 = 'NAME9_CASE_SIGN_CONSISTENT' if rate_first >= 0.70 and rate_second >= 0.70 else 'NAME9_CASE_SIGN_MEDIAN_ONLY'

# Step 3: every other name, literal other != name
labels = sorted({r['a_label'] for r in dis} | {r['b_label'] for r in dis})
others = []
for name in labels:
    if name in ('9', 'NC'):
        continue
    d = pattern(name_cases(name), name)
    if d['name_first'] >= 5 and d['name_second'] >= 5:
        others.append({'name': name, **d})
hits = [x['name'] for x in others if x['pattern']]
step3 = 'NAME9_PATTERN_UNIQUE' if not hits else 'NAME9_PATTERN_NOT_UNIQUE'

out = {
 'gate': gate,
 'name9_non_c_full': full9,
 'step1_pages': pages,
 'step1_lopo': lopo,
 'step1_left_min': min(x['left_median_abs_diff'] for x in lopo),
 'step1_left_max': max(x['left_median_abs_diff'] for x in lopo),
 'step1_right_min': min(x['right_median_abs_diff'] for x in lopo),
 'step1_right_max': max(x['right_median_abs_diff'] for x in lopo),
 'step1_verdict': step1,
 'step2_left_values_9_first': first_vals,
 'step2_left_values_9_second': second_vals,
 'step2_match_9_first': match_first, 'step2_n_9_first': len(first_vals), 'step2_rate_9_first': rate_first,
 'step2_match_9_second': match_second, 'step2_n_9_second': len(second_vals), 'step2_rate_9_second': rate_second,
 'step2_verdict': step2,
 'step3_eligible_other_names': others,
 'step3_pattern_hits': hits,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'name9-1411.json').write_text(text)
(base/'name9-output-1411.txt').write_text(text)
print(text, end='')
