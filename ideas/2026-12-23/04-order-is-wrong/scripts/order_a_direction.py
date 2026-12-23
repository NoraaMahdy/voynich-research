#!/usr/bin/env python3
"""Idea 4 / test (a): word structure when the line is read from its end.

PREREG committed before this run in ideas/2026-12-23/04-order-is-wrong/README.md:
  transforms F (current), R1 (word order reversed, words intact),
             R2 (full mirror: word order reversed and each word mirrored).
  measures   H_beg, H_end (entropy in bits over the first-2 / last-2 character classes),
             C4_beg, C4_end (coverage of the 4 commonest classes),
             LTV (word-length distribution distance to F; must be 0),
             M = H_beg - H_end  (direction index; natural LTR text has M > 0),
             E = H_end(last word of line) - H_end(first word of line).
  control    letter shuffle inside each word, 200 reps, seed 20261223, central 95%.
  verdict    PASS(a) = M(R2) > M(F) outside the 95% band in BOTH A and B;
             FAIL(a) = M(F) >= M(R2) in A and B, or the difference inside the band;
             INCONCLUSIVE = the controls themselves give M <= 0.

Reads only: inputs/ZL3b-n.txt, inputs/dante_clean_v1.txt, inputs/manzoni_1840_clean_A.txt
Writes: results/order_a_direction.json
"""
import json, math, os, random, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zlparse

ROOT = zlparse.ROOT
SEED = 20261223
REPS = 200

def classof(w, n, where):
    return w[:n] if where == 'beg' else w[-n:]

def entropy(counts):
    tot = sum(counts.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counts.values())

def coverage(counts, k):
    tot = sum(counts.values())
    if tot == 0:
        return 0.0
    return sum(sorted(counts.values(), reverse=True)[:k]) / tot

def tvd(a, b):
    keys = set(a) | set(b)
    ta, tb = sum(a.values()), sum(b.values())
    return 0.5 * sum(abs(a.get(k, 0) / ta - b.get(k, 0) / tb) for k in keys)

def measure(lines):
    allw = [w for l in lines for w in l]
    beg = collections.Counter(classof(w, 2, 'beg') for w in allw)
    end = collections.Counter(classof(w, 2, 'end') for w in allw)
    lens = collections.Counter(len(w) for w in allw)
    firsts = [l[0] for l in lines if l]
    lasts = [l[-1] for l in lines if l]
    e_first = collections.Counter(classof(w, 2, 'end') for w in firsts)
    e_last = collections.Counter(classof(w, 2, 'end') for w in lasts)
    b_first = collections.Counter(classof(w, 2, 'beg') for w in firsts)
    b_last = collections.Counter(classof(w, 2, 'beg') for w in lasts)
    return dict(
        n_words=len(allw), n_lines=len(lines),
        mean_len=sum(len(w) for w in allw) / len(allw),
        n_beg=len(beg), n_end=len(end),
        H_beg=entropy(beg), H_end=entropy(end),
        C4_beg=coverage(beg, 4), C4_end=coverage(end, 4),
        M=entropy(beg) - entropy(end),
        H_end_first=entropy(e_first), H_end_last=entropy(e_last),
        E=entropy(e_last) - entropy(e_first),
        H_beg_first=entropy(b_first), H_beg_last=entropy(b_last),
        _lens=lens, _end=end, _beg=beg,
    )

def transform(lines, mode):
    if mode == 'F':
        return lines
    if mode == 'R1':
        return [list(reversed(l)) for l in lines]
    if mode == 'R2':
        return [[w[::-1] for w in reversed(l)] for l in lines]
    raise ValueError(mode)

NULL_SAMPLE = 30000

def null_M(words, rng, reps):
    """Null band for M under the within-word letter shuffle.

    A uniform shuffle of a word's letters makes its first two letters a uniform ordered
    2-subset of that word and its last two a uniform ordered 2-subset of the rest, so the
    two classes can be drawn directly instead of materialising every shuffled word.
    The band is computed on a fixed random sample of NULL_SAMPLE words per corpus (drawn
    with the same seed), and that scope is recorded with the numbers.
    """
    Ms = []
    for _ in range(reps):
        beg, end = {}, {}
        for w in words:
            L = len(w)
            if L <= 2:
                b = e = w
            elif L == 3:
                i = rng.randrange(3)
                j = (i + 1 + rng.randrange(2)) % 3
                b, e = w[i] + w[j], w[3 - i - j]
            else:
                i = rng.randrange(L)
                j = rng.randrange(L - 1)
                if j >= i:
                    j += 1
                k = rng.randrange(L - 2)
                if k >= i:
                    k += 1
                if k >= j:
                    k += 1
                l = rng.randrange(L - 3)
                for p in sorted((i, j, k)):
                    if l >= p:
                        l += 1
                b, e = w[i] + w[j], w[k] + w[l]
            beg[b] = beg.get(b, 0) + 1
            end[e] = end.get(e, 0) + 1
        Ms.append(entropy(beg) - entropy(end))
    return sorted(Ms)

