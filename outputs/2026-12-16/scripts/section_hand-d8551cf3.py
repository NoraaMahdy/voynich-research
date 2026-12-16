# -*- coding: utf-8 -*-
"""Commitment inside one section, and hand vs section.
   Family: -y -dy -edy -ey -hey -eey (longest match, stem >= 2 chars, tokens of length 5-6).
   hand / language come from the IVTFF page metadata ($H= / $L=).
"""
import re, json, math, collections, random, statistics

FAM = ('eey', 'hey', 'edy', 'ey', 'dy', 'y')
LENS = (5, 6); MINSTEMLEN = 2
SECMAP = {'herbal': 'herbal', 'biological': 'biological', 'pharmaceutical': 'pharmaceutical',
          'phamaceutical': 'pharmaceutical', 'cosmological': 'cosmological',
          'astronomical': 'astronomical', 'text only / stars': 'text-only', 'text only/ stars': 'text-only',
          'text only  / stars': 'text-only', 'text only': 'text-only'}
ZODIAC = {'pisces', 'aries (dark)', 'aries (light)', 'taurus (light)', 'taurus (dark)', 'gemini', 'cancer',
          'leo', 'virgo', 'libra', 'scorpius', 'sagittarius'}
LOG = [0.0] + [math.log2(i) for i in range(1, 200000)]


def parse():
    rows = []; sec = None; hand = None; lang = None; pend = False
    for ln in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
        if ln.startswith('#'):
            s = ln[1:].strip()
            if re.match(r'^page\s+\d+', s, re.I):
                pend = True; continue
            if pend:
                low = s.lower()
                if low in SECMAP: sec = SECMAP[low]
                elif low in ZODIAC: sec = 'astronomical'
                pend = False
            continue
        pend = False
        m = re.match(r"^<([^>]+)>\s*(.*)$", ln)
        if not m: continue
        tag, body = m.groups()
        if re.match(r'^f\d+[rv]', tag) and '<!' in body:
            h = re.search(r'\$H=([^ >]*)', body); l = re.search(r'\$L=([^ >]*)', body)
            if h: hand = h.group(1)
            if l: lang = l.group(1)
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        toks = [''.join(w) for w in b.split() if w]
        if toks: rows.append({'tokens': toks, 'section': sec, 'hand': hand, 'lang': lang})
    return rows


def fam(tok):
    for k in range(min(4, len(tok) - MINSTEMLEN), 0, -1):
        if tok[-k:] in FAM:
            return tok[-k:], tok[:-k]
    return None, None


def build(rows):
    out = []
    for r in rows:
        n = len(r['tokens'])
        for i, t in enumerate(r['tokens']):
            if len(t) not in LENS: continue
            e, st = fam(t)
            if e is None: continue
            out.append({'ending': e, 'stem': st, 'section': r['section'], 'hand': r['hand'],
                        'lang': r['lang'], 'pos': 'first' if i == 0 else ('last' if i == n - 1 else 'middle')})
    return out


def commit_table(toks, where, minocc=10):
    by = collections.defaultdict(list)
    for x in toks: by[x['stem']].append(x['ending'])
    rows = []
    for s, es in by.items():
        if len(es) < minocc: continue
        c = collections.Counter(es)
        top = c.most_common(1)[0][1]
        rows.append({'stem': s, 'n': len(es), 'endings': dict(c), 'top_share': 100.0 * top / len(es)})
    if not rows: return None
    sh = [r['top_share'] for r in rows]
    return {'where': where, 'stems': len(rows), 'tokens': sum(r['n'] for r in rows),
            'single_ending_stems': sum(1 for r in rows if len(r['endings']) == 1),
            'single_pct': round(100.0 * sum(1 for r in rows if len(r['endings']) == 1) / len(rows), 1),
            'top80_stems': sum(1 for r in rows if r['top_share'] >= 80),
            'top80_pct': round(100.0 * sum(1 for r in rows if r['top_share'] >= 80) / len(rows), 1),
            'median_top_share': round(statistics.median(sh), 1),
            'mean_endings': round(statistics.mean(len(r['endings']) for r in rows), 2),
            'rows': sorted(rows, key=lambda r: -r['n'])[:12]}


def mi_fast(E, C, K):
    tot = 0.0
    for e, c in zip(E, C):
        n = len(e); cnt = [0] * (K * 6)
        for j in range(n): cnt[c[j] * 6 + e[j]] += 1
        ce = [0] * 6; cc = [0] * K
        for ci in range(K):
            for ei in range(6):
                k = cnt[ci * 6 + ei]
                if k: ce[ei] += k; cc[ci] += k
        s = 0.0
        for ci in range(K):
            for ei in range(6):
                k = cnt[ci * 6 + ei]
                if k: s += k * (LOG[k] + LOG[n] - LOG[ce[ei]] - LOG[cc[ci]])
        tot += s / n
    return tot


