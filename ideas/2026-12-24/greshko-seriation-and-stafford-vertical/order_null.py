#!/usr/bin/env python3
"""AUTHOR: Instinct

Where does a given folio order sit among random folio orders?

The three numbers are order statistics: they are computed from the order of the
pages. So "the number fell under Greshko's order" only means something if we
know what a random folio order does to the same number. This script recomputes
the three headline statistics under N random folio permutations (the folio is
the unit that Greshko moves) and reports where the observed orders sit.

Statistic definitions are the ones in the scripts, not new ones:
  S1  verify15: mean over Currier A and B of Spearman(page position, ending share)
      for ey and for al, pages with >=40 two-unit words.
  S2  verify19: max |Spearman(page index, share)| over the 8 most common
      two-unit endings, on 170-word pages of the raw word stream.
  S3  verify21: mean within-quire Spearman(index, ey/al share), quires with >=6 pages.

The between-quire number of verify21 is not here: it is computed on quire
letters sorted alphabetically, so no page order enters it (see RESULT.md).

Usage: python3 order_null.py [--n 200]
"""
import argparse, json, os, random, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'scripts'))
sys.path.insert(0, HERE)
from invariants import su              # noqa: E402
from build_order import split_blocks, ZL, greshko_folio_order   # noqa: E402

SEED = 20261224


