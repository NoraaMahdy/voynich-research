# -*- coding: utf-8 -*-
"""Limited-lexicon segmentation attack (parent spec):
   lexicon = words (>=4 chars, <=12) from 80% of pliny_norm; DP with lambda=0.5;
   objective = covered letters - 0.5*words (non-fragmenting: min word length 4).
"""
import csv, collections, random, math, re, json, sys, time, unicodedata, argparse, os
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

LAM = 0.5
MINL, MAXL = 4, 12

CELL = {}; TABLES = []
for r in csv.DictReader(open('/downloads/naibbe_tables_greshko2025-f3504ab9.csv', encoding='utf-8-sig')):
    st, tb, le = r['code'].split('_')
    CELL[(st, tb, le)] = r['glyphs']
    if tb not in TABLES: TABLES.append(tb)
ALPHA = sorted({le for (st, tb, le) in CELL})
pre_g = collections.defaultdict(list); suf_g = collections.defaultdict(list); uni_g = collections.defaultdict(list)
for (st, tb, le), g in CELL.items():
    {'unigram': uni_g, 'prefix': pre_g, 'suffix': suf_g}[st][g].append((tb, le))

def decompositions(tok):
    out = []
    for (tb, le) in uni_g.get(tok, []):
        out.append((('unigram', tb, le),))
    for i in range(1, len(tok)):
        L, R = tok[:i], tok[i:]
        if L in pre_g and R in suf_g:
            for (t1, A) in pre_g[L]:
                for (t2, B) in suf_g[R]:
                    out.append((('prefix', t1, A), ('suffix', t2, B)))
    return list(dict.fromkeys(out))

def norm(w):
    w = unicodedata.normalize('NFKD', w)
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower()
    w = w.replace('j', 'i').replace('v', 'u').replace('w', 'u')
    return ''.join(c for c in w if 'a' <= c <= 'z')

# ---- lexicon: 80/20 split of pliny_norm by lines ----
PL = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().split('\n')
PL = [l for l in PL if l.strip()]
cut = int(len(PL) * 0.8)
train_lines, held_lines = PL[:cut], PL[cut:]
LEX = set()
for l in train_lines:
    for w in l.split():
        n = norm(w)
        if MINL <= len(n) <= MAXL: LEX.add(n)
BYLEN = collections.defaultdict(set)
for w in LEX: BYLEN[len(w)].add(w)
LENS = sorted(BYLEN)
HELD = ''.join(norm(l) for l in held_lines)

def dp_seg(s):
    n = len(s)
    best = [0.0]*(n+1); back = [0]*(n+1)
    for i in range(n-1, -1, -1):
        b = best[i+1]; bl = 0
        for L in LENS:
            j = i+L
            if j > n: break
            if s[i:j] in BYLEN[L]:
                v = L - LAM + best[j]
                if v > b: b = v; bl = L
        best[i] = b; back[i] = bl
    i = 0; words = []; cov = 0
    while i < n:
        L = back[i]
        if L: words.append(s[i:i+L]); cov += L
        i += (L or 1)
    return best[0], cov, words

def load_zl(path):
    lines = []
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m: continue
        tag, body = m.groups()
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        seq = []
        for w in b.split():
            d = decompositions(''.join(su(w)))
            if len(d) == 1: seq.append(d[0])
        if seq: lines.append(seq)
    return lines

def load_genc(path):
    lines = []
    for line in open(path, encoding='utf-8'):
        seq = []
        for w in line.split():
            d = decompositions(w)
            if len(d) == 1: seq.append(d[0])
        if seq: lines.append(seq)
    return lines

def enc(tok, pi):
    return tok if isinstance(tok, str) else ''.join(pi[(c[1], c[2])] for c in tok)

def stream(lines, pi):
    return ''.join(enc(t, pi) for ln in lines for t in ln)

