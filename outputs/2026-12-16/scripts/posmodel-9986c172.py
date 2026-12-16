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


def decomps(tok):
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


# ---- Latin word-position model ----
def latin_words(path):
    t = open(path, encoding='utf-8', errors='replace').read().lower()
    m = re.search(r"\*\*\* ?START OF[^\n]*\n(.*?)\*\*\* ?END OF", t, re.S)
    if m:
        t = m.group(1)
    t = t.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
    t = ''.join(c if c in 'abcdefghilmnopqrstuvxyz' else ' ' for c in t)
    return t.split()


ws = latin_words('/downloads/voynich-kinnovich_placeholder' if False else '/downloads/voynich-kinnison/pg18837_latin_source.txt.txt')
start = collections.Counter(w[0] for w in ws if w)
end = collections.Counter(w[-1] for w in ws if w)
endbi = collections.Counter(w[-2:] for w in ws if len(w) >= 2)
Ns = sum(start.values()); Ne = sum(end.values()); Nb = sum(endbi.values())
V = 23


def sc_unit(u):
    if len(u) == 1:
        p = (start.get(u, 0) + 0.1) / (Ns + 0.1 * V)
        q = (end.get(u, 0) + 0.1) / (Ne + 0.1 * V)
        return math.log(0.5 * p + 0.5 * q)
    p = (start.get(u[0], 0) + 0.1) / (Ns + 0.1 * V)
    q = (endbi.get(u, 0) + 0.1) / (Nb + 0.1 * V)
    return math.log(0.5 * p + 0.5 * q)


_sc = {}


def sc(u):
    v = _sc.get(u)
    if v is None:
        v = sc_unit(u)
        _sc[u] = v
    return v


ENDINGS = {'us', 'um', 'is', 'am', 'em', 'ae', 'or', 'ar', 'ur', 'os', 'as', 'es', 'om', 'on', 'ia', 'io'}
END1 = set('oiuae')


def load(path, is_zl):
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
            toks = [''.join(su(w)) for w in b.split()]
            toks = [t for t in toks if len(decomps(t)) == 1]
            if toks:
                lines.append(toks)
    else:
        for line in open(path):
            toks = [w for w in line.split() if len(decomps(w)) == 1]
            if toks:
                lines.append(toks)
    return lines


rng = random.Random(61); pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
pl = ''.join(c for c in pl if c in ALPHA)
pu = []; i = 0
while i < len(pl):
    if i == len(pl) - 1 or rng.random() < 17 / 36:
        pu.append(pl[i]); i += 1
    else:
        pu.append(pl[i:i + 2]); i += 2
ubc = collections.Counter(zip(pu, pu[1:]))


def run(path, is_zl, label, seeds=8, moves=30000):
    lines = load(path, is_zl)
    sym = {}
    for l in lines:
        for t in l:
            sym.setdefault(t, decomps(t)[0])
    freq = collections.Counter(t for l in lines for t in l)
    cell2sym = collections.defaultdict(set)
    for s, d in sym.items():
        for c in d:
            cell2sym[c].add(s)

    def unit(s, pi):
        d = sym[s]
        return pi[(d[0][1], d[0][2])] if len(d) == 1 else pi[(d[0][1], d[0][2])] + pi[(d[1][1], d[1][2])]

    def attest(pi):
        tot = ok = 0
        for l in lines:
            for a, b in zip(l, l[1:]):
                tot += 1
                if ubc.get((unit(a, pi), unit(b, pi)), 0) > 0:
                    ok += 1
        return round(100.0 * ok / max(1, tot), 2)

    def endings(pi):
        n = ok = 0
        for s, f in freq.items():
            u = unit(s, pi)
            n += f
            if (len(u) == 2 and u in ENDINGS) or (len(u) == 1 and u in END1):
                ok += f
        return round(100.0 * ok / max(1, n), 2)

    def start_pub():
        return {(t, L): L for t in TABLES for L in ALPHA}

    def start_rank():
        lf = collections.Counter(pl); letters = [L for L, _ in lf.most_common()]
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
            for (f, L), tgt in zip(cells, letters):
                pi[(tb, L)] = tgt
        return pi

    def start_rand():
        vals = list(ALPHA) * 0
        pi = {}
        for tb in TABLES:
            v = list(ALPHA)
            random.Random(hash(tb) % 9999).shuffle(v)
            for L, x in zip(ALPHA, v):
                pi[(tb, L)] = x
        return pi

    def hill(pi0, seed):
        rnd = random.Random(seed)
        pi = dict(pi0)
        cur = sum(f * sc(unit(s, pi)) for s, f in freq.items())
        best = cur; bestpi = dict(pi)
        for mv in range(moves):
            tb = rnd.choice(TABLES)
            L1, L2 = rnd.sample(ALPHA, 2)
            aff = set()
            for st in ('unigram', 'prefix', 'suffix'):
                aff |= cell2sym.get((st, tb, L1), set())
                aff |= cell2sym.get((st, tb, L2), set())
            old = sum(freq[s] * sc(unit(s, pi)) for s in aff)
            pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
            new = sum(freq[s] * sc(unit(s, pi)) for s in aff)
            if new >= old:
                cur += new - old
                if cur > best:
                    best = cur; bestpi = dict(pi)
            else:
                pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
        return best, bestpi

    OUT = {'corpus': label, 'symbols': len(sym), 'tokens': sum(freq.values())}
    for name, mk in (('published', start_pub), ('rank', start_rank), ('random', start_rand)):
        pi0 = mk()
        OUT[name + '_start'] = {'attest': attest(pi0), 'endings': endings(pi0)}
        bestv = None; bestpi = None
        for k in range(seeds):
            v, pi = hill(pi0, 100 + k)
            if bestv is None or v > bestv:
                bestv, bestpi = v, pi
        OUT[name + '_end'] = {'attest': attest(bestpi), 'endings': endings(bestpi)}
    OUT['first_line_80'] = ' '.join(unit(t, bestpi) for t in lines[0][:80])
    return OUT


o = run('/downloads/ZL3b-n-7b351ee4.txt', True, 'ZL3b')
print(json.dumps(o, ensure_ascii=False, indent=1))
json.dump(o, open('/downloads/gen/pos_zl.json', 'w'), ensure_ascii=False, indent=1)
o2 = run('/downloads/workshop_k2_s61-0b395979.txt', False, 'generated', seeds=3, moves=10000)
print(json.dumps(o2, ensure_ascii=False, indent=1))
json.dump(o2, open('/downloads/gen/pos_gen.json', 'w'), ensure_ascii=False, indent=1)
