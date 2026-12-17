#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Positional locking of symbol types: manuscript vs homophonic substitution.

STANDALONE: no imports from any other script of mine. Needs only Python 3 and two text files:
  <repo>/inputs/ZL3b-n.txt        (the ZL3b EVA transcription, v3b of 2025-05-13)
  <repo>/inputs/dante_clean_v1.txt (Dante, cleaned)
Run:
  python3 positional_final.py --repo /path/to/voynich-research
or point at the files directly:
  python3 positional_final.py --zl3b /path/ZL3b-n.txt --dante /path/dante_clean_v1.txt

Every number in positional-locking-results.md is printed here; the [S#] tags in the report are
the section tags printed below.

Statistic: for each symbol type count occurrences at word-initial / medial / final position; a type
is locked when max(position counts)/total >= threshold; report the share of locked types.

Tokenisation (identical rules both sides):
  Latin script: lowercase, Gutenberg boilerplate and tags stripped, split on non-letters, keep
                tokens of >= 2 letters.
  ZL3b:         text lines only, <...> [...] {...} removed, split on [.,;=], keep tokens of
                >= 2 units (ch, sh, cth, ckh, cph, cfh are single units).

Controls (Dante, 21 letters -> 31 symbols, each letter >= 1 symbol, at most 4, uniform choice):
  C1 prefix truncated to the manuscript's letter count
  C2 word-length approximated to the manuscript histogram (coverage printed in [S6])
  C3 C2 plaintext with letters permuted inside each word, then encoded
  C4 the manuscript with symbols permuted inside each word (its own rarity floor)
100 random assignments each.
"""
import argparse, os, random, re, sys
from collections import Counter, defaultdict

THRESH = [1.00, 0.95, 0.90, 0.80, 0.70, 0.60, 0.50]
RUNS = 100
PG_START = re.compile(r"\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", re.I | re.S)
PG_END = re.compile(r"\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", re.I | re.S)
FOLD = {"ä": "a", "ö": "o", "ü": "u", "ß": "ss", "æ": "ae", "œ": "oe", "é": "e", "è": "e",
        "ê": "e", "á": "a", "à": "a", "â": "a", "í": "i", "ì": "i", "î": "i", "ó": "o",
        "ò": "o", "ô": "o", "ú": "u", "ù": "u", "û": "u", "ç": "c", "ñ": "n"}
MULTI = ["cth", "ckh", "cph", "cfh", "ch", "sh"]


# ------------------------------------------------------------------ tokenisers
def alpha_words(txt):
    m = PG_START.search(txt)
    if m:
        txt = txt[m.end():]
    m = PG_END.search(txt)
    if m:
        txt = txt[:m.start()]
    txt = txt.lower()
    txt = re.sub(r"<[^>]+>", " ", txt)
    for a, b in FOLD.items():
        txt = txt.replace(a, b)
    return [w for w in re.split(r"[^a-z]+", txt) if len(w) >= 2]


def eva_units(s):
    out, i = [], 0
    while i < len(s):
        for m in MULTI:
            if s.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(s[i]); i += 1
    return out


def manuscript_words(path):
    words = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            body = line.split(">", 1)[1] if (line.startswith("<") and ">" in line) else line
            for pat in (r"<[^>]*>", r"\[[^\]]*\]", r"\{[^}]*\}"):
                body = re.sub(pat, "", body)
            for chunk in re.split(r"[.,;=]", body):
                chunk = re.sub(r"[^a-z]", "", chunk.replace("?", ""))
                if chunk:
                    w = eva_units(chunk)
                    if len(w) >= 2:
                        words.append(w)
    return words


# ------------------------------------------------------------------- statistic
def positions(words, exclude_single=False):
    pos = defaultdict(lambda: [0, 0, 0])
    for w in words:
        L = len(w)
        if exclude_single and L < 2:
            continue
        for i, s in enumerate(w):
            k = 0 if i == 0 else (2 if i == L - 1 else 1)
            pos[s][k] += 1
    return pos


def locked(pos, thr, min_count=1):
    types = [v for v in pos.values() if sum(v) >= min_count]
    if not types:
        return None, 0, 0
    n = sum(1 for v in types if max(v) / sum(v) >= thr)
    return n / len(types), n, len(types)


def row(tag, pos, min_count=1):
    cells = []
    for t in THRESH:
        s, n, k = locked(pos, t, min_count)
        cells.append(f"{t:.2f}:{s*100:5.1f}%({n}/{k})")
    print(f"  {tag:32s} " + "  ".join(cells))


# -------------------------------------------------------------------- controls
def homophonic_map(letters, n_symbols, rng, cap=4):
    syms = list(range(n_symbols))
    rng.shuffle(syms)
    m = {L: [syms[i]] for i, L in enumerate(letters)}
    order = list(letters)
    for s in syms[len(letters):]:
        rng.shuffle(order)
        for L in order:
            if len(m[L]) < cap:
                m[L].append(s)
                break
    return m


def encode(words, mapping, rng):
    return [[rng.choice(mapping[x]) for x in w] for w in words]


def shuffle_inside(words, rng):
    out = []
    for w in words:
        w2 = list(w)
        rng.shuffle(w2)
        out.append(w2)
    return out


def prefix_to(words, target):
    sub, n = [], 0
    for w in words:
        sub.append(w); n += len(w)
        if n >= target:
            break
    return sub, n


def length_matched(words, lengths, rng):
    bylen = defaultdict(list)
    for w in words:
        bylen[len(w)].append(w)
    need = Counter(lengths)
    out, unmatched = [], {}
    for L, k in sorted(need.items()):
        src = bylen.get(L)
        if not src:
            unmatched[L] = k
            continue
        for _ in range(k):
            out.append(src[rng.randrange(len(src))])
    return out, unmatched


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", help="repo root containing inputs/")
    ap.add_argument("--zl3b", default=None, help="path to ZL3b-n.txt (overrides --repo)")
    ap.add_argument("--dante", default=None, help="path to dante_clean_v1.txt (overrides --repo)")
    args = ap.parse_args()
    zl3b = args.zl3b or os.path.join(args.repo, "inputs", "ZL3b-n.txt")
    dante = args.dante or os.path.join(args.repo, "inputs", "dante_clean_v1.txt")
    for p in (zl3b, dante):
        if not os.path.exists(p):
            sys.exit(f"missing input file: {p}")

    rng = random.Random(2026)
    voy = manuscript_words(zl3b)
    voy_chars = [[c for s in w for c in s] for w in voy]
    n_letters = sum(len(w) for w in voy_chars)
    n_words = len(voy_chars)
    print("[S1] manuscript: %d words, %d letters, %d raw types, %d EVA units"
          % (n_words, n_letters, len(set(s for w in voy_chars for s in w)),
             len(set(s for w in voy for s in w))))

    print("\n[S2] MANUSCRIPT locked share (raw chars unless said otherwise)")
    row("all types", positions(voy_chars))
    row("types >=300 tokens", positions(voy_chars), 300)
    row("types >=1000 tokens", positions(voy_chars), 1000)
    row("types >=3000 tokens", positions(voy_chars), 3000)
    row("EVA units, all types", positions(voy))
    row("EVA units, >=1000 tokens", positions(voy), 1000)

    print("\n[S3] locked types at threshold 0.90 (raw chars): symbol, init, med, fin, total, max share")
    posv = positions(voy_chars)
    for sym, v in sorted(posv.items(), key=lambda kv: -sum(kv[1])):
        tot = sum(v)
        if max(v) / tot >= 0.90:
            print(f"  {sym!r:5s} init={v[0]:6d} med={v[1]:6d} fin={v[2]:6d} total={tot:6d} maxshare={max(v)/tot:.3f}")

    ita = alpha_words(open(dante, encoding="utf-8", errors="replace").read())
    print("\n[S4] single-letter check")
    print(f"  tokens of length 1: manuscript {sum(1 for w in voy_chars if len(w)==1)}, "
          f"Italian {sum(1 for w in ita if len(w)==1)}")
    row("manuscript, exclude_single=True", positions(voy_chars, exclude_single=True))

    letters = sorted({c for w in ita for c in w})
    print(f"\n[S5] Italian: {len(ita)} words, {sum(len(w) for w in ita)} letters, {len(letters)} letters")
    c1, n1 = prefix_to(ita, n_letters)
    c2, unmatched = length_matched(ita, [len(w) for w in voy_chars], random.Random(3))
    print(f"  C1: {len(c1)} words, {n1} letters")
    print(f"  C2: {len(c2)} words, {sum(len(w) for w in c2)} letters, "
          f"mean length {sum(len(w) for w in c2)/len(c2):.3f} vs manuscript {n_letters/n_words:.3f}")

    print("\n[S6] C2 length coverage")
    hv = Counter(len(w) for w in voy_chars)
    hc = Counter(len(w) for w in c2)
    missing_words = sum(unmatched.values())
    missing_letters = sum(L * k for L, k in unmatched.items())
    print(f"  lengths in the manuscript: {len(hv)}; lengths with no Italian source: {len(unmatched)}")
    for L, k in sorted(unmatched.items()):
        print(f"    length {L}: manuscript has {k} words ({L*k} letters), no Italian word of that length")
    print(f"  unmatched: {missing_words} words, {missing_letters} letters = "
          f"{100*missing_words/n_words:.2f}% of words, {100*missing_letters/n_letters:.2f}% of letters")
    print(f"  matched: {len(c2)} of {n_words} words = {100*len(c2)/n_words:.2f}%")
    print("  per-length counts (length: manuscript / C2):")
    print("   " + "  ".join(f"{L}:{hv[L]}/{hc.get(L,0)}" for L in sorted(hv)))

    for label, plain in (("C1 prefix", c1), ("C2 length-approximated", c2)):
        for mc in (1, 1000, 3000):
            runs = {t: [] for t in THRESH}
            for _ in range(RUNS):
                m = homophonic_map(letters, 31, rng)
                pos = positions(encode(plain, m, rng))
                for t in THRESH:
                    runs[t].append(locked(pos, t, mc)[0])
            print(f"\n[S7] CONTROL {label}, min_count={mc} ({RUNS} assignments)")
            for t in THRESH:
                v = sorted(runs[t])
                print(f"  thr {t:.2f}: min {v[0]*100:5.1f}%  median {v[len(v)//2]*100:5.1f}%  max {v[-1]*100:5.1f}%")

    print(f"\n[S8] CONTROL C3 floor: C2 plaintext, letters permuted inside each word ({RUNS} assignments)")
    runs = {t: [] for t in THRESH}
    for _ in range(RUNS):
        m = homophonic_map(letters, 31, rng)
        pos = positions(encode(shuffle_inside(c2, rng), m, rng))
        for t in THRESH:
            runs[t].append(locked(pos, t)[0])
    for t in THRESH:
        v = sorted(runs[t])
        print(f"  thr {t:.2f}: min {v[0]*100:5.1f}%  median {v[len(v)//2]*100:5.1f}%  max {v[-1]*100:5.1f}%")

    print(f"\n[S9] CONTROL C4 floor: manuscript, symbols permuted inside each word ({RUNS} assignments)")
    r2 = random.Random(7)
    runs = {t: [] for t in THRESH}
    for _ in range(RUNS):
        pos = positions(shuffle_inside(voy_chars, r2))
        for t in THRESH:
            runs[t].append(locked(pos, t)[0])
    for t in THRESH:
        v = sorted(runs[t])
        print(f"  thr {t:.2f}: min {v[0]*100:5.1f}%  median {v[len(v)//2]*100:5.1f}%  max {v[-1]*100:5.1f}%")


if __name__ == "__main__":
    main()
