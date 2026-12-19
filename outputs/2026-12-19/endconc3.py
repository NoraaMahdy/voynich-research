#!/usr/bin/env python3
# AUTHOR: Instinct
# -*- coding: utf-8 -*-
# endconc3.py - endconc2.py with one consistent section table (2026-12-19).
#
# Why this file exists: the 2026-12-19 folder held two different section tables.
#   outputs/2026-12-19/tests.json          recipes 11478 / herbal 10197 / biological 5805  (sums to 32220)
#   outputs/2026-12-19/endconc2.json       recipes 10935 / herbal  9926 / biological 5416  (sums to 31886)
# endconc3.py keeps one table, built from the page-level map, and it sums to the word gate.
#
# WHICH MAP IS THE AUTHORITATIVE ONE FOR SECTION BUCKETS
# Both maps are locked inputs (decisions/v24-with-corrections.md, [تصحيح ٤]; inputs/MANIFEST_v22_inputs.md §3):
#   inputs/section-map.csv        102 rows, one per folio. A folio whose pages fall in different
#                                 sections gets a COMPOSITE label ("herbal+text-only", ...). That label
#                                 is not a section: it merges the words of two or more sections into one
#                                 bucket that exists in no other table.
#   inputs/section-map-pages.csv  227 rows, one per page/panel, single section per page. MANIFEST §3:
#                                 "Use this file when a folio's pages fall in different sections."
# So the page-level map is the one that can carry a per-section word count, and it is the map
# tests.json already used. The folio-level map stays a locked input and its hash is recorded in the
# output; it is not used for bucketing. (No "one section per folio" rule is applied anywhere.)
#
# WHAT CHANGED AGAINST endconc2.py (three differences only)
#   DIFF 1 - Currier labels: same header-row fix as endconc2.py (endconc2.py lines 63-68), kept.
#   DIFF 2 - section key: endconc2.py keyed the section map by folio (section-map.csv). Here the key
#            is the page itself, from section-map-pages.csv, so a mixed folio's pages land in their
#            own sections instead of a composite bucket.
#   DIFF 3 - the size floor `if len(ww) < 300: continue` is REMOVED. Reason: it was a display filter
#            inside a count table. It silently deleted three buckets (astronomical+cosmological 221,
#            herbal+cosmological 77, cosmological 36 words), which is why endconc2.json's section
#            table summed to 31886 instead of the 32220 word gate. A section table must account for
#            every eligible word; a small-section threshold belongs to a test, not to the census.
#            Sections that end up with zero eligible words (zodiac, unclassified) are kept in the
#            table with tokens=0 rather than dropped, so the table always has all 9 sections.
# clean(), units_of(), parse_zl()'s word filter (>=4 words per line) and every measurement are
# identical to endconc2.py / endconc.py. endconc.py and endconc2.py are not touched.
"""End concentration: the manuscript's word-final symbols against six languages.

Every number printed here is reproducible from the two inputs named below.
Manuscript : inputs/ZL3b-n.txt (IVTFF 2.0, ZL transliteration, version 3b of 13/05/2025)
             paragraph text only (locus types @P0 and +P0), lines with >= 4 words
Languages  : plain-text corpora shipped in the same repository (inputs/ and corpora/)
Sections   : inputs/section-map-pages.csv (page-level map; see header note)
"""
import re, csv, json, collections, hashlib, unicodedata
from pathlib import Path

REPO = Path('/tmp/repo')
COMPOUNDS = ('cth', 'ckh', 'cph', 'cfh', 'ch', 'sh')


def units_of(w):
    out, i = [], 0
    while i < len(w):
        for c in COMPOUNDS:
            if w.startswith(c, i):
                out.append(c); i += len(c); break
        else:
            out.append(w[i]); i += 1
    return out


def clean(raw):
    s = re.sub(r'<[^>]*>', '', raw)
    s = s.replace('%', '')
    s = re.sub(r'\[([^\]]*)\]', lambda m: m.group(1).split(':')[0], s)
    s = re.sub(r'\{([^}]*)\}', lambda m: m.group(1).split(':')[0], s)
    return s


