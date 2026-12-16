# -*- coding: utf-8 -*-
"""Quad verification, part 2: comparability diagnostics + matched-depth measures.
Definitions for the 'parent' measure are copied verbatim from morph_net (minocc 5, pct .95, maxsuf 4,
cells on tokens of length 5 and 6, stem >= 2 chars, longest qualifying suffix wins, SUF reported = suffixes actually used).
"""
import re, json, collections, statistics, random

N = 9992; MINOCC = 5; PCT = 0.95; MAXSUF = 4; LT = (5, 6)


def load_zl():
    zl = []
    for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m: continue
        tag, body = m.groups()
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        zl += [''.join(w) for w in b.split() if w]
    return zl[:N]


def load_pliny():
    pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
    pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
    pl = re.sub(r"[^a-z ]", " ", pl)
    return pl.split()[:N]


def inventory(toks):
    end = collections.Counter(); tot = collections.Counter()
    for t in toks:
        L = len(t)
        for k in range(1, min(MAXSUF, L - 1) + 1): end[t[-k:]] += 1
        for i in range(L):
            for k in range(1, min(MAXSUF, L - i) + 1): tot[t[i:i + k]] += 1
    return {s for s in end if end[s] >= MINOCC and end[s] / tot[s] >= PCT}, end, tot


def network(toks):
    SUF, end, tot = inventory(toks)
    cells = collections.defaultdict(set); occ = collections.Counter()
    for t in toks:
        if len(t) not in LT: continue
        for k in range(min(MAXSUF, len(t) - 2), 0, -1):
            s = t[-k:]
            if s in SUF:
                cells[t[:-k]].add(s); occ[t[:-k]] += 1; break
    used = set()
    for v in cells.values(): used |= v
    return {'inv': len(SUF), 'used': used, 'cells': dict(cells), 'occ': dict(occ)}


def pmetrics(toks):
    net = network(toks)
    cells, occ = net['cells'], net['occ']
    per = [len(v) for v in cells.values()]
    tokc = [occ[s] for s in cells]
    def cond(th):
        xs = [(len(v), occ[s]) for s, v in cells.items() if occ[s] >= th]
        if not xs: return {'stems': 0, 'single_pct': None, 'mean_suf': None}
        return {'stems': len(xs),
                'single_pct': round(100.0 * sum(1 for a, b in xs if a == 1) / len(xs), 1),
                'mean_suf': round(sum(a for a, b in xs) / len(xs), 2)}
    n56 = sum(1 for t in toks if len(t) in LT)
    return {'inv_suffixes': net['inv'], 'used_suffixes': len(net['used']), 'stems': len(cells),
            'cells': sum(per),
            'mean_suf': round(sum(per) / max(1, len(per)), 2),
            'median_suf': statistics.median(per) if per else 0,
            'max_suf': max(per) if per else 0,
            'single_pct': round(100.0 * sum(1 for x in per if x == 1) / max(1, len(per)), 1),
            'covered': sum(tokc), 'len56': n56,
            'coverage_pct': round(100.0 * sum(tokc) / max(1, n56), 1),
            'tokens_per_stem_mean': round(sum(tokc) / max(1, len(tokc)), 2),
            'tokens_per_stem_median': statistics.median(tokc) if tokc else 0,
            'ge3': cond(3), 'ge5': cond(5), 'ge10': cond(10)}


def gen_free(stems, sufs, rnd, weights=None):
    if weights is None:
        return [rnd.choice(stems) + rnd.choice(sufs) for _ in range(N)]
    return [rnd.choices(stems, weights=weights, k=1)[0] + rnd.choice(sufs) for _ in range(N)]


def gen_cons(stems, sufs, rnd, weights=None):
    table = {s: rnd.sample(sufs, rnd.randint(1, 3)) for s in stems}
    if weights is None:
        return [rnd.choice(stems) + rnd.choice(table[s]) for s in [rnd.choice(stems)] * N] if False else \
               [ (lambda s: s + rnd.choice(table[s]))(rnd.choice(stems)) for _ in range(N)]
    return [(lambda s: s + rnd.choice(table[s]))(rnd.choices(stems, weights=weights, k=1)[0]) for _ in range(N)]


