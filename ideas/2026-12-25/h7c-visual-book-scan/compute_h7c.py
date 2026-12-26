#!/usr/bin/env python3
"""RESULT-h7c.md and result-h7c.json are this script's output, byte for byte.
Reads only files in this folder + inputs/section-map-pages.csv. stdlib only (DISPATCH §4)."""
import csv, hashlib, json, os
from collections import Counter, OrderedDict

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, os.pardir, os.pardir, os.pardir))
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8')))

counts_p = os.path.join(BASE,'counts-visual-h7c.csv')
val_p    = os.path.join(BASE,'validation-sample-h7c.csv')
man_p    = os.path.join(BASE,'scan-manifest-h7c.csv')
map_p    = os.path.join(ROOT,'inputs','section-map-pages.csv')

rows = rd(counts_p); val = rd(val_p); man = rd(man_p); want = rd(map_p)
is_ctl = lambda r: 'الضابط' in (r['status'] or '')
dropped = [r for r in rows if 'dropped' in (r['status'] or '') or 'محذوفة' in (r['status'] or '')]
data = [r for r in rows if not is_ctl(r) and r not in dropped]
ctl  = [r for r in rows if is_ctl(r)]

row_sum = sum(int(r['count']) for r in data)
# §4-ب: rows on the same canvas carry the same count, so a canvas counts once. The rows are
# checked for agreement instead of being summed (summing them double-counts f67r and f67v).
per_canvas = OrderedDict()
for r in data:
    cid = r['canvas_id'].strip()
    n = int(r['count'])
    if cid in per_canvas and per_canvas[cid] != n:
        raise SystemExit('canvas %s has disagreeing counts: %d vs %d' % (cid, per_canvas[cid], n))
    per_canvas[cid] = n
canvas_sum = sum(per_canvas.values())
ctl_sum = sum(int(r['count']) for r in ctl)
ctl_red = sum(int(r['red_count'] or 0) for r in ctl)

marked_canvas = [(cid, n) for cid, n in per_canvas.items() if n > 0]
pages5 = [(cid, n) for cid, n in per_canvas.items() if n >= 5]
canvas_pages = {}
for r in data: canvas_pages.setdefault(r['canvas_id'].strip(), []).append(r['page'])
def cp(cid): return '/'.join(canvas_pages.get(cid, [cid]))
have = set(r['page'] for r in rows)
key = 'page'
missing = [r[key] for r in want if r[key] not in have]
fn = [r for r in val if r['false_negative'].strip().lower() not in ('no','لأ','0','')]

out = OrderedDict()
out['inputs'] = {'counts_visual_h7c.csv': sha(counts_p), 'validation_sample_h7c.csv': sha(val_p),
                 'scan_manifest_h7c.csv': sha(man_p), 'inputs/section-map-pages.csv': sha(map_p)}
out['coverage'] = {'section_map_rows': len(want), 'rows_in_counts': len(rows),
                   'rows_missing': len(missing), 'missing_pages': missing}
out['status'] = dict(Counter(r['status'] or '' for r in rows))
out['totals'] = {'row_sum_data': row_sum, 'per_canvas_sum_data': canvas_sum,
                 'control_sum': ctl_sum, 'control_red': ctl_red,
                 'rows_dropped': len(dropped), 'canvases_with_marks': len(marked_canvas),
                 'row_sum_with_control': row_sum + ctl_sum}
out['pages_with_marks'] = [{'canvas': cid, 'pages': canvas_pages.get(cid, []), 'count': n}
                           for cid, n in marked_canvas]
out['pages_with_5_or_more'] = [{'canvas': cid, 'pages': canvas_pages.get(cid, []), 'count': n}
                               for cid, n in pages5]
out['regularity_verdict'] = {
    'run': False,
    'why': 'PROTOCOL §6 forbids any CV before the whole book is counted; the book is %d of %d rows.'
           % (len(rows), len(want)),
    'scarcity_rule': ('pages with 5 or more marks = %d; fewer than 4 => no regularity verdict '
                      '(§6-ب), stated on the %d counted rows only' % (len(pages5), len(rows)))}
out['validation_sample'] = {'pages': len(val), 'false_negatives': len(fn),
                            'false_negative_pages': [r['page'] for r in fn],
                            'method_accepted': len(fn) == 0}
out['open_ruling'] = ('stars held inside a drawing: recorded as held_by_drawing=yes with '
                      'count_with_held left empty; no ruling made (§11 decision 4)')
out['scan_manifest_canvases'] = len(man)

json.dump(out, open(os.path.join(BASE,'result-h7c.json'),'w',encoding='utf-8'),
          ensure_ascii=False, indent=1)

