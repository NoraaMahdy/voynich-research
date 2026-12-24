#!/usr/bin/env python3
"""AUTHOR: Instinct

Vertical position inside the paragraph, on ZL3b.

Question (task 2, branch b): are the units at the top of a paragraph different
from the units in its middle or at its end?

Unit definitions are the ones the repo already uses (verify14/verify21):
  * paragraph = a line tagged @P0 followed by its +P0 lines, inside one page;
    @P1/+P1/+P lines are outside this run, as in verify14/verify21;
  * word = the normalised token of verify14;
  * unit = su() of scripts/invariants.py.

Statistics (pooled over all eligible paragraphs):
  T1  TV distance between the line-initial unit distribution of the FIRST lines
      and of the MIDDLE lines.  <-- primary, governs the verdict
  T2  same, LAST vs MIDDLE (line-initial unit)
  T3  TV distance, line-FINAL unit, FIRST vs MIDDLE
  T4  same, line-FINAL unit, LAST vs MIDDLE
  G   share of lines whose first unit is a gallows glyph (p, t, k, f) in each
      class (descriptive, with the same null)

Control: within each paragraph the order of its own lines is shuffled. Content,
line count, page and paragraph membership are held fixed; only the vertical
position label is destroyed. 1000 shuffles, seed 20261224,
p = (1 + #{null >= observed}) / (N + 1).

Usage: python3 stafford_paragraph_position.py
"""
import json, os, random, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'scripts'))
from invariants import su                      # noqa: E402

ZL = os.path.join(REPO, 'inputs', 'ZL3b-n.txt')
SEED = 20261224
NPERM = 1000
GALLOWS = ('p', 't', 'k', 'f')
PAGE = re.compile(r'^<f(\d+)([rv])(\d*)>')
LINE = re.compile(r'^<([^>]+)>\s*(.*)$')
PARA = re.compile(r'(?:^|,)(@P0|\+P0)(?:$|,)')


def norm_tokens(body):
    b = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
    b = re.sub(r'\{[^}]*\}', '', b)
    b = re.sub(r'<[^>]*>', '', b)
    b = re.sub(r'@\d+;?', '', b)
    b = re.sub(r'\d+', '', b)
    b = re.sub(r'[.,\-]', ' ', b)
    b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", '', b)
    return ' '.join(b.split()).split()


def paragraphs():
    """list of paragraphs; each = list of lines, each line = list of words."""
    out, cur, page = [], None, None
    for raw in open(ZL, encoding='utf-8', errors='replace'):
        raw = raw.rstrip('\n')
        m = PAGE.match(raw)
        if m:
            page = m.group(0)[1:-1]
            cur = None
            continue
        m = LINE.match(raw)
        if not m:
            continue
        tag, body = m.group(1), m.group(2)
        pm = PARA.search(tag)
        if not pm:
            cur = None
            continue
        if pm.group(1) == '@P0':
            cur = {'page': page, 'lines': []}
            out.append(cur)
        if cur is None:
            continue
        cur['lines'].append(norm_tokens(body))
    return out


def tv(p, q, keys):
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def features(paras):
    """per eligible paragraph: list of (init, fin, gallows) per line."""
    keep = []
    for p in paras:
        ls = p['lines']
        if len(ls) < 3 or any(len(w) == 0 for w in ls):
            continue
        f = []
        for ws in ls:
            u0 = su(ws[0])
            u1 = su(ws[-1])
            f.append((u0[0], u1[-1], u0[0] in GALLOWS))
        keep.append(f)
    return keep


def stat(keep):
    first = [f[0] for f in keep]
    mid = [f[i] for f in keep for i in range(1, len(f) - 1)]
    last = [f[-1] for f in keep]
    out = {}
    for feat, idx in (('init', 0), ('fin', 1)):
        A = Counter(x[idx] for x in first)
        B = Counter(x[idx] for x in mid)
        C = Counter(x[idx] for x in last)
        keys = set(A) | set(B) | set(C)
        na, nb, nc = sum(A.values()), sum(B.values()), sum(C.values())
        pa = {k: A.get(k, 0) / na for k in keys}
        pb = {k: B.get(k, 0) / nb for k in keys}
        pc = {k: C.get(k, 0) / nc for k in keys}
        out['T_%s_first_mid' % feat] = tv(pa, pb, keys)
        out['T_%s_last_mid' % feat] = tv(pc, pb, keys)
        if feat == 'init':
            out['_top'] = {k: (round(pa[k] - pb[k], 4)) for k in keys}
    for name, cls in (('first', first), ('mid', mid), ('last', last)):
        n = len(cls)
        out['gallows_' + name] = sum(1 for x in cls if x[2]) / n if n else None
        out['n_' + name] = n
    return out


def main():
    paras = paragraphs()
    keep = features(paras)
    obs = stat(keep)

    rng = random.Random(SEED)
    keys = ['T_init_first_mid', 'T_init_last_mid', 'T_fin_first_mid', 'T_fin_last_mid']
    null = defaultdict(list)
    for _ in range(NPERM):
        shuffled = []
        for f in keep:
            g = f[:]
            rng.shuffle(g)
            shuffled.append(g)
        s = stat(shuffled)
        for k in keys:
            null[k].append(s[k])

    res = {
        'input': {'path': 'inputs/ZL3b-n.txt'},
        'design': {'unit': 'su() of scripts/invariants.py', 'paragraph': '@P0 + +P0 lines',
                   'min_lines': 3, 'permutations': NPERM, 'seed': SEED,
                   'primary': 'T_init_first_mid'},
        'counts': {'paragraphs_total': len(paras), 'paragraphs_eligible': len(keep),
                   'lines': sum(len(f) for f in keep)},
        'observed': {k: (round(v, 6) if isinstance(v, float) else v) for k, v in obs.items() if not k.startswith('_')},
        'top_init_shift_first_minus_mid': dict(sorted(obs['_top'].items(), key=lambda kv: -abs(kv[1]))[:10]),
        'null': {k: {'mean': round(sum(v) / len(v), 6),
                     'p95': round(sorted(v)[int(0.95 * len(v))], 6),
                     'max': round(max(v), 6)} for k, v in null.items()},
        'p': {k: round((1 + sum(1 for v in null[k] if v >= obs[k])) / (NPERM + 1), 4) for k in keys},
    }
    res['verdict'] = ('top of the paragraph differs from the middle' if res['p']['T_init_first_mid'] <= 0.01
                      else 'no measured difference at the top of the paragraph')
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'results', 'stafford-paragraph-position.json'), 'w',
                        encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
