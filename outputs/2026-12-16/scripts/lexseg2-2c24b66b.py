# -*- coding: utf-8 -*-
"""Resumable lexicon-segmentation hill-climb (chunked to fit the 120 s bash limit)."""
import sys, time, json, os, random, math, argparse
sys.argv_saved = sys.argv
exec(open('/downloads/gen/lexseg.py').read().split("if __name__")[0])

STATE_DIR = '/downloads/gen/lexstate'
os.makedirs(STATE_DIR, exist_ok=True)

def load_state(fn, start, rnd):
    if os.path.exists(fn):
        d = json.load(open(fn))
        pi = {tuple(k.split('|')): v for k, v in d['pi'].items()}
        st = d['rng']
        rnd.setstate((st[0], tuple(st[1]), st[2]))
        return pi, d['best'], d['it'], d['cur'], d['T']
    if start == 'identity':
        pi = {(t, L): L for t in TABLES for L in ALPHA}
    else:
        pi = {}
        for t in TABLES:
            perm = ALPHA[:]; rnd.shuffle(perm)
            for a, b in zip(ALPHA, perm): pi[(t, a)] = b
    return pi, None, 0, None, 0.8

def save_state(fn, pi, best, it, cur, T, rnd):
    st = rnd.getstate()
    json.dump({'pi': {'%s|%s' % k: v for k, v in pi.items()}, 'best': best, 'it': it,
               'cur': cur, 'T': T, 'rng': [st[0], list(st[1]), st[2]]}, open(fn, 'w'))

def run_chunk(lines, seed, iters, start, sample_tokens, budget, log, corpus='zl'):
    fn = os.path.join(STATE_DIR, 'st_%s_%s_%d.json' % (corpus, start, seed))
    rnd = random.Random(seed * 7919 + (0 if start == 'identity' else 13))
    pi, best, it, cur, T = load_state(fn, start, rnd)
    samp = [tok for ln in lines for tok in ln][:sample_tokens]
    def enc(tok):
        return tok if isinstance(tok, str) else ''.join(pi[(c[1], c[2])] for c in tok)
    def score():
        s = ''.join(enc(tok) for tok in samp)
        v, cov, w = dp_seg(s)
        return v, cov, len(s), len(w)
    if cur is None:
        cur = score()[0]
    if best is None:
        best = cur
    t_end = time.time() + budget
    while it < iters and time.time() < t_end:
        t = rnd.choice(TABLES); L1, L2 = rnd.sample(ALPHA, 2)
        if pi[(t, L1)] == pi[(t, L2)]:
            it += 1; continue
        pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
        v = score()[0]
        if v >= cur or rnd.random() < math.exp((v - cur) / max(T, 1e-9)):
            cur = v
            if v > best:
                best = v
        else:
            pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
        T *= 0.99993
        it += 1
        if it % 2000 == 0:
            save_state(fn, pi, best, it, cur, T, rnd)
    save_state(fn, pi, best, it, cur, T, rnd)
    # current-sample stats
    s = ''.join(enc(tok) for tok in samp)
    v, cov, w = dp_seg(s); n = len(s)
    return {'seed': seed, 'start': start, 'it': it, 'iters': iters, 'best': best,
            'cur_score': round(v, 1), 'sample_cov': round(cov / n, 4), 'sample_words': w,
            'sample_chars': n, 'done': it >= iters}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', default='0,1,2,3,4,5,6,7')
    ap.add_argument('--start', default='identity')
    ap.add_argument('--iters', type=int, default=30000)
    ap.add_argument('--sample', type=int, default=450)
    ap.add_argument('--budget', type=float, default=95)
    ap.add_argument('--corpus', default='zl')
    a = ap.parse_args()
    t0 = time.time()
    if a.corpus in ('zl','zlbig'):
        lines = zl_lines('/downloads/ZL3b-n-7b351ee4.txt')
    elif a.corpus == 'genc':
        lines = []
        for line in open('/downloads/workshop_k2_s61-0b395979.txt', encoding='utf-8'):
            seq = []
            for w in line.split():
                d = decompositions(w)
                if len(d) == 1: seq.append(d[0])
            if seq: lines.append(seq)
    elif a.corpus == 'gen':
        tm = {}
        for l in open('/downloads/gen/truth_map.tsv'):
            p = l.rstrip('\n').split('\t'); tm[p[0]] = p[1]
        lines = gen_lines('/downloads/workshop_k2_s61-0b395979.txt', tm)
    out = []
    for sd in [int(x) for x in a.seeds.split(',')]:
        r = run_chunk(lines, sd, a.iters, a.start, a.sample, a.budget, True, a.corpus)
        out.append(r)
        print(json.dumps(r), flush=True)
        if not r['done']:
            break
    print('elapsed', round(time.time() - t0, 1))
