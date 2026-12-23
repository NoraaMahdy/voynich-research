#!/usr/bin/env python3
# AUTHOR: Instinct
# -*- coding: utf-8 -*-
"""cv_grid.py — CV grid test for syllabic inventories. Idea 02, 2026-12-23.

Definitions are fixed in ../README.md (ت١-ت٧) before any run on the manuscript.
A "sign" is a tuple of shapes. A sign is a syllable iff it has exactly one vowel
shape (ت١/ت٤). The core grid is (empty or single-consonant onset) x (vowels) and
fill = filled cells / (rows * columns) (ت٥). A gap is called phonotactically
forbidden only if a 1000-permutation null gives p < 0.01 AND the gap's expected
count under row/column independence is >= 1 (ت٦).
"""
import collections
import hashlib
import random
import re
import unicodedata

DEFAULT_COMPOUNDS = ('ch', 'sh', 'ee', 'ii')


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def tokenize_shapes(s, compounds=DEFAULT_COMPOUNDS):
    """EVA shape tokenizer, identical to outputs/step2/bar5-reimpl-2026-12-22.py."""
    out, i = [], 0
    while i < len(s):
        for c in compounds:
            if s.startswith(c, i):
                out.append(c)
                i += len(c)
                break
        else:
            out.append(s[i])
            i += 1
    return out


def parse_sign(shapes, vowel_shapes, variant_map=None):
    """ت٤: split at the single vowel shape."""
    variant_map = variant_map or {}
    idx = [i for i, x in enumerate(shapes) if x in vowel_shapes]
    if len(idx) != 1:
        return {'syllable': False, 'n_nuclei': len(idx)}
    k = idx[0]
    return {'syllable': True, 'n_nuclei': 1,
            'onset': tuple(shapes[:k]),
            'nucleus': variant_map.get(shapes[k], shapes[k]),
            'coda': tuple(shapes[k + 1:])}


def _fill(onsets, nuclei, cells):
    if not onsets or not nuclei:
        return 0.0
    return len(cells) / float(len(onsets) * len(nuclei))


def grid_report(sign_counts, vowel_shapes, variant_map=None,
                n_perm=1000, seed=20261223, label=''):
    """sign_counts: {tuple_of_shapes: token_count}. Returns the ت٥/ت٦ report."""
    variant_map = variant_map or {}
    total_types = len(sign_counts)
    total_tokens = sum(sign_counts.values())

    good, ill = {}, {}
    for sign, cnt in sign_counts.items():
        p = parse_sign(list(sign), vowel_shapes, variant_map)
        if p['syllable']:
            good[sign] = (cnt, p)
        else:
            ill[sign] = (cnt, p['n_nuclei'])

    core = {s: v for s, v in good.items() if len(v[1]['onset']) <= 1}
    complex_onset = {s: v for s, v in good.items() if len(v[1]['onset']) > 1}

    onsets = sorted({''.join(v[1]['onset']) for v in core.values()})
    nuclei = sorted({v[1]['nucleus'] for v in core.values()})
    cells = sorted({(''.join(v[1]['onset']), v[1]['nucleus']) for v in core.values()})
    fill = _fill(onsets, nuclei, cells)

    row_tok, col_tok = collections.Counter(), collections.Counter()
    for s, (cnt, p) in core.items():
        row_tok[''.join(p['onset'])] += cnt
        col_tok[p['nucleus']] += cnt
    n_core_tok = sum(row_tok.values())

    gaps = []
    for r in onsets:
        for c in nuclei:
            if (r, c) in cells:
                continue
            exp = (row_tok[r] * col_tok[c] / float(n_core_tok)) if n_core_tok else 0.0
            gaps.append({'onset': r, 'nucleus': c, 'expected_tokens': round(exp, 4),
                         'expected_ge_1': exp >= 1.0})

    # ت٦ permutation null: shuffle nucleus labels among syllable-valid types
    rng = random.Random(seed)
    labels = [v[1]['nucleus'] for v in good.values()]
    onsets_of = [''.join(v[1]['onset']) for v in good.values()]
    is_core = [len(v[1]['onset']) <= 1 for v in good.values()]
    null_fill = []
    for _ in range(n_perm):
        perm = labels[:]
        rng.shuffle(perm)
        o2, n2, c2 = set(), set(), set()
        for on, nu, ok in zip(onsets_of, perm, is_core):
            if not ok:
                continue
            o2.add(on)
            n2.add(nu)
            c2.add((on, nu))
        null_fill.append(_fill(o2, n2, c2))
    null_fill.sort()
    p_ge = sum(1 for x in null_fill if x >= fill - 1e-12) / float(len(null_fill))
    null_mean = sum(null_fill) / len(null_fill)

    return {
        'label': label,
        'sign_types': total_types,
        'sign_tokens': total_tokens,
        'syllable_valid_types': len(good),
        'syllable_valid_type_share': round(len(good) / float(total_types), 4),
        'syllable_valid_token_share': round(sum(v[0] for v in good.values()) / float(total_tokens), 4),
        'ill_formed_types': len(ill),
        'ill_formed_token_share': round(sum(v[0] for v in ill.values()) / float(total_tokens), 4),
        'ill_formed_no_vowel_types': sum(1 for v in ill.values() if v[1] == 0),
        'ill_formed_multi_vowel_types': sum(1 for v in ill.values() if v[1] >= 2),
        'ill_formed_list': sorted([(''.join(s), c, n) for s, (c, n) in ill.items()]),
        'complex_onset_types': len(complex_onset),
        'complex_onset_list': sorted([(''.join(s), ''.join(v[1]['onset']), v[1]['nucleus']) for s, v in complex_onset.items()]),
        'with_coda_types': sum(1 for v in good.values() if v[1]['coda']),
        'with_coda_token_share': round(sum(v[0] for v in good.values() if v[1]['coda']) / float(total_tokens), 4),
        'grid_rows': onsets,
        'grid_cols': nuclei,
        'grid_cells_filled': len(cells),
        'grid_cells_total': len(onsets) * len(nuclei),
        'grid_fill': round(fill, 4),
        'cells': cells,
        'gaps': gaps,
        'gaps_with_expected_ge_1': sum(1 for g in gaps if g['expected_ge_1']),
        'null_fill_mean': round(null_mean, 4),
        'null_fill_max': round(null_fill[-1], 4),
        'null_fill_p_ge_observed': round(p_ge, 4),
        'n_perm': n_perm,
        'seed': seed,
    }


