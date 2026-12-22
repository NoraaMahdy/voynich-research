#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
shape_features.py — 4.6 descriptive column: measured shape features for each symbol of the
closed inventory, taken from the published EVA character chart.

Basis:
  inventory : the 26 symbols of outputs/2026-12-22/4.6-letter-table/letters.csv
              (25 lowercase letters + one capital I), verified separately in verify_letters.py
  glyphs    : the EVA Alphabet Font v2 Reference, G. Landini 1997-2004,
              https://www.voynich.nu/hist/gabriel/eva2_reference.pdf, page 1,
              rendered at 600 dpi. Each glyph is cut from its cell in the BASIC EVA CHARACTERS
              table; the capital I is cut from the Capitalised EVA column of the same row.

Features, all computed by code from the binarised cell (no hand-written values):
  components   number of connected ink components (strokes that do not touch)
  holes        number of enclosed background regions
  ink_ratio    ink pixels / bounding-box area
  aspect       bounding-box width / height
  height_frac  bounding-box height / cell inner height
  sym_v        IoU of the glyph with its mirror image (vertical-axis symmetry)
  sym_h        IoU of the glyph with its vertical flip (horizontal-axis symmetry)
  cent_y       ink centroid height inside the cell, 0 = top, 1 = bottom
  endpoints    skeleton pixels with exactly one skeleton neighbour
  branches     skeleton pixels with three or more skeleton neighbours
  skeleton     Zhang-Suen thinning, 40 iterations

