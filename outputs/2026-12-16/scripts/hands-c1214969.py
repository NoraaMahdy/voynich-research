# -*- coding: utf-8 -*-
"""Are the hand differences organised? Shared stems across hands, ending x ending table,
LOO prediction of hand-2 ending from hand-1 ending, permutation null, and a vocabulary test
after applying the mapping.
"""
import re, json, math, collections, random, statistics

FAM = ('eey', 'hey', 'edy', 'ey', 'dy', 'y')
ORDER = ['edy', 'eey', 'y', 'dy', 'ey', 'hey']
LENS = (5, 6); MINSTEMLEN = 2
SECMAP = {'herbal': 'herbal', 'biological': 'biological', 'pharmaceutical': 'pharmaceutical',
          'phamaceutical': 'pharmaceutical', 'cosmological': 'cosmological',
          'astronomical': 'astronomical', 'text only / stars': 'text-only', 'text only/ stars': 'text-only',
          'text only  / stars': 'text-only', 'text only': 'text-only'}
ZODIAC = {'pisces', 'aries (dark)', 'aries (light)', 'taurus (light)', 'taurus (dark)', 'gemini', 'cancer',
          'leo', 'virgo', 'libra', 'scorpius', 'sagittarius'}


def parse():
    rows = []; sec = None; hand = None; pend = False
    for ln in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
        if ln.startswith('#'):
            s = ln[1:].strip()
            if re.match(r'^page\s+\d+', s, re.I): pend = True; continue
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
            h = re.search(r'\$H=([^ >]*)', body)
            if h: hand = h.group(1)
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
        b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        toks = [''.join(w) for w in b.split() if w]
        if toks: rows.append({'tokens': toks, 'section': sec, 'hand': hand})
    return rows


def fam(tok):
    for k in range(min(4, len(tok) - MINSTEMLEN), 0, -1):
        if tok[-k:] in FAM: return tok[-k:], tok[:-k]
    return None, None


def build(rows):
    out = []
    for r in rows:
        for t in r['tokens']:
            if len(t) not in LENS: continue
            e, st = fam(t)
            if e is None: continue
            out.append({'tok': t, 'ending': e, 'stem': st, 'hand': r['hand'], 'section': r['section']})
    return out


def dom(counter):
    if not counter: return None, 0
    m = max(counter.values())
    tops = [e for e, v in counter.items() if v == m]
    return sorted(tops)[0], m


def loo_acc(pairs, fallback):
    """pairs: list of (e1, e2). LOO: predict e2 from e1 using the other stems."""
    hit = 0
    for i, (a, b) in enumerate(pairs):
        tab = collections.defaultdict(collections.Counter)
        for j, (a2, b2) in enumerate(pairs):
            if j != i: tab[a2][b2] += 1
        if tab.get(a):
            pred = tab[a].most_common(1)[0][0]
        else:
            pred = fallback
        hit += (pred == b)
    return 100.0 * hit / len(pairs)


