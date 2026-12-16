import csv, collections, sys, random, math, re, json, os, time
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

STATE = '/downloads/gen/tri_state.json'
TOTAL = 60000
CHUNK = 10000
BUDGET = float(sys.argv[1]) if len(sys.argv) > 1 else 280.0
SEEDS_PER_START = 4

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
while i < len(pl):
    if i == len(pl) - 1 or rng.random() < 17 / 36:
        pu.append(pl[i]); i += 1
    else:
        pu.append(pl[i:i + 2]); i += 2
ubc = collections.Counter(zip(pu, pu[1:]))

lines = []
for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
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
        t = ''.join(su(w))
        if len(decompositions(t)) == 1:
            seq.append(t)
    if seq:
        lines.append(seq)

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


def line_score(li, pi):
    s = ''.join(unit(t, pi) for t in lines[li])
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


def temp(mv):
    return 1.0 if mv < 30000 else (0.3 if mv < 50000 else 0.05)


st = json.load(open(STATE)) if os.path.exists(STATE) else {}
keys = ['%s:%d' % (s, k) for s in ('published', 'rank') for k in range(SEEDS_PER_START)]
t0 = time.time()
done_any = False
for key in keys:
    if time.time() - t0 > BUDGET:
        break
    sname, kk = key.split(':'); k = int(kk)
    if key not in st:
        pi = start_published() if sname == 'published' else start_rank()
        cur = sum(line_score(li, pi) for li in range(len(lines)))
        st[key] = {'moves': 0, 'pi': {f'{t}|{L}': v for (t, L), v in pi.items()}, 'cur': cur,
                   'best': cur, 'best_pi': {f'{t}|{L}': v for (t, L), v in pi.items()},
                   'trace': [[0, attest(pi)]]}
    S = st[key]
    if S['moves'] >= TOTAL:
        continue
    pi = {tuple(k2.split('|')): v for k2, v in S['pi'].items()}
    cur = S['cur']
    rnd = random.Random(5000 + k + (0 if sname == 'published' else 99))
    target = min(TOTAL, S['moves'] + CHUNK)
    while S['moves'] < target:
        mv = S['moves']
        tb = rnd.choice(TABLES)
        L1, L2 = rnd.sample(ALPHA, 2)
        if pi[(tb, L1)] == pi[(tb, L2)]:
            S['moves'] += 1
            continue
        aff = set()
        for s2 in ('unigram', 'prefix', 'suffix'):
            aff |= cell2lines.get((s2, tb, L1), set())
            aff |= cell2lines.get((s2, tb, L2), set())
        old = sum(line_score(li, pi) for li in aff)
        pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
        new = sum(line_score(li, pi) for li in aff)
        T = temp(mv)
        if new >= old or rnd.random() < math.exp(min(0.0, (new - old) / T)):
            cur += new - old
        else:
            pi[(tb, L1)], pi[(tb, L2)] = pi[(tb, L2)], pi[(tb, L1)]
        S['moves'] += 1
        if S['moves'] % 5000 == 0:
            a = attest(pi)
            S['trace'].append([S['moves'], a])
            if cur > S['best']:
                S['best'] = cur
                S['best_pi'] = {f'{t}|{L}': v for (t, L), v in pi.items()}
    S['pi'] = {f'{t}|{L}': v for (t, L), v in pi.items()}
    S['cur'] = cur
    if cur > S['best']:
        S['best'] = cur
        S['best_pi'] = {f'{t}|{L}': v for (t, L), v in pi.items()}
    json.dump(st, open(STATE, 'w'))
    print('chunk done', key, 'moves', S['moves'], 'attest_now', S['trace'][-1][1], flush=True)
    done_any = True
json.dump(st, open(STATE, 'w'))
print('elapsed', round(time.time() - t0, 1), 'keys_done', sum(1 for k in keys if st.get(k, {}).get('moves', 0) >= TOTAL), '/', len(keys))