Outputs: data/glyph-features.csv, results/shape-distinctness.json, crops/<char>.png
Run: python3 shape_features.py --chart /downloads/eva/big-1.png [--letters PATH]
"""
import argparse
import csv
import json
import os
import re

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
OUTDIR = os.path.join(ROOT, 'results')
DATADIR = os.path.join(ROOT, 'data')
CROPDIR = os.path.join(ROOT, 'crops')
ORDER = ["'", 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n',
         'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'x', 'y', 'z']
INVENTORY = list('abcdefghijklmnopqrstuvxyz') + ['I']


def find_upward(rel, arg=None):
    if arg:
        return arg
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


def rules(binary, axis):
    """positions of long dark runs: horizontal rules (axis=0) or vertical rules (axis=1)"""
    prof = binary.sum(axis=1 if axis == 0 else 0)
    span = binary.shape[1] if axis == 0 else binary.shape[0]
    idx = np.where(prof > 0.55 * span)[0]
    groups, cur = [], []
    for i in idx:
        if cur and i - cur[-1] <= 2:
            cur.append(i)
        else:
            if cur:
                groups.append(int(np.mean(cur)))
            cur = [i]
    if cur:
        groups.append(int(np.mean(cur)))
    return groups


def zhang_suen(img):
    """thin a boolean image; returns the skeleton"""
    I = img.copy()
    changed = True
    it = 0
    while changed and it < 40:
        changed = False
        it += 1
        for step in (0, 1):
            P = np.pad(I, 1)
            p2 = P[:-2, 1:-1]; p3 = P[:-2, 2:]; p4 = P[1:-1, 2:]; p5 = P[2:, 2:]
            p6 = P[2:, 1:-1]; p7 = P[2:, :-2]; p8 = P[1:-1, :-2]; p9 = P[:-2, :-2]
            B = (p2.astype(int) + p3 + p4 + p5 + p6 + p7 + p8 + p9)
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            A = sum(((seq[k].astype(int) == 0) & (seq[k + 1].astype(int) == 1)).astype(int)
                    for k in range(8))
            if step == 0:
                cond = (I & (B >= 2) & (B <= 6) & (A == 1) & ~(p2 & p4 & p6) & ~(p4 & p6 & p8))
            else:
                cond = (I & (B >= 2) & (B <= 6) & (A == 1) & ~(p2 & p4 & p8) & ~(p2 & p6 & p8))
            if cond.any():
                I = I & ~cond
                changed = True
    return I


def neighbours_count(skel):
    P = np.pad(skel.astype(int), 1)
    s = np.zeros_like(skel, dtype=int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            s += P[1 + dy:1 + dy + skel.shape[0], 1 + dx:1 + dx + skel.shape[1]]
    return s


def glyph_mask(sub):
    """keep the glyph: drop components touching the cell edge and specks below 10 px"""
    lab, n = ndimage.label(sub, structure=np.ones((3, 3)))
    keep = np.zeros_like(sub)
    h, w = sub.shape
    for i in range(1, n + 1):
        comp = lab == i
        area = int(comp.sum())
        if area < 10:
            continue
        ys, xs = np.nonzero(comp)
        if ys.min() <= 0 or xs.min() <= 0 or ys.max() >= h - 1 or xs.max() >= w - 1:
            continue
        keep |= comp
    return keep


def features(mask, cell_h):
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    filled = ndimage.binary_fill_holes(mask)
    holes_lab, n_holes = ndimage.label(filled & ~mask, structure=np.ones((3, 3)))
    ys, xs = np.nonzero(mask)
    h = ys.max() - ys.min() + 1
    w = xs.max() - xs.min() + 1
    bbox = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    ink = mask.sum()
    mir = bbox[:, ::-1]
    inter = (bbox & mir).sum()
    union = (bbox | mir).sum()
    flip = bbox[::-1, :]
    inter2 = (bbox & flip).sum()
    union2 = (bbox | flip).sum()
    skel = zhang_suen(bbox)
    nb = neighbours_count(skel)
    endpoints = int(((skel) & (nb == 1)).sum())
    branches = int(((skel) & (nb >= 3)).sum())
    return {'components': int(n), 'holes': int(n_holes),
            'ink_ratio': round(float(ink) / (h * w), 4),
            'aspect': round(float(w) / h, 4),
            'height_frac': round(float(h) / cell_h, 4),
            'sym_v': round(float(inter) / union, 4) if union else 0.0,
            'sym_h': round(float(inter2) / union2, 4) if union2 else 0.0,
            'cent_y': round(float(ys.mean()) / cell_h, 4),
            'endpoints': endpoints, 'branches': branches,
            'skeleton_px': int(skel.sum()), 'ink_px': int(ink), 'bbox': [int(w), int(h)]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chart', required=True)
    ap.add_argument('--letters', default=None)
    args = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(DATADIR, exist_ok=True)
    os.makedirs(CROPDIR, exist_ok=True)
    inv_path = find_upward(os.path.join('outputs', '2026-12-22', '4.6-letter-table', 'letters.csv'),
                           args.letters)
    inventory = [r['char'] for r in csv.DictReader(open(inv_path, encoding='utf-8'))]

    img = Image.open(args.chart).convert('L')
    a = np.asarray(img)
    binimg = a < 100
    # the table lives in the left third of the page
    left = binimg[:, :int(0.42 * a.shape[1])]
    hs = rules(left, 0)
    vs = rules(binimg, 1)
    vs = [v for v in vs if v < 0.42 * a.shape[1]]
    if len(hs) < 10 or len(vs) < 3:
        raise SystemExit('grid not detected: %d rows, %d cols' % (len(hs), len(vs)))
    # the basic-characters block: rows between the first two rules that carry the 26 glyph rows
    cells = []
    for i in range(len(hs) - 1):
        top, bot = hs[i], hs[i + 1]
        if bot - top < 40:
            continue
        cells.append((top, bot))
    # EVA glyph column = the second column of the basic table (first is empty)
    colx = vs[1], vs[2] if len(vs) > 2 else (vs[0], vs[1])
    colx = (vs[1], vs[2])
    rows = []
    for (top, bot) in cells:
        sub = binimg[top + 12:bot - 12, colx[0] + 12:colx[1] - 12]
        if sub.size == 0:
            continue
        if sub.sum() < 30:
            rows.append(None)
            continue
        rows.append((top, bot, sub))
    # map the 26 glyph rows in reading order
    # drop header rows: a row whose ink spans more than 150 px is table text, not a glyph
    def width_of(sub):
        ys, xs = np.nonzero(sub)
        return (xs.max() - xs.min() + 1) if len(xs) else 0
    glyph_rows = [r for r in rows if r is not None and width_of(r[2]) <= 150]
    if len(glyph_rows) < 26:
        raise SystemExit('found only %d glyph cells' % len(glyph_rows))
    result = {}
    for ch, (top, bot, sub) in zip(ORDER, glyph_rows):
        if ch == "'":
            continue
        gm = glyph_mask(sub)
        if gm.sum() < 10:
            continue
        feats = features(gm, sub.shape[0])
        result[ch] = feats
        ys, xs = np.nonzero(gm)
        crop = sub[max(0, ys.min() - 8):ys.max() + 9, max(0, xs.min() - 8):xs.max() + 9]
        Image.fromarray((~crop * 255).astype(np.uint8)).resize(
            (crop.shape[1] * 3, crop.shape[0] * 3), Image.LANCZOS).save(
            os.path.join(CROPDIR, '%s.png' % ch))
    # capitalised I: third column, same row as i
    # capitalised I: in the row of 'i', the largest ink blob to the right of the EVA column
    irow = glyph_rows[ORDER.index('i')]
    top, bot = irow[0], irow[1]
    right = binimg[top + 12:bot - 12, colx[1] + 12:int(0.42 * a.shape[1])]
    lab, n = ndimage.label(right, structure=np.ones((3, 3)))
    best = None
    for i in range(1, n + 1):
        comp = lab == i
        area = int(comp.sum())
        if area < 30:
            continue
        if best is None or area > best[0]:
            best = (area, comp)
    if best is not None:
        gm = best[1]
        result['I'] = features(gm, right.shape[0])
        ys, xs = np.nonzero(gm)
        crop = right[max(0, ys.min() - 8):ys.max() + 9, max(0, xs.min() - 8):xs.max() + 9]
        Image.fromarray((~crop * 255).astype(np.uint8)).resize(
            (crop.shape[1] * 3, crop.shape[0] * 3), Image.LANCZOS).save(
            os.path.join(CROPDIR, 'I.png'))
    missing = [c for c in inventory if c not in result]
    keys = ['components', 'holes', 'ink_ratio', 'aspect', 'height_frac', 'sym_v', 'sym_h',
            'cent_y', 'endpoints', 'branches']
    with open(os.path.join(DATADIR, 'glyph-features.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['char'] + keys)
        for ch in inventory:
            if ch in result:
                w.writerow([ch] + [result[ch][k] for k in keys])
    # pairwise distinctness on the measured vector
    chars = [c for c in inventory if c in result]
    vec = {c: [result[c][k] for k in keys] for c in chars}
    pairs = []
    for i in range(len(chars)):
        for j in range(i + 1, len(chars)):
            a1, b1 = chars[i], chars[j]
            d = sum(1 for x, y in zip(vec[a1], vec[b1]) if x != y)
            pairs.append((d, a1, b1))
    pairs.sort()
    collisions = [p for p in pairs if p[0] == 0]
    nearest = {}
    for c in chars:
        cand = [p for p in pairs if c in (p[1], p[2])]
        cand.sort()
        nearest[c] = {'nearest': cand[0][2] if cand[0][1] == c else cand[0][1],
                      'differing_features': cand[0][0]}
    res = {'inventory': inventory, 'measured': chars, 'missing': missing,
           'features': keys, 'values': {c: result[c] for c in chars},
           'distinct_vectors': len({tuple(vec[c]) for c in chars}),
           'collisions': collisions, 'nearest_neighbour': nearest,
           'min_distance': pairs[0][0] if pairs else None,
           'closest_pair': pairs[0][1:] if pairs else None}
    with open(os.path.join(OUTDIR, 'shape-distinctness.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print('measured', len(chars), 'of', len(inventory), '| missing', missing)
    print('distinct feature vectors', res['distinct_vectors'], '| collisions', len(collisions))
    print('closest pair', res['closest_pair'], 'distance', res['min_distance'])
    for c in chars:
        v = result[c]
        print('%-2s comp=%d holes=%d ink=%.3f asp=%.2f h=%.2f symv=%.2f symh=%.2f cy=%.2f end=%d br=%d'
              % (c, v['components'], v['holes'], v['ink_ratio'], v['aspect'], v['height_frac'],
                 v['sym_v'], v['sym_h'], v['cent_y'], v['endpoints'], v['branches']))


if __name__ == '__main__':
    main()
