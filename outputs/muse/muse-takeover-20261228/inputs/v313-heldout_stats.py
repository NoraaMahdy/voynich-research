#!/usr/bin/env python3
"""heldout_stats.py - pre-registered analysis for the held-out shape test (2026-12-27).

Reads letters.csv (reader A), letters-b.csv (reader B), manual.csv (the 50-line reference)
and boxes.csv (the sample definition).
Writes results.json next to letters.csv and prints a short summary.
No network, no image access, no other input. Seed and draw count are fixed here.
"""
import csv, json, random, collections, math, sys

NAMES = ['c', '9', 'o', '8', '4', 'a', 'H', '2', 'w', 'u', 'd']
# NC = a mark the locked visual key gives no applicable cue for (a, w, u, d, conf=u,
# ambiguous / merged / overlapping ink). Registered label, never a shape name.
# Every mark gets a row, so NC stays in the count and in the coverage denominator.
NC = 'NC'
# The names the locked visual key (visual-key-v4, sha256 d7b991b9...) gives a positive cue
# for. V2 compares the two sides on this support only: a, w, u and d are outside the key's
# coverage, so the new read can never produce them (they become NC), and leaving them in
# the reference side would compare a distribution against one it cannot produce.
KEY_COVERED = ['c', '9', 'o', '8', '4', 'H', '2']
UNCOVERED_NAMES = ['a', 'w', 'u', 'd']
LINES_PER_PAGE = 5
XMIN = 200          # letters start at the box's left edge; the right bound comes from boxes.csv per page
SEED = 20261227
DRAWS = 10000
REF_ROWS, REF_LINES, REF_PAGES = 2132, 50, 7


def load(path):
    out = []
    for r in csv.DictReader(open(path, newline='')):
        lab = r['label'].strip()
        out.append(dict(page=r['page'].strip(), line=int(r['line']), idx=int(r['idx']),
                        label=lab, base=lab.rstrip('?'), x0=int(r['x0']), x1=int(r['x1']),
                        conf=r['conf'].strip()))
    return out


def by_line(rows):
    d = collections.defaultdict(list)
    for r in rows:
        d[(r['page'], r['line'])].append(r)
    return d


def tvd(ca, cb, keys):
    na = sum(ca[k] for k in keys); nb = sum(cb[k] for k in keys)
    if na == 0 or nb == 0:
        return None
    return 0.5 * sum(abs(ca[k] / na - cb[k] / nb) for k in keys)


def pct_rank(obs, draws):
    lo = sum(1 for v in draws if v <= obs)
    return lo / len(draws)


def pctl(draws, p):
    s = sorted(draws); k = int(round(p * (len(s) - 1)))
    return s[k]