def perm_test(toks, cov, minocc, reps, tag):
    by = collections.defaultdict(list)
    for x in toks: by[x['stem']].append(x)
    groups = [g for g in by.values() if len(g) >= minocc and len({x['ending'] for x in g}) >= 2]
    if len(groups) < 5: return {'tag': tag, 'stems': len(groups), 'note': 'too few stems'}
    levels = {}
    E = [[x['ending'] for x in g] for g in groups]
    C = [[levels.setdefault(x[cov], len(levels)) for x in g] for g in groups]
    codes = {e: i for i, e in enumerate(sorted({x['ending'] for x in toks}))}
    Ec = [[codes[v] for v in e] for e in E]
    K = len(levels)
    obs = mi_fast(Ec, C, K)
    rnd = random.Random(4242); work = [list(e) for e in Ec]; null = []
    for _ in range(reps):
        for w in work: rnd.shuffle(w)
        null.append(mi_fast(work, C, K))
    null.sort()
    p = (1 + sum(1 for v in null if v >= obs)) / (1 + reps)
    return {'tag': tag, 'stems': len(groups), 'tokens': sum(len(g) for g in groups), 'levels': K,
            'mi': round(obs, 3), 'null_median': round(statistics.median(null), 3),
            'null_p95': round(null[int(0.95 * len(null))], 3), 'p': round(p, 4), 'reps': reps}


def loo(toks, covs, minocc=10):
    by = collections.defaultdict(list)
    for x in toks: by[x['stem']].append(x)
    groups = [g for g in by.values() if len(g) >= minocc and len({x['ending'] for x in g}) >= 2]
    hit = 0; n = 0
    for g in groups:
        for i, x in enumerate(g):
            pool = [y['ending'] for j, y in enumerate(g) if j != i]
            if covs:
                sub = [y['ending'] for j, y in enumerate(g) if j != i and all(y[c] == x[c] for c in covs)]
                if sub: pool = sub
            pred = collections.Counter(pool).most_common(1)[0][0]
            hit += (pred == x['ending']); n += 1
    return round(100.0 * hit / n, 2), n


if __name__ == '__main__':
    toks = build(parse())
    print('family tokens', len(toks))
    print('by hand', collections.Counter(x['hand'] for x in toks).most_common())
    print('by lang', collections.Counter(x['lang'] for x in toks).most_common())
    print('hand x section', collections.Counter((x['hand'], x['section']) for x in toks).most_common(12))

    print('\n=== 1/2) commitment per section (stems >=10 tokens inside that section) ===')
    for s in ('biological', 'herbal', 'text-only', 'pharmaceutical', 'astronomical', 'cosmological'):
        sub = [x for x in toks if x['section'] == s]
        r = commit_table(sub, s)
        if r is None: print(s, 'no stems'); continue
        print('%-15s stems=%-3d tokens=%-5d single-ending %d (%.1f%%) | top>=80%% %d (%.1f%%) | median top-share %.1f | mean #endings %.2f'
              % (s, r['stems'], r['tokens'], r['single_ending_stems'], r['single_pct'],
                 r['top80_stems'], r['top80_pct'], r['median_top_share'], r['mean_endings']))
        for row in r['rows'][:6]:
            print('      %-6s n=%-3d top=%.0f%%  %s' % (row['stem'], row['n'], row['top_share'], row['endings']))

    print('\n=== 3) section effect inside each hand ===')
    for h in ('1', '2', '3'):
        sub = [x for x in toks if x['hand'] == h]
        print('hand %s: %d family tokens' % (h, len(sub)))
        print('   ', perm_test(sub, 'section', 10, 999, 'hand %s: section' % h))
        print('   ', perm_test(sub, 'section', 5, 499, 'hand %s: section (min5)' % h))
    print('\n   hand x section cells (>=150 tokens):')
    for (h, s), c in sorted(collections.Counter((x['hand'], x['section']) for x in toks).items()):
        if c < 150: continue
        r = commit_table([x for x in toks if x['hand'] == h and x['section'] == s], '%s/%s' % (h, s), 10)
        if r: print('   hand %s / %-14s tokens=%-5d stems=%-3d single %.1f%% top80 %.1f%%' % (h, s, r['tokens'], r['stems'], r['single_pct'], r['top80_pct']))

    print('\n=== 4) LOO prediction ===')
    models = [('stem', []), ('stem+hand', ['hand']), ('stem+lang', ['lang']), ('stem+section', ['section']),
              ('stem+hand+section', ['hand', 'section']), ('stem+lang+section', ['lang', 'section'])]
    base = None
    for name, covs in models:
        a, n = loo(toks, covs)
        if base is None: base = a
        print('   %-22s %6.2f%%  (n=%d)  delta vs stem-only %+.2f' % (name, a, n, a - base))
    print('\n=== 5) commitment inside hand 1 / biological and hand 2 / biological ===')
    for h in ('1', '2'):
        for s in ('biological', 'text-only', 'herbal'):
            sub = [x for x in toks if x['hand'] == h and x['section'] == s]
            r = commit_table(sub, '%s/%s' % (h, s), 10)
            if r: print('   hand %s / %-12s stems=%-3d tokens=%-5d single %.1f%% top80 %.1f%% median top %.0f%%' %
                        (h, s, r['stems'], r['tokens'], r['single_pct'], r['top80_pct'], r['median_top_share']))