def ending_div(toks, k, depths=(2, 3, 5, 10), reps=150, rnd=None):
    g = collections.defaultdict(list)
    for t in toks:
        if len(t) in LT: g[t[:-k]].append(t[-k:])
    out = {}
    for n in depths:
        elig = [v for v in g.values() if len(v) >= n]
        if not elig:
            out[n] = None; continue
        vals = []
        for _ in range(reps):
            s = 0
            for v in elig:
                smp = rnd.sample(v, n)
                s += len(set(smp))
            vals.append(s / len(elig))
        out[n] = {'mean_distinct': round(statistics.mean(vals), 2), 'stems': len(elig)}
    return out


if __name__ == '__main__':
    rnd = random.Random(90210)
    zl = load_zl(); pl = load_pliny()
    netm = network(zl)
    stems = sorted(netm['cells']); sufs = sorted(netm['used'])
    # manuscript stem frequency weights for the matched nulls
    sf = collections.Counter(netm['occ'])
    wts = [sf[s] for s in stems]

    out = {}
    out['manuscript'] = pmetrics(zl)
    out['pliny'] = pmetrics(pl)

    def agg(fn, reps=20):
        rs = [pmetrics(fn()) for _ in range(reps)]
        o = {}
        for k in ('used_suffixes', 'stems', 'cells', 'mean_suf', 'median_suf', 'max_suf', 'single_pct',
                  'covered', 'coverage_pct', 'tokens_per_stem_mean'):
            vals = [r[k] for r in rs]
            o[k] = round(statistics.median(vals), 2)
            o[k + '_range'] = [min(vals), max(vals)]
        for th in ('ge3', 'ge5', 'ge10'):
            vals = [r[th]['single_pct'] for r in rs if r[th]['single_pct'] is not None]
            valm = [r[th]['mean_suf'] for r in rs if r[th]['mean_suf'] is not None]
            o[th] = {'stems': round(statistics.median([r[th]['stems'] for r in rs]), 1),
                     'single_pct': round(statistics.median(vals), 1) if vals else None,
                     'mean_suf': round(statistics.median(valm), 2) if valm else None}
        return o

    out['free'] = agg(lambda: gen_free(stems, sufs, rnd))
    out['constrained'] = agg(lambda: gen_cons(stems, sufs, rnd))
    out['free_matchedfreq'] = agg(lambda: gen_free(stems, sufs, rnd, wts))
    out['constrained_matchedfreq'] = agg(lambda: gen_cons(stems, sufs, rnd, wts))

    # ---- matched-depth measure: fixed k, distinct endings per stem, rarefied ----
    md = {}
    for k in (2, 3, 4):
        md['k%d' % k] = {'manuscript': ending_div(zl, k, rnd=rnd), 'pliny': ending_div(pl, k, rnd=rnd)}
        for nm, fn in (('free', lambda: gen_free(stems, sufs, rnd)),
                       ('constrained', lambda: gen_cons(stems, sufs, rnd)),
                       ('free_matchedfreq', lambda: gen_free(stems, sufs, rnd, wts)),
                       ('constrained_matchedfreq', lambda: gen_cons(stems, sufs, rnd, wts))):
            rr = [ending_div(fn(), k, reps=25, rnd=rnd) for _ in range(4)]
            dd = {}
            for n in (2, 3, 5, 10):
                vals = [r[n]['mean_distinct'] for r in rr if r[n]]
                dd[n] = round(statistics.median(vals), 2) if vals else None
            md['k%d' % k][nm] = dd
    out['ending_diversity'] = md

    # same-token-cost check: how many distinct endings does a stem show when its own token count is used
    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open('/downloads/gen/quad2.json', 'w'), indent=1, default=str)