def wilson(k, n, z=1.96):
    """95% Wilson interval for k successes in n trials."""
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def match_lines(a, b):
    """Optimal one-to-one matching of letters by centre.

    Max cardinality first, then minimum total |difference|. Exact for 1-D
    absolute distance: the optimal assignment never crosses, so a DP over the
    two centre-sorted sequences gives the optimum. Greedy nearest is not
    optimal: with tol2 = 24, A = [40,60],[60,80] and B = [20,40],[50,70],
    greedy matches 1 pair and this matches 2.
    """
    if not a or not b:
        return [], list(a), list(b)
    widths = sorted(r['x1'] - r['x0'] for r in a)
    tol2 = 2 * 0.6 * widths[len(widths) // 2]
    A = sorted(a, key=lambda r: r['x0'] + r['x1'])
    B = sorted(b, key=lambda r: r['x0'] + r['x1'])
    ca = [r['x0'] + r['x1'] for r in A]
    cb = [r['x0'] + r['x1'] for r in B]
    n, m = len(A), len(B)
    best = [[(0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            cand = best[i + 1][j] if best[i + 1][j] >= best[i][j + 1] else best[i][j + 1]
            d = abs(ca[i] - cb[j])
            if d <= tol2:
                mm, cc = best[i + 1][j + 1]
                alt = (mm + 1, cc - d)
                if alt > cand:
                    cand = alt
            best[i][j] = cand
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        d = abs(ca[i] - cb[j])
        mm, cc = best[i + 1][j + 1]
        if d <= tol2 and (mm + 1, cc - d) == best[i][j]:
            pairs.append((A[i], B[j])); i += 1; j += 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    ua = {id(x) for x, _ in pairs}
    ub = {id(y) for _, y in pairs}
    return pairs, [r for r in a if id(r) not in ua], [r for r in b if id(r) not in ub]


def compare_readers(A, B):
    lines = sorted(set(A) & set(B))
    per_line, all_pairs = [], []
    for key in lines:
        a = sorted(A[key], key=lambda r: r['idx'])
        b = sorted(B[key], key=lambda r: r['idx'])
        pairs, un_a, un_b = match_lines(a, b)
        all_pairs.extend(pairs)
        per_line.append({'page': key[0], 'line': key[1], 'n_a': len(a), 'n_b': len(b),
                         'matched': len(pairs), 'unmatched_a': len(un_a), 'unmatched_b': len(un_b),
                         'label_agree': sum(1 for x, y in pairs if x['base'] == y['base'])})
    d0 = sorted(abs(x['x0'] - y['x0']) for x, y in all_pairs)
    d1 = sorted(abs(x['x1'] - y['x1']) for x, y in all_pairs)
    def q(v, f):
        return v[min(len(v) - 1, int(f * (len(v) - 1)))] if v else None
    w = None
    if A:
        ws = sorted(r['x1'] - r['x0'] for rows in A.values() for r in rows)
        w = ws[len(ws) // 2]
    res = {'lines': len(lines), 'pairs': len(all_pairs),
            'letters_a': sum(p['n_a'] for p in per_line), 'letters_b': sum(p['n_b'] for p in per_line),
            'label_agree': sum(p['label_agree'] for p in per_line),
            'label_agree_share': (sum(p['label_agree'] for p in per_line) / len(all_pairs)) if all_pairs else None,
            'unmatched_a': sum(p['unmatched_a'] for p in per_line),
            'unmatched_b': sum(p['unmatched_b'] for p in per_line),
            'dx0_median': q(d0, .5), 'dx0_p90': q(d0, .9), 'dx0_max': d0[-1] if d0 else None,
            'dx1_median': q(d1, .5), 'dx1_p90': q(d1, .9), 'dx1_max': d1[-1] if d1 else None,
            'within_10px_x0': sum(1 for v in d0 if v <= 10), 'within_10px_x1': sum(1 for v in d1 if v <= 10),
            'median_letter_width': w, 'per_line': per_line}
    return res


def main(letters_path, manual_path, newshapes_path, boxes_path, letters_b_path):
    fails = []
    new = load(letters_path)
    ref = load(manual_path)
    new_lines = by_line(new)
    ref_lines = by_line(ref)
    box_rows = list(csv.DictReader(open(boxes_path, newline='')))
    sample = [(r['page'].strip(), int(r['line'])) for r in box_rows]
    SAMPLE = set(sample)
    # G4's right bound is the page's own x1 from boxes.csv, not a fixed number: a page whose
    # text runs past 2350 has x1 above it, and its letters are allowed to reach that x1 + 40.
    BOXX = {(r['page'].strip(), int(r['line'])): (int(r['x0']), int(r['x1'])) for r in box_rows}
    PAGES = sorted({p for p, _ in sample})
    newB = load(letters_b_path)
    linesB = by_line(newB)
    cn = collections.Counter(r['base'] for r in new)
    n = len(new)
    n_nc = cn.get(NC, 0)
    n_new = sum(v for k, v in cn.items() if k not in NAMES and k != NC)
    n_out = n_nc + n_new
    n_covered = n - n_nc

    # ---- gates: stop before any statistic if one fails
    if sorted(new_lines) != sorted(SAMPLE):
        fails.append('G1 (page,line) set in letters.csv != boxes.csv')
    if sorted(linesB) != sorted(SAMPLE):
        fails.append('G7 (page,line) set in letters-b.csv != boxes.csv')
    for p in PAGES:
        ls = sorted(l for (pp, l) in new_lines if pp == p)
        if ls != list(range(LINES_PER_PAGE)):
            fails.append('G2 %s lines %s' % (p, ls))
    for key, rows in new_lines.items():
        idx = sorted(r['idx'] for r in rows)
        if idx != list(range(len(idx))):
            fails.append('G3 idx not contiguous %s' % (key,))
    for r in new:
        if not r['x0'] < r['x1']:
            fails.append('G4 x0>=x1 %s L%s i%s' % (r['page'], r['line'], r['idx']))
        bx0, bx1 = BOXX[(r['page'], r['line'])]
        if r['x1'] > bx1 + 40 or r['x0'] < bx0 - 40:
            fails.append('G4 x outside the page box %d..%d +-40 %s L%s i%s'
                         % (bx0, bx1, r['page'], r['line'], r['idx']))
    declared = set()
    if newshapes_path:
        try:
            for r in csv.DictReader(open(newshapes_path, newline='')):
                declared.add(r['name'].strip())
        except FileNotFoundError:
            pass
    for r in new:
        b = r['base']
        if b in NAMES:
            continue
        if b == NC:
            continue                      # G5 exception: NC is a registered label, not a shape
        if not (b.startswith('N') and b[1:].isdigit()):
            fails.append('G5 undeclared label "%s" %s L%s i%s' % (r['label'], r['page'], r['line'], r['idx']))
        elif b not in declared:
            fails.append('G5 label %s missing from new-shapes.csv' % b)
    for r in new:
        if r['base'] == NC and r['conf'] != 'u':
            fails.append('G5b NC with conf=%s %s L%s i%s' % (r['conf'], r['page'], r['line'], r['idx']))
        if r['base'] == NC and r['label'] != NC:
            fails.append('G5b NC carries a suffix "%s" %s L%s i%s' % (r['label'], r['page'], r['line'], r['idx']))
    for key in sorted(SAMPLE):
        if len(new_lines.get(key, [])) == 0:
            fails.append('G8 no letters.csv rows for %s L%s' % key)
        if len(linesB.get(key, [])) == 0:
            fails.append('G8 no letters-b.csv rows for %s L%s' % key)
    if n_covered == 0:
        fails.append('V1 no covered marks: every mark is NC, nothing can be judged')
    if sum(cn.get(k, 0) for k in KEY_COVERED) == 0:
        fails.append('V2 no marks on the key support: nothing to compare against the 50 lines')
    if len(ref) != REF_ROWS or len(ref_lines) != REF_LINES or len({r['page'] for r in ref}) != REF_PAGES:
        fails.append('G6 manual.csv shape %d rows / %d lines / %d pages' % (
            len(ref), len(ref_lines), len({r['page'] for r in ref})))
    ref_names = {r['base'] for r in ref}
    if ref_names != set(NAMES):
        fails.append('G6 manual.csv labels %s' % sorted(ref_names))

    res = {'seed': SEED, 'draws': DRAWS, 'names': NAMES, 'pages': PAGES,
           'n_letters_new': len(new), 'n_lines_new': len(new_lines),
           'n_letters_ref': len(ref), 'n_lines_ref': len(ref_lines)}

    if fails:
        res['gate'] = 'FAIL'
        res['failures'] = fails
        json.dump(res, open('results.json', 'w'), ensure_ascii=False, indent=1)
        print('GATE FAIL - no statistic computed')
        for f in fails:
            print(' -', f)
        return 2

    res['gate'] = 'PASS'
    keys = [k for k in (NAMES + sorted({r['base'] for r in new if r['base'] not in NAMES})) if k != NC]
    cr = collections.Counter(r['base'] for r in ref)

    # ---- V1 coverage
    # n_out = every mark whose name is outside the eleven. Two parts, and the verdict
    # uses only one: NC marks were not nameable in this round, so they are not evidence
    # of a new shape. Keeping them inside n_out keeps them counted.
    per_label = {}
    for k in keys:
        if k == NC:
            continue
        k_cnt = cn.get(k, 0)
        lo, hi = wilson(k_cnt, n_covered)
        per_label[k] = {'count': k_cnt, 'share': k_cnt / n_covered, 'ci95': [lo, hi]}
    new_detail = {}
    for k in keys:
        if k in NAMES:
            continue
        lines = sorted({(r['page'], r['line']) for r in new if r['base'] == k})
        new_detail[k] = {'count': cn.get(k, 0),
                         'lines': ['%s_L%d' % ln for ln in lines],
                         'status': 'named' if len(lines) >= 2 else 'one-off'}
    nc_lo, nc_hi = wilson(n_nc, n)
    res['V1'] = {
        'n_total': n,
        'n_out': n_out,
        'n_out_nc': n_nc,
        'n_out_new': n_new,
        'n_covered': n_covered,
        'nc_share_of_all_marks': n_nc / n,
        'nc_ci95': [nc_lo, nc_hi],
        'coverage_share': n_covered / n,
        'verdict_scope': 'covered marks only (n_covered); NC marks are counted but not judged',
        'per_label': per_label,
        'per_page': {p: dict(collections.Counter(r['base'] for r in new if r['page'] == p)) for p in PAGES},
        'uncertain': sum(1 for r in new if r['label'].endswith('?') or r['conf'] == 'u'),
        'verdict': 'NO_NEW_SHAPE' if n_new == 0 else 'NEW_SHAPE_PRESENT',
        'new_shapes': new_detail,
        'detection_floor_p95': 1 - 0.05 ** (1.0 / n_covered),
        'claim_rule': 'p >= 3/n_covered (NC marks are not judged, so not in the denominator)',
        'claim_max_share': 3.0 / n_covered,
        'claim_max_pct': 300.0 / n_covered,
        'per_line_letters': {('%s_L%d' % k): len(v) for k, v in sorted(new_lines.items())},
    }

    # ---- V2 distribution against the 50 lines, two nulls
    v2_keys = [k for k in keys if k in KEY_COVERED]
    v2_n = sum(cn.get(k, 0) for k in v2_keys)
    v2_ref_n = sum(cr.get(k, 0) for k in v2_keys)
    obs = tvd(cn, cr, v2_keys)
    ref_pool = [ref_lines[k] for k in sorted(ref_lines)]
    ref_pages = sorted({r['page'] for r in ref})
    rng = random.Random(SEED)
    nullA, nullB = [], []
    for _ in range(DRAWS):
        pick = [rng.choice(ref_pool) for _ in range(len(new_lines))]
        c = collections.Counter(r['base'] for ln in pick for r in ln)
        nullA.append(tvd(c, cr, v2_keys))
    for _ in range(DRAWS):
        pick = []
        for _ in range(len(PAGES)):
            pg = rng.choice(ref_pages)
            ls = [ref_lines[k] for k in sorted(ref_lines) if k[0] == pg]
            for _ in range(LINES_PER_PAGE):
                pick.append(rng.choice(ls))
        c = collections.Counter(r['base'] for ln in pick for r in ln)
        nullB.append(tvd(c, cr, v2_keys))
    pA, pB = pct_rank(obs, nullA), pct_rank(obs, nullB)
    if pA <= 0.975 and pB <= 0.975:
        verdict2 = 'CONSISTENT'
    elif pA > 0.975 and pB > 0.975:
        verdict2 = 'DIFFERS'
    else:
        verdict2 = 'INCONCLUSIVE_BETWEEN_NULLS'
    contrib = sorted(((k, abs(cn.get(k, 0) / v2_n - cr.get(k, 0) / v2_ref_n)) for k in v2_keys),
                     key=lambda t: -t[1])[:3]
    res['V2'] = {'tvd_basis': 'same support on both sides: the seven names the key covers (c 9 o 8 4 H 2), '
                              'both sides renormalised; a w u d and NC and N<k> excluded',
                 'tvd_support': v2_keys,
                 'n_new_marks_on_support': v2_n,
                 'n_ref_marks_on_support': v2_ref_n,
                 'excluded_from_ref': {k: cr.get(k, 0) for k in UNCOVERED_NAMES},
                 'n_nc_excluded': n_nc,
                 'n_new_excluded': n_new,
                 'observed_tvd': obs,
                 'nullA_line': {'median': pctl(nullA, .5), 'p025': pctl(nullA, .025), 'p975': pctl(nullA, .975), 'rank': pA},
                 'nullB_page': {'median': pctl(nullB, .5), 'p025': pctl(nullB, .025), 'p975': pctl(nullB, .975), 'rank': pB},
                 'top_contributors': contrib,
                 'ref_share': {k: cr.get(k, 0) / v2_ref_n for k in v2_keys},
                 'verdict': verdict2}

    res['readers'] = compare_readers(new_lines, linesB)

    json.dump(res, open('results.json', 'w'), ensure_ascii=False, indent=1)
    print('gate PASS  marks %d  lines %d  outside11 %d (NC %d + new %d)  covered %d  coverage %.4f'
          % (n, len(new_lines), n_out, n_nc, n_new, n_covered, n_covered / n))
    print('NC %d of %d marks = %.4f [%.4f, %.4f] recorded, not judged' % (
        n_nc, n, n_nc / n, res['V1']['nc_ci95'][0], res['V1']['nc_ci95'][1]))
    r = res['readers']
    print('readers: A %d letters, B %d letters, %d lines; matched %d pairs (A unmatched %d, B unmatched %d)'
          % (r['letters_a'], r['letters_b'], r['lines'], r['pairs'], r['unmatched_a'], r['unmatched_b']))
    if r['pairs']:
        print('  label agreement %d/%d = %.4f' % (r['label_agree'], r['pairs'], r['label_agree_share']))
        print('  |dx0| median %s p90 %s max %s ; |dx1| median %s p90 %s max %s (px)'
              % (r['dx0_median'], r['dx0_p90'], r['dx0_max'], r['dx1_median'], r['dx1_p90'], r['dx1_max']))
        print('  within 10 px: x0 %d/%d, x1 %d/%d' % (r['within_10px_x0'], r['pairs'], r['within_10px_x1'], r['pairs']))
    print('readers: raw measures only, no reference, no pass/fail (protocol 2.10)')
    print('  per line: page_Lk  nA  nB  matched  unmatchedA  unmatchedB  agree')
    for pl in r['per_line']:
        print('    %s_L%d  %d  %d  %d  %d  %d  %d' % (pl['page'], pl['line'], pl['n_a'], pl['n_b'],
                                                       pl['matched'], pl['unmatched_a'], pl['unmatched_b'], pl['label_agree']))
    print('V1', res['V1']['verdict'], ' (covered marks only)  detection floor p95 %.4f%%' % (100 * res['V1']['detection_floor_p95']))
    print('claim: n_covered=%d allows "no new shape above %.4f%%" (3/n_covered), among covered marks only;'
          ' no claim tighter than that' % (n_covered, 300.0 / n_covered))
    for k, d in res['V1']['new_shapes'].items():
        print('  new shape %s: count %d, lines %d -> %s' % (k, d['count'], len(d['lines']), d['status']))
    print('V2 basis: seven covered names on both sides (a w u d dropped from the reference: %s); '
          'NC %d and N<k> %d excluded' % (
              ', '.join('%s=%d' % (k, cr.get(k, 0)) for k in UNCOVERED_NAMES), n_nc, n_new))
    print('V2 tvd %.4f  nullA %.4f [%.4f,%.4f] rank %.3f  nullB %.4f [%.4f,%.4f] rank %.3f  -> %s' % (
        obs, pctl(nullA, .5), pctl(nullA, .025), pctl(nullA, .975), pA,
        pctl(nullB, .5), pctl(nullB, .025), pctl(nullB, .975), pB, verdict2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[4], sys.argv[5]))
