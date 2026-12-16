# -*- coding: utf-8 -*-
"""Part 3: depth-matched comparison with a capped suffix inventory (same rule, inventory size fixed
across corpora), plus a check on the earlier 3.18 / 62% figures."""
import re, json, collections, statistics, random

N = 9992; MINOCC = 5; PCT = 0.95; MAXSUF = 4; LT = (5, 6)


def load_zl():
    zl = []
    for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m: continue
        tag, body = m.groups()
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        zl += [''.join(w) for w in b.split() if w]
    return zl[:N]


def load_pliny():
    pl = open('/downloads/pliny_norm-983994dd.txt', encoding='utf-8', errors='replace').read().lower()
    pl = pl.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
    pl = re.sub(r"[^a-z ]", " ", pl)
    return pl.split()[:N]


def counterz(toks):
    end = collections.Counter(); tot = collections.Counter()
    for t in toks:
        L = len(t)
        for k in range(1, min(MAXSUF, L - 1) + 1): end[t[-k:]] += 1
        for i in range(L):
            for k in range(1, min(MAXSUF, L - i) + 1): tot[t[i:i + k]] += 1
    return end, tot


def qualify(toks):
    end, tot = counterz(toks)
    ok = [s for s in end if end[s] >= MINOCC and end[s] / tot[s] >= PCT]
    ok.sort(key=lambda s: (-end[s], s))
    return ok


def cells_capped(toks, K):
    SUF = set(qualify(toks)[:K])
    cells = collections.defaultdict(set); occ = collections.Counter()
    for t in toks:
        if len(t) not in LT: continue
        for k in range(min(MAXSUF, len(t) - 2), 0, -1):
            s = t[-k:]
            if s in SUF:
                cells[t[:-k]].add(s); occ[t[:-k]] += 1; break
    return dict(cells), dict(occ)


def rarefied(toks, cells, occ, depth, reps=200, rnd=None):
    g = {s: [] for s in cells}
    for t in toks:
        if len(t) not in LT: continue
        for k in range(min(MAXSUF, len(t) - 2), 0, -1):
            s = t[-k:]
            if s in cells.get(t[:-k], ()):
                g[t[:-k]].append(s); break
    elig = [v for v in g.values() if len(v) >= depth]
    if not elig: return None
    vals = []
    for _ in range(reps):
        tot = 0
        for v in elig:
            tot += len(set(rnd.sample(v, depth)))
        vals.append(tot / len(elig))
    per = [len(v) for v in elig]
    return {'depth': depth, 'stems': len(elig),
            'mean_distinct_suf': round(statistics.mean(vals), 2),
            'single_pct': round(100.0 * sum(1 for x in per if x == 1) / len(per), 1)}


def gen_free(stems, sufs, rnd):
    return [rnd.choice(stems) + rnd.choice(sufs) for _ in range(N)]


def gen_cons(stems, sufs, rnd):
    table = {s: rnd.sample(sufs, rnd.randint(1, 3)) for s in stems}
    out = []
    for _ in range(N):
        s = rnd.choice(stems)
        out.append(s + rnd.choice(table[s]))
    return out


if __name__ == '__main__':
    rnd = random.Random(1234)
    zl = load_zl(); pl = load_pliny()
    cells, occ = cells_capped(zl, 10 ** 6)
    stems = sorted(cells); sufs = sorted({s for v in cells.values() for s in v})
    print('manuscript table', len(stems), len(sufs), 'cells', sum(len(v) for v in cells.values()))

    # --- check the earlier 3.18 / 62% figures ---
    per = [len(v) for v in cells.values()]
    print('mean over stems %.3f  single %.1f%%  cells %d' % (sum(per) / len(per), 100.0 * sum(1 for x in per if x == 1) / len(per), sum(per)))
    print('weighted by stem tokens %.3f' % (sum(len(v) * occ[s] for s, v in cells.items()) / sum(occ[s] for s in cells)))

    corpora = {'manuscript': zl, 'pliny': pl,
               'free': gen_free(stems, sufs, rnd), 'constrained': gen_cons(stems, sufs, rnd)}

    for K in (52, 20):
        print('\n=== capped inventory K=%d ===' % K)
        for name, toks in corpora.items():
            c, o = cells_capped(toks, K)
            per = [len(v) for v in c.values()]
            row = {'stems': len(c), 'suf_used': len({s for v in c.values() for s in v}),
                   'cells': sum(per), 'mean': round(sum(per) / max(1, len(per)), 2),
                   'single': round(100.0 * sum(1 for x in per if x == 1) / max(1, len(per)), 1)}
            print(name, row)
            for d in (3, 5, 10):
                r = rarefied(toks, c, o, d, rnd=rnd)
                print('   depth %-3d %s' % (d, r))
    json.dump({}, open('/tmp/_x.json', 'w'))
