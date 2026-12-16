import csv, collections, sys, random, math, re, json
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

CELL = {}          # (state, table, letter) -> glyph
TABLES = []
for r in csv.DictReader(open('/downloads/naibbe_tables_greshko2025-f3504ab9.csv', encoding='utf-8-sig')):
    st, tb, le = r['code'].split('_')
    CELL[(st, tb, le)] = r['glyphs']
    if tb not in TABLES:
        TABLES.append(tb)
ALPHA = sorted({le for (st, tb, le) in CELL})
byglyph = collections.defaultdict(list)
for k, g in CELL.items():
    byglyph[(k[0], g)].append(k)      # (state, glyph) -> cells

pre_g = collections.defaultdict(list); suf_g = collections.defaultdict(list); uni_g = collections.defaultdict(list)
for (st, tb, le), g in CELL.items():
    {'unigram': uni_g, 'prefix': pre_g, 'suffix': suf_g}[st][g].append((tb, le))


def decompositions(tok):
    out = []
    for (tb, le) in uni_g.get(tok, []):
        out.append((('unigram', tb, le),))
    for i in range(1, len(tok)):
        L, R = tok[:i], tok[i:]
        if L in pre_g and R in suf_g:
            for (t1, A) in pre_g[L]:
                for (t2, B) in suf_g[R]:
                    out.append((('prefix', t1, A), ('suffix', t2, B)))
    return list(dict.fromkeys(out))


# ---- Pliny model ----
pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
AL = set(ALPHA)
pl = ''.join(c for c in pl if c in AL)
rng = random.Random(61); pu = []; i = 0
while i < len(pl):
    if i == len(pl) - 1 or rng.random() < 17 / 36:
        pu.append(pl[i]); i += 1
    else:
        pu.append(pl[i:i + 2]); i += 2
bc = collections.Counter(zip(pu, pu[1:])); uc = collections.Counter(pu)
V = sorted(uc)


_lpc = {}


def lp(a, b):
    k = (a, b)
    v = _lpc.get(k)
    if v is None:
        v = math.log((bc.get(k, 0) + 0.1) / (uc.get(a, 0) + 0.1 * len(V)))
        _lpc[k] = v
    return v


def build(corpus_lines, is_zl):
    lines = []
    if is_zl:
        for line in open(corpus_lines, encoding='utf-8', errors='replace'):
            m = re.match(r"^<([^>]+)>\s*(.*)$", line)
            if not m:
                continue
            tag, body = m.groups()
            if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)", tag):
                continue
            b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
            b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
            b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
            toks = b.split()
            seq = []
            for w in toks:
                d = decompositions(''.join(su(w)))
                if len(d) == 1:
                    seq.append((''.join(su(w)), d[0]))
            if seq:
                lines.append(seq)
    else:
        for line in open(corpus_lines):
            seq = []
            for w in line.split():
                d = decompositions(w)
                if len(d) == 1:
                    seq.append((w, d[0]))
            if seq:
                lines.append(seq)
    return lines


def run(corpus_lines, is_zl, seeds=30, iters=60000, label=''):
    lines = build(corpus_lines, is_zl)
    sym = {}
    for l in lines:
        for tok, d in l:
            sym[tok] = d
    S = sorted(sym)
    cell2sym = collections.defaultdict(list)
    for s in S:
        for c in sym[s]:
            cell2sym[c].append(s)
    big = collections.Counter()
    for l in lines:
        for a, b in zip(l, l[1:]):
            big[(a[0], b[0])] += 1
    sym2big = collections.defaultdict(list)
    for (a, b), n in big.items():
        sym2big[a].append(((a, b), n))
        if b != a:
            sym2big[b].append(((a, b), n))
    OUT = {'corpus': label, 'symbols': len(S), 'lines': len(lines),
           'bigram_types': len(big), 'bigram_tokens': sum(big.values())}

    def unit(s, pi):
        d = sym[s]
        if len(d) == 1:
            return pi[(d[0][1], d[0][2])]
        return pi[(d[0][1], d[0][2])] + pi[(d[1][1], d[1][2])]

    def total(pi):
        return sum(n * lp(unit(a, pi), unit(b, pi)) for (a, b), n in big.items())

    def attest(pi):
        tot = ok = 0
        for (a, b), n in big.items():
            tot += n
            if bc.get((unit(a, pi), unit(b, pi)), 0) > 0:
                ok += n
        return round(100.0 * ok / max(1, tot), 2)

    def hill(seed, iters):
        rnd = random.Random(seed)
        pi = {(t, L): L for t in TABLES for L in ALPHA}
        cur = total(pi)
        best = cur; bestpi = dict(pi)
        T = 0.6
        trace = [(0, attest(pi))]
        for it in range(1, iters + 1):
            t = rnd.choice(TABLES)
            L1, L2 = rnd.sample(ALPHA, 2)
            if pi[(t, L1)] == pi[(t, L2)]:
                continue
            affected = set()
            for st in ('unigram', 'prefix', 'suffix'):
                for s in cell2sym.get((st, t, L1), []) + cell2sym.get((st, t, L2), []):
                    affected.add(s)
            pairs = set()
            for s in affected:
                for p, n in sym2big[s]:
                    pairs.add(p)
            old = sum(big[(x, y)] * lp(unit(x, pi), unit(y, pi)) for (x, y) in pairs)
            pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
            new = sum(big[(x, y)] * lp(unit(x, pi), unit(y, pi)) for (x, y) in pairs)
            if new >= old or rnd.random() < math.exp((new - old) / max(T, 1e-9)):
                cur += new - old
                if cur > best:
                    best = cur; bestpi = dict(pi)
            else:
                pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
            T *= 0.99995
            if it % 10000 == 0:
                trace.append((it, attest(pi)))
        return best, bestpi, trace, attest(pi)

    start = attest({(t, L): L for t in TABLES for L in ALPHA})
    OUT['attest_start'] = start
    bestall = None; bestpi = None; besttrace = None
    for seed in range(seeds):
        b, pi, tr, fin = hill(seed, iters)
        if bestall is None or b > bestall:
            bestall, bestpi, besttrace, bestfin = b, pi, tr, fin
    OUT['seeds'] = seeds
    OUT['iters'] = iters
    OUT['attest_best_end'] = bestfin
    OUT['trace_best_run'] = besttrace
    OUT['first_line_80'] = ' '.join(unit(t, bestpi) for t, d in lines[0][:80])
    return OUT, bestpi, sym


import time
t0 = time.time()
o_zl, pi_zl, sym_zl = run('/downloads/ZL3b-n-7b351ee4.txt', True, 30, 20000, 'ZL3b')
print('elapsed', round(time.time() - t0, 1))
print(json.dumps(o_zl, ensure_ascii=False, indent=1))
json.dump(o_zl, open('/downloads/gen/pertable_zl.json', 'w'), ensure_ascii=False, indent=1)
o_gen, pi_gen, sym_gen = run('/downloads/workshop_k2_s61-0b395979.txt', False, 5, 20000, 'generated')
print(json.dumps(o_gen, ensure_ascii=False, indent=1))
json.dump(o_gen, open('/downloads/gen/pertable_gen.json', 'w'), ensure_ascii=False, indent=1)
with open('/downloads/gen/best_map_pertable.tsv', 'w') as f:
    for (t, L), v in sorted(pi_zl.items()):
        f.write('%s\t%s\t%s\n' % (t, L, v))
