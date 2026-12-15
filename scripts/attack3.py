import sys, random, math, json, re
from collections import Counter, defaultdict
sys.path.insert(0, '/downloads/rep/voynich_replication/analysis')
from test_hybrid import TAB, TABLES, WEIGHTS, ALPHABET, pliny_units
from test_sandhi import SCORE
from test_secburst import SECLINES, LAM
import voy_parse
import test_parisel4 as P4

OUT = {}
# ---------- regenerate with recording (identical RNG order to gen_full) ----------
line_lens = [len(l) for l in P4.voynich_lines()] if hasattr(P4, 'voynich_lines') else None
from test_hybrid import voynich_lines
line_lens = [len(l) for l in voynich_lines()]
units = pliny_units(random.Random(61))

rnd = random.Random(61)
record = []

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

gen_text = '\n'.join(' '.join(l) for l in lines)
ref = open('/downloads/gen/workshop_k2_s61.txt').read().strip()
OUT['regen_matches_file'] = (gen_text.strip() == ref)
OUT['regen_tokens'] = len(record)

# truth from the actual generation
truth = {}
conf = Counter()
for w, u in record:
    if w in truth and truth[w] != u:
        conf[w] += 1
    truth.setdefault(w, u)
OUT['truth_forms_observed'] = len(truth)
OUT['forms_with_conflict'] = len(conf)

words = [w for w, u in record]
cnt = Counter(words)

# ---------- ambiguity stats ----------
fpu = defaultdict(set)
for w, u in truth.items():
    fpu[u].add(w)
OUT['units_observed'] = len(fpu)
OUT['forms_per_unit_mean'] = round(sum(len(v) for v in fpu.values()) / len(fpu), 2)
OUT['forms_per_unit_max'] = max(len(v) for v in fpu.values())
OUT['attested_types'] = len(cnt)

# ---------- source prior ----------
src = open('/downloads/rep/voynich_replication/data/research/pliny_norm.txt', encoding='utf-8', errors='ignore').read().lower()
src = ''.join(re.findall(r'[a-z]+', src)).replace('w', 'uu').replace('j', 'i').replace('k', 'c')
src = ''.join(c for c in src if c in ALPHABET)
letf = Counter(src); tot_l = sum(letf.values())
bigf = Counter(src[i:i + 2] for i in range(len(src) - 1)); tot_b = sum(bigf.values())
prior = {L: (17 / 36) * letf[L] / tot_l for L in ALPHABET}
for bg, n in bigf.items():
    if n > 5:
        prior[bg] = (19 / 36) * n / tot_b
unit_rank = [u for u, _ in sorted(prior.items(), key=lambda kv: -kv[1])]
OUT['candidate_units'] = len(unit_rank)


def acc(guess, k=None):
    items = [w for w, _ in cnt.most_common(k)] if k else list(guess)
    items = [w for w in items if w in guess]
    if not items:
        return [0.0, 0]
    ok = sum(1 for w in items if w in truth and guess[w] == truth[w])
    return [round(100.0 * ok / len(items), 2), len(items)]


# ---------- Attack A ----------
guessA = {w: u for w, u in zip([w for w, _ in cnt.most_common()], unit_rank)}
for k in (100, 500, None):
    OUT['A_acc_top%s' % (k or 'all')] = acc(guessA, k)
OUT['chance'] = round(100.0 / len(unit_rank), 3)

# ---------- Attack B: hill-climbing, Latin trigram ----------
tri = Counter()
for i in range(len(src) - 2):
    tri[src[i:i + 3]] += 1
tot3 = sum(tri.values())


def lp3(s):
    return math.log2((tri.get(s, 0) + 0.1) / (tot3 + 0.1 * len(tri)))


sample = words[:4000]
types = [w for w, _ in cnt.most_common(800)]
cands = unit_rank[:800]
rnd2 = random.Random(7)
g = {w: guessA.get(w, rnd2.choice(cands)) for w in types}


def score(g):
    txt = ''.join(g.get(w, '') for w in sample)
    s = 0.0
    for i in range(len(txt) - 2):
        s += lp3(txt[i:i + 3])
    return s


cur = score(g); best = dict(g); bests = cur
for it in range(2000):
    w = rnd2.choice(types)
    old = g[w]
    g[w] = rnd2.choice(cands)
    s = score(g)
    if s >= cur:
        cur = s
        if s > bests:
            bests = s; best = dict(g)
    else:
        g[w] = old
OUT['B_iters'] = 2000
OUT['B_acc_types800'] = acc(best, 800)
OUT['B_acc_top100'] = acc(best, 100)

# ---------- Attack C: EM alignment with known plaintext ----------
U = units  # plaintext unit stream, known to attacker who has the source
cur_map = {}
for it in range(6):
    votes = defaultdict(Counter)
    j = 0
    for w in words:
        if j >= len(U):
            break
        if w not in cur_map:
            votes[w][U[j]] += 1; j += 1
        elif cur_map[w] == U[j]:
            votes[w][U[j]] += 1; j += 1
        else:
            votes[w][cur_map[w]] += 1  # treat as reuse, do not consume
    new = {w: c.most_common(1)[0][0] for w, c in votes.items()}
    cur_map = new
    OUT['C_iter%d' % it] = {'top100': acc(cur_map, 100), 'top500': acc(cur_map, 500),
                            'all': acc(cur_map), 'map_size': len(cur_map)}
OUT['C_acc_top100'] = acc(cur_map, 100)
OUT['C_acc_top500'] = acc(cur_map, 500)
OUT['C_acc_all'] = acc(cur_map)

print(json.dumps(OUT, ensure_ascii=False, indent=1))
json.dump(OUT, open('/downloads/gen/attack2.json', 'w'), ensure_ascii=False, indent=1)