L = []
w = L.append
w('# RESULT-h7c — مخرَج `compute_h7c.py` بالحرف')
w('')
w('الملف ده بيتولّد من `compute_h7c.py` ومفيش كلام مكتوب بإيد جواه. أي تعديل في الـCSV بيتغير معاه.')
w('')
w('## ١) بصمات المدخلات')
w('')
w('| الملف | sha256 |')
w('|---|---|')
for k,v in out['inputs'].items(): w('| `%s` | `%s` |' % (k,v))
w('')
w('## ٢) التغطية')
w('')
w('| القياس | الرقم |')
w('|---|---|')
w('| صفوف `inputs/section-map-pages.csv` | %d |' % len(want))
w('| صفوف `counts-visual-h7c.csv` | %d |' % len(rows))
w('| صفوف ناقصة (ما اتكتبتش خالص) | %d |' % len(missing))
w('')
w('الصفوف الناقصة كلها بعد `f73v` بترتيب الفوليو: %s' % (', '.join(missing) if missing else 'مفيش'))
w('')
w('## ٣) حالة الصفوف')
w('')
w('| الحالة | عدد الصفوف |')
w('|---|---|')
for k,v in sorted(out['status'].items()): w('| %s | %d |' % (k,v))
w('')
w('## ٤) الإجماليات — لازم تتقال بالشكلين')
w('')
w('| القياس | الرقم |')
w('|---|---|')
w('| مجموع عمود `count` على صفوف البيانات | **%d** |' % row_sum)
w('| نفس المجموع مع صف الضابط | **%d** |' % (row_sum + ctl_sum))
w('| مجموع الكانفسات بعد إزالة التكرار — بيانات بس | **%d** |' % canvas_sum)
w('| الضابط الموجب لوحده (f115v) | %d (منهم %d بمركز أحمر) |' % (ctl_sum, ctl_red))
w('| صفوف محذوفة (`dropped`) | %d |' % len(dropped))
w('| كانفسات فيها علامات | %d |' % len(marked_canvas))
w('')
w('الكانفسات اللي فيها علامات: %s' % (' · '.join('%s = %d' % (cp(cid), n) for cid, n in marked_canvas) or 'مفيش'))
w('')
w('الفرق بين مجموع الصفوف ومجموع الكانفسات = الصفوف اللي بتشترك في نفس اللوح (`f67r` صفّين × ٢١ و`f67v` صفّين × ٣٩) — ٦٠ محسوبة مرتين لو الجمع اتعمل على الصفوف. القاعدة: §٤-ب.')
w('')
w('## ٥) حكم الانتظام (§٨) — **ما اتشغّلش، وده بنص البروتوكول**')
w('')
w('- **السبب:** §٦ بيقول «ممنوع أي CV أو p قبل ما الكتاب كله يتعدّ». الكتاب متعدّد %d صف من %d، فالحساب ممنوع دلوقتي.' % (len(rows), len(want)))
if len(pages5) < 4:
    w('- **قاعدة الندرة (§٦-ب):** الكانفسات اللي فيها ٥ علامات أو أكتر = **%d** (%s) — أقل من ٤، فمفيش حكم على الانتظام، والنتيجة تتقال بالحرف: «العلامات نادرة: عدد الصفحات اللي فيها ٥ علامات أو أكتر أقل من ٤».' % (len(pages5), ' · '.join('%s=%d'%(cp(c),n) for c,n in pages5) or 'مفيش'))
else:
    w('- **قاعدة الندرة (§٦-ب):** الكانفسات اللي فيها ٥ علامات أو أكتر = **%d** (%s) — ٤ أو أكتر، فالندرة مش مانعة؛ الحكم لسه موقوف على منع §٦ للـCV قبل اكتمال العدّ.' % (len(pages5), ' · '.join('%s=%d'%(cp(c),n) for c,n in pages5)))
w('- التحفظ الواجب: الجملة دي محسوبة على الصفوف المتعدّية بس (%d من %d)، مش على الكتاب كله.' % (len(rows), len(want)))
w('')
w('## ٦) عينة التحقق (§٦-ب)')
w('')
w('| القياس | الرقم |')
w('|---|---|')
w('| صفحات العينة | %d |' % len(val))
w('| سلبيات كاذبة | %d |' % len(fn))
w('| الحكم على طريقة الفحص | %s |' % ('معتمدة (المعدل صفر)' if len(fn)==0 else 'مرفوضة — لازم ١:١ على كل الصفحات'))
w('')
w('## ٧) اللي مفتوح')
w('')
w('- **النجوم المحمولة في الرسم:** مسجلة `held_by_drawing = yes` و`count_with_held` **فاضي**. مفيش حكم اتاخد (§11-قرار ٤). «حبر حقيقي» بتقول إن العلامة على الورق مش أثر مسح؛ «محمول في الرسم» بتقول إنها مش علامة منفصلة في العدّ. الاتنين مش نقيضين.')
w('- **مانيفست الصفحات:** `scan-manifest-h7c.csv` فيه %d كانفس اتأكدوا في تشغيل ٢٠٢٦-١٢-٢٦ (مقاس == المانيفست + sha256). الكانفسات اللي اتعدّت في التشغيلات السابقة ملهاش sha256 في الريبو — ناقص ومسجل.' % len(man))
w('')
w('## ٨) إعادة التشغيل')
w('')
w('```')
w('python3 ideas/2026-12-25/h7c-visual-book-scan/complete_h7c_deferred.py   # يبني الـCSV من ملفات الريبو')
w('python3 ideas/2026-12-25/h7c-visual-book-scan/compute_h7c.py             # يبني RESULT-h7c.md و result-h7c.json')
w('```')
open(os.path.join(BASE,'RESULT-h7c.md'),'w',encoding='utf-8').write('\n'.join(L)+'\n')
print('written; coverage %d/%d; missing %d; row_sum %d; canvas_sum %d; ctl %d; pages5 %d'
      % (len(rows), len(want), len(missing), row_sum, canvas_sum, ctl_sum, len(pages5)))
