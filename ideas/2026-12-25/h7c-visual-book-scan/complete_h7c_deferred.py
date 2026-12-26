#!/usr/bin/env python3
# stdlib only (DISPATCH §4). Rewrites the 21 deferred rows of counts-visual-h7c.csv
# under PROTOCOL-h7c.md §11 decision 4 (dual columns, ruling left open) and fixes
# the recorded data defects. Idempotent.
import csv, hashlib, re, json, os, sys

# paths are resolved from this file, so the documented re-run command works from any clone
BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, os.pardir, os.pardir, os.pardir))
CSV = os.path.join(BASE, 'counts-visual-h7c.csv')
MAP = os.path.join(ROOT, 'inputs', 'section-map-pages.csv')
DATE = '2026-12-26'
FIELDS = ['page','canvas_label','iiif_id','count','red_count','coordinates','date','status','note',
          'held_by_drawing','count_with_held','count_without_held','canvas_id','rows_in_canvas','row_kind']

# keys carry the folio prefix exactly as it appears in the `page` column (page[:4])
CANVAS = {'f68r':'1006196','f68v':'1006197','f69v':'1006199','f70r':'1006199','f70v':'1006200',
          'f71r':'1006202','f71v':'1006203','f72r':'1006203','f72v':'1006205','f73r':'1006206',
          'f73v':'1006207'}
# 72v is imaged over two canvases (§11-ج); f72v3 sits on 1006204, f72v1/f72v2 on 1006205
CANVAS_OVERRIDE = {'f72v3':'1006204','f72v1':'1006205','f72v2':'1006205',
                   'f70v1':'1006201','f70v2':'1006200'}   # 70v and 72v are each imaged over two canvases (§11-ج)
# f72r shares canvas 1006203 with 71v (§11-ج)
LABEL_OVERRIDE = {'f72r2':'71v and 72r','f72r3':'71v and 72r'}
PLATES = {'1006196':1,'1006197':1,'1006199':2,'1006200':1,'1006201':1,'1006202':1,'1006203':2,
          '1006204':1,'1006205':1,'1006206':1,'1006207':1}
HELD_NOTE = ('النجوم في الرسم: البروتوكول ما بيطلبش عدّ نجوم الرسم، والعدد التقريبي زي ما هو '
             'مسجل في الملاحظة الأصلية (٢٠+ / ٤٠+ / ~١٦) — مش متعدّ بدقة ومش داخل أي إجمالي.')
EV = ('عدّ ٢٠٢٦-١٢-٢٦: الورقة كاملة على ٠٫٥٥ + شرايط ١:١ على الأربع حواف من make_strips.py — '
      'صفر علامة منفصلة عن الرسم؛ النجوم كلها جزء من الرسوم. الحكم على النجوم المحمولة مفتوح (§11-قرار ٤).')

