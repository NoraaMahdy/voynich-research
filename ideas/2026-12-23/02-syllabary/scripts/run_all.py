#!/usr/bin/env python3
# AUTHOR: Instinct
# -*- coding: utf-8 -*-
"""run_all.py — idea 02 (syllabary): controls first, then the manuscript.

Usage (from the repository root):
    python3 ideas/2026-12-23/02-syllabary/scripts/run_all.py --repo-root .

Writes results/controls.json, results/voynich.json and results/run.log.
Reads only: no manuscript file is written or generated from.
"""
import argparse
import collections
import importlib.util
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv_grid as cg  # noqa: E402


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def units_from_words(bar5, words):
    """Replicate bar5's greedy merge and return the full unit counter.

    The loop is the one in outputs/step2/bar5-reimpl-2026-12-22.py::measure,
    reproduced only to expose the full inventory; the result is checked against
    measure() and the run stops if they disagree.
    """
    wl = [bar5.tokenize(w) for w in words]
    wl = [w for w in wl if w]
    alpha = collections.Counter(u for w in wl for u in w)
    n_shapes = sum(alpha.values())
    stock = len(alpha)
    h_shape = bar5.entropy(alpha)
    lg = math.log2(stock)

    def cost(units):
        c = collections.Counter(units)
        n = sum(c.values())
        h = bar5.entropy(c)
        return n * h + sum(len(u) * lg for u in c), h, n, c

    cur = wl
    L, H, n, c = cost([u for w in cur for u in w])
    merges = 0
    while merges < bar5.MAX_MERGES:
        pairs = collections.Counter()
        for w in cur:
            for i in range(len(w) - 1):
                pairs[(w[i], w[i + 1])] += 1
        if not pairs:
            break
        best = pairs.most_common(1)[0][0]
        if len(best[0]) + len(best[1]) > bar5.MAX_UNIT_LEN:
            break
        new = []
        for w in cur:
            out, i = [], 0
            while i < len(w):
                if i < len(w) - 1 and w[i] == best[0] and w[i + 1] == best[1]:
                    out.append(best[0] + best[1])
                    i += 2
                else:
                    out.append(w[i])
                    i += 1
            new.append(out)
        units = [u for w in new for u in w]
        L2, H2, n2, c2 = cost(units)
        if L2 < L - 1e-12:
            cur, L, H, n, c = new, L2, H2, n2, c2
            merges += 1
        else:
            break

    ref = bar5.measure(words)
    if (len(c) != ref['unit_stock'] or merges != ref['merges']
            or n != ref['units'] or n_shapes != ref['shapes']):
        raise SystemExit('STOP: replicated merge disagrees with bar5.measure(): %r vs %r'
                         % ({'stock': len(c), 'merges': merges, 'units': n, 'shapes': n_shapes}, ref))
    return {'counter': c, 'merges': merges, 'units': n, 'shapes': n_shapes,
            'shape_stock': stock, 'H_shape': h_shape, 'H_unit': H,
            'delta_frac': (h_shape - H * n / float(n_shapes)) / h_shape, 'top': c.most_common(12)}


def syllabify(shapes, vowels):
    """Road 2 rule (fixed before this run): maximal onset, no internal codas.

    Every vowel shape opens a syllable; the consonants since the previous vowel
    form its onset; consonants after the last vowel are the word-final coda.
    """
    out, cur = [], []
    for s in shapes:
        cur.append(s)
        if s in vowels:
            out.append(''.join(cur))
            cur = []
    if cur:
        if out:
            out[-1] += ''.join(cur)
        else:
            out.append(''.join(cur))
    return out


def resyllab_report(words_shapes, vowels, label, reference=None):
    syl = [syllabify(w, vowels) for w in words_shapes]
    cnt = collections.Counter(s for w in syl for s in w)
    toks = sum(cnt.values())
    order = cnt.most_common()
    cum = 0
    need95 = None
    top52 = None
    for i, (s, c) in enumerate(order, 1):
        cum += c
        if need95 is None and cum / float(toks) >= 0.95:
            need95 = i
        if i == 52:
            top52 = round(cum / float(toks), 4)
    rec = None
    if reference is not None:
        got = set(cnt)
        rec = {'reference_types': len(reference),
               'recovered_in_reference': len(got & reference),
               'recovered_not_in_reference': sorted(got - reference)[:20],
               'reference_not_recovered': sorted(reference - got)[:20]}
    return {'label': label, 'words': len(syl), 'syllables': toks,
            'types': len(cnt), 'types_for_95pct': need95,
            'top52_coverage': top52,
            'mean_syllables_per_word': round(toks / float(len(syl)), 4),
            'top10': [s for s, _ in order[:10]],
            'recovery': rec}


