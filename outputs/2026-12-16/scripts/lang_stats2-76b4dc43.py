# -*- coding: utf-8 -*-
"""Token statistics with the two fixes the parent asked for:
   (1) length control: stratified comparison by token length (4,5,6) + length-matched Pliny resample;
   (2) homophonic controls at the manuscript's ACTUAL alphabet size, plus 2-3 symbols/letter with unequal
       distribution, plus nulls at 10% and 20%.
"""
import re, json, random, collections, math, sys
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

N = 9992
zl = []
for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
    m = re.match(r"^<([^>]+)>\s*(.*)$", line)
    if not m: continue
    tag, body = m.groups()
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    zl += [''.join(su(w)) for w in b.split() if w]
ALPHA_M = sorted(set(''.join(zl)))
print('manuscript EVA alphabet size:', len(ALPHA_M), ''.join(ALPHA_M), flush=True)
zl = zl[:N]

pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
pl = re.sub(r"[^a-z ]", " ", pl)
ptok = pl.split()[:N]
letters = sorted(set(''.join(ptok)))
print('latin letters', len(letters), flush=True)

rnd = random.Random(99)
SYM = [chr(0x4E00 + i) for i in range(400)]

def homophonic(nsym_per_letter):
    """nsym_per_letter: dict letter->count; returns encryptor"""
    alloc = {}
    k = 0
    for L in letters:
        n = nsym_per_letter[L]
        alloc[L] = SYM[k:k+n]; k += n
    return alloc

def enc(toks, alloc, null_p=0.0):
    out = []
    for w in toks:
        s = ''.join(rnd.choice(alloc[ch]) for ch in w)
        if null_p and rnd.random() < null_p:
            i = rnd.randrange(len(s)+1)
            s = s[:i] + SYM[390] + s[i:]
        out.append(s)
    return out

# C1: alphabet size = manuscript EVA alphabet size, spread evenly
na = len(ALPHA_M)
base = {L: na // len(letters) for L in letters}
for L in letters[:na % len(letters)]: base[L] += 1
C1 = enc(ptok, homophonic(base))

# C2: 2-3 symbols per letter, unequal (most frequent letters get 3)
freq = collections.Counter(''.join(ptok))
ranked = [L for L, _ in freq.most_common()]
uneq = {L: (3 if i < len(ranked)//3 else (2 if i < 2*len(ranked)//3 else 1)) for i, L in enumerate(ranked)}
C2 = enc(ptok, homophonic(uneq))

# C3/C4: nulls 10% / 20% on top of the actual-size homophonic
C3 = enc(ptok, homophonic(base), 0.10)
C4 = enc(ptok, homophonic(base), 0.20)

simple = {L: SYM[200+i] for i, L in enumerate(letters)}
D = enc(ptok, simple)

def stats(toks):
    n = len(toks)
    lens = [len(t) for t in toks]
    mean = sum(lens)/n
    sd = math.sqrt(sum((x-mean)**2 for x in lens)/n)
    c = collections.Counter(toks); types = len(c)
    hapax = sum(1 for v in c.values() if v == 1)
    fr = sorted(c.values(), reverse=True)
    xs = [math.log(i+1) for i in range(len(fr))]; ys = [math.log(v) for v in fr]
    mx = sum(xs)/len(xs); my = sum(ys)/len(ys)
    slope = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/sum((x-mx)**2 for x in xs)
    bg = list(zip(toks, toks[1:])); btypes = len(set(bg))
    return {'tokens': n, 'mean_len': round(mean, 2), 'sd_len': round(sd, 2),
            'types_pct': round(100.0*types/n, 2), 'hapax_pct': round(100.0*hapax/types, 2),
            'zipf_slope': round(slope, 3), 'bigram_rep_pct': round(100.0*(1-btypes/len(bg)), 2)}

corp = {'A_manuscript': zl, 'B_pliny': ptok, 'C1_homo_actual_size': C1,
        'C2_homo_2_3_unequal': C2, 'C3_nulls10': C3, 'C4_nulls20': C4, 'D_simple': D}
OUT = {k: stats(v) for k, v in corp.items()}

# length-matched pliny: resample so the length histogram matches A
hist = collections.Counter(len(t) for t in zl)
bylen = collections.defaultdict(list)
for w in ptok: bylen[len(w)].append(w)
Bm = []
for L, n in sorted(hist.items()):
    pool = bylen.get(L) or bylen[min(bylen, key=lambda x: abs(x-L))]
    Bm += [rnd.choice(pool) for _ in range(n)]
rnd.shuffle(Bm)
OUT['Bm_pliny_lenmatched'] = stats(Bm)

# stratified: within length 4,5,6
strat = {}
for L in (4, 5, 6):
    row = {}
    for name, toks in [('A_manuscript', zl), ('B_pliny', ptok), ('C1_homo_actual_size', C1), ('C2_homo_2_3_unequal', C2)]:
        sub = [t for t in toks if len(t) == L]
        if len(sub) < 50: row[name] = None; continue
        c = collections.Counter(sub)
        bg = list(zip(sub, sub[1:])); bt = len(set(bg))
        row[name] = {'n': len(sub), 'types_pct': round(100.0*len(c)/len(sub), 2),
                     'bigram_rep_pct': round(100.0*(1-bt/len(bg)), 2)}
    strat['len%d' % L] = row

keys = ['mean_len', 'sd_len', 'types_pct', 'hapax_pct', 'zipf_slope', 'bigram_rep_pct']
A = OUT['A_manuscript']
for k in OUT:
    if k == 'A_manuscript': continue
    OUT[k]['distance_to_A'] = round(math.sqrt(sum(((OUT[k][m]-A[m])/max(1e-9, abs(A[m])))**2 for m in keys)), 3)

OUT['_meta'] = {'eva_alphabet': ''.join(ALPHA_M), 'eva_alphabet_size': len(ALPHA_M),
                'N': N, 'stratified': strat}
for k, v in OUT.items():
    if k.startswith('_'): continue
    print(k, json.dumps({m: v[m] for m in keys + ['distance_to_A'] if m in v}))
print('stratified', json.dumps(strat))
json.dump(OUT, open('/downloads/gen/lang_stats2.json', 'w'), indent=1)
