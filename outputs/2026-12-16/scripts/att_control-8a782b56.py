# -*- coding: utf-8 -*-
"""Is the published letter assignment more than a frequency-rank mapping?
   (a) per-table frequency key: rank each table's cells by manuscript frequency, assign Latin letters ranked by Pliny frequency.
   (b) score with the same unit-bigram attestation used before (published key = 24.92% in pertable_final.py; parent quotes 25.7%).
   (c) 999 random per-table bijections -> median / max.
   Also: cell-level agreement of the frequency key with the published key.
"""
import csv, collections, random, re, json, sys, math
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

CELL = {}; TABLES = []
for r in csv.DictReader(open('/downloads/naibbe_tables_greshko2025-f3504ab9.csv', encoding='utf-8-sig')):
    st, tb, le = r['code'].split('_')
    CELL[(st, tb, le)] = r['glyphs']
    if tb not in TABLES: TABLES.append(tb)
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

# manuscript token sequence (unique-decomposition tokens, in order)
seq = []
for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
    m = re.match(r"^<([^>]+)>\s*(.*)$", line)
    if not m: continue
    tag, body = m.groups()
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    for w in b.split():
        d = decompositions(''.join(su(w)))
        if len(d) == 1: seq.append(d[0])
print('tokens used', len(seq), flush=True)

# cell frequency in the manuscript
cf = collections.Counter()
for tok in seq:
    for c in tok: cf[(c[1], c[2])] += 1

# Latin letter frequency from pliny_norm
pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
AL = set(ALPHA); pl = ''.join(c for c in pl if c in AL)
lf = collections.Counter(pl)
LAT = [l for l, _ in lf.most_common()]
print('latin letters by frequency:', ''.join(LAT), flush=True)

# unit-bigram model (same construction as pertable_final.py)
rng = random.Random(61); pu = []; i = 0
while i < len(pl):
    if i == len(pl)-1 or rng.random() < 17/36: pu.append(pl[i]); i += 1
    else: pu.append(pl[i:i+2]); i += 2
ubc = collections.Counter(zip(pu, pu[1:]))

def units(pi):
    return [''.join(pi[(c[1], c[2])] for c in tok) for tok in seq]

def attest(pi):
    u = units(pi)
    tot = ok = 0
    for a, b in zip(u, u[1:]):
        tot += 1
        if ubc.get((a, b), 0) > 0: ok += 1
    return round(100.0*ok/max(1, tot), 2)

published = {(t, L): L for t in TABLES for L in ALPHA}
print('published (identity) attest %.2f' % attest(published), flush=True)

# frequency key: per table, cells ranked by frequency -> letters ranked by Latin frequency
freqkey = {}
for t in TABLES:
    cells = sorted([(cf.get((t, L), 0), L) for L in ALPHA], key=lambda x: -x[0])
    for (n, L), lat in zip(cells, LAT):
        freqkey[(t, L)] = lat
fa = attest(freqkey)
agree = 100.0 * sum(1 for k in published if freqkey[k] == published[k]) / len(published)
print('frequency key attest %.2f  agreement with published %.2f%%' % (fa, agree), flush=True)

rnd = random.Random(4242)
sc = []; ag = []
for k in range(999):
    pi = {}
    for t in TABLES:
        perm = ALPHA[:]; rnd.shuffle(perm)
        for a, b in zip(ALPHA, perm): pi[(t, a)] = b
    sc.append(attest(pi))
    ag.append(100.0 * sum(1 for kk in published if pi[kk] == published[kk]) / len(published))
sc.sort(); ag.sort()
OUT = {'published_attest': attest(published),
       'frequency_key_attest': fa,
       'frequency_key_agreement_with_published': round(agree, 2),
       'random_attest_median': sc[len(sc)//2], 'random_attest_max': max(sc), 'random_attest_min': min(sc),
       'random_attest_p95': sc[int(0.95*len(sc))],
       'random_agreement_median': round(ag[len(ag)//2], 2), 'random_agreement_max': round(max(ag), 2),
       'tokens': len(seq), 'latin_order': ''.join(LAT)}
print(json.dumps(OUT, indent=1))
json.dump(OUT, open('/downloads/gen/att_control.json', 'w'), indent=1)
