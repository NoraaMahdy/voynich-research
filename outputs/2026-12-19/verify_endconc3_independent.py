#!/usr/bin/env python3
# AUTHOR: Instinct
# -*- coding: utf-8 -*-
"""Independent verification of outputs/2026-12-19/endconc3.py (2026-12-19).

This file does NOT import endconc3.py, endconc2.py or endconc.py and shares no code
with them. It re-reads the raw inputs itself:

  inputs/ZL3b-n.txt          with its own IVTFF reader (page headers for the Currier
                             label, <locus,type> rows, @P0/+P0, >= 4 words per line,
                             its own markup stripper) and its own compound-unit
                             splitter, written from the definition (cth ckh cph cfh
                             ch sh, longest match first).
  inputs/section-map-pages.csv  read directly, one section per page.

It recomputes the three gates, the Currier buckets and the section table, then
compares every number against the saved endconc3.json, and cross-checks the section
word counts against outputs/2026-12-19/tests.json (the other 2026-12-19 path, which
also used the page-level map).

Writes EXTERNAL_VERIFICATION_endconc3. Exit code 0 only if every check passes.
"""
import hashlib, json, re, collections
from pathlib import Path

REPO = Path('/tmp/repo')
OUT = REPO / 'outputs/2026-12-19'
RESULT = OUT / 'endconc3.json'                      # committed copy; what a fresh clone can check
if not RESULT.exists():
    RESULT = Path('/tmp/voy/endconc3.json')         # fallback to the run location used by endconc3.py
TESTS = OUT / 'tests.json'

COMPOUND = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
UNIT_RE = re.compile('|'.join(COMPOUND) + '|[a-z]')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def strip_markup(s):
    """Remove <...> spans, '%', and [x:y] / {x:y} -> x. Independent of endconc3.clean()."""
    kept, depth = [], 0
    for ch in s:
        if ch == '<':
            depth += 1
        elif ch == '>':
            depth = max(0, depth - 1)
        elif depth == 0:
            kept.append(ch)
    s = ''.join(kept).replace('%', '')

    def expand(text, opener, closer):
        """[x:y] -> x, done in one left-to-right pass; unmatched openers are dropped."""
        out, i = [], 0
        while i < len(text):
            if text[i] == opener:
                j = text.find(closer, i)
                if j == -1:
                    i += 1
                    continue
                out.append(text[i + 1:j].split(':')[0])
                i = j + 1
            else:
                out.append(text[i])
                i += 1
        return ''.join(out)

    # same order as the reference cleaner: square brackets first, then braces
    return expand(expand(s, '[', ']'), '{', '}')


def read_zl(path):
    """Own IVTFF reader: returns (lines, currier_of_page)."""
    currier = {}
    lines = []
    for raw in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if not raw or raw.lstrip().startswith('#'):
            continue
        if not raw.startswith('<'):
            continue
        close = raw.find('>')
        if close == -1:
            continue
        inside, rest = raw[1:close], raw[close + 1:].lstrip()   # same leading-space trim as the reference regex
        if rest.lstrip().startswith('<!'):          # page header row: <f1r> <! $Q=A ... $L=A ...>
            m = re.search(r'\$L=([A-Z])', rest)
            if m:
                currier[inside.split('.')[0]] = m.group(1)
            continue
        if ',' not in inside:                        # any other non-locus tag
            continue
        locus, typ = inside.split(',', 1)
        typ = typ.strip()
        if typ not in ('@P0', '+P0'):
            continue
        text = strip_markup(rest)
        words = [w for w in re.split(r'[.,;]', text) if w and re.fullmatch(r'[a-z]+', w)]
        if len(words) < 4:
            continue
        lines.append((locus.split('.')[0], words))
    return lines, currier


def units(w):
    return UNIT_RE.findall(w)


