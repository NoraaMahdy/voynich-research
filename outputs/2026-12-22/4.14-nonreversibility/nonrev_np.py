# -*- coding: utf-8 -*-
"""4.14 non-reversibility direction test — numpy engine, SAME definition as PREREG.md (a317719).
D = I(w_i; w_i+1) - I(w_i-1; w_i) over interior positions; 999 within-line shuffles as control."""
import re, json, math, sys
import numpy as np

REPS = 999
log2 = math.log2

def parse_zl(path):
    rows = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        if ln.startswith('#'):
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", ln)
        if not m:
            continue
        body = m.group(2)
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
        b = re.sub(r"\{[^}]*\}", "", b); b = re.sub(r"<[^>]*>", "", b)
        b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b)
        b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        t = b.split()
        if t: rows.append(t)
    return rows

def parse_plain(path):
    rows = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        ln = ln.strip().lower()
        if not ln: continue
        ln = re.sub(r"[^a-zàèéìòù' ]", " ", ln)
        t = ln.split()
        if t: rows.append(t)
    return rows

def encode(rows, keep=None):
    vocab = {}
    if keep is not None:
        vocab = {w: i for i, w in enumerate(sorted(keep))}
    out = []
    for r in rows:
        a = []
        for w in r:
            if w not in vocab:
                if keep is not None: continue
                vocab[w] = len(vocab)
            a.append(vocab[w])
        if a: out.append(np.array(a, dtype=np.int64))
    return out, len(vocab)

def mi(a, b, V):
    n = len(a)
    if n == 0: return 0.0
    code = a.astype(np.int64) * V + b.astype(np.int64)
    uc, cnt = np.unique(code, return_counts=True)
    ca = np.bincount(a, minlength=V); cb = np.bincount(b, minlength=V)
    ia = uc // V; ib = uc % V
    c = cnt.astype(np.float64)
    return float(np.sum(c * np.log2(c * n / (ca[ia] * cb[ib]))) / n)

def measure(rows, V):
    A = []; Bf = []; Bb = []
    for w in rows:
        n = len(w)
        if n < 3: continue
        A.append(w[1:-1]); Bf.append(w[2:]); Bb.append(w[:-2])
    if not A: return 0.0, 0.0, 0.0, 0
    a = np.concatenate(A); bf = np.concatenate(Bf); bb = np.concatenate(Bb)
    If = mi(a, bf, V); Ib = mi(a, bb, V)
    return If - Ib, If, Ib, len(a)

def run(name, path, parser):
    rows_txt = parser(path)
    rows, V = encode(rows_txt)
    D, If, Ib, npairs = measure(rows, V)
    rng = np.random.default_rng(20261222)
    ds = []
    for rep in range(REPS):
        sh = [rng.permutation(r) for r in rows]
        ds.append(measure(sh, V)[0])
    ds = np.array(ds); absd = np.sort(np.abs(ds))
    q975 = float(absd[int(0.975 * (len(absd) - 1))])
    # hapax sensitivity
    from collections import Counter
    cnt = Counter(w for r in rows_txt for w in r)
    keep = {w for w, c in cnt.items() if c > 1}
    rows_h, Vh = encode(rows_txt, keep=keep)
    Dh = measure(rows_h, Vh)[0]
    return dict(corpus=name, lines=len(rows), words=sum(len(r) for r in rows), vocab=V,
                interior_pairs=npairs, I_fwd=If, I_back=Ib, D_obs=D,
                null_mean=float(ds.mean()), null_sd=float(ds.std()),
                null_q025=float(np.quantile(ds, 0.025)), null_q975=float(np.quantile(ds, 0.975)),
                abs_q975=q975, reps=REPS,
                hapax_D=Dh, hapax_vocab=Vh)

out = {}
out['ZL'] = run('ZL', 'inputs/ZL3b-n.txt', parse_zl)
out['IT'] = run('IT', 'inputs/dante_clean_v1.txt', parse_plain)
z, i = out['ZL'], out['IT']
k1 = abs(z['D_obs']) <= z['abs_q975']
k2 = (z['D_obs'] > 0) != (i['D_obs'] > 0)
out['verdict'] = dict(K1_triggered=k1, K2_triggered=k2,
                      verdict=('Failed' if (k1 or k2) else 'Standing'))
print(json.dumps(out, ensure_ascii=False, indent=1))
