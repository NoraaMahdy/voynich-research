# -*- coding: utf-8 -*-
"""Stem x suffix network for tokens of length 5 and 6.
   Suffix = longest string that (a) occurs >=5 times at token end, (b) >=95% of ALL its occurrences
   in the corpus are at token end.  Stem = token minus that suffix (>=2 chars).
   Network: stems x suffixes; report filled/empty cells, suffixes per stem, stems with a single suffix.
   Control: order-1 Markov text with the same lengths, 99 replicates.
"""
import re, json, random, collections, statistics, sys
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

N = 9992; MINOCC = 5; PCT = 0.95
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

CH = collections.Counter(''.join(zl)); CHARS = list(CH); CW = [CH[c] for c in CHARS]
TR = collections.defaultdict(collections.Counter)
for t in zl:
    for a, b in zip(t, t[1:]): TR[a][b] += 1
TRN = {a: (list(c), list(c.values())) for a, c in TR.items()}
rnd = random.Random(2024)
def gen_order1():
    out = []
    for L in LENS:
        s = [rnd.choices(CHARS, weights=CW, k=1)[0]]
        for _ in range(L-1):
            c = TRN.get(s[-1])
            s.append(rnd.choices(c[0], weights=c[1], k=1)[0] if c else rnd.choices(CHARS, weights=CW, k=1)[0])
        out.append(''.join(s))
    return out

def network(toks, maxsuf=4):
    end = collections.Counter(); tot = collections.Counter()
    for t in toks:
        L = len(t)
        for k in range(1, min(maxsuf, L-1)+1):
            end[t[-k:]] += 1
        for i in range(L):
            for k in range(1, min(maxsuf, L-i)+1):
                tot[t[i:i+k]] += 1
    SUF = {s for s in end if end[s] >= MINOCC and end[s]/tot[s] >= PCT}
    cells = collections.defaultdict(set); stems = set()
    for t in toks:
        if len(t) not in (5, 6): continue
        for k in range(min(maxsuf, len(t)-2), 0, -1):
            s = t[-k:]
            if s in SUF:
                stem = t[:-k]
                cells[stem].add(s); stems.add(stem); break
    SU = set()
    for v in cells.values(): SU |= v
    ncell = len(stems)*len(SU)
    filled = sum(len(v) for v in cells.values())
    per = [len(v) for v in cells.values()]
    return {'suffixes': len(SU), 'stems': len(stems), 'filled_cells': filled,
            'possible_cells': ncell, 'empty_pct': round(100.0*(ncell-filled)/max(1, ncell), 2),
            'mean_suf_per_stem': round(sum(per)/max(1, len(per)), 2),
            'median_suf_per_stem': statistics.median(per) if per else 0,
            'max_suf_per_stem': max(per) if per else 0,
            'single_suffix_stems_pct': round(100.0*sum(1 for x in per if x == 1)/max(1, len(per)), 2),
            'tokens_covered': filled}

A = network(zl)
print('manuscript', json.dumps(A), flush=True)
runs = [network(gen_order1()) for _ in range(99)]
OUT = {'manuscript': A, 'order1': {}}
for k in ['suffixes', 'stems', 'empty_pct', 'mean_suf_per_stem', 'single_suffix_stems_pct', 'max_suf_per_stem']:
    vals = [r[k] for r in runs]
    OUT['order1'][k] = {'median': statistics.median(vals), 'min': min(vals), 'max': max(vals)}
print('order1', json.dumps(OUT['order1']), flush=True)
json.dump(OUT, open('/downloads/gen/morph_net.json', 'w'), indent=1)