def main():
    lines, currier_of_page = read_zl(REPO / 'inputs/ZL3b-n.txt')
    words = [w for _, ws in lines for w in ws]
    n_lines, n_words = len(lines), len(words)

    y_end = sum(1 for w in words if w.endswith('y'))
    pct = 100.0 * y_end / n_words

    cur = collections.defaultdict(lambda: dict(rows=0, pages=set(), tokens=0))
    for page, ws in lines:
        b = cur[currier_of_page.get(page, '?')]
        b['rows'] += 1
        b['pages'].add(page)
        b['tokens'] += len(ws)

    page_sec = {}
    with (REPO / 'inputs/section-map-pages.csv').open(newline='', encoding='utf-8') as f:
        import csv
        for row in csv.DictReader(f):
            page_sec[row['page']] = row['section']
    missing = sorted({p for p, _ in lines} - set(page_sec))
    sec = collections.defaultdict(lambda: dict(pages=set(), tokens=0))
    for page, ws in lines:
        s = sec[page_sec.get(page, 'unmapped')]
        s['pages'].add(page)
        s['tokens'] += len(ws)

    d = json.loads(RESULT.read_text(encoding='utf-8'))
    t = json.loads(TESTS.read_text(encoding='utf-8'))

    L, fails = [], []

    def check(name, got, want):
        ok = got == want
        if not ok:
            fails.append(name)
        L.append('%-46s got=%-8s expected=%-8s -> %s' % (name, got, want, 'PASS' if ok else 'FAIL'))
        return ok

    L.append('INDEPENDENT VERIFICATION of endconc3.py (own parser, no import of the script)')
    L.append('')
    L.append('INPUTS')
    L.append('  inputs/ZL3b-n.txt SHA-256              : ' + sha(REPO / 'inputs/ZL3b-n.txt'))
    L.append('  inputs/section-map-pages.csv SHA-256   : ' + sha(REPO / 'inputs/section-map-pages.csv'))
    L.append('  inputs/section-map.csv SHA-256         : ' + sha(REPO / 'inputs/section-map.csv'))
    L.append('  endconc3.py SHA-256                    : ' + sha(OUT / 'endconc3.py'))
    L.append('  endconc3.json SHA-256                  : ' + sha(RESULT))
    L.append('  tests.json SHA-256                     : ' + sha(TESTS))
    L.append('')
    L.append('GATES (recomputed from the raw IVTFF)')
    check('GATE_1 lines', n_lines, 3686)
    check('GATE_2 words', n_words, 32220)
    check('GATE_3 y at word end (count)', y_end, 13105)
    check('GATE_3 y at word end (percent, 2dp)', round(pct, 2), 40.67)
    L.append('  y_final raw = %d/%d = %.6f%%' % (y_end, n_words, pct))
    check('endconc3.json preflight.lines', d['preflight']['lines'], n_lines)
    check('endconc3.json preflight.words', d['preflight']['words'], n_words)
    L.append('')

    L.append('CURRIER (recomputed vs endconc3.json)')
    for label in sorted(set(cur) | set(d['currier'])):
        got = cur.get(label, dict(rows=0, pages=set(), tokens=0))
        want = d['currier'].get(label, {})
        check('  %-4s tokens' % label, got['tokens'], want.get('tokens'))
        check('  %-4s pages' % label, len(got['pages']), want.get('pages'))
        check('  %-4s rows' % label, got['rows'], want.get('rows'))
    check('  currier token sum', sum(v['tokens'] for v in cur.values()), 32220)
    L.append('  A 10120/113 pages, B 21804/81 pages, ? 296/8 pages expected')
    check('  A tokens', cur['A']['tokens'], 10120)
    check('  A pages', len(cur['A']['pages']), 113)
    check('  B tokens', cur['B']['tokens'], 21804)
    check('  B pages', len(cur['B']['pages']), 81)
    check('  ? tokens', cur['?']['tokens'], 296)
    check('  ? pages', len(cur['?']['pages']), 8)
    L.append('')

    L.append('SECTIONS (page-level map, recomputed vs endconc3.json)')
    L.append('  eligible pages not in section-map-pages.csv: %s' % (missing if missing else 'none'))
    for s in sorted(set(sec) | set(d['sections']), key=lambda k: -sec.get(k, {}).get('tokens', -1)):
        got = sec.get(s, dict(pages=set(), tokens=0))
        want = d['sections'].get(s, {})
        check('  %-16s tokens' % s, got['tokens'], want.get('tokens'))
        L.append('  %-16s pages(eligible)=%d pages(map)=%d top3=%s'
                 % (s, len(got['pages']), want.get('pages_in_map'), want.get('top3')))
    check('  section token sum', sum(v['tokens'] for v in sec.values()), 32220)
    check('  endconc3.json sections_total_tokens', d['sections_total_tokens'], 32220)
    check('  number of sections in table', len(d['sections']), 9)
    L.append('')

    L.append('CROSS-CHECK against tests.json (test_4_y_by_section.section_rows)')
    trows = {r['section']: r['word_count'] for r in t['test_4_y_by_section']['section_rows']}
    for s in sorted(trows):
        check('  %-16s word_count' % s, sec.get(s, {}).get('tokens', 0), trows[s])
    L.append('')

    L.append('RESULT: ' + ('ALL CHECKS PASS' if not fails else 'FAILURES: ' + ', '.join(fails)))
    text = '\n'.join(L) + '\n'
    (OUT / 'EXTERNAL_VERIFICATION_endconc3').write_text(text, encoding='utf-8')
    print(text)
    return 0 if not fails else 1


if __name__ == '__main__':
    raise SystemExit(main())
