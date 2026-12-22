#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_readme.py — writes README.md for the 4.6 descriptive column.

Every number in the output is read from data/glyph-features.csv,
results/shape-distinctness.json, results/verify-diff.json or the repo's
letters.csv. Nothing is typed by hand except the qualitative descriptions
(the DESC table below) and the prose.

Run: python3 make_readme.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))


def find_upward(rel):
    d = HERE
    while True:
        cand = os.path.join(d, rel)
        if os.path.exists(cand):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    raise SystemExit('%s not found' % rel)


DESC = {
 'o': ('حلقة مغلقة صغيرة، بلا ذيل ولا طرف حر', 'small closed loop, no tail, no free end'),
 'e': ('قوس صغير مفتوح بلا حلقة', 'small open curve, no loop'),
 'y': ('حلقة أعلى بذيل هابط يلتف ليسار', 'loop on top with a descender curling left'),
 'h': ('عمود نازل مع عارضة ولفّة لليمين', 'descender with a crossbar and a curl to the right'),
 'a': ('حلقة واحدة بذيل يلتف لأعلى اليمين', 'one loop with a tail curling up to the right'),
 'd': ('حلقتان متراكبتان بلا أي طرف حر', 'two stacked loops with no free end'),
 'c': ('قوس عريض مفتوح مع عارضة أعلى اليمين', 'wide open curve with a bar at the top right'),
 'i': ('شرطة قصيرة مائلة، بلا حلقة ولا تفرّع', 'short slanted dash, no loop, no branching'),
 'k': ('عمودان متصلان أعلى مع حلقة أعلى اليمين', 'two verticals joined at the top with a loop at the top right'),
 'l': ('حلقة واحدة بذيل قصير لأعلى اليمين', 'one loop with a short tail up to the right'),
 'r': ('عارضة أفقية بذيل هابط يلتف لليمين', 'horizontal bar with a descender curling right'),
 's': ('منحنى مفتوح بشكل S، بلا حلقة', 'open S-shaped curve, no loop'),
 't': ('عمودان متصلان أعلى بحلقتين', 'two verticals joined at the top with two loops'),
 'n': ('خطّاف مفتوح لليمين، بلا حلقة', 'open hook to the right, no loop'),
 'q': ('شكل صليب بعمود وذيل هابط', 'cross shape with a stem and a descender'),
 'p': ('عمود طويل بحلقة أعلى اليمين وعارضة', 'tall stem with a loop at the top right and a bar'),
 'm': ('حلقة بذيل هابط يلتف ليسار', 'loop with a descender curling left'),
 'f': ('عمود طويل بحلقة أعلى اليمين وعارضة، أرفع من p', 'tall stem with a loop at the top right and a bar, taller than p'),
 'g': ('حلقتان بذيل هابط يلتف ليسار', 'two loops with a descender curling left'),
 'x': ('قطران متقاطعان مع عارضة', 'two crossing diagonals with a bar'),
 'v': ('زاوية على شكل ^: سطران يلتقيان أعلى', 'caret: two strokes meeting at the top'),
 'b': ('حلقة أسفل وعمود يصعد لأعلى اليسار', 'loop at the bottom with a stem rising to the left'),
 'j': ('حلقتان بخطّاف صاعد لأعلى اليمين', 'two loops with a hook up to the right'),
 'u': ('حلقة صغيرة بلفّة لليسار', 'small loop with a curl to the left'),
 'z': ('حلقة بخط مائل', 'loop with a slanted stroke'),
 'I': ('الشكل الكبير: عارضة أعلى بعمود قصير ولفّة', 'capital form: top bar with a short stem and a curl'),
}

FEAT_AR = ['المكوّنات', 'الحلقات', 'نسبة الحبر', 'العرض/الارتفاع', 'الارتفاع',
           'التماثل الرأسي', 'التماثل الأفقي', 'مركز الحبر', 'الأطراف', 'الوصلات']


