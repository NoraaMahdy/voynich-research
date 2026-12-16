import csv, collections, sys, random, math, re, json
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

CELL = {}; TABLES = []
for r in csv.DictReader(open('/downloads/naibbe_tables_greshko2025-f3504ab9.csv', encoding='utf-8-sig')):
    st, tb, le = r['code'].split('_')
    CELL[(st, tb, le)] = r['glyphs']
    if tb not in TABLES:
        TABLES.append(tb)
ALPHA = sorted({le for (st, tb, le) in CELL})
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


# ---- Pliny letter model (trigram, simple backoff) ----
pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
AL = set(ALPHA)
pl = ''.join(c for c in pl if c in AL)
uni = collections.Counter(pl); bi = collections.Counter(pl[i:i + 2] for i in range(len(pl) - 1))
tri = collections.Counter(pl[i:i + 3] for i in range(len(pl) - 2))
Nu = sum(uni.values()); Nb = sum(bi.values()); Nt = sum(tri.values()); V = len(uni)
_c = {}


def lp3(a, b, c):
    k = (a, b, c)
    v = _c.get(k)
    if v is not None:
        return v
    p1 = (uni.get(c, 0) + 0.05) / (Nu + 0.05 * V)
    p2 = (bi.get(b + c, 0) + 0.05) / (uni.get(b, 0) + 0.05 * V)
    p3 = (tri.get(a + b + c, 0) + 0.05) / (bi.get(a + b, 0) + 0.05 * V)
    p = 0.8 * p3 + 0.15 * p2 + 0.05 * p1
    v = math.log(p)
    _c[k] = v
    return v


# ---- Pliny unit bigrams for the independent metric ----
rng = random.Random(61); pu = []; i = 0
while i < len(pl):
    if i == len(pl) - 1 or rng.random() < 17 / 36:
        pu.append(pl[i]); i += 1
    else:
        pu.append(pl[i:i + 2]); i += 2
ubc = collections.Counter(zip(pu, pu[1:]))


def build(path, is_zl):
    lines = []
    if is_zl:
        for line in open(path, encoding='utf-8', errors='replace'):
            m = re.match(r"^<([^>]+)>\s*(.*)$", line)
            if not m:
                continue
            tag, body = m.groups()
            if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)", tag):
                continue
            b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
            b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
            b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
            seq = []
            for w in b.split():
                t = ''.join(su(w)); d = decompositions(t)
                if len(d) == 1:
                    seq.append(t)
            if seq:
                lines.append(seq)
    else:
        for line in open(path):
            seq = [w for w in line.split() if len(decompositions(w)) == 1]
            if seq:
                lines.append(seq)
    return lines


def run(path, is_zl, label, starts, seeds_each, iters):
    lines = build(path, is_zl)
    sym = {}
    for l in lines:
        for t in l:
            sym.setdefault(t, decompositions(t)[0])
    freq = collections.Counter(t for l in lines for t in l)
    cell2lines = collections.defaultdict(set)
    for li, l in enumerate(lines):
        for t in l:
            for c in sym[t]:
                cell2lines[c].add(li)

    def unit(t, pi):
        d = sym[t]
        return pi[(d[0][1], d[0][2])] if len(d) == 1 else pi[(d[0][1], d[0][2])] + pi[(d[1][1], d[1][2])]

    def line_chars(li, pi):
        return ''.join(unit(t, pi) for t in lines[li])

    def line_score(li, pi):
        s = line_chars(li, pi)
        return sum(lp3(s[i], s[i + 1], s[i + 2]) for i in range(len(s) - 2))

    def attest(pi):
        tot = ok = 0
        for l in lines:
            for a, b in zip(l, l[1:]):
                tot += 1
                if ubc.get((unit(a, pi), unit(b, pi)), 0) > 0:
                    ok += 1
        return round(100.0 * ok / max(1, tot), 2)

    def start_published():
        return {(t, L): L for t in TABLES for L in ALPHA}

    def start_rank():
        # per table: cells sorted by corpus frequency of their glyph vs Latin letter frequency
        lf = collections.Counter(pl); letters_by_freq = [L for L, _ in lf.most_common()]
        pi = {}
        for tb in TABLES:
            cells = []
            for L in ALPHA:
                g = None
                for st in ('unigram', 'prefix', 'suffix'):
                    if (st, tb, L) in CELL:
                        g = CELL[(st, tb, L)]
                        break
                cells.append((freq.get(g, 0), L))
            cells.sort(reverse=True)
            for (f, L), target in zip(cells, letters_by_freq):
                pi[(tb, L)] = target
        return pi

    OUT = {'corpus': label, 'symbols': len(sym), 'lines': len(lines)}
    best = None; bestpi = None; besttrace = None
    for sname in starts:
        pi0 = start_published() if sname == 'published' else start_rank()
        for k in range(seeds_each):
            rnd = random.Random(1000 * k + (0 if sname == 'published' else 7))
            pi = dict(pi0)
            cur = sum(line_score(li, pi) for li in range(len(lines)))
            trace = [(0, attest(pi))]
            T0 = 0.6
            for it in range(1, iters + 1):
                tb = rnd.choice(TABLES)
                L1, L2 = rnd.sample(ALPHA, 2)
                if pi[(tb, L1)] == pi[(tb, L2)]:
                    continue
                aff = set()
                for st in ('unigram', 'prefix', 'suffix'):
                    aff |= cell2lines.get((st, tb, L1), set())
                    aff |= cell2lines.get((st, tb, L2), set())
                old = sum(line_score(li, pi) for li in aff)
                pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
                new = sum(line_score(li, pi) for li in aff)
                temp = T0 if it <= 20000 else 0.02
                if new >= old or rnd.random() < math.exp(min(0.0, (new - old) / temp)):
                    cur += new - old
                else:
                    pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
                if it % 1000 == 0:
                    trace.append((it, attest(pi)))
            print('run', sname, k, 'attest', attest(pi), flush=True)
            if best is None or cur > best:
                best = cur; bestpi = dict(pi); besttrace = trace
                OUT['start'] = sname
    OUT['iters'] = iters
    OUT['attest_end'] = attest(bestpi)
    OUT['trace'] = besttrace
    OUT['first_line_80'] = ' '.join(unit(t, bestpi) for t in lines[0][:80])
    return OUT, bestpi


import time as _t
_t0 = _t.time()
o1, pi1 = run('/downloads/ZL3b-n-7b351ee4.txt', True, 'ZL3b',
              ['published', 'rank'], 15, 3000)
print('elapsed', round(_t.time() - _t0, 1))
print(json.dumps(o1, ensure_ascii=False, indent=1))
json.dump(o1, open('/downloads/gen/tri_zl.json', 'w'), ensure_ascii=False, indent=1)
with open('/downloads/gen/best_map_tri.tsv', 'w') as f:
    for (t, L), v in sorted(pi1.items()):
        f.write('%s\t%s\t%s\n' % (t, L, v))
