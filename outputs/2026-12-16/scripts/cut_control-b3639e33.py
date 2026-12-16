# -*- coding: utf-8 -*-
"""Control for the '74.3% cut coverage' number:
   (1) 999 random Latin-letter bijections, cipher side fixed;
   (2) 999 random permutations of the glyph strings among the cells of each table (cipher inventory fixed, assignment shuffled);
   (3) 999 random tables of identical shape (same cell count, same per-cell string lengths) with random EVA strings.
   Metric: % of manuscript tokens that admit at least one decomposition (and unique-decomposition %).
"""
import csv, collections, random, re, json, sys
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

rows = list(csv.DictReader(open('/downloads/naibbe_tables_greshko2025-f3504ab9.csv', encoding='utf-8-sig')))
CELLS = []          # (state, table, letter, glyphs)
for r in rows:
    st, tb, le = r['code'].split('_')
    CELLS.append([st, tb, le, r['glyphs']])
TABLES = sorted({c[1] for c in CELLS})
ALPHA = sorted({c[2] for c in CELLS})

# manuscript tokens
toks = []
for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
    m = re.match(r"^<([^>]+)>\s*(.*)$", line)
    if not m: continue
    tag, body = m.groups()
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    toks += [''.join(su(w)) for w in b.split() if w]
TOKS = collections.Counter(toks)
print('tokens', sum(TOKS.values()), 'types', len(TOKS), flush=True)

def build(cells):
    uni = collections.defaultdict(set); pre = collections.defaultdict(set); suf = collections.defaultdict(set)
    for st, tb, le, g in cells:
        {'unigram': uni, 'prefix': pre, 'suffix': suf}[st][g].add((tb, le))
    return uni, pre, suf

def coverage(cells):
    uni, pre, suf = build(cells)
    n_any = n_uniq = 0
    for t, n in TOKS.items():
        cnt = len(uni.get(t, ()))
        for i in range(1, len(t)):
            L, R = t[:i], t[i:]
            if L in pre and R in suf:
                cnt += len(pre[L]) * len(suf[R])
        if cnt >= 1: n_any += n
        if cnt == 1: n_uniq += n
    tot = sum(TOKS.values())
    return round(100.0*n_any/tot, 2), round(100.0*n_uniq/tot, 2)

pub_any, pub_uniq = coverage(CELLS)
print('published table: any %.2f%% unique %.2f%%' % (pub_any, pub_uniq), flush=True)
OUT = {'published': {'any': pub_any, 'unique': pub_uniq}, 'tokens': sum(TOKS.values()), 'types': len(TOKS)}

rnd = random.Random(2026)

# (1) random Latin-letter bijections (cipher side fixed) -> decomposition coverage is invariant
c1 = []
for k in range(999):
    perm = ALPHA[:]; rnd.shuffle(perm); m = dict(zip(ALPHA, perm))
    cells = [[st, tb, m[le], g] for st, tb, le, g in CELLS]
    c1.append(coverage(cells))
OUT['letters_bijection'] = {'median_any': sorted(x[0] for x in c1)[len(c1)//2],
                            'max_any': max(x[0] for x in c1),
                            'distinct_values': len(set(c1))}
print('control1 letters:', OUT['letters_bijection'], flush=True)

# (2) shuffle glyph strings among the cells of each table (same cipher inventory, different assignment)
c2 = []
for k in range(999):
    cells = []
    for tb in TABLES:
        idx = [i for i, c in enumerate(CELLS) if c[1] == tb]
        gs = [CELLS[i][3] for i in idx]
        rnd.shuffle(gs)
        for i, g in zip(idx, gs):
            cells.append([CELLS[i][0], CELLS[i][1], CELLS[i][2], g])
    c2.append(coverage(cells))
a2 = sorted(x[0] for x in c2)
OUT['glyph_shuffle'] = {'median_any': a2[len(a2)//2], 'max_any': max(a2), 'min_any': min(a2)}
print('control2 glyph shuffle:', OUT['glyph_shuffle'], flush=True)

# (3) random tables of identical shape: same cell count and per-cell string lengths, random EVA strings
chars = collections.Counter(''.join(TOKS.elements()))
pop = list(chars); wts = [chars[c] for c in pop]
c3 = []
for k in range(999):
    cells = [[st, tb, le, ''.join(rnd.choices(pop, weights=wts, k=len(g)))]
             for st, tb, le, g in CELLS]
    c3.append(coverage(cells))
a3 = sorted(x[0] for x in c3)
OUT['random_strings'] = {'median_any': a3[len(a3)//2], 'max_any': max(a3), 'min_any': min(a3),
                         'p95': a3[int(0.95*len(a3))]}
print('control3 random strings:', OUT['random_strings'], flush=True)

json.dump(OUT, open('/downloads/gen/cut_control.json', 'w'), indent=1)
