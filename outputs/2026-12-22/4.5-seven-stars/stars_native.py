# -*- coding: utf-8 -*-
"""4.5 re-test at native resolution: all 13 marks, and the 7 red-centred ones.
Same statistic and same 999-draw null as PROTOCOL.md; star centres come from the visual
count on the two native-resolution crops (recorded in RESULT-NATIVE.md)."""
import json
import numpy as np
from PIL import Image

T_TEXT = 150
EDGE_TOP, EDGE_BOT = 150, 200

ALL13 = [280, 545, 695, 890, 1065, 1310, 1490, 1665, 1910, 2125, 2325, 2480, 2695]
RED7 = [280, 695, 1065, 1490, 1910, 2325, 2695]

def line_centres(path):
    a = np.asarray(Image.open(path).convert('L'), dtype=np.uint8)
    h, w = a.shape
    x0, x1 = int(0.20 * w), int(0.85 * w)
    strip = (a[:, x0:x1] < T_TEXT).sum(axis=1).astype(float)
    s = np.convolve(strip, np.ones(5) / 5, mode='same')
    z = s[EDGE_TOP:h - EDGE_BOT] - np.median(s[EDGE_TOP:h - EDGE_BOT])
    ac = np.correlate(z, z, 'full')[len(z) - 1:]
    ac[:20] = 0
    pitch = int(np.argmax(ac[20:200])) + 20
    best = max(((z[np.arange(ph, len(z), pitch)].sum(), ph) for ph in range(pitch)))
    ph = best[1]
    lines = [EDGE_TOP + ph + k * pitch for k in range(len(z) // pitch + 1)
             if EDGE_TOP + ph + k * pitch < h - EDGE_BOT]
    return lines, pitch, h, w

def stat(stars, lines):
    L = np.array(sorted(lines), dtype=float)
    mids = (L[:-1] + L[1:]) / 2.0
    dl = np.array([np.min(np.abs(L - s)) for s in stars])
    dm = np.array([np.min(np.abs(mids - s)) for s in stars])
    return float(np.mean(dm - dl)), float(np.mean(dl))

def test(stars, lines, reps=999, seed=20261222):
    obs, mdl = stat(stars, lines)
    rng = np.random.default_rng(seed)
    null = [stat(rng.uniform(min(lines), max(lines), len(stars)), lines)[0] for _ in range(reps)]
    null = np.array(null)
    return dict(n=len(stars), statistic=round(obs, 2), mean_d_line=round(mdl, 2),
                null_median=round(float(np.median(null)), 2),
                null_q025=round(float(np.quantile(null, .025)), 2),
                null_q975=round(float(np.quantile(null, .975)), 2),
                p_upper=round(float((null >= obs).mean()), 4),
                p_lower=round(float((null <= obs).mean()), 4))

def spacing(stars, reps=999, seed=20261222):
    s = np.array(sorted(stars), dtype=float)
    gaps = np.diff(s)
    cv = float(gaps.std() / gaps.mean())
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(reps):
        r = np.sort(rng.uniform(s.min(), s.max(), len(s)))
        g = np.diff(r)
        null.append(g.std() / g.mean())
    null = np.array(null)
    return dict(n=len(s), mean_gap=round(float(gaps.mean()), 1),
                sd_gap=round(float(gaps.std()), 1), cv=round(cv, 4),
                null_cv_median=round(float(np.median(null)), 4),
                p_regular=round(float((null <= cv).mean()), 4))

def main(path):
    lines, pitch, h, w = line_centres(path)
    out = dict(image=path, size=[w, h], pitch=pitch, n_lines=len(lines),
               first_line=lines[0], last_line=lines[-1],
               all13=test(ALL13, lines), red7=test(RED7, lines),
               spacing_all13=spacing(ALL13), spacing_red7=spacing(RED7))
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    import sys
    main(sys.argv[1])
