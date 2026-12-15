import sys, random, math, json, re
from collections import Counter
sys.path.insert(0, '/downloads/gen')
src = open('/downloads/gen/single2.py').read().split('cnt_all = Counter')[0]
exec(src)

forms_seq = [w for w, u in single if w in truth]
cnt = Counter(forms_seq)
forms = [w for w, _ in cnt.most_common()]
letters = list(ALPHABET)

# Latin letter bigram model
big = Counter()
for i in range(len(src) - 1):
    big[src[i:i + 2]] += 1
tot = sum(big.values())


def lp(a, b):
    return math.log2((big.get(a + b, 0) + 0.5) / (tot + 0.5 * len(big)))


sample = forms_seq[:12000]
rnd2 = random.Random(11)

# init from the frequency-profile attack
exp = sorted([(p[L] * w, L) for L in ALPHABET for w in WEIGHTS], reverse=True)
g = {f: L for (e, L), f in zip(exp, forms)}


def score(g):
    s = 0.0
    prev = g.get(sample[0], 'e')
    for w in sample[1:]:
        cur = g.get(w, 'e')
        s += lp(prev, cur)
        prev = cur
    return s


cur = score(g); best = dict(g); bests = cur
for it in range(4000):
    f = rnd2.choice(forms)
    old = g[f]
    g[f] = rnd2.choice(letters)
    s = score(g)
    if s >= cur:
        cur = s
        if s > bests:
            bests = s; best = dict(g)
    else:
        g[f] = old

ok = sum(1 for f in forms if best[f] == truth.get(f))
OUT = {'forms': len(forms), 'single_tokens': len(forms_seq), 'iters': 4000,
       'acc_context_hillclimb': round(100.0 * ok / len(forms), 2),
       'chance': round(100.0 / 23, 2)}
print(json.dumps(OUT, ensure_ascii=False, indent=1))
json.dump(OUT, open('/downloads/gen/single3.json', 'w'), ensure_ascii=False, indent=1)
