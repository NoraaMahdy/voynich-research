# -*- coding: utf-8 -*-
"""Is there a natural language under the surface? Token-level statistics for 4 corpora:
   A manuscript (ZL3b), B Latin (Pliny), C homophonic cipher over Pliny (129 symbols / 23 letters),
   D simple substitution over Pliny (23 symbols / 23 letters) = tool check.
   Measures: token length (mean/sd), repetition (types%, hapax%, Zipf slope), adjacent-bigram repetition.
"""
import re, json, random, collections, math, sys
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

N = 9992

# A: manuscript tokens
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

# B: Latin
pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
pl = re.sub(r"[^a-z ]", " ", pl)
ptok = pl.split()[:N]

# C: homophonic over 129 symbols, D: simple substitution
rnd = random.Random(99)
letters = sorted(set(''.join(ptok)))
NSYM = 129
syms = [chr(0x4E00 + i) for i in range(NSYM)]
alloc = collections.defaultdict(list)
for i, s in enumerate(syms):
    alloc[letters[i % len(letters)]].append(s)
homo = collections.defaultdict(list)
for L in letters:
    homo[L] = alloc[L]
C = [''.join(rnd.choice(homo[ch]) for ch in w) for w in ptok]
simple = {L: chr(0x4E00 + 500 + i) for i, L in enumerate(letters)}
D = [''.join(simple[ch] for ch in w) for w in ptok]

def stats(toks):
    n = len(toks)
    lens = [len(t) for t in toks]
    mean = sum(lens)/n
    sd = math.sqrt(sum((x-mean)**2 for x in lens)/n)
    c = collections.Counter(toks)
    types = len(c)
    hapax = sum(1 for v in c.values() if v == 1)
    # zipf slope: log freq vs log rank
    fr = sorted(c.values(), reverse=True)
    xs = [math.log(i+1) for i in range(len(fr))]; ys = [math.log(v) for v in fr]
    mx = sum(xs)/len(xs); my = sum(ys)/len(ys)
    slope = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/sum((x-mx)**2 for x in xs)
    bg = list(zip(toks, toks[1:]))
    btypes = len(set(bg))
    return {'tokens': n, 'mean_len': round(mean, 2), 'sd_len': round(sd, 2),
            'types_pct': round(100.0*types/n, 2), 'hapax_pct': round(100.0*hapax/types, 2),
            'zipf_slope': round(slope, 3),
            'bigram_rep_pct': round(100.0*(1 - btypes/len(bg)), 2),
            'bigram_types': btypes}

corp = {'A_manuscript': zl, 'B_pliny': ptok, 'C_homophonic': C, 'D_simple': D}
OUT = {k: stats(v) for k, v in corp.items()}
for k, v in OUT.items():
    print(k, json.dumps(v))

# distance of B,C,D to A on the 5 scalar measures (normalised by A's value)
keys = ['mean_len', 'sd_len', 'types_pct', 'hapax_pct', 'zipf_slope', 'bigram_rep_pct']
A = OUT['A_manuscript']
for k in ['B_pliny', 'C_homophonic', 'D_simple']:
    d = math.sqrt(sum(((OUT[k][m]-A[m])/max(1e-9, abs(A[m])))**2 for m in keys))
    OUT[k]['distance_to_A'] = round(d, 3)
    print(k, 'distance to A', round(d, 3))
json.dump(OUT, open('/downloads/gen/lang_stats.json', 'w'), indent=1)