def known_check(counts, known, vowels):
    """Compare the corpus sign inventory with the Unicode (published) inventory."""
    corpus = set(counts)
    outside = sorted(corpus - set(known))
    missing = sorted(set(known) - corpus)
    inside = {v: counts[v] for v in corpus if v in known}
    grid_all = cg.grid_report({tuple(v): n for v, n in counts.items()}, vowels, label='corpus')
    grid_std = cg.grid_report({tuple(v): n for v, n in inside.items()}, vowels, label='standard-only')
    return {
        'known_inventory_size': len(known),
        'corpus_values': len(corpus),
        'corpus_values_outside_known': outside,
        'known_values_not_in_corpus': missing,
        'grid_on_standard_only': grid_std,
        'grid_on_corpus': grid_all,
    }


def filter_syllabic(words):
    """Keep only words whose every sign passes the syllabogram filter (ت٢)."""
    out = []
    for w in words:
        signs = w.split('-')
        if signs and all(cg.syllabogram_value(s) is not None for s in signs):
            out.append(w)
    return out


# ------------------------------------------------------------------ controls
def controls(root):
    out = {}
    vowels = set('aeiou')

    # Linear B (DAMOS)
    p = os.path.join(root, 'outputs/2026-12-22-H5-control-corpora/data/linearb.txt')
    words = cg.load_hyphen_words(p)
    counts, dropped = cg.sign_counts_from_words(words)
    signs = {tuple(v): n for v, n in counts.items()}
    out['linearb'] = {
        'path': os.path.relpath(p, root), 'sha256': cg.sha256_file(p),
        'words': len(words), 'sign_types_kept': len(counts),
        'sign_tokens_kept': sum(counts.values()),
        'dropped_top': dropped.most_common(10),
        'grid': cg.grid_report(signs, vowels, label='linearb'),
        'stream': cg.stream_report(cg.word_shapes_from_hyphen(filter_syllabic(words)), vowels, label='linearb'),
    }
    known = cg.unicode_syllabary(0x10000, 0x10080)
    out['linearb']['known'] = known_check(counts, known, vowels)
    out['linearb']['resyllab'] = resyllab_report(
        cg.word_shapes_from_hyphen(filter_syllabic(words)), vowels, 'linearb', reference=set(counts))

    # Cypriot (IG XV, the registered 1,209-word normalized corpus)
    p = os.path.join(root, 'outputs/2026-12-22-3.1-cypriot/data/cypriot-syllabic-normalized.txt')
    words = [w for line in open(p, encoding='utf-8') for w in line.split() if '-' in w]
    counts, dropped = cg.sign_counts_from_words(words)
    signs = {tuple(v): n for v, n in counts.items()}
    out['cypriot'] = {
        'path': os.path.relpath(p, root), 'sha256': cg.sha256_file(p),
        'words': len(words), 'sign_types_kept': len(counts),
        'sign_tokens_kept': sum(counts.values()),
        'dropped_top': dropped.most_common(10),
        'grid': cg.grid_report(signs, vowels, label='cypriot'),
        'stream': cg.stream_report(cg.word_shapes_from_hyphen(filter_syllabic(words)), vowels, label='cypriot'),
    }
    known = cg.unicode_syllabary(0x10800, 0x10840)
    out['cypriot']['known'] = known_check(counts, known, vowels)
    out['cypriot']['resyllab'] = resyllab_report(
        cg.word_shapes_from_hyphen(filter_syllabic(words)), vowels, 'cypriot', reference=set(counts))

    # Akkadian (ORACC) — closed-syllable syllabary, stream only (its tokenisation
    # is not reliably sign-separated, so no sign grid is built from it)
    p = os.path.join(root, 'outputs/2026-12-22-H5-control-corpora/data/akkadian.txt')
    akk = []
    for line in open(p, encoding='utf-8', errors='replace'):
        w = line.strip()
        if not w:
            continue
        shapes = []
        for s in w.split('-'):
            s = re.sub(r'\d+$', '', s).replace('sz', 'Z')
            shapes.extend(ch for ch in s if ch.isalpha())
        if shapes:
            akk.append(shapes)
    out['akkadian'] = {'path': os.path.relpath(p, root), 'sha256': cg.sha256_file(p),
                       'resyllab': resyllab_report(akk, set('aeiu'), 'akkadian'),
                       'grid': None,
                       'grid_note': 'sign grid not built: ORACC tokenisation is not reliably sign-separated',
                       'stream': cg.stream_report(akk, set('aeiu'), label='akkadian')}

    # Latin (Gutenberg Vulgate) — alphabet, negative control
    p = os.path.join(root, 'corpora/lat_vulgate_16439.txt')
    text = open(p, encoding='utf-8', errors='replace').read()
    i, j = text.find('*** START OF'), text.find('*** END OF')
    if i >= 0 and j > i:
        text = text[i:j]
    lw = [w.lower() for w in re.findall(r'[A-Za-z]+', text) if len(w) >= 2]
    letters = collections.Counter(ch for w in lw for ch in w)
    signs = {tuple([ch]): n for ch, n in letters.items()}
    out['latin'] = {'path': os.path.relpath(p, root), 'sha256': cg.sha256_file(p),
                    'words': len(lw),
                    'grid': cg.grid_report(signs, vowels, label='latin'),
                    'stream': cg.stream_report([[ch for ch in w] for w in lw], vowels, label='latin')}
    return out


