# -*- coding: utf-8 -*-
"""Lexicon-segmentation attack on the Voynich letter stream.
Objective: maximize  covered_letters - LAM * n_words  (DP segmentation against a Latin lexicon).
Search: simulated annealing over within-table letter permutations (per-table independent substitution).
"""
import csv, collections, random, math, re, json, sys, time, unicodedata, argparse
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

LAM = 2.0
MAXL = 14

# ---------- glyph tables ----------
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

# ---------- Latin lexicon (UniMorph) ----------
def norm(w):
    w = unicodedata.normalize('NFKD', w)
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower()
    w = w.replace('j', 'i').replace('v', 'u').replace('w', 'u')
    return ''.join(c for c in w if 'a' <= c <= 'z')

LEX = set(); LEMMAS = set()
for line in open('/downloads/lat_unimorph.txt', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 2: continue
    l = norm(p[0]); f = norm(p[1])
    if l: LEMMAS.add(l)
    if 2 <= len(f) <= MAXL: LEX.add(f)
BYLEN = collections.defaultdict(set)
for w in LEX: BYLEN[len(w)].add(w)
LENS = sorted(BYLEN)

def dp_seg(s):
    n = len(s)
    best = [0.0]*(n+1); back = [0]*(n+1)
    for i in range(n-1, -1, -1):
        b = best[i+1]; bl = 0
        for L in LENS:
            j = i+L
            if j > n: break
            if s[i:j] in BYLEN[L]:
                v = L - LAM + best[j]
                if v > b: b = v; bl = L
        best[i] = b; back[i] = bl
    i = 0; words = []; cov = 0
    while i < n:
        L = back[i]
        if L: words.append(s[i:i+L]); cov += L
        i += (L or 1)
    return best[0], cov, words

# ---------- corpora ----------
def zl_lines(path):
    lines = []
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m: continue
        tag, body = m.groups()
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)", tag): continue
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        seq = []
        for w in b.split():
            d = decompositions(''.join(su(w)))
            if len(d) == 1: seq.append(d[0])
        if seq: lines.append(seq)
    return lines

def gen_lines(path, tmap):
    lines = []
    for line in open(path, encoding='utf-8'):
        seq = []
        for w in line.split():
            if w in tmap and tmap[w]:
                seq.append(tmap[w])
        if seq: lines.append(seq)
    return lines

def plain_lines(path):
    txt = open(path, encoding='utf-8', errors='replace').read().lower()
    out = []
    for line in txt.split('\n'):
        s = norm(line)
        if s: out.append([s])
    return out

def stream_of(lines, pi, limit_tokens=None):
    parts = []; n = 0
    for ln in lines:
        for tok in ln:
            parts.append(tok if isinstance(tok, str) else ''.join(pi[(c[1], c[2])] for c in tok))
            n += 1
            if limit_tokens and n >= limit_tokens: return ''.join(parts), n
    return ''.join(parts), n

# ---------- unit-bigram attestation (old metric) ----------
pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
AL = set(ALPHA); pl = ''.join(c for c in pl if c in AL)
rng = random.Random(61); pu = []; i = 0
while i < len(pl):
    if i == len(pl)-1 or rng.random() < 17/36: pu.append(pl[i]); i += 1
    else: pu.append(pl[i:i+2]); i += 2
ubc = collections.Counter(zip(pu, pu[1:]))

def attest(lines, pi):
    units = []
    for ln in lines:
        for tok in ln:
            units.append(tok if isinstance(tok, str) else ''.join(pi[(c[1], c[2])] for c in tok))
    tot = ok = 0
    for a, b in zip(units, units[1:]):
        tot += 1
        if ubc.get((a, b), 0) > 0: ok += 1
    return round(100.0*ok/max(1, tot), 2)

# ---------- search ----------
def hill(lines, seed, iters, start='identity', sample_tokens=520, log=True):
    rnd = random.Random(seed)
    if start == 'identity':
        pi = {(t, L): L for t in TABLES for L in ALPHA}
    else:
        pi = {}
        for t in TABLES:
            perm = ALPHA[:]; rnd.shuffle(perm)
            for a, b in zip(ALPHA, perm): pi[(t, a)] = b
    samp = [tok for ln in lines for tok in ln][:sample_tokens]
    def score():
        s = ''.join(''.join(pi[(c[1], c[2])] for c in tok) for tok in samp)
        v, cov, w = dp_seg(s)
        return v, cov, len(s), len(w)
    cur = score()[0]; best = cur; bestpi = dict(pi)
    T = 0.8
    for it in range(1, iters+1):
        t = rnd.choice(TABLES); L1, L2 = rnd.sample(ALPHA, 2)
        if pi[(t, L1)] == pi[(t, L2)]: continue
        pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
        v = score()[0]
        if v >= cur or rnd.random() < math.exp((v-cur)/max(T, 1e-9)):
            cur = v
            if v > best: best = v; bestpi = dict(pi)
        else:
            pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
        T *= 0.99993
        if log and it % 5000 == 0:
            s = ''.join(''.join(bestpi[(c[1], c[2])] for c in tok) for tok in samp)
            v2, cov, n, w = dp_seg(s)
            print('  seed %d it %d score %.1f cov %.4f words %d' % (seed, it, v2, cov/n, w), flush=True)
    return best, bestpi

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', default='search')
    ap.add_argument('--seeds', default='0')
    ap.add_argument('--iters', type=int, default=30000)
    ap.add_argument('--sample', type=int, default=520)
    ap.add_argument('--start', default='identity')
    ap.add_argument('--out', default='/downloads/gen/lexseg_out.json')
    a = ap.parse_args()
    t0 = time.time()
    zl = zl_lines('/downloads/ZL3b-n-7b351ee4.txt')
    print('lexicon forms %d lemmas %d tables %d' % (len(LEX), len(LEMMAS), len(TABLES)), flush=True)
    if a.mode == 'search':
        res = []
        for sd in [int(x) for x in a.seeds.split(',')]:
            b, pi = hill(zl, sd, a.iters, a.start, a.sample)
            fn = '/downloads/gen/lexseg_seed%d_%s.json' % (sd, a.start)
            json.dump({'seed': sd, 'iters': a.iters, 'start': a.start, 'score': b,
                       'map': {'%s|%s' % k: v for k, v in pi.items()}}, open(fn, 'w'))
            res.append({'seed': sd, 'score': b, 'file': fn})
            print('seed %d best sample score %.1f' % (sd, b), flush=True)
        json.dump({'runs': res, 'elapsed': round(time.time()-t0, 1), 'lambda': LAM,
                   'sample_tokens': a.sample, 'iters': a.iters}, open(a.out, 'w'), indent=1)
