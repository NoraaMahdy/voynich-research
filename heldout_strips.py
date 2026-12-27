#!/usr/bin/env python3
"""heldout_strips.py - ruler strips for the held-out lines, one image per page.

usage: python3 heldout_strips.py boxes.csv IMGDIR OUTDIR

boxes.csv columns: page,line,ytop,ybot,x0,x1
For every row the page name is bound to IMGDIR/<page>.jpg; a row whose page has no
image stops the run. Every output is OUTDIR/<page>_L<line>.png. An existing output
stops the run: nothing is ever overwritten. A manifest (strips-manifest.csv) records,
for each strip, the page, the line, the source file, the source sha256, the band and
the output sha256, and the run checks the output count and the binding afterwards.
"""
import csv, hashlib, os, sys
from PIL import Image, ImageDraw

SCALE = 2.2
TILE = 760
PAD = 6
MANIFEST = 'strips-manifest.csv'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def strip(im, x0, x1, ytop, ybot, out):
    W, H = im.size
    yt = max(0, ytop - PAD); yb = min(H, ybot + PAD)
    xa = max(0, x0 - 40); xb = min(W, x1 + 40)
    crop = im.crop((xa, yt, xb, yb))
    crop = crop.resize((int(crop.width * SCALE), int(crop.height * SCALE)), Image.LANCZOS)
    tiles = [crop.crop((i, 0, min(i + TILE, crop.width), crop.height)) for i in range(0, crop.width, TILE)]
    TW = max(t.width for t in tiles)
    out_im = Image.new('L', (TW, sum(t.height + 16 for t in tiles)), 255)
    d = ImageDraw.Draw(out_im); y = 0
    for i, t in enumerate(tiles):
        d.text((2, y + 2), 'x %d-%d' % (int(xa + i * TILE / SCALE), int(xa + min((i + 1) * TILE, crop.width) / SCALE)), fill=0)
        for px in range(0, t.width, 100):
            d.line([(px, y + 12), (px, y + 16)], fill=0)
            d.text((px + 1, y + 2), str(int(xa + (i * TILE + px) / SCALE)), fill=0)
        out_im.paste(t, (0, y + 16)); y += t.height + 16
    out_im.save(out)


def main():
    boxes, imgdir, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = list(csv.DictReader(open(boxes, newline='')))
    if not rows:
        print('REFUSING: boxes.csv is empty'); return 2
    pages = sorted({r['page'].strip() for r in rows})
    # every box must be inside its image and look like a line band
    bad_rows = []
    for r in rows:
        try:
            x0, x1, yt, yb = int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot'])
        except (TypeError, ValueError):
            bad_rows.append('%s_L%s: non-integer box' % (r['page'], r['line'])); continue
        if not (0 <= x0 < x1 and 0 <= yt < yb):
            bad_rows.append('%s_L%s: inverted or negative box' % (r['page'], r['line']))
            continue
        if not (20 <= yb - yt <= 200):
            bad_rows.append('%s_L%s: band height %d px outside 20-200' % (r['page'], r['line'], yb - yt))
    if bad_rows:
        print('REFUSING: bad box(es) in boxes.csv')
        [print(' -', b) for b in bad_rows]
        return 2

    imgs = {}
    for p in pages:
        path = os.path.join(imgdir, p + '.jpg')
        if not os.path.exists(path):
            print('REFUSING: no image for page %s at %s' % (p, path)); return 2
        imgs[p] = (path, sha(path))
    for r in rows:
        w, h = Image.open(imgs[r['page'].strip()][0]).size
        if int(r['x1']) > w or int(r['ybot']) > h:
            print('REFUSING: %s_L%s box exceeds image %dx%d' % (r['page'], r['line'], w, h)); return 2
    os.makedirs(outdir, exist_ok=True)
    outs = [os.path.join(outdir, '%s_L%s.png' % (r['page'].strip(), r['line'].strip())) for r in rows]
    if len(set(outs)) != len(outs):
        print('REFUSING: boxes.csv repeats a (page,line) pair'); return 2
    for o in outs:
        if os.path.exists(o):
            print('REFUSING: output exists, will not overwrite: %s' % o); return 2
    mpath = os.path.join(outdir, MANIFEST)
    if os.path.exists(mpath):
        print('REFUSING: manifest exists, will not overwrite: %s' % mpath); return 2

    man = []
    for r, o in zip(rows, outs):
        p = r['page'].strip(); ln = r['line'].strip()
        path, h = imgs[p]
        im = Image.open(path).convert('L')
        strip(im, int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot']), o)
        man.append([p, ln, os.path.basename(path), h, im.size[0], im.size[1],
                    r['ytop'], r['ybot'], r['x0'], r['x1'], os.path.basename(o), sha(o)])
    with open(mpath, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['page', 'line', 'source_file', 'source_sha256', 'source_w', 'source_h',
                    'ytop', 'ybot', 'x0', 'x1', 'out_file', 'out_sha256'])
        w.writerows(man)

    # post-checks: count, binding, one output per (page,line)
    bad = []
    if len(man) != len(rows):
        bad.append('manifest rows %d != boxes rows %d' % (len(man), len(rows)))
    if len(rows) != len(pages) * 5:
        bad.append('rows %d != pages %d x 5' % (len(rows), len(pages)))
    for m in man:
        if not m[2].startswith(m[0] + '.'):
            bad.append('%s_L%s came from %s' % (m[0], m[1], m[2]))
        if m[3] != imgs[m[0]][1]:
            bad.append('%s_L%s source hash mismatch' % (m[0], m[1]))
        if sha(os.path.join(outdir, m[10])) != m[11]:
            bad.append('%s_L%s output changed after writing' % (m[0], m[1]))
    if bad:
        print('POST-CHECK FAILED'); [print(' -', b) for b in bad]; return 3
    print('pages %d   strips %d   one image per page   no overwrite' % (len(pages), len(man)))
    for p in pages:
        print('  %-6s %s  %s  -> %d strips' % (p, imgs[p][0], imgs[p][1][:16], sum(1 for m in man if m[0] == p)))
    print('manifest %s  %s' % (mpath, sha(mpath)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