# ---------------------------------------------------------------- manuscript
VOW = set('aeiouy') | {'ee', 'ii'}
VOW_NO_Y = set('aeiou') | {'ee', 'ii'}
VARIANT = {'ee': 'e', 'ii': 'i'}


def manuscript(root):
    bar5 = load_mod(os.path.join(root, 'outputs/step2/bar5-reimpl-2026-12-22.py'), 'bar5')
    step6 = load_mod(os.path.join(root, 'outputs/step6/step6-2026-12-22.py'), 'step6')
    path = os.path.join(root, 'inputs/ZL3b-n.txt')
    words = bar5.load_manuscript(path)
    rows = step6.load_words_with_folio(path)
    if [w for w, _ in rows] != words:
        raise SystemExit('STOP: per-folio word list differs from the bar5 manuscript')

    groups = {'ALL': words, 'A': [], 'B': []}
    for w, lg in rows:
        if lg == 'A':
            groups['A'].append(w)
        elif lg == 'B':
            groups['B'].append(w)

    res = {}
    for g in ('ALL', 'A', 'B'):
        ws = groups[g]
        u = units_from_words(bar5, ws)
        signs = {tuple(bar5.tokenize(unit)): cnt for unit, cnt in u['counter'].items()}
        stream_words = [bar5.tokenize(w) for w in ws]
        finals = collections.Counter(w[-1] for w in stream_words if w)
        res[g] = {
            'words': len(ws),
            'units': {'types': len(u['counter']), 'tokens': u['units'], 'merges': u['merges'],
                      'shapes': u['shapes'], 'shape_stock': u['shape_stock'],
                      'H_shape': round(u['H_shape'], 6), 'H_unit': round(u['H_unit'], 6),
                      'delta_frac': round(u['delta_frac'], 6),
                      'inventory': sorted(u['counter'].items(), key=lambda x: (-x[1], x[0]))},
            'grid_y_vowel': cg.grid_report(signs, VOW, VARIANT, label='%s (y=vowel)' % g),
            'grid_y_consonant': cg.grid_report(signs, VOW_NO_Y, VARIANT, label='%s (y=consonant)' % g),
            'stream_y_vowel': cg.stream_report(stream_words, VOW, label='%s (y=vowel)' % g),
            'stream_y_consonant': cg.stream_report(stream_words, VOW_NO_Y, label='%s (y=consonant)' % g),
            'resyllab': resyllab_report(stream_words, VOW, '%s (y=vowel)' % g),
            'resyllab_y_consonant': resyllab_report(stream_words, VOW_NO_Y, '%s (y=consonant)' % g),
            'finals': {'top': finals.most_common(12),
                       'share_ynrl': round(sum(c for s, c in finals.items() if s in ('y', 'n', 'r', 'l'))
                                           / float(len(stream_words)), 4)},
        }

    # cross-check the ALL inventory against the registered outputs/step3/52units.csv
    csv_path = os.path.join(root, 'outputs/step3/52units.csv')
    registered = {}
    with open(csv_path, encoding='utf-8') as f:
        head = f.readline().strip().split(',')
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 2:
                registered[parts[0]] = int(parts[1])
    computed = dict(res['ALL']['units']['inventory'])
    res['_crosscheck_52units'] = {
        'csv': os.path.relpath(csv_path, root), 'sha256': cg.sha256_file(csv_path),
        'csv_types': len(registered), 'computed_types': len(computed),
        'names_equal': set(registered) == set(computed),
        'counts_equal': registered == computed,
        'differences': sorted([k for k in set(registered) | set(computed)
                               if registered.get(k) != computed.get(k)]),
    }
    res['_inputs'] = {
        'manuscript': {'path': 'inputs/ZL3b-n.txt', 'sha256': cg.sha256_file(path)},
        'bar5_script': {'path': 'outputs/step2/bar5-reimpl-2026-12-22.py',
                        'sha256': cg.sha256_file(os.path.join(root, 'outputs/step2/bar5-reimpl-2026-12-22.py'))},
        'step6_script': {'path': 'outputs/step6/step6-2026-12-22.py',
                         'sha256': cg.sha256_file(os.path.join(root, 'outputs/step6/step6-2026-12-22.py'))},
    }
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root', default='.')
    ap.add_argument('--only', choices=['controls', 'manuscript', 'all'], default='all')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.repo_root)
    outdir = os.path.join(HERE, '..', 'results')
    os.makedirs(outdir, exist_ok=True)
    log = []

    if a.only in ('controls', 'all'):
        c = controls(root)
        p = os.path.join(outdir, 'controls.json')
        json.dump(c, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False, sort_keys=True)
        log.append('controls.json sha256 %s' % cg.sha256_file(p))
        for k in ('linearb', 'cypriot', 'latin', 'akkadian'):
            r = c[k]
            g = r.get('grid')
            log.append('%-9s words %-6s grid_fill %-6s rows %-2s cols %-2s valid_types %-3s ill_formed %-3s final_cons %-6s cc %-6s' % (
                k, r.get('words'), g['grid_fill'] if g else '-',
                len(g['grid_rows']) if g else '-', len(g['grid_cols']) if g else '-',
                g['syllable_valid_types'] if g else '-', g['ill_formed_types'] if g else '-',
                r['stream']['final_consonant_rate'], r['stream']['cc_pair_rate']))

    if a.only in ('manuscript', 'all'):
        v = manuscript(root)
        p = os.path.join(outdir, 'voynich.json')
        json.dump(v, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False, sort_keys=True)
        log.append('voynich.json sha256 %s' % cg.sha256_file(p))
        for g in ('ALL', 'A', 'B'):
            r = v[g]
            for key in ('grid_y_vowel', 'grid_y_consonant'):
                gr = r[key]
                log.append('%-3s %-15s units %-3s valid %-3s ill %-3s fill %-6s cells %s/%s gaps(exp>=1) %-2s p %-6s' % (
                    g, key, r['units']['types'], gr['syllable_valid_types'], gr['ill_formed_types'],
                    gr['grid_fill'], gr['grid_cells_filled'], gr['grid_cells_total'],
                    gr['gaps_with_expected_ge_1'], gr['null_fill_p_ge_observed']))
            log.append('%-3s stream final_cons %s cc %s mean_len %s share_ynrl %s' % (
                g, r['stream_y_vowel']['final_consonant_rate'], r['stream_y_vowel']['cc_pair_rate'],
                r['stream_y_vowel']['mean_shapes_per_word'], r['finals']['share_ynrl']))
        for g in ('ALL', 'A', 'B'):
            r = v[g]['resyllab']
            log.append('%-3s road2 syllables %-7s types %-5s types@95%% %-5s top52 %-6s mean/word %s' % (
                g, r['syllables'], r['types'], r['types_for_95pct'], r['top52_coverage'], r['mean_syllables_per_word']))
        log.append('crosscheck 52units.csv: %r' % v['_crosscheck_52units'])

    logp = os.path.join(outdir, 'run.log')
    with open(logp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(log) + '\n')
    print('\n'.join(log))
    return 0


if __name__ == '__main__':
    sys.exit(main())
