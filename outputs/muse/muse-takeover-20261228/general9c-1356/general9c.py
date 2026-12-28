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

def left(r):
    return int(r['a_x0']) - int(r['b_x0'])

def right(r):
    return int(r['a_x1']) - int(r['b_x1'])

def dir_vals(cases, first, second, fn):
    a = [fn(r) for r in cases if r['a_label'] == first and r['b_label'] == second]
    b = [fn(r) for r in cases if r['a_label'] == second and r['b_label'] == first]
    return a, b

def median_abs_diff(a, b):
    if not a or not b:
        return None
    return abs(statistics.median(a) - statistics.median(b))

pair9c = [r for r in dis if unordered(r) == ('9', 'c')]
assert len(pair9c) == 31, len(pair9c)

# Step 1: leave-one-page-out on 9/c
pages = sorted({r['page'] for r in pair9c})
lopo = []
for p in pages:
    rest = [r for r in pair9c if r['page'] != p]
    la, lb = dir_vals(rest, '9', 'c', left)
    ra, rb = dir_vals(rest, '9', 'c', right)
    lopo.append({'page_removed': p, 'cases_removed': len(pair9c) - len(rest),
                 'n_9_to_c': len(la), 'n_c_to_9': len(lb),
                 'left_median_abs_diff': median_abs_diff(la, lb),
                 'right_median_abs_diff': median_abs_diff(ra, rb)})
step1_ok = all(x['left_median_abs_diff'] is not None and x['left_median_abs_diff'] >= 5
               and x['right_median_abs_diff'] is not None and x['right_median_abs_diff'] <= 2
               for x in lopo)
step1 = 'PAIR_9C_PAGE_GENERAL' if step1_ok else 'PAIR_9C_PAGE_DEPENDENT'

# Step 2: per-case left-edge sign consistency
la, lb = dir_vals(pair9c, '9', 'c', left)
assert len(la) == 11 and len(lb) == 20, (len(la), len(lb))
match_a = sum(1 for v in la if v < 0)
match_b = sum(1 for v in lb if v > 0)
rate_a = match_a / len(la)
rate_b = match_b / len(lb)
step2 = 'PAIR_9C_CASE_SIGN_CONSISTENT' if rate_a >= 0.70 and rate_b >= 0.70 else 'PAIR_9C_CASE_SIGN_MEDIAN_ONLY'

# Step 3: specificity vs 9-with-non-c and c-with-non-9
def group(name, exclude):
    cases = [r for r in dis if (r['a_label'] == name and r['b_label'] not in (name, exclude))
             or (r['b_label'] == name and r['a_label'] not in (name, exclude))]
    first = [r for r in cases if r['a_label'] == name]
    second = [r for r in cases if r['b_label'] == name]
    ld = median_abs_diff([left(r) for r in first], [left(r) for r in second])
    rd = median_abs_diff([right(r) for r in first], [right(r) for r in second])
    return {'cases': len(cases), 'name_first': len(first), 'name_second': len(second),
            'left_median_abs_diff': ld, 'right_median_abs_diff': rd,
            'pattern': bool(ld is not None and ld >= 5 and rd is not None and rd <= 2)}

g9 = group('9', 'c')
gc = group('c', '9')
if min(g9['name_first'], g9['name_second'], gc['name_first'], gc['name_second']) < 5:
    step3 = 'PAIR_9C_SPECIFICITY_UNDECIDABLE'
elif not g9['pattern'] and not gc['pattern']:
    step3 = 'PAIR_9C_PATTERN_SPECIFIC'
else:
    step3 = 'PAIR_9C_PATTERN_NOT_SPECIFIC'

out = {
 'gate': gate,
 'pair9c_all': len(pair9c),
 'step1_pages': pages,
 'step1_lopo': lopo,
 'step1_left_min': min(x['left_median_abs_diff'] for x in lopo if x['left_median_abs_diff'] is not None),
 'step1_left_max': max(x['left_median_abs_diff'] for x in lopo if x['left_median_abs_diff'] is not None),
 'step1_right_min': min(x['right_median_abs_diff'] for x in lopo if x['right_median_abs_diff'] is not None),
 'step1_right_max': max(x['right_median_abs_diff'] for x in lopo if x['right_median_abs_diff'] is not None),
 'step1_verdict': step1,
 'step2_left_values_9_to_c': la,
 'step2_left_values_c_to_9': lb,
 'step2_match_9_to_c': match_a,
 'step2_n_9_to_c': len(la),
 'step2_rate_9_to_c': rate_a,
 'step2_match_c_to_9': match_b,
 'step2_n_c_to_9': len(lb),
 'step2_rate_c_to_9': rate_b,
 'step2_verdict': step2,
 'step3_group_9_non_c': g9,
 'step3_group_c_non_9': gc,
 'step3_verdict': step3,
 'verdict': f'{step1} + {step2} + {step3}',
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
(base/'general9c-1356.json').write_text(text)
(base/'general9c-output-1356.txt').write_text(text)
print(text, end='')