def drop_unreadable(lines):
    out = [[w for w in l if '?' not in w and w] for l in lines]
    return [l for l in out if l]

def load_corpus(name):
    if name == 'book':
        recs = zlparse.parse()
        lines = [r['words'] for r in recs]
        groups = {'A': [r['words'] for r in recs if r['lang'] == 'A'],
                  'B': [r['words'] for r in recs if r['lang'] == 'B']}
        return lines, groups
    path = {'dante': 'inputs/dante_clean_v1.txt',
            'manzoni': 'inputs/manzoni_1840_clean_A.txt'}[name]
    lines = []
    for raw in open(os.path.join(ROOT, path), encoding='utf-8', errors='replace'):
        ws = re.findall(r"[a-z']+", raw.lower())
        if ws:
            lines.append(ws)
    return lines, {}

def run(lines, groups):
    res = {}
    targets = {'ALL': lines}
    targets.update(groups)
    for gname, g in targets.items():
        if not g:
            continue
        block = {}
        base = None
        for mode in ('F', 'R1', 'R2'):
            m = measure(transform(g, mode))
            if mode == 'F':
                base = m
            m['LTV_vs_F'] = tvd(base['_lens'], m['_lens'])
            block[mode] = m
        allw = [w for l in g for w in l]
        rng = random.Random('%s:%s' % (SEED, gname))
        if len(allw) > NULL_SAMPLE:
            allw = rng.sample(allw, NULL_SAMPLE)
        Ms = null_M(allw, rng, REPS)
        block['control'] = dict(reps=REPS, seed=SEED, n_null_words=len(allw),
                                M_median=Ms[len(Ms) // 2],
                                M_p2_5=Ms[int(0.025 * len(Ms))],
                                M_p97_5=Ms[int(0.975 * len(Ms)) - 1],
                                M_mean=sum(Ms) / len(Ms))
        res[gname] = block
    return res

def verdict(block):
    MF, MR2 = block['F']['M'], block['R2']['M']
    p2, p97 = block['control']['M_p2_5'], block['control']['M_p97_5']
    if MR2 > MF and (MR2 - MF) > (p97 - p2):
        return 'PASS'
    return 'FAIL'

os.makedirs('results', exist_ok=True)
want = sys.argv[1:] or ['book', 'dante', 'manzoni']
out = {}
for name in want:
    lines, groups = load_corpus(name)
    lines = drop_unreadable(lines)
    groups = {k: drop_unreadable(v) for k, v in groups.items()}
    out[name] = run(lines, groups)
    json.dump(out[name], open('results/_a_%s.json' % name, 'w'), indent=1, ensure_ascii=False, sort_keys=True)

if len(want) < 3:
    print('partial run written for', want)
    sys.exit(0)
for name in ('book', 'dante', 'manzoni'):
    if name not in out:
        out[name] = json.load(open('results/_a_%s.json' % name))
v = {g: verdict(out['book'][g]) for g in ('A', 'B', 'ALL')}
ctrl_sign = {g: ('POS' if out['book'][g]['control']['M_median'] > 0 else 'NEG') for g in ('A', 'B')}
res = dict(prereg=dict(seed=SEED, reps=REPS, class_len=2, top_k=4, transforms=['F', 'R1', 'R2'],
                       null_sample=NULL_SAMPLE),
           corpora=out, verdict_a=v, controls_M_positive=ctrl_sign)
for c in out.values():
    for g in c.values():
        for mode in ('F', 'R1', 'R2'):
            for k in ('_lens', '_end', '_beg'):
                g[mode].pop(k, None)
os.makedirs('results', exist_ok=True)
json.dump(res, open('results/order_a_direction.json', 'w'), indent=1, ensure_ascii=False, sort_keys=True)

print('%-8s %-4s %-3s %8s %8s %8s %8s %8s %8s %6s' % ('corpus', 'grp', 'tr', 'H_beg', 'H_end', 'M', 'C4_beg', 'C4_end', 'E', 'LTV'))
for name in ('book', 'dante', 'manzoni'):
    for g in ('A', 'B', 'ALL'):
        if g not in out[name]:
            continue
        b = out[name][g]
        for mode in ('F', 'R1', 'R2'):
            m = b[mode]
            print('%-8s %-4s %-3s %8.4f %8.4f %8.4f %8.3f %8.3f %8.4f %6.4f' % (
                name, g, mode, m['H_beg'], m['H_end'], m['M'], m['C4_beg'], m['C4_end'], m['E'], m['LTV_vs_F']))
        c = b['control']
        print('%-8s %-4s ctl  M median %.4f [%.4f, %.4f]  n=%d' % (name, g, c['M_median'], c['M_p2_5'], c['M_p97_5'], c['reps']))
print('verdict (a):', v, '| control M sign:', ctrl_sign)
