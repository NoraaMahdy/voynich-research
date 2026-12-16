import csv, collections, sys, random, math, re, json, time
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


pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
AL = set(ALPHA)
pl = ''.join(c for c in pl if c in AL)
uni = collections.Counter(pl); bi = collections.Counter(pl[i:i + 2] for i in range(len(pl) - 1))
tri = collections.Counter(pl[i:i + 3] for i in range(len(pl) - 2))
Nu = sum(uni.values()); V = len(uni)
_c = {}


def lp3(a, b, c):
    k = (a, b, c)
    v = _c.get(k)
    if v is not None:
        return v
    p1 = (uni.get(c, 0) + 0.05) / (Nu + 0.05 * V)
    p2 = (bi.get(b + c, 0) + 0.05) / (uni.get(b, 0) + 0.05 * V)
    p3 = (tri.get(a + b + c, 0) + 0.05) / (bi.get(a + b, 0) + 0.05 * V)
    v = math.log(0.8 * p3 + 0.15 * p2 + 0.05 * p1)
    _c[k] = v
    return v


rng = random.Random(61); pu = []; i = 0
while len(pu) == 0 or i < len(pl):
    if i >= len(pl) - 1:
        break
    if rng.random() < 17 / 36:
        pu.append(pl[i]); i += 1
    else:
        pu.append(pl[i:i + 2]); i += 2
ubc = collections.Counter(zip(pu, pu[1:]))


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
            toks = [t for t in toks if decomps(t)]
            if toks:
                lines.append(toks)
    else:
        for line in open(path):
            toks = [w for w in line.split() if decomps(w)]
            if toks:
                lines.append(toks)
    return lines


def unit_of(d, pi):
    return pi[(d[0][1], d[0][2])] if len(d) == 1 else pi[(d[0][1], d[0][2])] + pi[(d[1][1], d[1][2])]


def run(path, is_zl, label, pi0, iters=5, moves=5000):
    lines = load(path, is_zl)
    OUT = {'corpus': label, 'lines': len(lines), 'tokens': sum(len(l) for l in lines)}
    pi = dict(pi0)
    traces = []
    for it in range(iters):
        # E-step: greedy split choice given context
        symlines = []
        for l in lines:
            out = ''
            ids = []
            for t in l:
                best = None
                for d in decomps(t):
                    u = unit_of(d, pi)
                    sc = sum(lp3(out[j - 2], out[j - 1], u[j]) for j in range(len(u)) if len(out) >= 2) if out else 0.0
                    sc -= 0.0
                    if best is None or sc > best[0]:
                        best = (sc, d, u)
                ids.append((t, best[1]))
                out += best[2]
            symlines.append(ids)
        # M-step: swaps within tables on fixed splits
        symid = {}
        for l in symlines:
            for t, d in l:
                symid[(t, d)] = d
        cell2lines = collections.defaultdict(set)
        for li, l in enumerate(symlines):
            for t, d in l:
                for c in d:
                    cell2lines[c].add(li)

        def lscore(li):
            s = ''.join(unit_of(d, pi) for t, d in symlines[li])
            return sum(lp3(s[i], s[i + 1], s[i + 2]) for i in range(len(s) - 2))

        rnd = random.Random(11 + it)
        cur = sum(lscore(li) for li in range(len(symlines)))
        for mv in range(moves):
            tb = rnd.choice(TABLES)
            L1, L2 = rnd.sample(ALPHA, 2)
            if pi[(tb, L1)] == pi[(tb, L2)]:
                continue
            aff = set()
            for st in ('unigram', 'prefix', 'suffix'):
                aff |= cell2lines.get((st, tb, L1), set())
                aff |= cell2lines.get((st, tb, L2), set())
            old = sum(lscore(li) for li in aff)
            pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
            new = sum(lscore(li) for li in aff)
            if new >= old or rnd.random() < math.exp(min(0.0, (new - old) / 0.05)):
                cur += new - old
            else:
                pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
        # independent metric
        tot = ok = 0
        for l in symlines:
            for (t1, d1), (t2, d2) in zip(l, l[1:]):
                tot += 1
                if ubc.get((unit_of(d1, pi), unit_of(d2, pi)), 0) > 0:
                    ok += 1
        att = round(100.0 * ok / max(1, tot), 2)
        traces.append(att)
        print(label, 'iter', it, 'attest', att, flush=True)
    OUT['trace'] = traces
    OUT['first_line_80'] = ' '.join(unit_of(d, pi) for t, d in symlines[0][:80])
    return OUT, pi


pi0 = {}
for line in open('/downloads/gen/best_map_tri60.tsv'):
    t, L, v = line.rstrip('\n').split('\t')
    pi0[(t, L)] = v
import random as _r
_rn = _r.Random(3)
rand_pi = {(t, L): v for (t, L), v in pi0.items()}
vals = list(rand_pi.values()); _rn.shuffle(vals)
rand_pi = {k: v for k, v in zip(list(rand_pi), vals)}
o1, pi1 = run('/downloads/ZL3b-n-7b351ee4.txt', True, 'ZL3b_randstart', rand_pi, 3, 5000)
print(json.dumps(o1, ensure_ascii=False, indent=1))
json.dump(o1, open('/downloads/gen/em_null.json', 'w'), ensure_ascii=False, indent=1)
with open('/downloads/gen/best_map_em.tsv', 'w') as f:
    for (t, L), v in sorted(pi1.items()):
        f.write('%s\t%s\t%s\n' % (t, L, v))
o2, pi2 = run('/downloads/workshop_k2_s61-0b395979.txt', False, 'generated', pi0, 2, 5000)
print(json.dumps(o2, ensure_ascii=False, indent=1))
json.dump(o2, open('/downloads/gen/em_gen.json', 'w'), ensure_ascii=False, indent=1)