if __name__ == '__main__':
    toks = build(parse())
    byhand = collections.defaultdict(list)
    for x in toks: byhand[x['hand']].append(x)
    print('family tokens by hand:', {k: len(v) for k, v in sorted(byhand.items())})

    H1, H2, H3 = byhand['1'], byhand['2'], byhand['3']
    print('distinct stems: hand1 %d | hand2 %d | hand3 %d' %
          (len({x['stem'] for x in H1}), len({x['stem'] for x in H2}), len({x['stem'] for x in H3})))
    print('distinct tokens: hand1 %d | hand2 %d | hand3 %d' %
          (len({x['tok'] for x in H1}), len({x['tok'] for x in H2}), len({x['tok'] for x in H3})))

    def analyse(A, B, na, nb, label):
        ca = collections.defaultdict(collections.Counter); cb = collections.defaultdict(collections.Counter)
        ta = collections.Counter(); tb = collections.Counter()
        for x in A: ca[x['stem']][x['ending']] += 1; ta[x['stem']] += 1
        for x in B: cb[x['stem']][x['ending']] += 1; tb[x['stem']] += 1
        shared = [s for s in ca if ta[s] >= na and tb.get(s, 0) >= nb]
        print('\n=== %s: shared stems (>=%d in A, >=%d in B): %d stems, %d + %d tokens ===' %
              (label, na, nb, len(shared), sum(ta[s] for s in shared), sum(tb[s] for s in shared)))
        # stem-level overlap regardless of frequency
        allA = set(ca); allB = set(cb)
        print('   stem inventory overlap: %d shared of %d (A) / %d (B) = %.1f%% of B stems' %
              (len(allA & allB), len(allA), len(allB), 100.0 * len(allA & allB) / max(1, len(allB))))
        rows = []
        for s in shared:
            d1, m1 = dom(ca[s]); d2, m2 = dom(cb[s])
            rows.append({'stem': s, 'e1': d1, 'e2': d2, 'n1': ta[s], 'n2': tb[s],
                         'share1': round(100.0 * m1 / ta[s], 1), 'share2': round(100.0 * m2 / tb[s], 1)})
        tab = collections.Counter((r['e1'], r['e2']) for r in rows)
        print('   table (rows = ending in A, cols = ending in B):')
        print('      %-5s %s' % ('', ' '.join('%6s' % e for e in ORDER)))
        for e1 in ORDER:
            cells = [tab.get((e1, e2), 0) for e2 in ORDER]
            if sum(cells): print('      %-5s %s' % (e1, ' '.join('%6d' % c for c in cells)))
        diag = sum(tab.get((e, e), 0) for e in ORDER)
        print('   identity (e2 == e1): %d/%d = %.1f%%' % (diag, len(rows), 100.0 * diag / len(rows)))
        pairs = [(r['e1'], r['e2']) for r in rows]
        fallback = collections.Counter(r['e2'] for r in rows).most_common(1)[0][0]
        acc = loo_acc(pairs, fallback)
        rnd = random.Random(99); e2s = [r['e2'] for r in rows]; null = []
        for _ in range(999):
            rnd.shuffle(e2s)
            null.append(loo_acc([(r['e1'], e2) for r, e2 in zip(rows, e2s)], fallback))
        null.sort()
        p = (1 + sum(1 for v in null if v >= acc)) / 1000.0
        print('   LOO predict e2 from e1: %.2f%% | null median %.2f%% p95 %.2f%% max %.2f%% | p=%.4f'
              % (acc, statistics.median(null), null[int(0.95 * len(null))], null[-1], p))
        # majority map e1->e2 and inverse
        M = {}
        for e1 in ORDER:
            c = collections.Counter(r['e2'] for r in rows if r['e1'] == e1)
            if c: M[e1] = c.most_common(1)[0][0]
        Minv = {}
        for e2 in ORDER:
            c = collections.Counter(r['e1'] for r in rows if r['e2'] == e2)
            if c: Minv[e2] = c.most_common(1)[0][0]
        print('   map A->B:', M)
        print('   map B->A:', Minv)
        # vocabulary test
        V1 = {x['tok'] for x in A}
        Bt = collections.Counter(x['tok'] for x in B)
        before_types = sum(1 for t in Bt if t in V1)
        before_tok = sum(v for t, v in Bt.items() if t in V1)
        trans = collections.Counter()
        for x in B:
            e = Minv.get(x['ending'], x['ending'])
            trans[x['stem'] + e] += 1
        after_types = sum(1 for t in trans if t in V1)
        after_tok = sum(v for t, v in trans.items() if t in V1)
        print('   vocabulary: B has %d types / %d tokens. In A vocabulary: before %d types (%.1f%%) / %d tokens (%.1f%%)'
              % (len(Bt), sum(Bt.values()), before_types, 100.0 * before_types / len(Bt),
                 before_tok, 100.0 * before_tok / sum(Bt.values())))
        print('                 after applying B->A map: %d types (%.1f%%) / %d tokens (%.1f%%)'
              % (after_types, 100.0 * after_types / len(trans), after_tok, 100.0 * after_tok / sum(trans.values())))
        return {'label': label, 'shared': len(rows), 'acc': acc, 'p': p, 'identity': 100.0 * diag / len(rows),
                'map_AB': M, 'map_BA': Minv,
                'vocab': {'before_types_pct': round(100.0 * before_types / len(Bt), 1),
                          'after_types_pct': round(100.0 * after_types / len(trans), 1),
                          'before_tok_pct': round(100.0 * before_tok / sum(Bt.values()), 1),
                          'after_tok_pct': round(100.0 * after_tok / sum(trans.values()), 1)}}

    out = {}
    out['h1_h2'] = analyse(H1, H2, 5, 5, 'hand 1 vs hand 2')
    out['h1_h3'] = analyse(H1, H3, 5, 5, 'hand 1 vs hand 3')
    out['h2_h3'] = analyse(H2, H3, 5, 5, 'hand 2 vs hand 3')
    json.dump(out, open('/downloads/gen/hands.json', 'w'), indent=1)
