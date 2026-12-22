# -*- coding: utf-8 -*-
"""Count red-centred stars in the left margin of f115v at native resolution."""
import sys, json
import numpy as np
from PIL import Image

def run(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im, dtype=np.int16)
    h, w, _ = a.shape
    x0, x1 = int(0.056 * w), int(0.23 * w)
    band = a[:, x0:x1, :]
    R, G, B = band[:, :, 0], band[:, :, 1], band[:, :, 2]
    red = (R - np.maximum(G, B) > 25) & (R > 80)
    rows = red.sum(axis=1)
    on = rows > 2
    groups = []; i = 0; gap = 0
    while i < h:
        if on[i]:
            j = i; gap = 0
            while j < h and (on[j] or gap < 10):
                if on[j]: gap = 0
                else: gap += 1
                j += 1
            px = int(red[i:j].sum())
            if px >= 40:
                groups.append(dict(y0=int(i), y1=int(j), y=int((i + j) // 2), pixels=px))
            i = j; gap = 0
        else:
            i += 1
    return dict(image=path, size=[w, h], x_band=[x0, x1],
                red_pixels_total=int(red.sum()), n_red_clusters=len(groups), clusters=groups)

if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1]), ensure_ascii=False, indent=1))
