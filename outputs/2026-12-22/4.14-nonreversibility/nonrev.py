# -*- coding: utf-8 -*-
"""4.14 non-reversibility direction test. Definition is fixed in PREREG.md (committed before this run)."""
import re, math, random, json, sys, statistics
from collections import Counter

REPS = 999

def parse_zl(path):
    rows = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        if ln.startswith('#'):
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", ln)
        if not m:
            continue
        tag, body = m.groups()
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
        b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b)
        b = re.sub(r"@\d+;?", "", b)
        b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b)
        b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        toks = b.split()
        if toks:
            rows.append(toks)
    return rows

def parse_plain(path):
    rows = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        ln = ln.strip().lower()
        if not ln:
            continue
        ln = re.sub(r"[^a-zàèéìòùa-z' ]", " ", ln)
        toks = ln.split()
        if toks:
            rows.append(toks)
    return rows

def mi_bits(pairs):
    n = len(pairs)
    if n == 0:
        return 0.0
    ca = Counter(); cb = Counter(); cab = Counter()
    for a, b in pairs:
        ca[a] += 1; cb[b] += 1; cab[(a, b)] += 1
    log2 = math.log2
    s = 0.0
    for (a, b), c in cab.items():
        s += c * log2(c * n / (ca[a] * cb[b]))
    return s / n

def measure(rows):
    fwd = []; bwd = []
    for w in rows:
        n = len(w)
        if n < 3:
            continue
        for i in range(1, n - 1):
            fwd.append((w[i], w[i + 1]))
            bwd.append((w[i - 1], w[i]))
    return mi_bits(fwd) - mi_bits(bwd), mi_bits(fwd), mi_bits(bwd), len(fwd)

def drop_hapax(rows):
    c = Counter(t for w in rows for t in w)
    return [[t for t in w if c[t] > 1] for w in rows]

def null(rows, tag):
    obs = measure(rows)[0]
    ds = []
    for rep in range(REPS):
        rng = random.Random('4.14:%s:%d' % (tag, rep))
        sh = []
        for w in rows:
            w2 = list(w); rng.shuffle(w2); sh.append(w2)
        ds.append(measure(sh)[0])
    ds_sorted = sorted(ds)
    absd = sorted(abs(x) for x in ds)
    q975 = absd[int(0.975 * (len(absd) - 1))]
    return dict(D_obs=obs, null_mean=statistics.mean(ds), null_sd=statistics.pstdev(ds),
                null_q025=ds_sorted[int(0.025 * (len(ds_sorted) - 1))],
                null_q975=ds_sorted[int(0.975 * (len(ds_sorted) - 1))],
                abs_q975=q975, reps=REPS)

out = {}
for name, path, parser in (('ZL', 'inputs/ZL3b-n.txt', parse_zl),
                           ('IT', 'inputs/dante_clean_v1.txt', parse_plain)):
    rows = parser(path)
    D, f, b, npairs = measure(rows)
    res = null(rows, name)
    res.update(corpus=name, lines=len(rows), words=sum(len(w) for w in rows),
               interior_pairs=npairs, I_fwd=f, I_back=b)
    rows_h = drop_hapax(rows)
    Dh, fh, bh, nph = measure(rows_h)
    res.update(hapax_removed=dict(D=Dh, I_fwd=fh, I_back=bh, pairs=nph))
    out[name] = res

z, i = out['ZL'], out['IT']
k1 = abs(z['D_obs']) <= z['abs_q975']
k2 = (z['D_obs'] > 0) != (i['D_obs'] > 0)
verdict = 'Failed' if (k1 or k2) else 'Standing'
out['verdict'] = dict(K1_no_asymmetry_beyond_null=k1, K2_sign_matches_IT=(not k2), verdict=verdict,
                      note='K1: |D_obs(ZL)| <= 97.5%% of |D_shuffle|' )

print(json.dumps(out, ensure_ascii=False, indent=1))
