import sys, random, math, json, re
from collections import Counter, defaultdict
sys.path.insert(0, '/downloads/rep/voynich_replication/analysis')
from test_hybrid import TAB, TABLES, WEIGHTS, ALPHABET, pliny_units, voynich_lines
from test_sandhi import SCORE
from test_secburst import SECLINES, LAM
import voy_parse

OUT = {}
line_lens = [len(l) for l in voynich_lines()]
units = pliny_units(random.Random(61))
rnd = random.Random(61)
record = []
lineno = []


def enc_once(u, weights):
    if len(u) == 1:
        return TAB['unigram'][rnd.choices(TABLES, weights)[0]][u]
    return (TAB['prefix'][rnd.choices(TABLES, weights)[0]][u[0]] +
            TAB['suffix'][rnd.choices(TABLES, weights)[0]][u[1]])


def enc(u, weights, prev_end):
    cands = [enc_once(u, weights) for _ in range(2)]
    if prev_end is None:
        return cands[0]
    return max(cands, key=lambda w: SCORE.get((prev_end, voy_parse.eva_glyphs(w)[0]), 0.5))


idx, lines = 0, []
while sum(len(l) for l in lines) < 38190:
    sub = rnd.sample(range(len(TABLES)), 3)
    weights = [WEIGHTS[i] if i in sub else 0 for i in range(len(TABLES))]
    for _ in range(SECLINES):
        L = rnd.choice(line_lens)
        line, used, prev_end = [], [], None
        while len(line) < L and idx < len(units):
            if used and rnd.random() < LAM:
                u = rnd.choice(used)
            else:
                u = units[idx]; idx += 1
            used.append(u)
            w = enc(u, weights, prev_end)
            if line and w == line[-1]:
                w = enc(u, weights, prev_end)
            prev_end = voy_parse.eva_glyphs(w)[-1]
            line.append(w)
            record.append((w, u))
        if len(line) >= 3:
            lines.append(line)
        if idx >= len(units):
            idx = 0

single = [(w, u) for w, u in record if len(u) == 1]
truth = {}
for w, u in single:
    truth.setdefault(w, u)

# which table produced each single form (oracle, from the tables)
form2table = {}
for t in TABLES:
    for L in ALPHABET:
        f = TAB['unigram'][t][L]
        form2table.setdefault(f, []).append(t)

src = open('/downloads/rep/voynich_replication/data/research/pliny_norm.txt', encoding='utf-8', errors='ignore').read().lower()
src = ''.join(re.findall(r'[a-z]+', src)).replace('w', 'uu').replace('j', 'i').replace('k', 'c')
src = ''.join(c for c in src if c in ALPHABET)
lf = Counter(src); tot = sum(lf.values())
p = {L: lf[L] / tot for L in ALPHABET}


def profile_attack(counts, nforms_expected, weights):
    exp = sorted([(p[L] * w, L) for L in ALPHABET for w in weights], reverse=True)
    forms = [w for w, _ in counts.most_common()]
    g = {f: L for (e, L), f in zip(exp, forms)}
    ok = sum(1 for f in g if g[f] == truth.get(f))
    return round(100.0 * ok / len(g), 2), len(g)


cnt_all = Counter(w for w, u in single)
OUT['whole_text'] = profile_attack(cnt_all, 6, WEIGHTS)

# section-level: 40-line blocks (the generator's own section unit)
blocks = [lines[i:i + SECLINES] for i in range(0, len(lines), SECLINES)]
res = []
for b in blocks[:20]:
    words = [w for L in b for w in L]
    c = Counter(w for w in words if len(truth.get(w, '')) == 1 and w in truth)
    if sum(c.values()) < 200:
        continue
    a, n = profile_attack(c, 3, [1, 1, 1])
    res.append((a, n))
OUT['section_level_20blocks'] = {'n_blocks': len(res),
                                 'mean_acc': round(sum(a for a, _ in res) / len(res), 2),
                                 'min': min(a for a, _ in res), 'max': max(a for a, _ in res),
                                 'mean_forms': round(sum(n for _, n in res) / len(res), 1)}

# oracle: if the table of each token were known
by_table = defaultdict(Counter)
for w, u in single:
    ts = form2table.get(w, [])
    if ts:
        by_table[ts[0]][w] += 1
accs = []
for t, c in by_table.items():
    exp = sorted([(p[L] * 1.0, L) for L in ALPHABET], reverse=True)
    forms = [w for w, _ in c.most_common()]
    g = {f: L for (e, L), f in zip(exp, forms)}
    ok = sum(1 for f in g if g[f] == truth.get(f))
    accs.append(100.0 * ok / len(g))
OUT['oracle_table_split'] = {'tables': len(accs), 'mean_acc': round(sum(accs) / len(accs), 2),
                             'min': round(min(accs), 2), 'max': round(max(accs), 2)}

print(json.dumps(OUT, ensure_ascii=False, indent=1))
json.dump(OUT, open('/downloads/gen/single2.json', 'w'), ensure_ascii=False, indent=1)
