#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SYS-TAX-1 v2.0 — decision table over nine system classes.
Standalone, stdlib only, deterministic.

Re-runner: run this file unchanged on the same inputs; the acceptance condition
is that OUT_HASH matches the value printed at the end.

Inputs (inputs/, sha256 printed in the log and stored in results.json):
  ZL3b-n.txt                                 Voynich transcription v3b, 13/05/2025
  dante_clean_v1.txt                         Italian plaintext, cipher-family generators
  manzoni_promessi_sposi_1840_clean_v1.txt   second Italian plaintext
  gen_s61_trunc32396.txt                     published formal-generator output (Afryanov v1.2, seed 61)
  10 natural-language corpora                class 1 controls
  gate.py                                    registered cleaning function (imported verbatim)

Open values are listed in DECLARATIONS and printed in section 0, before any measurement.
"""
import sys, os, re, json, math, hashlib, random, statistics
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(BASE, 'inputs')
OUT = os.path.join(BASE, 'out')
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, INP)
import gate as G

LOG = []

def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s)
    LOG.append(s)

def sha(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def entropy(seq):
    n = len(seq)
    if n == 0:
        return 0.0
    c = Counter(seq)
    return -sum((v / n) * math.log2(v / n) for v in c.values())

def cond_entropy(pairs):
    ctx = defaultdict(Counter)
    for a, b in pairs:
        ctx[a][b] += 1
    tot = sum(sum(c.values()) for c in ctx.values())
    if tot == 0:
        return 0.0
    H = 0.0
    for c in ctx.values():
        s = sum(c.values())
        H += (s / tot) * (-sum((v / s) * math.log2(v / s) for v in c.values()))
    return H

FIVE = ['inv', 'H0', 'H1w', 'end_top10', 'rep']
FIVE_AR = {'inv': 'المخزون', 'H0': 'H0', 'H1w': 'H1w', 'end_top10': 'النهايات', 'rep': 'التكرار'}

def features(wu):
    """Five properties named by K1, plus descriptive extras."""
    units = [u for w in wu for u in w]
    n = len(units)
    cnt = Counter(units)
    H0 = entropy(units)
    H1w = cond_entropy([(a, b) for w in wu for a, b in zip(w, w[1:])])
    ends = [tuple(w[-2:]) for w in wu if len(w) >= 2]
    ec = Counter(ends)
    ne = len(ends) or 1
    ws = [''.join(w) for w in wu]
    w3 = Counter(tuple(ws[i:i + 3]) for i in range(len(ws) - 2))
    rep = 100.0 * sum(v for v in w3.values() if v >= 2) / max(sum(w3.values()), 1)
    init = Counter(w[0] for w in wu if w)
    fin = Counter(w[-1] for w in wu if w)
    def tv(pc, m):
        return 0.5 * sum(abs(pc[u] / m - cnt[u] / n) for u in cnt)
    pos = 0.5 * (tv(init, sum(init.values())) + tv(fin, sum(fin.values())))
    pref = Counter(tuple(w[:2]) for w in wu if len(w) >= 2)
    suf = Counter(tuple(w[-2:]) for w in wu if len(w) >= 2)
    combos = set((tuple(w[:2]), tuple(w[-2:])) for w in wu if len(w) >= 2)
    possible = len(pref) * len(suf)
    combo = 100.0 * len(combos) / possible if possible else 0.0
    return {'inv': float(len(cnt)), 'H0': H0, 'H1w': H1w,
            'end_top10': 100.0 * sum(v for _, v in ec.most_common(10)) / ne,
            'rep': rep,
            'end_types': float(len(ec)), 'pos_TV': pos, 'combo_cov': combo,
            'order_gain': (H0 - H1w) / H0 if H0 else 0.0,
            'units': float(n), 'words': float(len(wu))}

def letters_only(t):
    return re.sub(r'[^a-z]', '', t.lower())

def gutenberg_words(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r"\*\*\* ?START OF[^\n]*\n(.*?)\*\*\* ?END OF", t, re.S)
    if m:
        t = m.group(1)
    return re.sub(r'[^a-z\s]', ' ', t.lower()).split()

def plain_words(path):
    t = open(path, encoding='utf-8', errors='replace').read().lower()
    return [w for w in re.sub(r'[^a-z\s]', ' ', t).split() if w]

def by_len(words):
    d = defaultdict(list)
    for w in words:
        d[len(w)].append(w)
    return d

def sample_plain(pool, lens, rng):
    maxlen = max(pool)
    out = []
    for L in lens:
        p = pool.get(L)
        if not p:
            base = pool[maxlen][0]
            p = [(base + base[-1] * L)[:L]]
        out.append(rng.choice(p))
    return out

# ---------------------------------------------------------------- generators
def gen_c2(lens, seed, pool, letters, alpha):
    rng = random.Random(seed)
    plain = sample_plain(pool, lens, rng)
    m = dict(zip(letters, rng.sample(alpha, len(letters))))
    return [[m[c] for c in w] for w in plain]

def gen_c3(lens, seed, pool, letters, alpha):
    rng = random.Random(seed)
    plain = sample_plain(pool, lens, rng)
    m = dict(zip(letters, rng.sample(alpha, len(letters))))
    p = rng.randint(5, 12)
    key = [rng.randrange(1, 31) for _ in range(p)]
    out, pos = [], 0
    for w in plain:
        wl = []
        for c in w:
            wl.append(alpha[(alpha.index(m[c]) + key[pos % p]) % 31])
            pos += 1
        out.append(wl)
    return out

DUP = ['a', 'e', 'i', 'o', 'n', 'r', 't', 's', 'l', 'c']

def gen_c4(lens, seed, pool, letters, alpha):
    rng = random.Random(seed)
    plain = sample_plain(pool, lens, rng)
    syms = alpha[:]
    rng.shuffle(syms)
    it = iter(syms)
    m = {}
    for c in DUP:
        m[c] = [next(it), next(it)]
    for c in letters:
        if c not in m:
            m[c] = [next(it)]
    out, pos = [], 0
    for w in plain:
        wl = []
        for c in w:
            o = m[c]
            k = (int(sha(str(pos) + "42")[:8], 16) % 2) if len(o) == 2 else 0
            wl.append(o[k])
            pos += 1
        out.append(wl)
    return out

def gen_c5(lens, seed, pool, letters, alpha):
    rng = random.Random(seed)
    plain = sample_plain(pool, lens, rng)
    m = dict(zip(letters, rng.sample(alpha, len(letters))))
    out = []
    for w in plain:
        u = [m[c] for c in w]
        rng.shuffle(u)
        out.append(u)
    return out

def gen_c6(lens, seed, alpha):
    """concept system: units carry no positional preference and no order structure."""
    rng = random.Random(seed)
    w = [1.0 / (i + 1) for i in range(len(alpha))]
    return [[rng.choices(alpha, weights=w)[0] for _ in range(L)] for L in lens]

def gen_c7(lens, seed, alpha):
    """record system: fixed field order, small closed value tables."""
    rng = random.Random(seed)
    NF = 6
    vocab = {}
    for f in range(NF):
        for L in sorted(set(lens)):
            vocab[(f, L)] = [tuple(rng.choice(alpha) for _ in range(L)) for _ in range(8)]
    out, fi = [], 0
    for L in lens:
        f = fi % NF
        fi += 1
        out.append(list(rng.choice(vocab[(f, L)])))
    return out

def gen_c8(lens, seed, alpha):
    """numeric system: ten digits plus two separators, additive sequence."""
    rng = random.Random(seed)
    out = []
    a, b = rng.randrange(1000), rng.randrange(1000)
    for L in lens:
        a, b = b, (a + b) % 1000
        s = str(b).rjust(L, '0')
        if len(s) < L:
            s = s + 'x' * (L - len(s))
        out.append(list(s[:L]))
    return out

def gen_c9(lens, seed, pool):
    """formal generator: closed table, several spellings per entry."""
    rng = random.Random(seed)
    out = []
    for L in lens:
        p = pool.get(L) or pool[min(pool, key=lambda k: abs(k - L))]
        out.append(list(rng.choice(p)))
    return out

# ---------------------------------------------------------------- main
def main():
    dec = {}
    log("=" * 78)
    log("SYS-TAX-1 v2.0 — run log")
    log("=" * 78)
    log("\n[0] DECLARATIONS (values the spec leaves open; printed before any measurement)")
    dec['unit'] = ("The table's unit is the whole cleaned text: every signature in section 2 is a "
                   "whole-text property and the controls are built at the manuscript's size. The "
                   "closed 15% is used as an independent replication of the placement, not as the "
                   "verdict, because repetition and inventory are size-dependent.")
    dec['five'] = ("The five properties of K1 are measured as: inventory = number of distinct units; "
                   "H0 = zero-order entropy of the unit stream; H1w = first-order conditional entropy "
                   "inside words; endings = share of words covered by the ten most frequent final "
                   "two-unit strings; repetition = share of word-level 3-gram tokens whose type "
                   "recurs (the register's 3-gram measure: manuscript 0.97%, Dante 7.28%, Manzoni "
                   "7.44%, reproducing the register's 1.2 / 7.4 / 7.3).")
    dec['controls'] = ("80 synthetic = 10 per class for the eight classes that have a generator "
                       "(2-9). Class 1 has no generator: a synthesised natural language is a "
                       "substitution. Its 10 controls are real corpora at 32,396 words each.")
    dec['inventory'] = ("'Same unit inventory' is applied as 'same 31-symbol set': every synthetic "
                        "text draws its symbols from the manuscript's 31 units. The effective "
                        "inventory is whatever the mechanism yields, and inventory size is property 1.")
    dec['k1_target'] = ("K1's target is the manuscript's five measured properties, the reading the "
                        "table's own rows carry (the team's usage: 'the five properties'). +-5% is "
                        "relative, per property, class mean over its 10 instances.")
    dec['split'] = ("TEST_SPLIT 59.5/25.5/15 drawn by SHA256(locus_id + '42') within each section, "
                    "v22 section 8 rule as written: loci sorted by SHA256(locus_id + '42'), reserved "
                    "(3n+10)//20 per section, a section under 200 words reserves nothing, then 70/30 "
                    "learn/select on the remainder. Section map: section-map-pages.csv, page->section, "
                    "hash recorded under inputs. This is the only change from the 2026-12-20 17:52 run, "
                    "which applied the same 59.5/25.5/15 rule globally. The 15% is used once, for "
                    "replication.")
    dec['placement'] = ("Placement uses the measured envelope of each class: the text must lie inside "
                        "the [min,max] of all five properties across that class's 10 controls. No "
                        "class = the table is incomplete (DECISION_RULE).")
    for k, v in dec.items():
        log("  %-12s %s" % (k, v))

    files = ['ZL3b-n.txt', 'dante_clean_v1.txt', 'manzoni_promessi_sposi_1840_clean_v1.txt',
             'gen_s61_trunc32396.txt', 'gate.py', 'es_quijote.txt', 'fr_candide.txt', 'de_faust.txt',
             'pt_1.txt', 'fi_kalevala.txt', 'cs_1.txt', 'nl_1.txt', 'hu_1.txt', 'cy_1.txt',
             'lat_vulgate_826.txt', 'section-map-pages.csv']
    log("\n[1] INPUTS")
    inp = {}
    for f in files:
        p = os.path.join(INP, f)
        inp[f] = sha_file(p)
        log("  %-44s %s  %d bytes" % (f, inp[f], os.path.getsize(p)))

    log("\n[2] MANUSCRIPT AND GATE")
    rows = G.parse(os.path.join(INP, 'ZL3b-n.txt'))
    kept, words = G.build(rows)
    units_flat = [u for w in words for u in G.su(w)]
    inv = sorted(set(units_flat))
    pairs = len(units_flat) - len(words)
    corpus_hash = sha("\n".join("%s|%s|%s" % (l, t, ".".join(w)) for l, t, w in kept))
    gate_ok = (len(kept) == 3690 and len(words) == 32396 and len(units_flat) == 146741
               and pairs == 114345 and len(inv) == 31)
    log("  lines=%d words=%d units=%d pairs=%d |A|=%d  gate=%s"
        % (len(kept), len(words), len(units_flat), pairs, len(inv), 'PASS' if gate_ok else 'STOP'))
    log("  corpus_hash %s" % corpus_hash)
    if not gate_ok:
        log("  GATE STOP — run aborted")
        return
    ALPHA = inv
    word_units = [G.su(w) for w in words]
    lens = [len(u) for u in word_units]

    log("\n[3] TEST_SPLIT (SHA256(locus + '42'), per section — v22 section 8)")
    import csv as _csv
    page_section = {}
    with open(os.path.join(INP, 'section-map-pages.csv'), newline='', encoding='utf-8') as _fh:
        for _rec in _csv.DictReader(_fh):
            page_section[_rec['page']] = _rec['section']
    by_section = defaultdict(list)
    for _i, _row in enumerate(kept):
        by_section[page_section[_row[0].split('.')[0]]].append(_i)
    split_of = {}
    for _sec, _idxs in by_section.items():
        _ordered = sorted(_idxs, key=lambda i: (sha(kept[i][0] + "42"), kept[i][0]))
        _sec_words = sum(len(kept[i][2]) for i in _idxs)
        _n_res = 0 if _sec_words < 200 else (3 * len(_idxs) + 10) // 20
        _rest = _ordered[_n_res:]
        _n_learn = (7 * len(_rest) + 5) // 10
        for _i in _ordered[:_n_res]:
            split_of[_i] = 2
        for _i in _rest[:_n_learn]:
            split_of[_i] = 0
        for _i in _rest[_n_learn:]:
            split_of[_i] = 1
    log("  sections: %d (%s)" % (len(by_section), ', '.join('%s=%d lines/%d words' % (k, len(v), sum(len(kept[i][2]) for i in v)) for k, v in sorted(by_section.items()))))
    test_idx = [i for i in range(len(kept)) if split_of[i] == 2]
    sel_idx = [i for i in range(len(kept)) if split_of[i] == 1]
    tr_idx = [i for i in range(len(kept)) if split_of[i] == 0]
    te_words = [word_units[i] for i in sorted(test_idx)]
    split_hash = sha(json.dumps({'train': sorted(tr_idx), 'select': sorted(sel_idx),
                                 'test': sorted(test_idx)}))
    log("  train %d lines | select %d | test %d (%d words)" % (len(tr_idx), len(sel_idx), len(test_idx), len(te_words)))
    log("  split_hash %s" % split_hash)

    log("\n[4] MANUSCRIPT FIVE PROPERTIES")
    mf = features(word_units)
    mf_test = features(te_words)
    for k in FIVE:
        log("  %-10s full %10.4f | test %10.4f" % (k, mf[k], mf_test[k]))
    log("  descriptive: end_types %.0f pos_TV %.3f combo_cov %.2f order_gain %.3f"
        % (mf['end_types'], mf['pos_TV'], mf['combo_cov'], mf['order_gain']))

    log("\n[5] CONTROLS (distribution printed before any classification)")
    dante = plain_words(os.path.join(INP, 'dante_clean_v1.txt'))
    pool = by_len(dante)
    letters = sorted(set(''.join(dante)))
    gen = [G.su(w) for w in plain_words(os.path.join(INP, 'gen_s61_trunc32396.txt'))]
    gpool = defaultdict(list)
    for w in gen:
        gpool[len(w)].append(w)
    corpora = ['es_quijote.txt', 'fr_candide.txt', 'de_faust.txt', 'pt_1.txt', 'fi_kalevala.txt',
               'cs_1.txt', 'nl_1.txt', 'hu_1.txt', 'cy_1.txt', 'lat_vulgate_826.txt']
    controls = []
    rng0 = random.Random(20261220)
    for i, c in enumerate(corpora):
        ws = gutenberg_words(os.path.join(INP, c))
        if len(ws) < 32396:
            ws = ws * (32396 // max(len(ws), 1) + 1)
        controls.append((1, i + 1, None, [list(w) for w in rng0.sample(ws, 32396)], c))
    gens = {2: lambda s: gen_c2(lens, s, pool, letters, ALPHA),
            3: lambda s: gen_c3(lens, s, pool, letters, ALPHA),
            4: lambda s: gen_c4(lens, s, pool, letters, ALPHA),
            5: lambda s: gen_c5(lens, s, pool, letters, ALPHA),
            6: lambda s: gen_c6(lens, s, ALPHA),
            7: lambda s: gen_c7(lens, s, ALPHA),
            8: lambda s: gen_c8(lens, s, ALPHA),
            9: lambda s: gen_c9(lens, s, gpool)}
    seeds = {}
    for cid in sorted(gens):
        seeds[cid] = [1000 * cid + i for i in range(1, 11)]
        for i, s in enumerate(seeds[cid], 1):
            controls.append((cid, i, s, gens[cid](s), ''))
    dist = Counter(c[0] for c in controls)
    log("  controls: %d" % len(controls))
    for cid in sorted(dist):
        log("    class %d: %d instances, seeds %s" % (cid, dist[cid], seeds.get(cid, 'real corpora')))
    log("  scrambles: 20, seed 42, units shuffled inside word boundaries (v22 section 6)")

    log("\n[6] FEATURES")
    cfeat = []
    for cid, iid, seed, wu, src in controls:
        cfeat.append({'class': cid, 'instance': iid, 'seed': seed, 'src': src, 'f': features(wu)})
    rngs = random.Random(42)
    scr = []
    for i in range(1, 21):
        out = []
        for w in word_units:
            u = list(w)
            rngs.shuffle(u)
            out.append(u)
        scr.append({'instance': i, 'f': features(out)})
    log("  %d control vectors, %d scramble vectors" % (len(cfeat), len(scr)))

    prof = {}
    for cid in sorted(dist):
        rs = [r for r in cfeat if r['class'] == cid]
        prof[cid] = {k: {'mean': statistics.fmean(r['f'][k] for r in rs),
                         'min': min(r['f'][k] for r in rs),
                         'max': max(r['f'][k] for r in rs),
                         'sd': statistics.pstdev([r['f'][k] for r in rs]) if len(rs) > 1 else 0.0}
                     for k in FIVE}

    log("\n[7] K1 — each class's generator against the manuscript's five properties (+-5%)")
    reasons = {
        1: 'no generator (real-language controls)',
        2: 'a one-to-one substitution carries the plaintext H1w and endings unchanged',
        3: 'a periodic cipher over 31 symbols carries H0 near log2(31)',
        4: 'a many-to-one homophonic map raises H1w above the plaintext',
        5: 'a transposition keeps H0 and destroys order, so H1w rises to H0',
        6: 'no positional categories and no order gain means H1w rises to H0',
        7: 'a repeated entry template raises 3-gram repetition far above 1%',
        8: 'a numeric alphabet is ten digits, not 31 units',
        9: 'closed table: matches H0, H1w and endings; differs in inventory and repetition',
    }
    k1 = {}
    for cid in sorted(prof):
        dev = {}
        worst = 0.0
        for k in FIVE:
            m = prof[cid][k]['mean']
            d = 100.0 * (m - mf[k]) / mf[k] if mf[k] else 0.0
            dev[k] = round(d, 2)
            worst = max(worst, abs(d))
        ok = (worst <= 5.0) if cid != 1 else False
        k1[cid] = {'dev_pct': dev, 'worst_pct': round(worst, 2), 'pass': ok, 'reason': reasons[cid]}
        log("  class %d: inv %+8.2f%%  H0 %+8.2f%%  H1w %+8.2f%%  end %+8.2f%%  rep %+9.2f%%  -> %s"
            % (cid, dev['inv'], dev['H0'], dev['H1w'], dev['end_top10'], dev['rep'],
               'PASS' if ok else 'REMOVED'))
    survivors = [c for c in sorted(prof) if k1[c]["pass"] and c != 1]
    log("  surviving classes: %s (%d) — K1 needs >= 7" % (survivors, len(survivors)))
    k1_fires = len(survivors) < 7
    log("  K1: %s" % ('FIRES — the table is not viable as instantiated' if k1_fires else 'does not fire'))

    log("\n[7b] INSTANCE STABILITY (diagnostic: spread of the 10 instances, % of the mean)")
    for cid in sorted(prof):
        if cid == 1:
            continue
        sp = {k: round(100.0 * (prof[cid][k]['max'] - prof[cid][k]['min']) / max(abs(prof[cid][k]['mean']), 1e-9), 1)
              for k in FIVE}
        log("  class %d: %s" % (cid, sp))

    log("\n[8] PLACEMENT (measured envelope of each class, all five properties)")
    def inside(x, cid):
        return all(prof[cid][k]['min'] <= x[k] <= prof[cid][k]['max'] for k in FIVE)
    matches = [c for c in sorted(prof) if inside(mf, c)]
    matches_test = [c for c in sorted(prof) if inside(mf_test, c)]
    log("  full text matches: %s" % (matches if matches else 'no class'))
    log("  test 15%% matches: %s" % (matches_test if matches_test else 'no class'))
    if len(matches) == 1:
        decision = 'class %d' % matches[0]
    elif len(matches) == 0:
        decision = 'no class'
    else:
        decision = 'two or more classes'
    log("  DECISION_RULE: %s" % decision)
    # nearest class by normalised distance, for the record
    def zdist(x, cid):
        z = [(x[k] - prof[cid][k]['mean']) / max(prof[cid][k]['sd'], abs(prof[cid][k]['mean']) * 0.02, 1e-9) for k in FIVE]
        return math.sqrt(sum(v * v for v in z) / len(z))
    near = sorted(((round(zdist(mf, c), 2), c) for c in prof))
    within = {c: sum(1 for k in FIVE if abs(k1[c]['dev_pct'][k]) <= 5.0) for c in sorted(prof)}
    log("  properties within +-5%% of the manuscript, per class: %s" % within)
    log("  nearest classes by z: %s" % near[:3])

    log("\n[9] K2 / K3 (on the surviving classes)")
    if survivors:
        conf = defaultdict(Counter)
        for r in cfeat:
            if r['class'] in survivors:
                m = [c for c in survivors if inside(r['f'], c)]
                conf[r['class']][tuple(m) if m else None] += 1
        correct = sum(conf[c][(c,)] for c in conf)
        total = sum(sum(v.values()) for v in conf.values())
        scr_bad = sum(1 for r in scr if any(inside(r['f'], c) for c in survivors))
        log("  synthetic placed in their own class: %d/%d (K2 needs >= 72)" % (correct, total))
        log("  scrambles placed in any surviving class: %d/20 (K2 allows <= 2)" % scr_bad)
        log("  confusion: %s" % {c: dict(conf[c]) for c in sorted(conf)})
        k2 = {'correct': correct, 'total': total, 'scrambles': scr_bad,
              'pass': correct >= 72 and scr_bad <= 2}
    else:
        log("  not reached: K1 removed every class before K2")
        k2 = {'reached': False}
        scr_bad = None
    k3 = {'reached': False, 'ties': len(matches), 'fires': len(matches) >= 5}
    log("  K3: %s (%d classes matched the manuscript)" % ('FIRES' if k3['fires'] else 'does not fire', len(matches)))

    log("\n[10] CALIBRATION (20 repeats: 80% resample of the manuscript, same envelopes)")
    cal = []
    for rep in range(1, 21):
        rng = random.Random(rep)
        sub = [word_units[i] for i in rng.sample(range(len(word_units)), int(0.8 * len(word_units)))]
        f = features(sub)
        m = [c for c in sorted(prof) if inside(f, c)]
        cal.append({'repeat': rep, 'placement': ('class %d' % m[0]) if len(m) == 1 else ('no class' if not m else 'two or more'),
                    'matches': m})
    cd = Counter(x['placement'] for x in cal)
    log("  placements: %s" % dict(cd))

    log("\n[11] BAR_VALUE — >= 7 of 9 classes with a measured signature, no two identical")
    ident = []
    for a in sorted(prof):
        for b in sorted(prof):
            if b <= a:
                continue
            if all(not (prof[a][k]['max'] < prof[b][k]['min'] or prof[b][k]['max'] < prof[a][k]['min']) for k in FIVE):
                ident.append([a, b])
    log("  classes with a measured signature: 9")
    log("  pairs whose five-property ranges overlap on all five: %s" % (ident if ident else 'none'))
    bar = {'measured': 9, 'overlapping_pairs': ident, 'pass': len(ident) == 0}

    log("\n[12] SECTION 6")
    s6 = ("Only this path (taxonomy) returns a result in this run. With fewer than two paths "
          "carrying a valid result, rule (4) applies: the cross-path decision is deferred.")
    log("  %s" % s6)

    res = {
        'rule': {'id': 'SYS-TAX-1', 'version': '2.0', 'status': 'draft', 'closed_by': 'Noraa',
                 'bar_value': '7 of 9 classes with a measured signature, no two identical'},
        'declarations': dec, 'inputs': inp,
        'gate': {'lines': len(kept), 'words': len(words), 'units': len(units_flat), 'pairs': pairs,
                 'alphabet': inv, 'corpus_hash': corpus_hash, 'pass': gate_ok},
        'split': {'train_lines': len(tr_idx), 'select_lines': len(sel_idx),
                  'test_lines': len(test_idx), 'test_words': len(te_words), 'split_hash': split_hash},
        'manuscript': {'full': mf, 'test': mf_test},
        'controls': {'distribution': {str(k): v for k, v in sorted(dist.items())},
                     'seeds': {str(k): v for k, v in seeds.items()},
                     'rows': [{'class': r['class'], 'instance': r['instance'], 'seed': r['seed'],
                               'src': r['src'], 'five': {k: r['f'][k] for k in FIVE},
                               'all': r['f']} for r in cfeat]},
        'scrambles': [{'instance': r['instance'], 'five': {k: r['f'][k] for k in FIVE}} for r in scr],
        'profiles': {str(c): {k: {kk: round(float(vv), 6) for kk, vv in v.items()} for k, v in p.items()}
                     for c, p in prof.items()},
        'k1': {str(k): v for k, v in k1.items()}, 'k1_fires': k1_fires,
        'survivors': survivors,
        'placement': {'matches_full': matches, 'matches_test': matches_test, 'decision': decision,
                      'nearest': near[:3], 'within_5pct': within},
        'k2': k2, 'k3': k3, 'calibration': {'repeats': cal, 'distribution': dict(cd)},
        'bar': bar, 'section6': s6,
    }
    canon = json.dumps(res, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    out_hash = sha(canon)
    res['out_hash'] = out_hash
    with open(os.path.join(OUT, 'results.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, sort_keys=True, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, 'run.log'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(LOG) + '\n')
    log("\n" + "=" * 78)
    log("OUT_HASH %s" % out_hash)
    log("=" * 78)

if __name__ == '__main__':
    main()
