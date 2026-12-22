# -*- coding: utf-8 -*-
"""4.5/3.5 — do the margin marks of f115v align with the text lines?"""
import sys, json
import numpy as np
from PIL import Image

T_TEXT = 150
T_STAR = 90
EDGE_TOP, EDGE_BOT = 120, 150

def load(p):
    return np.asarray(Image.open(p).convert('L'), dtype=np.uint8)

def line_centres(a):
    h, w = a.shape
    x0, x1 = int(0.20 * w), int(0.85 * w)
    strip = (a[:, x0:x1] < T_TEXT).sum(axis=1).astype(float)
    s = np.convolve(strip, np.ones(5) / 5, mode='same')
    z = s[EDGE_TOP:h - EDGE_BOT] - np.median(s[EDGE_TOP:h - EDGE_BOT])
    ac = np.correlate(z, z, 'full')[len(z) - 1:]
    ac[:20] = 0
    pitch = int(np.argmax(ac[20:200])) + 20
    best = None
    for ph in range(pitch):
        idx = np.arange(ph, len(z), pitch)
        v = z[idx].sum()
        if best is None or v > best[0]:
            best = (v, ph)
    ph = best[1]
    lines = [EDGE_TOP + ph + k * pitch for k in range(len(z) // pitch + 1)
             if EDGE_TOP + ph + k * pitch < h - EDGE_BOT]
    return lines, pitch, ph

def star_centres(a):
    h, w = a.shape
    x0, x1 = int(0.10 * w), int(0.17 * w)
    strip = (a[:, x0:x1] < T_STAR).sum(axis=1).astype(float)
    on = strip > 3
    on[:EDGE_TOP] = False; on[h - EDGE_BOT:] = False
    groups = []; i = 0; gap = 0
    while i < h:
        if on[i]:
            j = i; gap = 0
            while j < h and (on[j] or gap < 8):
                if on[j]: gap = 0
                else: gap += 1
                j += 1
            if 12 <= (j - i) <= 60:
                groups.append(int((i + j - 1) / 2))
            i = j; gap = 0
        else:
            i += 1
    return groups

def score(stars, lines):
    if len(lines) < 2 or len(stars) < 1:
        return None
    L = np.array(sorted(lines), dtype=float)
    mids = (L[:-1] + L[1:]) / 2.0
    dl = np.array([np.min(np.abs(L - s)) for s in stars])
    dm = np.array([np.min(np.abs(mids - s)) for s in stars])
    return float(np.mean(dm - dl)), float(np.mean(dl)), float(np.mean(dm))

def main(path):
    a = load(path)
    lines, pitch, phase = line_centres(a)
    stars = star_centres(a)
    obs = score(stars, lines)
    rng = np.random.default_rng(20261222)
    null = []
    for _ in range(999):
        rs = rng.uniform(min(lines), max(lines), len(stars))
        s = score(rs, lines)
        if s:
            null.append(s[0])
    null = np.array(null)
    out = dict(page='f115v', image=path, pitch=pitch, phase=phase,
               n_lines=len(lines), first_line=lines[0], last_line=lines[-1],
               n_stars=len(stars), star_centres=stars,
               mean_d_line=round(obs[1], 2), mean_d_mid=round(obs[2], 2),
               statistic=round(obs[0], 2),
               null_median=round(float(np.median(null)), 2),
               null_q025=round(float(np.quantile(null, 0.025)), 2),
               null_q975=round(float(np.quantile(null, 0.975)), 2),
               p_upper=round(float((null >= obs[0]).mean()), 4),
               p_lower=round(float((null <= obs[0]).mean()), 4))
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main(sys.argv[1])