def sh(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()

rows = list(csv.DictReader(open(CSV, newline='', encoding='utf-8')))
before = sh(CSV)
# idempotent: on a re-run the same 21 rows already carry the completed status
deferred = [r for r in rows if ('مؤجل' in (r.get('status') or '')
                               or 'صفر علامة منفصلة' in (r.get('status') or ''))]
assert len(deferred) == 21, len(deferred)

# canonical order = order of appearance
for i, r in enumerate(deferred, 1):
    page = r['page']
    lab = LABEL_OVERRIDE.get(page, r['canvas_label'])
    cid = CANVAS_OVERRIDE.get(page) or CANVAS.get(page[:4])
    assert cid, 'no canvas in the map for %r — add it to CANVAS, do not fall back' % page
    # guard against silent drift: the recorded iiif_id must agree with the resolved canvas
    if r['iiif_id'].strip() and r['iiif_id'].strip() != cid and page not in CANVAS_OVERRIDE:
        raise SystemExit('canvas mismatch for %s: file says %s, map says %s'
                         % (page, r['iiif_id'], cid))
    r['canvas_label'] = lab
    r['iiif_id'] = cid
    r['canvas_id'] = cid
    r['count'] = '0'
    r['red_count'] = '0'
    r['count_without_held'] = '0'
    r['count_with_held'] = ''            # ruling open: not counted, not zero
    r['held_by_drawing'] = 'yes'
    r['date'] = DATE
    r['coordinates'] = 'الورقة كاملة — مفيش علامة منفصلة تتسجل'
    r['row_kind'] = ''
    if page == 'f71r':
        r['status'] = 'عدّها واضح — صفر علامة منفصلة (سؤال التعريف مفتوح)'
    else:
        r['status'] = 'عدّها واضح — صفر علامة منفصلة'
    # keep the original reason, drop the broken serial, append the evidence line
    note = r['note']
    # idempotent: drop a previously appended evidence tail, then the old serial forms
    cut = note.find('عدّ ٢٠٢٦-١٢-٢٦:')
    if cut != -1:
        note = note[:cut].rstrip()
    note = re.sub(r'^مؤجل\s*(\d+|[٠-٩]+)\s*من\s*(٢١|21)\s*\(كانفس\s*\d+\)\.\s*', '', note)
    # drop every old serial form (e.g. "مؤجل ١٤ من ٤٧." / "مؤجل 136 من ٤٧" / "مؤجل رقم 22")
    note = re.sub(r'مؤجل\s*(\d+|[٠-٩]+)\s*من\s*(٤٧|47)\s*\.?', '', note)
    note = re.sub(r'مؤجل\s*رقم\s*\d+\s*(\(رقم متسلسل[^)]*\))?\s*\.?', '', note)
    note = note.replace('(رقم متسلسل، الإجمالي النهائي في RESULT).', '')
    note = note.replace('كانفس  (لافتة ``،  لوح)', 'كانفس 1006203 (لافتة `71v and 72r`، 2 لوح)')
    note = note.replace('كانفس 1006204 (لافتة `72v (part)`، 1 لوح) — حقول نجوم فلكية كتيفة (٢٠+ نجمة). كتيف.',
                        'كانفس %s (لافتة `72v (part)`، 1 لوح) — حقول نجوم فلكية كتيفة (٢٠+ نجمة). كتيف.' % cid)
    note = ' '.join(note.split())
    r['note'] = ('مؤجل %d من ٢١ (كانفس %s). ' % (i, cid)) + note + ' ' + EV + ' ' + HELD_NOTE
    if page == 'f73r':
        r['note'] += (' تعارض مسجل: validation-sample-h7c.csv عدّها ٠ على المقياسين، '
                      'والملاحظة الأصلية هنا بتقول «كتيف ٤٠+» — الاتنين متسجلين وما اتلغاش واحد منهم.')

# rows_in_canvas over the whole file
from collections import Counter
cnt = Counter(r['canvas_id'] for r in rows if r.get('canvas_id'))
for r in rows:
    cid = r.get('canvas_id') or ''
    r['rows_in_canvas'] = str(cnt[cid]) if cid else ''
    if 'صفر علامة' in (r.get('status') or ''):
        # keep the file's own vocabulary ('data' / 'control'); the leaf-vs-shared fact
        # is already in the note and in rows_in_canvas
        r['row_kind'] = 'data'

with open(CSV, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=FIELDS, quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    for r in rows:
        w.writerow({k: (r.get(k) or '') for k in FIELDS})

after = sh(CSV)
counted = [r for r in rows if 'مؤجل' not in (r.get('status') or '')]
print(json.dumps({'csv_before_sha256': before, 'csv_after_sha256': after,
                  'rows': len(rows), 'deferred_before': len(deferred),
                  'counted_after': len(counted)}, ensure_ascii=False, indent=1))

# --- coverage of section-map-pages.csv ---
want = [r for r in csv.DictReader(open(MAP, newline='', encoding='utf-8'))]
key = [k for k in want[0].keys()][0]
print('section-map columns:', list(want[0].keys()))
have = set(r['page'] for r in rows)
missing = [r[key] for r in want if r[key] not in have]
print('section-map rows:', len(want), 'csv pages:', len(have), 'missing:', len(missing))
print('missing list:', ', '.join(missing))
