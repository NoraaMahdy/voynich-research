#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يصنّف صفحات المخطوط نصي/رسم من ملفات الريبو، ويكتب text-pages.csv.
مفيش قراءة صورة ومفيش قياس هنا. المصدر الوحيد:
  - inputs/section-map-pages.csv        (القسم لكل صفحة، ٢٢٧ صفحة)
  - inputs/images/IMAGE-INVENTORY.md    (كانفس Yale + iiif id + نوع الرسم لكل كانفس)
المعيار (مكتوب قبل التطبيق): الصفحة «نصية» لو قسمها في خريطة الأقسام = text-only أو recipes.
"""
import csv, re, hashlib, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SEC = os.path.join(ROOT, 'inputs', 'section-map-pages.csv')
INV = os.path.join(ROOT, 'inputs', 'images', 'IMAGE-INVENTORY.md')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'text-pages.csv')

TEXT_SECTIONS = ('text-only', 'recipes')

EXCLUDE = {
    'f66r':  'محروقة: ٢٠ سطر اتقرت حروفها من الصورة في ideas/2026-12-26/shape-table-from-images (manual.csv)',
    'f103r': 'محروقة: ضمن السبعة في manual.csv (٥٠ سطر، جدول الأشكال)',
    'f111r': 'محروقة: ضمن السبعة في manual.csv (٥٠ سطر، جدول الأشكال)',
    'f1r':   'اتجربت واترفضت ٢٦ ديسمبر: الحبر باهت والتقطيع فوّت أغلب السطور (README-shape-table.md §٤)',
}
USED_BEFORE = {
    'f58r': 'اتعدّت عليها علامات في h7c (counts-visual-h7c.csv) — عدّ علامات معزولة، مش قراءة أشكال',
    'f58v': 'اتعدّت عليها علامات في h7c (counts-visual-h7c.csv) — عدّ علامات معزولة، مش قراءة أشكال',
    'f115v': 'ضمن كانفس 1006275 مع f116r في مسح h7c (عدّ علامات، مش قراءة أشكال)',
    'f116r': 'ضمن كانفس 1006275 مع f115v في مسح h7c (عدّ علامات، مش قراءة أشكال)',
}

def read_inventory():
    rows = [l for l in open(INV, encoding='utf-8').read().split('\n') if re.match(r'^\|\s*\d+\s*\|', l)]
    out = {}
    for l in rows:
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) < 13:
            continue
        pages = c[8]
        if pages in ('—', '-', ''):
            continue
        out[pages] = dict(canvas_label=c[1], iiif=c[2], source_size=c[3], drawing=c[10])
    return out

def main():
    sec = list(csv.DictReader(open(SEC, encoding='utf-8')))
    inv = read_inventory()
    rows = []
    n_text = n_draw = 0
    for r in sec:
        page, section = r['page'], r['section']
        is_text = section in TEXT_SECTIONS
        if is_text:
            n_text += 1
        else:
            n_draw += 1
        meta = inv.get(page, {})
        own_canvas = 'yes' if meta else 'no'
        reason = ''
        eligible = 'no'
        if not is_text:
            reason = 'صفحة فيها رسم (قسمها %s)' % section
        elif page in EXCLUDE:
            reason = EXCLUDE[page]
        elif page[-1].isdigit():
            reason = 'جزء من مطوية (اسمها فيه رقم جزء؛ IMAGE-INVENTORY: «بالورقة الأم»)'
        else:
            eligible = 'yes'
        rows.append(dict(page=page, folio=r['folio'], quire=r['quire'], section=section,
                         drawing_label=meta.get('drawing', '—'), canvas_label=meta.get('canvas_label', '—'),
                         iiif_id=meta.get('iiif', '—'), source_size=meta.get('source_size', '—'),
                         own_canvas=own_canvas, eligible=eligible, exclusion_reason=reason,
                         used_before=USED_BEFORE.get(page, '')))
    fields = ['page','folio','quire','section','drawing_label','canvas_label','iiif_id','source_size',
              'own_canvas','eligible','exclusion_reason','used_before']
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    elig = [r['page'] for r in rows if r['eligible'] == 'yes']
    print('صفحات في خريطة الأقسام: %d' % len(rows))
    print('صفحات نصية (text-only + recipes): %d' % n_text)
    print('صفحات فيها رسم: %d' % n_draw)
    print('صفحات نصية مؤهلة: %d' % len(elig))
    print('المؤهلة: ' + ', '.join(sorted(elig)))
    print('sha256(text-pages.csv) = ' + hashlib.sha256(open(OUT,'rb').read()).hexdigest())
    print('sha256(section-map-pages.csv) = ' + hashlib.sha256(open(SEC,'rb').read()).hexdigest())
    print('sha256(IMAGE-INVENTORY.md) = ' + hashlib.sha256(open(INV,'rb').read()).hexdigest())

if __name__ == '__main__':
    main()
