# -*- coding: utf-8 -*-
"""Context conditioning inside one ending family: -y, -dy, -edy, -ey, -hey, -eey.
Statistic: total within-stem mutual information MI(ending; covariate) in bits.
Null: permute the endings inside each stem (keeps stem frequency, each stem's ending multiset,
each stem's covariate multiset). Fast integer implementation.
"""
import re, json, math, collections, random, statistics

FAM = ('eey', 'hey', 'edy', 'ey', 'dy', 'y')
LENS = (5, 6)
MINSTEMLEN = 2
REPS = 999
REPS_ROB = 199

SECMAP = {'herbal': 'herbal', 'biological': 'biological', 'pharmaceutical': 'pharmaceutical',
          'phamaceutical': 'pharmaceutical', 'cosmological': 'cosmological',
          'astronomical': 'astronomical', 'text only / stars': 'text-only', 'text only/ stars': 'text-only',
          'text only  / stars': 'text-only', 'text only': 'text-only'}
ZODIAC = {'pisces', 'aries (dark)', 'aries (light)', 'taurus (light)', 'taurus (dark)', 'gemini', 'cancer',
          'leo', 'virgo', 'libra', 'scorpius', 'sagittarius'}
LOG = [0.0] + [math.log2(i) for i in range(1, 200000)]


def parse():
    rows = []; sec = None; folio = None; pend = False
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
        fm = re.match(r'^f(\d+)([rv])', tag)
        if fm: folio = 'f%s%s' % fm.groups()
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        toks = [''.join(w) for w in b.split() if w]
        if toks: rows.append({'tokens': toks, 'section': sec, 'folio': folio, 'line': tag})
    return rows


def family_ending(tok):
    for k in range(min(4, len(tok) - MINSTEMLEN), 0, -1):
        if tok[-k:] in FAM:
            return tok[-k:], tok[:-k]
    return None, None


def build(rows, ntok=None):
    toks = []; seen = 0
    for r in rows:
        n = len(r['tokens'])
        for i, t in enumerate(r['tokens']):
            if ntok is not None and seen >= ntok: return toks
            seen += 1
            if len(t) not in LENS: continue
            e, stem = family_ending(t)
            if e is None: continue
            pos = 'first' if i == 0 else ('last' if i == n - 1 else 'middle')
            rel = (i / (n - 1)) if n > 1 else 0.0
            prev = r['tokens'][i - 1] if i > 0 else None
            prevfam = 'other'
            if prev is not None:
                pe, _ = family_ending(prev)
                prevfam = pe if pe else 'other'
            toks.append({'ending': e, 'stem': stem, 'pos': pos, 'relbin': min(3, int(rel * 4)),
                         'prev': prev, 'prevfam': prevfam, 'section': r['section']})
    return toks


COVS = [('a1 position in line (first/mid/last)', 'pos', False),
        ('a2 relative position (4 bins)', 'relbin', False),
        ('b1 previous token identity', 'prev', True),
        ('b2 previous token family class', 'prevfam', True),
        ('c section', 'section', False)]


def prepare(groups, cov, need_prev):
    E = []; C = []; levels = {}
    for g in groups:
        gg = [x for x in g if (x[cov] is not None)]
        if len(gg) < 2: continue
        cs = [x[cov] for x in gg]
        E.append([x['ending'] for x in gg])
        C.append([levels.setdefault(v, len(levels)) for v in cs])
    return E, C, len(levels)


def mi_fast(E, C, K, ends):
    tot = 0.0
    for e, c in zip(E, C):
        n = len(e)
        cnt = [0] * (K * 6)
        for j in range(n):
            cnt[c[j] * 6 + e[j]] += 1
        ce = [0] * 6; cc = [0] * K
        s = 0.0
        for ci in range(K):
            base = ci * 6
            for ei in range(6):
                k = cnt[base + ei]
                if k:
                    ce[ei] += k; cc[ci] += k
        for ci in range(K):
            base = ci * 6
            for ei in range(6):
                k = cnt[base + ei]
                if k:
                    s += k * (LOG[k] + LOG[n] - LOG[ce[ei]] - LOG[cc[ci]])
        tot += s / n
    return tot


def test(toks, minocc, reps, tag):
    stems = collections.Counter(x['stem'] for x in toks)
    ends = collections.defaultdict(set)
    for x in toks: ends[x['stem']].add(x['ending'])
    keep = {s for s in stems if stems[s] >= minocc and len(ends[s]) >= 2}
    bystem = collections.defaultdict(list)
    for x in toks:
        if x['stem'] in keep: bystem[x['stem']].append(x)
    groups = list(bystem.values())
    ecodes = {e: i for i, e in enumerate(sorted({x['ending'] for x in toks}))}
    print('\n### %s | stems with >=%d tokens and >=2 endings: %d stems, %d tokens' %
          (tag, minocc, len(groups), sum(len(g) for g in groups)), flush=True)
    out = {'stems': len(groups), 'tokens': sum(len(g) for g in groups), 'minocc': minocc, 'reps': reps}
    for name, cov, need_prev in COVS:
        E0, C, K = prepare(groups, cov, need_prev)
        Ec = [[ecodes[v] for v in e] for e in E0]
        ntok = sum(len(e) for e in Ec)
        obs = mi_fast(Ec, C, K, 6)
        rnd = random.Random(777)
        null = []
        work = [list(e) for e in Ec]
        for _ in range(reps):
            for w in work: rnd.shuffle(w)
            null.append(mi_fast(work, C, K, 6))
        null.sort()
        p = (1 + sum(1 for v in null if v >= obs)) / (1 + reps)
        out[name] = {'tokens': ntok, 'stems': len(Ec), 'levels': K, 'mi_bits': round(obs, 4),
                     'null_median': round(statistics.median(null), 4),
                     'null_p95': round(null[int(0.95 * len(null))], 4),
                     'p': round(p, 4)}
        print('  %-42s tokens=%-5d stems=%-3d levels=%-4d MI=%7.3f | null med %6.3f p95 %6.3f | p=%.4f'
              % (name, ntok, len(Ec), K, obs, out[name]['null_median'], out[name]['null_p95'], p), flush=True)
    return out


if __name__ == '__main__':
    rows = parse()
    full = build(rows)
    sub = build(rows, 9992)
    print('family tokens: full corpus %d | first 9992 tokens %d' % (len(full), len(sub)))
    print('endings:', collections.Counter(x['ending'] for x in full).most_common())
    print('sections:', collections.Counter(x['section'] for x in full).most_common())
    res = {}
    res['full_min10'] = test(full, 10, REPS, 'full corpus, stems >=10 tokens')
    res['full_min5'] = test(full, 5, REPS_ROB, 'full corpus, stems >=5 tokens')
    res['sub9992_min10'] = test(sub, 10, REPS_ROB, 'first 9992 tokens, stems >=10 tokens')
    json.dump(res, open('/downloads/gen/context_test.json', 'w'), indent=1)
    print('\nsaved /downloads/gen/context_test.json')