def stream_report(words_shapes, vowel_shapes, label=''):
    """ت٧: segmentation-free signature of a syllabic text on the shape stream."""
    n = len(words_shapes)
    final_cons = sum(1 for w in words_shapes if w and w[-1] not in vowel_shapes)
    pairs = cc = 0
    for w in words_shapes:
        for i in range(len(w) - 1):
            pairs += 1
            if w[i] not in vowel_shapes and w[i + 1] not in vowel_shapes:
                cc += 1
    inv = collections.Counter(s for w in words_shapes for s in w)
    lens = [len(w) for w in words_shapes]
    finals = collections.Counter(w[-1] for w in words_shapes if w)
    return {
        'label': label,
        'words': n,
        'shapes': sum(lens),
        'inventory': len(inv),
        'mean_shapes_per_word': round(sum(lens) / float(n), 4) if n else None,
        'final_consonant_rate': round(final_cons / float(n), 4) if n else None,
        'cc_pair_rate': round(cc / float(pairs), 4) if pairs else None,
        'cc_pairs': cc,
        'pairs': pairs,
        'top_final_shapes': finals.most_common(10),
        'top4_final_share': round(sum(c for _, c in finals.most_common(4)) / float(n), 4) if n else None,
    }


def unicode_syllabary(lo, hi):
    """Known sign inventory from the Unicode character names (no network).

    LINEAR B SYLLABLE B008 A -> 'a' ; CYPRIOT SYLLABLE KA -> 'ka'.
    Used as the known-answer list for the two control syllabaries.
    """
    out = {}
    for cp in range(lo, hi):
        try:
            name = unicodedata.name(chr(cp))
        except ValueError:
            continue
        if 'SYLLABLE' not in name:
            continue
        out[name.split()[-1].lower()] = chr(cp)
    return out


def load_hyphen_words(path):
    """One word per line, signs separated by '-'. Returns list of word strings."""
    return [l.strip() for l in open(path, encoding='utf-8', errors='replace') if l.strip()]


SYLLABOGRAM_RE = re.compile(r'^[a-z]{0,2}[aeiou]{1,2}$')


def syllabogram_value(sign):
    """ت٢: a syllabogram is 0-2 consonants + 1-2 vowels; trailing digits stripped."""
    v = re.sub(r'\d+$', '', sign.lower())
    return v if SYLLABOGRAM_RE.match(v) else None


def sign_counts_from_words(words):
    """{sign_value: tokens} for a hyphen-separated syllabic corpus, plus dropped tokens."""
    counts, dropped = collections.Counter(), collections.Counter()
    for w in words:
        for s in w.split('-'):
            v = syllabogram_value(s)
            if v is None:
                dropped[s] += 1
            else:
                counts[v] += 1
    return counts, dropped


def word_shapes_from_hyphen(words, compounds=()):
    """Letter stream of a hyphen-separated corpus (sign boundaries removed)."""
    out = []
    for w in words:
        shapes = []
        for s in w.split('-'):
            shapes.extend(tokenize_shapes(re.sub(r'\d+$', '', s.lower()), compounds))
        if shapes:
            out.append(shapes)
    return out