def parse_zl(path):
    rows, cur_lang, lang_of_page = [], None, {}
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('#'):
            continue
        h = re.match(r'<([^,>]+)>\s*<!(.*)$', line)          # page header row: "<f1r>  <! $Q=A ... $L=A ...>"
        if h:
            lm = re.search(r'\$L=([A-Z])', h.group(2))
            if lm:
                lang_of_page[h.group(1).split('.')[0]] = lm.group(1)
            continue
        m = re.match(r'<([^,>]+),([^>]+)>\s*(.*)', line)
        if not m:
            continue
        locus, typ, raw = m.group(1), m.group(2).strip(), m.group(3)
        page = locus.split('.')[0]
        lm = re.search(r'\$L=([A-Z])', raw)
        if lm:
            lang_of_page[page] = lm.group(1)
        if typ not in ('@P0', '+P0'):
            continue
        txt = clean(raw)
        words = [w for w in re.split(r'[.,;]', txt) if w and re.fullmatch(r'[a-z]+', w)]
        if len(words) < 4:
            continue
        rows.append(dict(locus=locus, page=page, words=words))
    return rows, lang_of_page


def concentration(counter, ks=(1, 5, 10)):
    tot = sum(counter.values())
    out = {}
    cum = 0
    items = counter.most_common()
    for i, (sym, c) in enumerate(items, 1):
        cum += c
        if i in ks:
            out['top%d' % i] = round(100.0 * cum / tot, 2)
    return out, tot, items


