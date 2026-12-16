# -*- coding: utf-8 -*-
"""Null controls for the 64% decomposition number:
   order-0 (i.i.d. chars from the manuscript's char distribution) and order-1 (Markov on the
   manuscript's char transitions), same token count and length distribution, 99 replicates each.
   Same definition: a token of length L decomposes if some split has both parts occurring >=5 times
   as independent tokens in the same corpus.
   Plus: positional table per token length (prefix / middle / suffix), manuscript vs controls.
"""
import re, json, random, collections, statistics, sys
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

N = 9992; THRESH = 5
zl = []
for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
    m = re.match(r"^<([^>]+)>\s*(.*)$", line)
    if not m: continue
    tag, body = m.groups()
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    zl += [''.join(su(w)) for w in b.split() if w]
zl = zl[:N]
LENS = [len(t) for t in zl]

CH = collections.Counter(''.join(zl))
CHARS = list(CH); CW = [CH[c] for c in CHARS]
TR = collections.defaultdict(collections.Counter)
for t in zl:
    for a, b in zip(t, t[1:]): TR[a][b] += 1
TRN = {a: (list(c), [c2 for c2 in c.values()]) for a, c in TR.items()}

rnd = random.Random(2024)
def gen_order0():
    return [''.join(rnd.choices(CHARS, weights=CW, k=L)) for L in LENS]
def gen_order1():
    out = []
    for L in LENS:
        s = [rnd.choices(CHARS, weights=CW, k=1)[0]]
        for _ in range(L-1):
            c = TRN.get(s[-1])
            s.append(rnd.choices(c[0], weights=c[1], k=1)[0] if c else rnd.choices(CHARS, weights=CW, k=1)[0])
        out.append(''.join(s))
    return out

def decomp_pct(toks):
    freq = collections.Counter(toks)
    res = {}
    for L in (4, 5, 6):
        sub = [t for t in toks if len(t) == L]
        dec = 0
        for t in sub:
            for i in range(1, L):
                if freq.get(t[:i], 0) >= THRESH and freq.get(t[i:], 0) >= THRESH:
                    dec += 1; break
        res[L] = round(100.0*dec/max(1, len(sub)), 2)
    return res

def positions(toks):
    freq = collections.Counter(toks)
    out = {}
    for L in (4, 5, 6):
        sub = [t for t in toks if len(t) == L]
        parts = set()
        for t in sub:
            for i in range(1, L):
                a, b = t[:i], t[i:]
                if freq.get(a, 0) >= THRESH and freq.get(b, 0) >= THRESH:
                    parts.add(a); parts.add(b)
        cat = collections.Counter()
        for p in parts:
            ps = set()
            for t in sub:
                st = 0
                while True:
                    j = t.find(p, st)
                    if j < 0: break
                    if j == 0: ps.add('P')
                    elif j + len(p) == L: ps.add('S')
                    else: ps.add('M')
                    st = j + 1
            if ps == {'P'}: cat['prefix_only'] += 1
            elif ps == {'S'}: cat['suffix_only'] += 1
            elif ps == {'M'}: cat['middle_only'] += 1
            else: cat['multi'] += 1
        n = len(parts)
        out[L] = {'parts': n, **{k: v for k, v in cat.items()},
                  'prefix_only_pct': round(100.0*cat['prefix_only']/max(1, n), 1),
                  'suffix_only_pct': round(100.0*cat['suffix_only']/max(1, n), 1),
                  'multi_pct': round(100.0*cat['multi']/max(1, n), 1)}
    return out

OUT = {}
base = decomp_pct(zl)
OUT['manuscript'] = base
for name, fn in (('order0', gen_order0), ('order1', gen_order1)):
    runs = [decomp_pct(fn()) for _ in range(99)]
    OUT[name] = {str(L): {'median': statistics.median([r[L] for r in runs]),
                          'min': min(r[L] for r in runs), 'max': max(r[L] for r in runs)} for L in (4, 5, 6)}
    print(name, json.dumps(OUT[name]), flush=True)
print('manuscript', base, flush=True)
OUT['positions_manuscript'] = positions(zl)
OUT['positions_order1'] = positions(gen_order1())
OUT['positions_order0'] = positions(gen_order0())
print('pos manuscript', json.dumps(OUT['positions_manuscript']))
print('pos order1', json.dumps(OUT['positions_order1']))
print('pos order0', json.dumps(OUT['positions_order0']))
json.dump(OUT, open('/downloads/gen/comp_null.json', 'w'), indent=1)
