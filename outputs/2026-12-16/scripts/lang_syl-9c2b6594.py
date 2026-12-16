# -*- coding: utf-8 -*-
"""Are the manuscript's units closer to Latin SYLLABLES than to Latin WORDS?
   Latin syllabification (rule based): nucleus = vowel or diphthong; between two nuclei a single
   consonant goes to the onset, two consonants split unless the cluster is a valid onset
   (stop/f + liquid, or qu). Controls: random segmentation and every-2-letters split.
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
zl = zl[:N]

pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
pl = re.sub(r"[^a-z ]", " ", pl)
ptok = pl.split()[:N]

VOW = set('aeiouy')
DIPH = {'ae', 'oe', 'au', 'eu', 'ei', 'oi', 'ui'}
LIQ = set('lr')
STOP = set('bdgptc')

def syllabify(w):
    # mark nuclei
    nuc = []
    i = 0
    while i < len(w):
        c = w[i]
        if c in VOW and not (i > 0 and w[i-1] == 'q' and c == 'u'):
            if i+1 < len(w) and (c + w[i+1]) in DIPH:
                nuc.append((i, i+2)); i += 2; continue
            nuc.append((i, i+1))
        i += 1
    if len(nuc) <= 1:
        return [w] if w else []
    bounds = []
    for k in range(len(nuc)-1):
        s, e = nuc[k][1], nuc[k+1][0]
        cl = w[s:e]
        if len(cl) == 0: b = s
        elif len(cl) == 1: b = s
        else:
            # last two consonants form an onset?
            if cl[-2] in STOP and cl[-1] in LIQ: b = e-2
            elif cl[-1] == 'u' and cl[-2] == 'q': b = e-2
            else: b = e-1
        bounds.append(b)
    out = []; prev = 0
    for b in bounds:
        out.append(w[prev:b]); prev = b
    out.append(w[prev:])
    return [s for s in out if s]

syl = []
for w in ptok:
    syl += syllabify(w)
print('pliny words', len(ptok), 'syllables', len(syl), 'mean syll len', round(sum(len(s) for s in syl)/len(syl), 2), flush=True)

rnd = random.Random(5)
# random segmentation of the pliny letter stream into len(syl) segments with the syllable length histogram
hist = collections.Counter(len(s) for s in syl)
lens = list(hist.elements())
rnd.shuffle(lens)
stream = ''.join(ptok)
randseg = []; pos = 0
while pos < len(stream) and len(randseg) < len(syl):
    L = rnd.choice(lens)
    randseg.append(stream[pos:pos+L]); pos += L
# every 2 letters
two = [stream[i:i+2] for i in range(0, min(len(stream), 2*len(syl)), 2)]

def stats(toks):
    n = len(toks)
    lens_ = [len(t) for t in toks]
    mean = sum(lens_)/n
    sd = math.sqrt(sum((x-mean)**2 for x in lens_)/n)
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

corp = {'A_manuscript': zl, 'W_pliny_words': ptok, 'S_pliny_syllables': syl,
        'R_random_segments': randseg, 'T_two_letters': two}
OUT = {k: stats(v) for k, v in corp.items()}
keys = ['mean_len', 'sd_len', 'types_pct', 'hapax_pct', 'zipf_slope', 'bigram_rep_pct']
A = OUT['A_manuscript']
for k in OUT:
    if k == 'A_manuscript': continue
    OUT[k]['distance_to_A'] = round(math.sqrt(sum(((OUT[k][m]-A[m])/max(1e-9, abs(A[m])))**2 for m in keys)), 3)

strat = {}
for L in (3, 4, 5):
    row = {}
    for name, toks in [('A_manuscript', zl), ('W_pliny_words', ptok), ('S_pliny_syllables', syl)]:
        sub = [t for t in toks if len(t) == L]
        if len(sub) < 50: row[name] = None; continue
        c = collections.Counter(sub)
        bg = list(zip(sub, sub[1:])); bt = len(set(bg))
        row[name] = {'n': len(sub), 'types_pct': round(100.0*len(c)/len(sub), 2),
                     'bigram_rep_pct': round(100.0*(1-bt/len(bg)), 2)}
    strat['len%d' % L] = row

OUT['_stratified'] = strat
for k, v in OUT.items():
    if k.startswith('_'): continue
    print(k, json.dumps(v))
print('stratified', json.dumps(strat))
json.dump(OUT, open('/downloads/gen/syl_stats.json', 'w'), indent=1)