def dist_block(words_units, label):
    last = collections.Counter(u[-1] for u in words_units if u)
    first = collections.Counter(u[0] for u in words_units if u)
    mid = collections.Counter(u[len(u) // 2] for u in words_units if u)
    lc, ltot, litems = concentration(last)
    fc, ftot, fitems = concentration(first)
    mc, mtot, mitems = concentration(mid)
    return dict(label=label, tokens=ltot,
                last=dict(conc=lc, items=[(s, c, round(100.0 * c / ltot, 2)) for s, c in litems]),
                first=dict(conc=fc, items=[(s, c, round(100.0 * c / ftot, 2)) for s, c in fitems[:12]]),
                mid=dict(conc=mc, items=[(s, c, round(100.0 * c / mtot, 2)) for s, c in mitems[:12]]))


def endings(words_units, n):
    c = collections.Counter(tuple(u[-n:]) for u in words_units if len(u) >= n)
    tot = len([u for u in words_units if len(u) >= n])
    return [((''.join(k)), v, round(100.0 * v / tot, 2)) for k, v in c.most_common(10)], tot


GUT_START = re.compile(r'\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*', re.I | re.S)
GUT_END = re.compile(r'\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*', re.I | re.S)


def load_words(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace')
    a = GUT_START.search(txt); b = GUT_END.search(txt)
    if a and b:
        txt = txt[a.end():b.start()]
    txt = unicodedata.normalize('NFD', txt.lower())
    txt = ''.join(ch for ch in txt if not unicodedata.combining(ch))
    txt = txt.replace('’', "'").replace('ʼ', "'")
    return re.findall(r"[a-z]+", txt)


def lang_block(path, label):
    words = load_words(path)
    last = collections.Counter(w[-1] for w in words)
    conc, tot, items = concentration(last)
    return dict(label=label, tokens=tot,
                conc=conc,
                items=[(s, c, round(100.0 * c / tot, 2)) for s, c in items[:12]])


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    rows, lang_of_page = parse_zl(REPO / 'inputs/ZL3b-n.txt')
    words = [w for r in rows for w in r['words']]
    wu = [units_of(w) for w in words]
    print('PREFLIGHT lines=%d words=%d units=%d alphabet=%d' % (
        len(rows), len(words), sum(len(u) for u in wu),
        len(set(u for x in wu for u in x))))

    out = {}
    out['preflight'] = dict(lines=len(rows), words=len(words),
                            units=sum(len(u) for u in wu),
                            alphabet=len(set(u for x in wu for u in x)))
    out['sources'] = dict(
        manuscript='inputs/ZL3b-n.txt',
        manuscript_sha256=sha(REPO / 'inputs/ZL3b-n.txt'),
        section_map_pages='inputs/section-map-pages.csv',
        section_map_pages_sha256=sha(REPO / 'inputs/section-map-pages.csv'),
        section_map_folio='inputs/section-map.csv',
        section_map_folio_sha256=sha(REPO / 'inputs/section-map.csv'),
        section_map_used='inputs/section-map-pages.csv (page-level; single section per page)',
        section_map_folio_not_used=('folio-level composite labels such as herbal+text-only are not '
                                    'sections; bucketing by folio splits section word counts across '
                                    'composite buckets. Recorded here, not used for bucketing.'),
    )

    # --- manuscript, unit level
    ms = dist_block(wu, 'manuscript (EVA units)')
    out['manuscript'] = ms

    # character level (letters only), to compare with the 02:06 check
    chars = [list(w) for w in words]
    out['manuscript_chars'] = dist_block(chars, 'manuscript (single letters)')

    for n in (1, 2, 3):
        e, tot = endings(wu, n)
        out['endings_len%d' % n] = dict(tokens_eligible=tot, top10=e)

    # --- by section (DIFF 2 + DIFF 3: page-level map, no size floor)
    page_sec = {}
    with (REPO / 'inputs/section-map-pages.csv').open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            page_sec[row['page']] = row['section']
    bysec = collections.defaultdict(list)
    for r in rows:
        bysec[page_sec.get(r['page'], 'unmapped')].append(r)
    # every section the map knows about is present in the table, even with zero eligible words
    for s in set(page_sec.values()):
        bysec.setdefault(s, [])
    pages_in_map = collections.Counter(page_sec.values())
    secs = {}
    for s, rs in sorted(bysec.items(), key=lambda kv: -sum(len(x['words']) for x in kv[1])):
        ww = [units_of(w) for r in rs for w in r['words']]
        last = collections.Counter(u[-1] for u in ww if u)
        conc, tot, items = concentration(last)
        secs[s] = dict(pages=len(set(r['page'] for r in rs)),
                       pages_in_map=pages_in_map.get(s, 0), tokens=tot, conc=conc,
                       top3=[(a, round(100.0 * b / tot, 2)) for a, b in items[:3]])
    out['sections'] = secs
    out['sections_total_tokens'] = sum(v['tokens'] for v in secs.values())
    if out['sections_total_tokens'] != len(words):
        raise SystemExit('section table does not account for every eligible word: %d vs %d'
                         % (out['sections_total_tokens'], len(words)))

    # --- by Currier language (DIFF 1: header-row labels, as in endconc2.py)
    bylang = collections.defaultdict(list)
    for r in rows:
        bylang[lang_of_page.get(r['page'], '?')].append(r)
    langs = {}
    for L, rs in sorted(bylang.items()):
        ww = [units_of(w) for r in rs for w in r['words']]
        last = collections.Counter(u[-1] for u in ww if u)
        conc, tot, items = concentration(last)
        langs[L] = dict(tokens=tot, pages=len(set(r['page'] for r in rs)),
                        rows=len(rs), conc=conc,
                        top3=[(a, round(100.0 * b / tot, 2)) for a, b in items[:3]])
    out['currier'] = langs

    # --- six languages + appendix
    six = [
        ('inputs/dante_petrocchi_clean_D.txt', 'Italian - Dante (Petrocchi)'),
        ('inputs/manzoni_1840_clean_D.txt', 'Italian - Manzoni 1840'),
        ('corpora/lat_vulgate_16439.txt', 'Latin - Vulgate'),
        ('corpora/de_faust.txt', 'German - Faust'),
        ('corpora/es_quijote.txt', 'Spanish - Quijote'),
        ('corpora/fr_candide.txt', 'French - Candide'),
    ]
    more = [
        ('corpora/cs_1.txt', 'Czech'), ('corpora/cy_1.txt', 'Welsh'),
        ('corpora/fi_kalevala.txt', 'Finnish'), ('corpora/hu_1.txt', 'Hungarian'),
        ('corpora/nl_1.txt', 'Dutch'), ('corpora/pt_1.txt', 'Portuguese'),
    ]
    out['languages'] = {}
    for p, lab in six + more:
        fp = REPO / p
        if not fp.exists():
            out['languages'][lab] = dict(error='missing file: ' + p)
            continue
        out['languages'][lab] = lang_block(fp, lab)
        out['languages'][lab]['file'] = p

    Path('/tmp/voy').mkdir(parents=True, exist_ok=True)
    (Path('/tmp/voy') / 'endconc3.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1)[:12000])


if __name__ == '__main__':
    main()