def ranks(x):
    """average ranks for ties (the standard Spearman convention).

    Page shares are multiples of 1/170, so ties are everywhere (228 of 402 pages
    tie on chy). Ordinal tie-breaking moves chy by 0.05; average ranks do not.
    """
    idx = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and x[idx[j + 1]] == x[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            r[idx[k]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 2:
        return None
    ra, rb = ranks(a), ranks(b)
    n = len(ra)
    ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((ra[i] - ma) * (rb[i] - mb) for i in range(n))
    da = sum((v - ma) ** 2 for v in ra) ** 0.5
    db = sum((v - mb) ** 2 for v in rb) ** 0.5
    if da == 0 or db == 0:
        return None
    return num / (da * db)


def page_keys(seq, blocks):
    """new position key for every page tag: (folio rank, position inside folio)."""
    by_folio = defaultdict(list)
    for b in blocks:
        by_folio[b['folio']].append(b['tag'])
    rank_of = {f: i for i, f in enumerate(seq)}
    key = {}
    for f, tags in by_folio.items():
        for j, t in enumerate(tags):
            key[t] = (rank_of[f], j)
    return key


def s1_s3(pages, key):
    pos = sorted(pages, key=lambda p: key[p['tag']])
    for i, p in enumerate(pos):
        p['newpos'] = i
    out = {}
    for name, col in (('ey', 2), ('al', 3)):          # CATS = dy,ol,ey,al,ar
        vals = []
        for lang in ('A', 'B'):
            sub = [p for p in pos if p['L'] == lang]
            r = spearman([p['newpos'] for p in sub], [p['vec'][col] for p in sub])
            if r is not None:
                vals.append(r)
        out['S1_' + name] = sum(vals) / len(vals) if vals else None
        byq = defaultdict(list)
        for p in pos:
            if p['Q']:
                byq[p['Q']].append(p['vec'][col])
        rs = []
        for q in sorted(byq):
            v = byq[q]
            if len(v) < 6:
                continue
            r = spearman(list(range(len(v))), v)
            if r is not None:
                rs.append(r)
        out['S3_' + name] = sum(rs) / len(rs) if rs else None
    return out


def token_stream(header, blocks):
    """per-page list of two-unit ending keys of the words, in file order.

    verify19 reads the whole file, header comments included, so the header words
    come first here too; dropping them shifts every 170-word page boundary.
    """
    stream = {}
    head = re.findall(r'[a-z]+', '\n'.join(header).lower())
    stream['__header__'] = [(''.join(su(w)[-2:]) if len(su(w)) >= 2 else None) for w in head]
    for b in blocks:
        ws = re.findall(r'[a-z]+', '\n'.join(b['lines']).lower())
        keys = []
        for w in ws:
            u = su(w)
            keys.append(''.join(u[-2:]) if len(u) >= 2 else None)
        stream[b['tag']] = keys
    return stream


def s2(stream, order, per=170):
    words = list(stream['__header__'])
    for t in order:
        words.extend(stream[t])
    pages = [words[i:i + per] for i in range(0, len(words) - per + 1, per)]
    cnt = Counter()
    for p in pages:
        for k in p:
            if k:
                cnt[k] += 1
    tops = [k for k, _ in cnt.most_common(8)]
    series = {k: [] for k in tops}
    for p in pages:
        c = Counter(k for k in p if k)
        n = sum(c.values()) or 1
        for k in tops:
            series[k].append(c.get(k, 0) / n)
    rs = [spearman(list(range(len(pages))), series[k]) for k in tops]
    rs = [r for r in rs if r is not None]
    best = max(rs, key=abs)
    return {'max_abs_rho': abs(best), 'rho': best, 'pages': len(pages),
            'per_ending': {k: round(v, 4) for k, v in
                           ((k, spearman(list(range(len(pages))), series[k]) or 0.0) for k in tops)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=200)
    a = ap.parse_args()

    header, blocks = split_blocks(ZL)
    cur = json.load(open(os.path.join(HERE, 'results', 'current', 'verify14.json'), encoding='utf-8'))['pages']
    stream = token_stream(header, blocks)
    file_order = [b['tag'] for b in blocks]

    gresh, _, _ = greshko_folio_order()
    gresh_tags = []
    by_folio = defaultdict(list)
    for b in blocks:
        by_folio[b['folio']].append(b['tag'])
    for f in gresh:
        gresh_tags.extend(by_folio.get(f, []))

    out = {'n_permutations': a.n, 'seed': SEED, 'observed': {}}

    for name, seq in (('current', [b['folio'] for b in blocks]), ('greshko', gresh)):
        key = page_keys(seq, blocks)
        r = s1_s3([dict(p) for p in cur], key)
        r.update(s2(stream, [b['tag'] for b in blocks] if name == 'current' else gresh_tags))
        out['observed'][name] = r

    rng = random.Random(SEED)
    folios = sorted(by_folio)
    null = {'S1_ey': [], 'S1_al': [], 'S3_ey': [], 'S3_al': [], 'S2': []}
    for _ in range(a.n):
        seq = folios[:]
        rng.shuffle(seq)
        tags = []
        for f in seq:
            tags.extend(by_folio[f])
        key = page_keys(seq, blocks)
        r = s1_s3([dict(p) for p in cur], key)
        for k in ('S1_ey', 'S1_al', 'S3_ey', 'S3_al'):
            if r[k] is not None:
                null[k].append(r[k])
        null['S2'].append(s2(stream, tags)['max_abs_rho'])

    out['null'] = {k: {'mean': round(sum(v) / len(v), 4),
                       'p05': round(sorted(v)[int(0.05 * len(v))], 4),
                       'p50': round(sorted(v)[len(v) // 2], 4),
                       'p95': round(sorted(v)[int(0.95 * len(v))], 4),
                       'max': round(max(v), 4)} for k, v in null.items()}
    out['percentile_of'] = {}
    for k, obs_key in (('S1_ey', 'S1_ey'), ('S1_al', 'S1_al'), ('S3_ey', 'S3_ey'),
                       ('S3_al', 'S3_al'), ('S2', 'max_abs_rho')):
        out['percentile_of'][k] = {
            'current': round(sum(1 for v in null[k] if v >= out['observed']['current'][obs_key]) / len(null[k]), 4),
            'greshko': round(sum(1 for v in null[k] if v >= out['observed']['greshko'][obs_key]) / len(null[k]), 4),
        }
    json.dump(out, open(os.path.join(HERE, 'results', 'order_null.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(json.dumps({'observed': out['observed'], 'null': out['null'],
                      'percentile_of': out['percentile_of']}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
