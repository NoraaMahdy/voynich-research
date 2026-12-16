# -*- coding: utf-8 -*-
"""Compositionality test: are long tokens (len 4,5,6) built from two parts that also occur
   as independent tokens (freq >= 5)?  Same test on Pliny words and on a random-syllable
   generated control with the manuscript's token count and length distribution.
   Then: positional distribution of the parts (initial only / final only / anywhere).
"""
import re, json, random, collections, math, sys
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

N = 9992
THRESH = 5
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

# syllables of pliny (same rule as lang_syl.py)
VOW = set('aeiouy'); DIPH = {'ae', 'oe', 'au', 'eu', 'ei', 'oi', 'ui'}
LIQ = set('lr'); STOP = set('bdgptc')
def syllabify(w):
    nuc = []; i = 0
    while i < len(w):
        c = w[i]
        if c in VOW and not (i > 0 and w[i-1] == 'q' and c == 'u'):
            if i+1 < len(w) and (c + w[i+1]) in DIPH:
                nuc.append((i, i+2)); i += 2; continue
            nuc.append((i, i+1))
        i += 1
    if len(nuc) <= 1: return [w] if w else []
    bounds = []
    for k in range(len(nuc)-1):
        s, e = nuc[k][1], nuc[k+1][0]; cl = w[s:e]
        if len(cl) <= 1: b = s
        elif cl[-2] in STOP and cl[-1] in LIQ: b = e-2
        elif cl[-1] == 'u' and cl[-2] == 'q': b = e-2
        else: b = e-1
        bounds.append(b)
    out = []; prev = 0
    for b in bounds: out.append(w[prev:b]); prev = b
    out.append(w[prev:])
    return [s for s in out if s]
syls = [s for w in ptok for s in syllabify(w)]

rnd = random.Random(77)
GEN = []
for t in zl:
    L = len(t); s = ''
    while len(s) < L: s += rnd.choice(syls)
    GEN.append(s[:L])

def analyse(toks, name):
    freq = collections.Counter(toks)
    res = {'name': name, 'tokens': len(toks)}
    pos = collections.defaultdict(set)   # part -> set of positions where it occurs
    pos_all_parts = set()
    for L in (4, 5, 6):
        sub = [t for t in toks if len(t) == L]
        dec = 0; parts_all = []
        for t in sub:
            best = None
            for i in range(1, L):
                a, b = t[:i], t[i:]
                if freq.get(a, 0) >= THRESH and freq.get(b, 0) >= THRESH:
                    sc = min(freq[a], freq[b])
                    if best is None or sc > best[0]: best = (sc, a, b)
            if best:
                dec += 1; parts_all += [best[1], best[2]]
                pos_all_parts.add(best[1]); pos_all_parts.add(best[2])
                for p, at in ((best[1], 'I'), (best[2], 'F')):
                    pos[p].add(at)
            # positional info for all splits of this token
            for i in range(1, L):
                a, b = t[:i], t[i:]
                if freq.get(a, 0) >= THRESH:
                    pos[a].add('I' if i == 0 else ('F' if i == L else 'M'))
                if freq.get(b, 0) >= THRESH:
                    pos[b].add('F' if i == L else ('I' if i == 0 else 'M'))
        res['len%d' % L] = {'n': len(sub), 'decomposable': dec,
                            'pct': round(100.0*dec/max(1, len(sub)), 2),
                            'distinct_parts': len(set(parts_all)),
                            'mean_part_freq': round(sum(freq[p] for p in parts_all)/max(1, len(parts_all)), 2)}
    # positional table: for every part, where does it occur across ALL tokens of len 4-6?
    pos = collections.defaultdict(set)
    subs = [t for t in toks if len(t) in (4, 5, 6)]
    for p in list(pos_all_parts):
        for t in subs:
            st = 0
            while True:
                j = t.find(p, st)
                if j < 0: break
                if j == 0: pos[p].add('I')
                elif j + len(p) == len(t): pos[p].add('F')
                else: pos[p].add('M')
                st = j + 1
    onlyI = onlyF = onlyM = multi = 0
    for p, ps in pos.items():
        if ps == {'I'}: onlyI += 1
        elif ps == {'F'}: onlyF += 1
        elif ps == {'M'}: onlyM += 1
        else: multi += 1
    res['positions'] = {'initial_only': onlyI, 'final_only': onlyF, 'middle_only': onlyM,
                        'multi_position': multi, 'distinct_parts': len(pos)}
    return res

OUT = {'manuscript': analyse(zl, 'manuscript'), 'pliny_words': analyse(ptok, 'pliny_words'),
       'generated_syllable_mix': analyse(GEN, 'generated')}
for k, v in OUT.items():
    print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != 'name'}))
json.dump(OUT, open('/downloads/gen/comp_stats.json', 'w'), indent=1)