def cov_of(s):
    v, cov, w = dp_seg(s)
    return {'chars': len(s), 'coverage': round(cov/len(s), 4), 'words': len(w),
            'mean_len': round(cov/max(1, len(w)), 2), 'score': round(v, 1)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', default='eval')
    ap.add_argument('--corpus', default='zl')
    ap.add_argument('--seeds', default='0')
    ap.add_argument('--iters', type=int, default=30000)
    ap.add_argument('--sample', type=int, default=600)
    ap.add_argument('--start', default='identity')
    ap.add_argument('--budget', type=float, default=95)
    ap.add_argument('--out', default='/downloads/gen/seg3_out.json')
    a = ap.parse_args()
    ident = {(t, L): L for t in TABLES for L in ALPHA}
    t0 = time.time()
    print('lexicon words %d (len %d-%d), pliny train lines %d held lines %d, held chars %d'
          % (len(LEX), MINL, MAXL, len(train_lines), len(held_lines), len(HELD)), flush=True)
    if a.mode == 'eval':
        out = {}
        out['lexicon'] = {'words': len(LEX), 'min': MINL, 'max': MAXL, 'lambda': LAM,
                          'train_lines': len(train_lines), 'held_lines': len(held_lines)}
        out['pliny_heldout'] = cov_of(HELD)
        rs = random.Random(7); sl = list(HELD); rs.shuffle(sl)
        out['pliny_heldout_shuffled'] = cov_of(''.join(sl))
        out['pliny_heldout_random'] = cov_of(''.join(rs.choice('abcdefghilmnopqrstu') for _ in range(len(HELD))))
        if a.corpus == 'zl':
            zl = load_zl('/downloads/ZL3b-n-7b351ee4.txt')
            s = stream(zl, ident)
            out['zl_identity'] = cov_of(s)
            sl = list(s); rs = random.Random(11); rs.shuffle(sl)
            out['zl_identity_shuffled'] = cov_of(''.join(sl))
        if a.corpus == 'genc':
            g = load_genc('/downloads/workshop_k2_s61-0b395979.txt')
            s = stream(g, ident)
            out['genc_identity'] = cov_of(s)
            sl = list(s); rs = random.Random(11); rs.shuffle(sl)
            out['genc_identity_shuffled'] = cov_of(''.join(sl))
        print(json.dumps(out, indent=1))
        json.dump(out, open(a.out, 'w'), indent=1)
    else:
        if a.corpus == 'zl':
            lines = load_zl('/downloads/ZL3b-n-7b351ee4.txt')
        elif a.corpus == 'zltok':
            base = load_zl('/downloads/ZL3b-n-7b351ee4.txt')
            toks = [t for ln in base for t in ln]
            rs = random.Random(11); rs.shuffle(toks)
            lines = [toks[i:i+20] for i in range(0, len(toks), 20)]
        elif a.corpus == 'zlshuf':
            base = load_zl('/downloads/ZL3b-n-7b351ee4.txt')
            s0 = stream(base, ident)
            rs = random.Random(11); sl = list(s0); rs.shuffle(sl)
            s1 = ''.join(sl)
            lines = [[s1[i:i+2]] for i in range(0, len(s1), 2)]
        else:
            lines = load_genc('/downloads/workshop_k2_s61-0b395979.txt')
        os.makedirs('/downloads/gen/segstate', exist_ok=True)
        samp = [t for ln in lines for t in ln][:a.sample]
        res = []
        for sd in [int(x) for x in a.seeds.split(',')]:
            fn = '/downloads/gen/segstate/s_%s_%s_%d.json' % (a.corpus, a.start, sd)
            rnd = random.Random(sd*7919 + (0 if a.start == 'identity' else 13))
            if os.path.exists(fn):
                d = json.load(open(fn)); pi = {tuple(k.split('|')): v for k, v in d['pi'].items()}
                it = d['it']; best = d['best']; cur = d['cur']; T = d['T']
                st = d['rng']; rnd.setstate((st[0], tuple(st[1]), st[2]))
            else:
                if a.start == 'identity':
                    pi = dict(ident)
                else:
                    pi = {}
                    for t in TABLES:
                        perm = ALPHA[:]; rnd.shuffle(perm)
                        for x, y in zip(ALPHA, perm): pi[(t, x)] = y
                it = 0; best = None; cur = None; T = 0.6
            def sc():
                s = ''.join(enc(t, pi) for t in samp)
                v, cov, w = dp_seg(s)
                return v
            if cur is None: cur = sc()
            if best is None: best = cur
            t_end = time.time() + a.budget
            while it < a.iters and time.time() < t_end:
                t = rnd.choice(TABLES); L1, L2 = rnd.sample(ALPHA, 2)
                if pi[(t, L1)] == pi[(t, L2)]:
                    it += 1; continue
                pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
                v = sc()
                if v >= cur or rnd.random() < math.exp((v-cur)/max(T, 1e-9)):
                    cur = v
                    if v > best: best = v
                else:
                    pi[(t, L1)], pi[(t, L2)] = pi[(t, L2)], pi[(t, L1)]
                T *= 0.99993; it += 1
                if it % 2000 == 0:
                    st = rnd.getstate()
                    json.dump({'pi': {'%s|%s' % k: v for k, v in pi.items()}, 'it': it, 'best': best,
                               'cur': cur, 'T': T, 'rng': [st[0], list(st[1]), st[2]]}, open(fn, 'w'))
            st = rnd.getstate()
            json.dump({'pi': {'%s|%s' % k: v for k, v in pi.items()}, 'it': it, 'best': best,
                       'cur': cur, 'T': T, 'rng': [st[0], list(st[1]), st[2]]}, open(fn, 'w'))
            sampstats = cov_of(''.join(enc(t, pi) for t in samp))
            fullstats = cov_of(stream(lines, pi))
            r = {'corpus': a.corpus, 'seed': sd, 'start': a.start, 'it': it, 'iters': a.iters,
                 'sample': sampstats, 'full': fullstats, 'done': it >= a.iters}
            res.append(r); print(json.dumps(r), flush=True)
            if it < a.iters: break
        print('elapsed', round(time.time()-t0, 1))
