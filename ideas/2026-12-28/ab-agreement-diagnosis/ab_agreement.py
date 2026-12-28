#!/usr/bin/env python3
"""ab_agreement.py - every agreement number between reader A and reader B on the 20 held-out lines.

One command, no network, no randomness:

    python3 ab_agreement.py letters.csv letters-b.csv [--json ab-results.json]

Inputs are the files of branch letters-a-20261228 at commit 9251680 (letters.csv,
letters-b.csv). The pairing routine match_lines() is copied verbatim from
heldout_stats.py v3.13 (hash 9433d1e3...) so that the baseline reproduces exactly.

What it prints:
  A. baseline (the published number) and its reproduction check
  B. T1 - how much of the gap a better pairing could close (label-aware ceiling)
  C. T2 - box-edge test (agreement on pairs whose box edges agree within 3 px)
  D. T3 - unit test (per-line counts, box overlap multiplicity, overlap pairing)
  E. T4 - reading test (both-named agreement, chance, kappa, confusion matrix)
  F. leave-one-line-out (influence of every single line)
  G. verdict lines computed from the pre-registered rules in
     PREREG-ab-agreement-2026-12-28.md

No label, box or line is changed by this script.
"""
import csv, sys, json, math, collections, argparse

NAMES = ['c', '9', 'o', '8', '4', 'H', '2', 'a', 'w', 'u', 'd']
TOL_W = 0.6          # same as heldout_stats v3.13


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


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def match_lines(a, b, labaware=False):
    """heldout_stats.py v3.13 match_lines, plus an optional label-aware variant.

    Max cardinality first, then minimum total |centre difference|; monotone DP,
    tolerance 2*0.6*median width in centre units. labaware=True maximises label
    agreement first (the ceiling of any monotone one-to-one pairing).
    """
    if not a or not b:
        return [], list(a), list(b)
    widths = sorted(r['x1'] - r['x0'] for r in a)
    tol2 = 2 * TOL_W * widths[len(widths) // 2]
    A = sorted(a, key=lambda r: r['x0'] + r['x1'])
    B = sorted(b, key=lambda r: r['x0'] + r['x1'])
    ca = [r['x0'] + r['x1'] for r in A]
    cb = [r['x0'] + r['x1'] for r in B]
    n, m = len(A), len(B)
    best = [[(0, 0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            cand = max(best[i + 1][j], best[i][j + 1])
            d = abs(ca[i] - cb[j])
            if d <= tol2:
                ag, mm, cc = best[i + 1][j + 1]
                gain = 1 if (labaware and A[i]['base'] == B[j]['base']) else 0
                alt = (ag + gain, mm + 1, cc - d) if labaware else (ag, mm + 1, cc - d)
                if alt > cand:
                    cand = alt
            best[i][j] = cand
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        d = abs(ca[i] - cb[j])
        ag, mm, cc = best[i + 1][j + 1]
        gain = 1 if (labaware and A[i]['base'] == B[j]['base']) else 0
        alt = (ag + gain, mm + 1, cc - d) if labaware else (ag, mm + 1, cc - d)
        if d <= tol2 and alt == best[i][j]:
            pairs.append((A[i], B[j])); i += 1; j += 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    ua = {id(x) for x, _ in pairs}
    ub = {id(y) for _, y in pairs}
    return pairs, [r for r in a if id(r) not in ua], [r for r in b if id(r) not in ub]


def overlap_pair(a, b):
    """Alternative pairing: each A box takes the B box with the largest x-overlap,
    accepted when the overlap covers >=50% of the smaller box."""
    out = []
    for x in a:
        besty, bestov = None, 0
        for y in b:
            ov = min(x['x1'], y['x1']) - max(x['x0'], y['x0'])
            if ov > bestov:
                besty, bestov = y, ov
        if besty is not None and bestov >= 0.5 * min(x['x1'] - x['x0'], besty['x1'] - besty['x0']):
            out.append((x, besty))
    return out


def agree(pairs):
    return sum(1 for x, y in pairs if x['base'] == y['base'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('letters_a'); ap.add_argument('letters_b')
    ap.add_argument('--json')
    a = ap.parse_args()
    A = load(a.letters_a); B = load(a.letters_b)
    LA, LB = by_line(A), by_line(B)
    lines = sorted(set(LA) & set(LB))
    R = {'input': {'letters_a_rows': len(A), 'letters_b_rows': len(B), 'lines': len(lines)}}

    # ---- A. baseline
    pairs = []
    per = []
    for k in lines:
        p, ua, ub = match_lines(LA[k], LB[k])
        pairs += p
        per.append({'page': k[0], 'line': k[1], 'n_a': len(LA[k]), 'n_b': len(LB[k]),
                    'pairs': len(p), 'unmatched_a': len(ua), 'unmatched_b': len(ub),
                    'agree': agree(p)})
    n_pairs, n_ag = len(pairs), agree(pairs)
    lo, hi = wilson(n_ag, n_pairs)
    R['A_baseline'] = {'pairs': n_pairs, 'agree': n_ag, 'share': n_ag / n_pairs,
                       'ci95': [lo, hi], 'unmatched_a': sum(p['unmatched_a'] for p in per),
                       'unmatched_b': sum(p['unmatched_b'] for p in per), 'per_line': per}
    print('A. BASELINE  pairs %d  agree %d  = %.4f  [%.4f, %.4f]' % (n_pairs, n_ag, n_ag / n_pairs, lo, hi))
    print('   unmatched A %d / %d  (%.1f%%),  unmatched B %d / %d  (%.1f%%)'
          % (sum(p['unmatched_a'] for p in per), len(A), 100 * sum(p['unmatched_a'] for p in per) / len(A),
             sum(p['unmatched_b'] for p in per), len(B), 100 * sum(p['unmatched_b'] for p in per) / len(B)))

    # ---- B. T1 pairing ceiling
    cp, cag = 0, 0
    for k in lines:
        p, _, _ = match_lines(LA[k], LB[k], labaware=True)
        cp += len(p); cag += agree(p)
    R['B_T1_ceiling'] = {'pairs': cp, 'agree': cag, 'share': cag / cp, 'gain_points': 100 * (cag / cp - n_ag / n_pairs)}
    print('B. T1 pairing ceiling (best possible monotone 1-1 pairing): %d/%d = %.4f  gain %+.1f points'
          % (cag, cp, cag / cp, 100 * (cag / cp - n_ag / n_pairs)))
    sweep = []
    for tm in (0.3, 0.45, 0.6, 0.9, 1.2, 2.0):
        globals()['TOL_W'] = tm
        ps = []
        for k in lines:
            ps += match_lines(LA[k], LB[k])[0]
        sweep.append({'tol_widths': tm, 'pairs': len(ps), 'agree': agree(ps), 'share': agree(ps) / len(ps)})
        print('   tol %.2f w: pairs %4d agree %3d %.4f' % (tm, len(ps), agree(ps), agree(ps) / len(ps)))
    globals()['TOL_W'] = 0.6
    R['B_T1_tolerance_sweep'] = sweep

    # ---- C. T2 box edges
    d0 = [abs(x['x0'] - y['x0']) for x, y in pairs]
    d1 = [abs(x['x1'] - y['x1']) for x, y in pairs]
    def q(v, f):
        s = sorted(v); return s[min(len(s) - 1, int(f * (len(s) - 1)))]
    tight = [(x, y) for x, y in pairs if abs(x['x0'] - y['x0']) <= 3 and abs(x['x1'] - y['x1']) <= 3]
    R['C_T2_box'] = {'dx0_median': q(d0, .5), 'dx0_p90': q(d0, .9), 'dx1_median': q(d1, .5), 'dx1_p90': q(d1, .9),
                     'tight_n': len(tight), 'tight_agree': agree(tight),
                     'tight_share': agree(tight) / len(tight) if tight else None,
                     'gain_points': 100 * (agree(tight) / len(tight) - n_ag / n_pairs) if tight else None}
    print('C. T2 box edges: |dx0| median %d p90 %d ; |dx1| median %d p90 %d' % (q(d0, .5), q(d0, .9), q(d1, .5), q(d1, .9)))
    print('   pairs with |dx0|,|dx1| <= 3 px: %d, agree %d = %.4f  gain %+.1f points'
          % (len(tight), agree(tight), agree(tight) / len(tight), 100 * (agree(tight) / len(tight) - n_ag / n_pairs)))
    signed = [x['x0'] - y['x0'] for x, y in pairs]
    R['C_T2_signed'] = {'mean': sum(signed) / len(signed), 'median': q(signed, .5), 'p10': q(signed, .1), 'p90': q(signed, .9)}

    # ---- D. T3 units
    cnt = [{'page': p['page'], 'line': p['line'], 'n_a': p['n_a'], 'n_b': p['n_b'],
            'diff': abs(p['n_a'] - p['n_b'])} for p in per]
    mean_diff = sum(c['diff'] for c in cnt) / len(cnt)
    multi = 0
    for k in lines:
        bs = sorted(LB[k], key=lambda r: r['x0'])
        for x in sorted(LA[k], key=lambda r: r['x0']):
            ov = [y for y in bs if min(x['x1'], y['x1']) > max(x['x0'], y['x0'])]
            if len(ov) > 1:
                multi += 1
    op = []
    for k in lines:
        op += overlap_pair(LA[k], LB[k])
    R['D_T3_units'] = {'mean_abs_count_diff': mean_diff, 'max_abs_count_diff': max(c['diff'] for c in cnt),
                       'per_line_counts': cnt,
                       'a_boxes_with_2plus_b': multi, 'a_boxes': len(A),
                       'overlap_pairs': len(op), 'overlap_agree': agree(op),
                       'overlap_share': agree(op) / len(op)}
    print('D. T3 units: mean |nA-nB| per line %.1f (max %d of 20 lines)' % (mean_diff, max(c['diff'] for c in cnt)))
    print('   A boxes containing >=2 B boxes: %d / %d (%.1f%%)' % (multi, len(A), 100 * multi / len(A)))
    print('   overlap pairing (not centre): %d pairs, agree %d = %.4f' % (len(op), agree(op), agree(op) / len(op)))

    # ---- E. T4 reading
    both = [(x, y) for x, y in pairs if x['base'] != 'NC' and y['base'] != 'NC']
    bothnc = [(x, y) for x, y in pairs if x['base'] == 'NC' and y['base'] == 'NC']
    one_nc = [(x, y) for x, y in pairs if (x['base'] == 'NC') != (y['base'] == 'NC')]
    cA = collections.Counter(x['base'] for x, y in both)
    cB = collections.Counter(y['base'] for x, y in both)
    labs = sorted(set(cA) | set(cB))
    po = agree(both) / len(both)
    pe = sum((cA[l] / len(both)) * (cB[l] / len(both)) for l in labs)
    kappa = (po - pe) / (1 - pe)
    blo, bhi = wilson(agree(both), len(both))
    conf_c = [(x, y) for x, y in pairs if x['conf'] == 'c' and y['conf'] == 'c']
    cm = collections.Counter((x['base'], y['base']) for x, y in both)
    loop = {'c', '9', 'o', '8', '4'}
    within_loop = sum(n for (u, v), n in cm.items() if u != v and u in loop and v in loop)
    cross = sum(n for (u, v), n in cm.items() if u != v) - within_loop
    R['E_T4_reading'] = {'both_named': len(both), 'both_named_agree': agree(both), 'both_named_share': po,
                         'both_named_ci95': [blo, bhi], 'both_nc': len(bothnc), 'one_nc': len(one_nc),
                         'chance': pe, 'kappa': kappa,
                         'both_conf_c': len(conf_c), 'both_conf_c_agree': agree(conf_c),
                         'both_conf_c_share': agree(conf_c) / len(conf_c) if conf_c else None,
                         'confusion': {('%s>%s' % k2): v for k2, v in cm.items()},
                         'disagreements_within_loop5': within_loop, 'disagreements_cross': cross,
                         'a_dist': dict(cA), 'b_dist': dict(cB)}
    print('E. T4 reading: both named %d, agree %d = %.4f [%.4f, %.4f]' % (len(both), agree(both), po, blo, bhi))
    print('   both NC %d, one NC %d ; chance %.4f ; kappa %.4f' % (len(bothnc), len(one_nc), pe, kappa))
    print('   both confident (conf=c): %d pairs, agree %d = %.4f'
          % (len(conf_c), agree(conf_c), agree(conf_c) / len(conf_c) if conf_c else 0))
    print('   of %d disagreements, %d (%.0f%%) are inside {c,9,o,8,4}, %d cross to H/2'
          % (len(both) - agree(both), within_loop, 100 * within_loop / (len(both) - agree(both)), cross))
    print('   confusion A>B: ' + ', '.join('%s=%d' % (k2, v) for k2, v in cm.most_common(12)))

    # ---- F. leave one line out
    loo = []
    for k in lines:
        ps = []
        for k2 in lines:
            if k2 == k:
                continue
            ps += match_lines(LA[k2], LB[k2])[0]
        loo.append({'dropped': '%s:%d' % k, 'pairs': len(ps), 'agree': agree(ps), 'share': agree(ps) / len(ps)})
    R['F_leave_one_out'] = loo
    print('F. leave-one-line-out: ' + ', '.join('%s %.4f' % (d['dropped'], d['share']) for d in loo))

    # ---- G. verdicts from the pre-registered rules
    gain_pair = 100 * (cag / cp - n_ag / n_pairs)
    gain_box = 100 * (agree(tight) / len(tight) - n_ag / n_pairs) if tight else 0
    v = {
        'T1_pairing_is_cause': gain_pair >= 5.0,
        'T1_gain_points': round(gain_pair, 2),
        'T2_box_is_cause': gain_box >= 10.0,
        'T2_gain_points': round(gain_box, 2),
        'T4_reading_unstable': (po < 0.60),
        'T4_reading_share': round(po, 4),
        'kappa': round(kappa, 4),
    }
    if v['T1_pairing_is_cause'] or v['T2_box_is_cause']:
        v['verdict'] = 'PAIRING_OR_BOX'
    elif v['T4_reading_unstable']:
        v['verdict'] = 'READING'
    else:
        v['verdict'] = 'NONE'
    R['G_verdict'] = v
    print('G. VERDICT: %s  (T1 gain %+.1f pts <5 -> pairing not the cause; T2 gain %+.1f pts <10 -> box edges not the cause; both-named %.4f < 0.60 -> reading unstable)'
          % (v['verdict'], gain_pair, gain_box, po))

    if a.json:
        json.dump(R, open(a.json, 'w'), indent=1, sort_keys=True)
        print('written %s' % a.json)


if __name__ == '__main__':
    main()