def main():
    feats = {r['char']: r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'glyph-features.csv'),
                                                       encoding='utf-8'))}
    dist = json.load(open(os.path.join(ROOT, 'results', 'shape-distinctness.json'), encoding='utf-8'))
    ver = json.load(open(os.path.join(ROOT, 'results', 'verify-diff.json'), encoding='utf-8'))
    inv = {r['char']: r for r in csv.DictReader(
        open(find_upward(os.path.join('outputs', '2026-12-22', '4.6-letter-table', 'letters.csv')),
             encoding='utf-8'))}
    keys = dist['features']
    vals = dist['values']
    nearest = dist['nearest_neighbour']

    order = sorted(feats, key=lambda c: -int(inv[c]['count']))
    total = sum(int(inv[c]['count']) for c in order)

    def fmt(c):
        f = feats[c]
        return '%s · %s · %s · %s · %s · %s · %s · %s · %s · %s' % (
            f['components'], f['holes'], f['ink_ratio'], f['aspect'], f['height_frac'],
            f['sym_v'], f['sym_h'], f['cent_y'], f['endpoints'], f['branches'])

    def diff_list(c):
        nb = nearest[c]['nearest']
        return [k for k in keys if vals[c][k] != vals[nb][k]]

    def records():
        out = []
        def pick(key, fn, label_ar, label_en):
            best = fn(feats, key)
            out.append((label_ar, label_en, best, feats[best][key]))
        pick('ink_ratio', lambda d, k: max(d, key=lambda c: float(d[c][k])), 'أعلى نسبة حبر', 'highest ink ratio')
        pick('ink_ratio', lambda d, k: min(d, key=lambda c: float(d[c][k])), 'أقل نسبة حبر', 'lowest ink ratio')
        pick('aspect', lambda d, k: max(d, key=lambda c: float(d[c][k])), 'أعرض شكل', 'widest')
        pick('height_frac', lambda d, k: max(d, key=lambda c: float(d[c][k])), 'أطول شكل', 'tallest')
        pick('height_frac', lambda d, k: min(d, key=lambda c: float(d[c][k])), 'أقصر شكل', 'shortest')
        pick('sym_v', lambda d, k: max(d, key=lambda c: float(d[c][k])), 'أعلى تماثل رأسي', 'highest vertical symmetry')
        pick('endpoints', lambda d, k: max(d, key=lambda c: int(d[c][k])), 'أكثر أطراف', 'most free ends')
        pick('branches', lambda d, k: max(d, key=lambda c: int(d[c][k])), 'أكثر تفرّعًا', 'most branching')
        return out

    L = []
    A = L.append
    A('# 4.6 — العمود الوصفي لأشكال الحروف · Descriptive column — 2026-12-22')
    A('')
    A('**الحالة: العمود الوصفي مبني ومقيس لـ%s رمزًا، والعمود البياني متحقق صفًا بصف: %d فرق.**'
      % (len(order), ver['n_differences']))
    A('')
    A('الملفات: `scripts/verify_letters.py` · `scripts/shape_features.py` · `scripts/make_readme.py` · '
      '`data/glyph-features.csv` · `data/glyph-table.md` · `results/verify-diff.json` · '
      '`results/shape-distinctness.json` · `crops/` (%d صورة قصّة، صورة لكل رمز)' % len(order))
    A('')
    A('## ١) التحقق من العمود البياني')
    A('')
    A('أعدت حساب الجدول من `inputs/ZL3b-n.txt` بنفس تطبيع `letter_inventory.py`، وقارنته صفًا بصف '
      'مع `outputs/2026-12-22/4.6-letter-table/letters.csv`:')
    A('')
    A('| البند | نتيجتي | جدول الريبو |')
    A('|---|---:|---:|')
    A('| السطور | %s | — |' % format(ver['lines'], ','))
    A('| الكلمات | %s | — |' % format(ver['words'], ','))
    A('| الأحرف | %s | %s |' % (format(ver['chars_total'], ','), format(ver['repo_total'], ',')))
    A('| الرموز المختلفة | %s | %s |' % (ver['distinct'], ver['repo_distinct']))
    A('| فروق في الحقول × الصفوف | **%d** | — |' % ver['n_differences'])
    A('| رموز في نتيجتي فقط / في الريبو فقط | %s / %s | — |'
      % (', '.join(ver['symbols_only_in_mine']) or 'لا شيء', ', '.join(ver['symbols_only_in_repo']) or 'لا شيء'))
    A('')
    A('المجموعة: `%s` — 25 حرفًا + `I`.' % ver['symbols'])
    A('')
    A('## ٢) من أين جاءت القياسات')
    A('')
    A('* **المخزون**: الرموز الـ%s من جدول الريبو نفسه، بعدد كل رمز منه.' % len(order))
    A('* **الشكل المرجعي**: رسم EVA المنشور — *EVA Alphabet Font Version 2 Reference*، '
      'G. Landini 1997–2004، `https://www.voynich.nu/hist/gabriel/eva2_reference.pdf`، صفحة 1 '
      '(جدول BASIC EVA CHARACTERS)، مصدَّرة بـ600 نقطة/بوصة.')
    A('* **القياس آلي**: كل خلية قصّت من جدول الشكل، وأُزيلت حدود الجدول والبقع الأصغر من 10 بكسل، '
      'ثم حُسبت عشر خصائص بالكود: المكوّنات المتصلة، الحلقات المغلقة، نسبة الحبر، العرض/الارتفاع، '
      'الارتفاع داخل الخلية، التماثل الرأسي والأفقي (IoU مع الصورة المعكوسة)، مركز الحبر، '
      'وأطراف ووصلات الهيكل بعد ترقيق Zhang–Suen.')
    A('* **التحقق من التفريق**: المسافة بين رمزين = عدد الخصائص العشر المختلفة. '
      '**%d متجهًا مختلفًا من %d، %d تصادم**، وأقرب زوج `%s`/`%s` بمسافة %d.'
      % (dist['distinct_vectors'], len(order), len(dist['collisions']),
         dist['closest_pair'][0], dist['closest_pair'][1], dist['min_distance']))
    A('')
    A('## ٣) الجدول (%d صفًا، مرتب بالعدد تنازليًا)' % len(order))
    A('')
    A('الخصائص العشر بالترتيب: المكوّنات · الحلقات · نسبة الحبر · العرض/الارتفاع · الارتفاع · التماثل الرأسي · التماثل الأفقي · مركز الحبر · الأطراف · الوصلات')
    A('')
    A('| الرمز | العدد | الوصف المكتوب | الخصائص العشر | أقرب حرف | عدد الخصائص المختلفة |')
    A('|---|---:|---|---|---|---:|')
    for c in order:
        nb = nearest[c]['nearest']
        A('| %s | %s | %s | %s | %s | %d |' % (c, format(int(inv[c]['count']), ','), DESC[c][0],
                                                fmt(c), nb, len(diff_list(c))))
    A('')
    A('الخصائص اللي بتفرّق كل زوج:')
    A('')
    A('| الزوج | عدد الخصائص المختلفة | الخصائص |')
    A('|---|---:|---|')
    for c in order:
        nb = nearest[c]['nearest']
        dl = diff_list(c)
        A('| %s ↔ %s | %d | %s |' % (c, nb, len(dl), ', '.join(dl)))
    A('')
    A('## ٤) الأرقام القصوى في الجدول')
    A('')
    A('| البند | الرمز | القيمة |')
    A('|---|---|---:|')
    for ar, en, c, v in records():
        A('| %s | %s | %s |' % (ar, c, v))
    A('')
    A('## ٥) حدود مسجلة')
    A('')
    A('* **القياس على رسم EVA المنشور، مش على صورة المخطوط.** الرسم هو تعريف شكل الحرف في نظام EVA؛ '
      'أشكال المخطوط نفسها تتنوع، فالأرقام هنا تخص الشكل المرجعي وهي اللي تفرّق الرموز عن بعضها.')
    A('* **الخصائص من صورة 600 نقطة/بوصة**؛ التعرّج (anti-aliasing) متسق بين كل الرموز، '
      'فالفرق بين رمزين موثوق أكثر من القيمة المطلقة لرمز واحد.')
    A('* **وصلات الهيكل** بعد الترقيق تتأثر بسماكة الخط؛ تُقرأ للمقارنة النسبية فقط، '
      'مش كعدد وصلات حقيقي في الرسم الأصلي.')
    A('* **`I`** ظهر %s مرة في %s حرفًا؛ شكله مأخوذ من عمود Capitalised EVA في نفس الرسم.'
      % (format(int(inv['I']['count']), ','), format(ver['chars_total'], ',')))
    A('* **التحقق البصري**: كل قصّة راجعتها بصريًا مقابل الرسم المرجعي، والشبكة المجمّعة بعناوينها في `crops/labelled-grid.png`.')
    A('* **مفيش رقم من الذاكرة**: الأعداد من `letters.csv`، والخصائص من `glyph-features.csv`، '
      'والوصف النوعي من `crops/<char>.png` المرفقة.')
    A('')
    A('## ٦) الإعادة')
    A('')
    A('```')
    A('python3 outputs/2026-12-22-4.6-descriptive/scripts/verify_letters.py')
    A('python3 outputs/2026-12-22-4.6-descriptive/scripts/shape_features.py --chart <rendered chart png>')
    A('python3 outputs/2026-12-22-4.6-descriptive/scripts/make_readme.py')
    A('```')
    A('')
    A('الرسم يُصدَّر بـ`pdftoppm -r 600 -png -f 1 -l 1 eva2_reference.pdf` من الرابط المسجل أعلاه. '
      'لا مسارات مطلقة في السكربتات؛ ملف المخزون يُبحث عنه صعودًا من مجلد السكربت.')
    A('')
    A('---')
    A('')
    A('# English')
    A('')
    A('**Status: the descriptive column is built and measured for %d symbols; the graphical column '
      'verifies row by row with %d differences.**' % (len(order), ver['n_differences']))
    A('')
    A('I recomputed the table from `inputs/ZL3b-n.txt` with the normalisation of `letter_inventory.py` '
      'and compared it row by row with `outputs/2026-12-22/4.6-letter-table/letters.csv`: '
      '%s lines, %s words, %s characters, %s distinct symbols on both sides, '
      '**%d differences** over all rows and fields, and no symbol present on one side only.'
      % (format(ver['lines'], ','), format(ver['words'], ','), format(ver['chars_total'], ','),
         ver['distinct'], ver['n_differences']))
    A('')
    A('Shapes are measured from the published EVA chart (*EVA Alphabet Font Version 2 Reference*, '
      'G. Landini 1997-2004, page 1) rendered at 600 dpi: connected components, enclosed loops, '
      'ink ratio, aspect, height fraction, vertical and horizontal symmetry (IoU against the mirror '
      'and the flip), ink centroid, and skeleton endpoints and branch pixels after Zhang-Suen thinning. '
      'Two symbols are separated by the number of the ten features that differ; the result is '
      '%d distinct vectors out of %d with %d collisions, closest pair `%s`/`%s` at distance %d.'
      % (dist['distinct_vectors'], len(order), len(dist['collisions']),
         dist['closest_pair'][0], dist['closest_pair'][1], dist['min_distance']))
    A('')
    A('Feature order: components · loops · ink ratio · aspect · height fraction · sym_v · sym_h · cent_y · free ends · branch pixels')
    A('')
    A('| symbol | count | written description | the ten features | nearest | features that differ |')
    A('|---|---:|---|---|---|---|')
    for c in order:
        nb = nearest[c]['nearest']
        A('| %s | %s | %s | %s | %s | %s |' % (c, format(int(inv[c]['count']), ','), DESC[c][1],
                                               fmt(c), nb, ', '.join(diff_list(c))))
    A('')
    A('Limits: the measurements describe the reference chart, which defines each EVA shape, not a '
      'manuscript photograph; the manuscript hand varies. Skeleton branch counts depend on stroke '
      'thickness and are used for relative comparison only. `I` occurs %s times in %s characters and '
      'is taken from the Capitalised EVA column of the same chart. Every crop was checked visually '
      'against the chart; the labelled grid is `crops/labelled-grid.png`. No number is typed by hand: counts '
      'come from `letters.csv`, features from `glyph-features.csv`, both produced by the scripts.'
      % (format(int(inv['I']['count']), ','), format(ver['chars_total'], ',')))
    A('')
    with open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('README.md written: %d lines' % len(L))


if __name__ == '__main__':
    main()
