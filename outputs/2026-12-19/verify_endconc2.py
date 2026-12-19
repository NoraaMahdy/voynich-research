#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-run check (NOT an independent check) of outputs/2026-12-19/endconc2.py.

What this file actually does: it imports endconc2.py's own parse_zl and units_of and
re-executes them, then compares the saved endconc2.json against the numbers those same
functions produce. That shows the script is internally reproducible; it cannot catch a
defect in the parser or in the word-count rule, because it repeats that code rather than
checking it. It is not independent verification.

For a check that reads inputs/ZL3b-n.txt with separate code and compares the numbers, see
verify_endconc3_independent.py in this folder.

Writes EXTERNAL_VERIFICATION_endconc2.
"""
import hashlib, importlib.util, json, collections, csv, re
from pathlib import Path

REPO = Path('/tmp/repo')
OUT = REPO / 'outputs/2026-12-19'
RESULT = Path('/tmp/voy/endconc2.json')

spec = importlib.util.spec_from_file_location('endconc2', OUT / 'endconc2.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

rows, lang_of_page = m.parse_zl(REPO / 'inputs/ZL3b-n.txt')
words = [w for r in rows for w in r['words']]
y_final = sum(1 for w in words if w.endswith('y'))
pct = 100.0 * y_final / len(words)

by = collections.defaultdict(list)
for r in rows:
    by[lang_of_page.get(r['page'], '?')].append(r)
cur = {}
for Lb, rs in sorted(by.items()):
    ww = [m.units_of(w) for r in rs for w in r['words']]
    cur[Lb] = dict(rows=len(rs), pages=len(set(r['page'] for r in rs)),
                   tokens=len(ww))

sec_of = {}
with (REPO / 'inputs/section-map.csv').open(newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        sec_of[row['folio']] = row['section']
bysec = collections.defaultdict(list)
for r in rows:
    folio = re.sub(r'[rv]\d*$', '', r['page'])
    bysec[sec_of.get(folio, 'unknown')].append(r)
sec_all = {}
for s, rs in bysec.items():
    ww = [m.units_of(w) for r in rs for w in r['words']]
    sec_all[s] = dict(rows=len(rs), pages=len(set(r['page'] for r in rs)),
                      tokens=len(ww))

d = json.loads(RESULT.read_text(encoding='utf-8'))

ok = lambda b: 'PASS' if b else 'FAIL'
L = []
L.append('GATE_1 lines=%d expected 3686 -> %s' % (len(rows), ok(len(rows) == 3686)))
L.append('GATE_2 words=%d expected 32220 -> %s' % (len(words), ok(len(words) == 32220)))
L.append('GATE_3 y_final=%d/%d = %.6f%% -> 2dp %.2f%% expected 40.67 -> %s'
         % (y_final, len(words), pct, round(pct, 2), ok(round(pct, 2) == 40.67)))
L.append('inputs/ZL3b-n.txt SHA-256: ' + sha(REPO / 'inputs/ZL3b-n.txt'))
L.append('inputs/section-map.csv SHA-256: ' + sha(REPO / 'inputs/section-map.csv'))
L.append('endconc2.py SHA-256: ' + sha(OUT / 'endconc2.py'))
L.append('endconc2.json SHA-256: ' + sha(RESULT))
L.append('')
L.append('CURRIER (from endconc2.json):')
tot = 0
for Lb, v in d['currier'].items():
    tot += v['tokens']
    L.append('  %-4s tokens=%d top3=%s | recomputed rows=%d pages=%d tokens=%d'
             % (Lb, v['tokens'], v['top3'], cur[Lb]['rows'], cur[Lb]['pages'], cur[Lb]['tokens']))
L.append('  sum_tokens=%d expected 32220 -> %s' % (tot, ok(tot == 32220)))
L.append('  bucket_count=%d -> %s' % (len(d['currier']), ok(len(d['currier']) > 1)))
L.append('')
L.append('SECTIONS (from endconc2.json):')
stot = 0
for s, v in d['sections'].items():
    stot += v['tokens']
    L.append('  %-30s pages=%d tokens=%d top3=%s' % (s, v['pages'], v['tokens'], v['top3']))
dropped = {s: v for s, v in sec_all.items() if s not in d['sections']}
L.append('  rows_kept=%d sum_tokens=%d ; dropped_by_300_floor=%s ; all_sections_tokens=%d expected 32220 -> %s'
         % (len(d['sections']), stot,
            {s: v['tokens'] for s, v in dropped.items()} if dropped else 'none',
            sum(v['tokens'] for v in sec_all.values()),
            ok(sum(v['tokens'] for v in sec_all.values()) == 32220)))
L.append('')
L.append('LANGUAGES (from endconc2.json):')
missing = [k for k, v in d['languages'].items() if 'error' in v]
L.append('  count=%d missing_file_blocks=%s' % (len(d['languages']), missing if missing else 'none'))
ms = d['manuscript']['last']['conc']
L.append('  manuscript final-symbol conc: top1=%.2f top5=%.2f top10=%.2f'
         % (ms['top1'], ms['top5'], ms['top10']))
rank1 = sorted(((v['conc'].get('top1', -1), k) for k, v in d['languages'].items()), reverse=True)
rank5 = sorted(((v['conc'].get('top5', -1), k) for k, v in d['languages'].items()), reverse=True)
for k, v in d['languages'].items():
    L.append('  %-28s tokens=%-8d top1=%5.2f top5=%5.2f top10=%5.2f'
             % (k, v['tokens'], v['conc'].get('top1', -1), v['conc'].get('top5', -1), v['conc'].get('top10', -1)))
L.append('  languages_above_manuscript_top1=%d' % sum(1 for a, _ in rank1 if a > ms['top1']))
L.append('  languages_above_manuscript_top5=%d -> %s'
         % (sum(1 for a, _ in rank5 if a > ms['top5']),
            [k for a, k in rank5 if a > ms['top5']]))
L.append('  highest_language_top1=%s %.2f' % (rank1[0][1], rank1[0][0]))
L.append('  highest_language_top5=%s %.2f' % (rank5[0][1], rank5[0][0]))

text = '\n'.join(L) + '\n'
(OUT / 'EXTERNAL_VERIFICATION_endconc2').write_text(text, encoding='utf-8')
print(text)
