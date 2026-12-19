#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End concentration: the manuscript's word-final symbols against six languages.

Every number printed here is reproducible from the two inputs named below.
Manuscript : inputs/ZL3b-n.txt (IVTFF 2.0, ZL transliteration, version 3b of 13/05/2025)
             paragraph text only (locus types @P0 and +P0), lines with >= 4 words
Languages  : plain-text corpora shipped in the same repository (inputs/ and corpora/)
"""
import re, csv, json, collections, unicodedata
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

    # --- manuscript, unit level
    ms = dist_block(wu, 'manuscript (EVA units)')
    out['manuscript'] = ms

    # character level (letters only), to compare with the 02:06 check
    chars = [list(w) for w in words]
    out['manuscript_chars'] = dist_block(chars, 'manuscript (single letters)')

    for n in (1, 2, 3):
        e, tot = endings(wu, n)
        out['endings_len%d' % n] = dict(tokens_eligible=tot, top10=e)

    # --- by section
    sec_of = {}
    with (REPO / 'inputs/section-map.csv').open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            sec_of[row['folio']] = row['section']
    bysec = collections.defaultdict(list)
    for r in rows:
        folio = re.sub(r'[rv]\d*$', '', r['page']) if False else r['page'].rstrip('rv0123456789')
        bysec[sec_of.get(folio, 'unknown')].append(r)
    secs = {}
    for s, rs in sorted(bysec.items(), key=lambda kv: -sum(len(x['words']) for x in kv[1])):
        ww = [units_of(w) for r in rs for w in r['words']]
        if len(ww) < 300:
            continue
        last = collections.Counter(u[-1] for u in ww if u)
        conc, tot, items = concentration(last)
        secs[s] = dict(pages=len(set(r['page'] for r in rs)), tokens=tot, conc=conc,
                       top3=[(a, round(100.0 * b / tot, 2)) for a, b in items[:3]])
    out['sections'] = secs

    # --- by Currier language
    bylang = collections.defaultdict(list)
    for r in rows:
        bylang[lang_of_page.get(r['page'], '?')].append(r)
    langs = {}
    for L, rs in sorted(bylang.items()):
        ww = [units_of(w) for r in rs for w in r['words']]
        last = collections.Counter(u[-1] for u in ww if u)
        conc, tot, items = concentration(last)
        langs[L] = dict(tokens=tot, conc=conc,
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

    (Path('/tmp/voy') / 'endconc.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1)[:12000])


if __name__ == '__main__':
    main()
