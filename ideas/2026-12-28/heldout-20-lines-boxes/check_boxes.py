#!/usr/bin/env python3
"""check_boxes.py - mechanical check of a hand-placed boxes.csv. No measurement.

The line bands are placed by the reader; this script only verifies the file obeys the
protocol's mechanical gates before any strip is generated:

  G-b1  header is exactly page,line,ytop,ybot,x0,x1
  G-b2  exactly five rows per page, lines 0..4 each exactly once
  G-b3  0 <= ytop < ybot <= page height
  G-b4  20 <= ybot - ytop <= 200
  G-b5  x0 == 200 exactly, and 2350 <= x1 <= image width - 20
  G-b6  x1 < image width (implied by G-b5's upper bound)
  G-b7  bands are ordered and non-overlapping inside a page (ytop[k] >= ybot[k-1])

Exit 0 when every gate passes, 2 with the full failure list otherwise.
Page heights and widths come from the images (--imgdir), never from the file.
"""
import argparse, csv, os, sys

HEADER = ['page', 'line', 'ytop', 'ybot', 'x0', 'x1']
X0 = 200
X1_MIN = 2350
X1_MARGIN = 20
MIN_H, MAX_H = 20, 200
N_LINES = 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('boxes')
    ap.add_argument('--imgdir', required=True, help='directory holding <page>.jpg')
    ap.add_argument('--pages', help='comma separated expected pages (default: the pages in the file)')
    a = ap.parse_args()
    from PIL import Image

    fails = []
    rows = list(csv.reader(open(a.boxes, newline='')))
    if not rows or [c.strip() for c in rows[0]] != HEADER:
        print('G-b1 header is %s, expected %s' % (rows[0] if rows else None, HEADER))
        return 2
    data = rows[1:]
    pages = [p.strip() for p in a.pages.split(',')] if a.pages else sorted({r[0].strip() for r in data})
    sizes = {}
    for p in pages:
        path = os.path.join(a.imgdir, p + '.jpg')
        if not os.path.exists(path):
            fails.append('G-b6 image missing for page %s (%s)' % (p, path))
            continue
        w, h = Image.open(path).size
        sizes[p] = (w, h)

    per = {p: [] for p in pages}
    for i, r in enumerate(data, start=2):
        if len(r) != 6:
            fails.append('row %d has %d columns' % (i, len(r)))
            continue
        page = r[0].strip()
        try:
            line, ytop, ybot, x0, x1 = [int(x) for x in r[1:]]
        except ValueError:
            fails.append('row %d is not numeric: %s' % (i, r))
            continue
        if page not in per:
            fails.append('row %d: page %s not in the expected set %s' % (i, page, pages))
            continue
        per[page].append((line, ytop, ybot, x0, x1, i))

    for p in pages:
        got = sorted(per[p])
        if len(got) != N_LINES:
            fails.append('G-b2 %s has %d rows, expected %d' % (p, len(got), N_LINES))
        if sorted(x[0] for x in got) != list(range(N_LINES)):
            fails.append('G-b2 %s lines are %s, expected 0..4' % (p, sorted(x[0] for x in got)))
        h = sizes.get(p, (None, None))[1]
        prev_bot = None
        for line, ytop, ybot, x0, x1, row in got:
            if h is not None and not (0 <= ytop < ybot <= h):
                fails.append('G-b3 row %d (%s L%d): %d..%d outside 0..%d or inverted' % (row, p, line, ytop, ybot, h))
            if not (MIN_H <= ybot - ytop <= MAX_H):
                fails.append('G-b4 row %d (%s L%d): height %d outside %d..%d' % (row, p, line, ybot - ytop, MIN_H, MAX_H))
            if x0 != X0:
                fails.append('G-b5 row %d (%s L%d): x0=%d, expected %d' % (row, p, line, x0, X0))
            if p in sizes:
                w = sizes[p][0]
                if not (X1_MIN <= x1 <= w - X1_MARGIN):
                    fails.append('G-b5 row %d (%s L%d): x1=%d outside %d..%d (image width %d)'
                                 % (row, p, line, x1, X1_MIN, w - X1_MARGIN, w))
            if prev_bot is not None and ytop < prev_bot:
                fails.append('G-b7 row %d (%s L%d): ytop %d overlaps the previous band ending %d'
                             % (row, p, line, ytop, prev_bot))
            prev_bot = ybot

    if fails:
        print('BOXES FAIL - %d problem(s)' % len(fails))
        for f in fails:
            print(' -', f)
        return 2
    print('BOXES PASS  %d rows  %d pages x %d lines  x0=%d' % (len(data), len(pages), N_LINES, X0))
    for p in pages:
        xs = sorted({x1 for _, _, _, _, x1, _ in per[p]})
        print('  %-6s x1=%s  %s' % (p, ','.join(str(v) for v in xs),
                                    ' | '.join('%d..%d' % (t, b) for _, t, b, _, _, _ in sorted(per[p]))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
