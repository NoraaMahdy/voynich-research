#!/usr/bin/env python3
"""heldout_strips.py - ruler strips for the held-out lines, from explicit boxes.

Same crop/scale/tile/ruler layout as ideas/2026-12-26/shape-table-from-images/regen_strips.py,
but the band comes from boxes.csv (page,line,ytop,ybot,x0,x1) instead of bands.csv.

usage: python3 heldout_strips.py boxes.csv PAGE_full.jpg OUTDIR
"""
import csv, os, sys
from PIL import Image, ImageDraw

SCALE = 2.2
TILE = 760
PAD = 6

def strip(im, x0, x1, ytop, ybot, out):
    W, H = im.size
    yt = max(0, ytop - PAD); yb = min(H, ybot + PAD)
    xa = max(0, x0 - 40); xb = min(W, x1 + 40)
    crop = im.crop((xa, yt, xb, yb))
    crop = crop.resize((int(crop.width * SCALE), int(crop.height * SCALE)), Image.LANCZOS)
    tiles = [crop.crop((i, 0, min(i + TILE, crop.width), crop.height)) for i in range(0, crop.width, TILE)]
    TW = max(t.width for t in tiles); TH = crop.height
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
    boxes, img, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    im = Image.open(img).convert('L')
    n = 0
    for r in csv.DictReader(open(boxes, newline='')):
        if r['page'] != os.path.splitext(os.path.basename(img))[0]:
            continue
        out = os.path.join(outdir, '%s_L%s.png' % (r['page'], r['line']))
        strip(im, int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot']), out)
        print(out); n += 1
    print('%d strips from %s' % (n, img))

if __name__ == '__main__':
    main()
