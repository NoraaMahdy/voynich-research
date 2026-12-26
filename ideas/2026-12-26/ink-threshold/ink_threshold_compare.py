#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ink_threshold_compare.py — مقارنة تلات طرق لفصل الحبر عن البرشمان.

الطرق:
  A) Otsu عام لكل صفحة (عتبة واحدة من هيستوجرام الصفحة).
  B) عتبة تكيفية محلية (Sauvola، نافذة ٥١ بكسل، k=0.2).
  C) فصل بلون البرشمان: لون البرشمان يتقدّر من الصفحة نفسها (وسيط أفتح ٤٠٪)،
     والحبر = بكسلات بعيدة عنه بمسافة أكبر من ٣×MAD لتوزيع المسافة عند نفس البكسلات الفاتحة.

مفيش حكم على المخطوط. المخرج: نسبة بكسلات «حبر» لكل صفحة لكل طريقة،
وتشتّت النسب بين الصفحات، وارتباطها بسطوع الورقة.
"""
import argparse, hashlib, json, os, re, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def read_inventory(path):
    """يقرا جدول الكانفس من IMAGE-INVENTORY.md: id, file, sha256, url, pages, section."""
    rows = []
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| '):
            continue
        f = [x.strip() for x in line.split('|')]
        if len(f) < 15 or not re.fullmatch(r'\d+', f[1]):
            continue
        cid, url = f[3], f[12]
        sha = f[7].strip('`')
        if not re.fullmatch(r'[0-9a-f]{64}', sha) or 'iiif/2/' not in url:
            continue
        rows.append({'idx': int(f[1]), 'label': f[2], 'id': int(cid),
                     'file': f[8].strip('`'), 'sha256': sha, 'url': url,
                     'pages': f[9], 'section': f[10]})
    return rows


def load_gray_rgb(path, max_width=0):
    im = Image.open(path).convert('RGB')
    if max_width and im.width > max_width:
        h = int(round(im.height * max_width / im.width))
        im = im.resize((max_width, h), Image.BILINEAR)
    rgb = np.asarray(im, dtype=np.uint8)
    gray = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]).astype(np.float32)
    return gray, rgb


def otsu_threshold(gray):
    hist, _ = np.histogram(gray, bins=256, range=(0, 255))
    hist = hist.astype(np.float64)
    total = hist.sum()
    if total == 0:
        return 128.0
    omega = np.cumsum(hist) / total
    mu = np.cumsum(hist * np.arange(256)) / total
    mu_t = mu[-1]
    denom = omega * (1.0 - omega)
    denom[denom == 0] = 1e-12
    sigma_b = (mu_t * omega - mu) ** 2 / denom
    return float(np.argmax(sigma_b))


def box_mean_std(gray, win):
    """متوسط وانحراف محليين عبر صور تكاملية (سريع، بلا مكتبات إضافية)."""
    pad = win // 2
    g = np.pad(gray, pad, mode='reflect')
    c1 = np.cumsum(np.cumsum(g, axis=0), axis=1)
    c2 = np.cumsum(np.cumsum(g * g, axis=0), axis=1)
    c1 = np.pad(c1, ((1, 0), (1, 0)))
    c2 = np.pad(c2, ((1, 0), (1, 0)))
    H, W = gray.shape
    def window_sum(c):
        return (c[win:win + H, win:win + W] - c[0:H, win:win + W]
                - c[win:win + H, 0:W] + c[0:H, 0:W])
    n = float(win * win)
    mean = window_sum(c1) / n
    var = np.maximum(window_sum(c2) / n - mean * mean, 0)
    return mean.astype(np.float32), np.sqrt(var).astype(np.float32)


def method_otsu(gray, rgb):
    t = otsu_threshold(gray)
    return gray < t, {'threshold': t}


def method_sauvola(gray, rgb, win=51, k=0.2, R=128.0):
    mean, std = box_mean_std(gray, win)
    thr = mean * (1.0 + k * (std / R - 1.0))
    return gray < thr, {'win': win, 'k': k, 'R': R}


def method_parchment_color(gray, rgb, frac=0.40):
    """لون البرشمان من الصفحة نفسها، والفصل بمسافة لونية + عتبة Otsu على خريطة المسافة.

    الفكرة: البرشمان لونه ثابت تقريبًا جوه الصفحة، والحبر بيبعد عنه في المسافة اللونية.
    العتبة بتتحدد من توزيع المسافة نفسه (وضعين: نسيج البرشمان والحبر)، مش من سطوع الصفحة.
    """
    px = rgb.reshape(-1, 3).astype(np.float32)
    g = gray.reshape(-1)
    cut = np.quantile(g, 1.0 - frac)
    bright = px[g >= cut]
    parch = np.median(bright, axis=0)
    d_all = np.sqrt(((px - parch) ** 2).sum(axis=1))
    d = d_all.reshape(gray.shape)
    # Otsu على خريطة المسافة (بمقياس 0..255 للهيستوجرام)
    dmax = float(d.max()) or 1.0
    dn = d * (255.0 / dmax)
    t = otsu_threshold(dn)
    thr = t * (dmax / 255.0)
    ink = d > thr
    return ink, {'parchment_rgb': [round(float(x), 2) for x in parch],
                 'distance_threshold': round(float(thr), 3),
                 'max_distance': round(dmax, 3)}


def method_fixed160(gray, rgb, thr=160.0):
    """الطريقة الحالية في المستودع: عتبة رمادية ثابتة ١٦٠ على كل الصفحات."""
    return gray < thr, {'threshold': thr}


METHODS = {'fixed160': method_fixed160, 'otsu': method_otsu, 'sauvola': method_sauvola, 'parchment_color': method_parchment_color}


def pearson(x, y):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    if x.std() == 0 or y.std() == 0:
        return 0.0
    return float(((x - x.mean()) * (y - y.mean())).mean() / (x.std() * y.std()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--inventory', default='inputs/images/IMAGE-INVENTORY.md')
    ap.add_argument('--cache', default='/tmp/ink-cache')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--max-width', type=int, default=1000)
    ap.add_argument('--only-sections', default='')
    ap.add_argument('--only-cached', action='store_true')
    ap.add_argument('--json-out', default='result-ink-threshold.json')
    ap.add_argument('--md-out', default='RESULT-ink-threshold.md')
    args = ap.parse_args()

    rows = read_inventory(args.inventory)
    if args.only_sections:
        keep = set(args.only_sections.split(','))
        rows = [r for r in rows if r['section'] in keep]
    if args.limit:
        rows = rows[:args.limit]
    os.makedirs(args.cache, exist_ok=True)
    rows = [r for r in rows if not r['label'].startswith('[')]   # أغلفة/كعب/جوانب مش صفحات
    if args.only_cached:
        rows = [r for r in rows if os.path.exists(os.path.join(args.cache, r['file']))]

    per = []
    for r in rows:
        p = os.path.join(args.cache, r['file'])
        if not os.path.exists(p) or sha256_file(p) != r['sha256']:
            import urllib.request
            urllib.request.urlretrieve(r['url'], p)
            got = sha256_file(p)
            if got != r['sha256']:
                raise SystemExit(f"sha mismatch {r['file']}: {got} != {r['sha256']}")
        gray, rgb = load_gray_rgb(p, args.max_width)
        rec = {'id': r['id'], 'label': r['label'], 'section': r['section'],
               'file': r['file'], 'width': int(gray.shape[1]), 'height': int(gray.shape[0]),
               'mean_brightness': round(float(gray.mean()), 3),
               'median_brightness': round(float(np.median(gray)), 3)}
        for name, fn in METHODS.items():
            ink, meta = fn(gray, rgb)
            rec[name] = {'ink_fraction': round(float(ink.mean()), 6), **meta}
        per.append(rec)
        print(f"{r['label']:<40} bright={rec['mean_brightness']:6.1f} "
              f"otsu={rec['otsu']['ink_fraction']:.4f} sauvola={rec['sauvola']['ink_fraction']:.4f} "
              f"color={rec['parchment_color']['ink_fraction']:.4f}", flush=True)

    summary = {}
    bright = [p['mean_brightness'] for p in per]
    for name in METHODS:
        fr = [p[name]['ink_fraction'] for p in per]
        a = np.array(fr)
        summary[name] = {
            'n_pages': len(fr),
            'mean': round(float(a.mean()), 6),
            'sd': round(float(a.std(ddof=1)), 6) if len(fr) > 1 else 0.0,
            'cv': round(float(a.std(ddof=1) / a.mean()), 6) if len(fr) > 1 and a.mean() else 0.0,
            'min': round(float(a.min()), 6), 'max': round(float(a.max()), 6),
            'ratio_max_min': round(float(a.max() / a.min()), 4) if a.min() else None,
            'pearson_r_with_brightness': round(pearson(fr, bright), 4),
        }
    out = {'inventory': args.inventory, 'analysis_max_width': args.max_width, 'n_canvases': len(per),
           'methods': list(METHODS), 'summary': summary, 'pages': per}
    json.dump(out, open(args.json_out, 'w'), ensure_ascii=False, indent=1)
    print('\nSUMMARY')
    for name, s in summary.items():
        print(f"  {name:<16} mean={s['mean']:.4f} cv={s['cv']:.4f} "
              f"min={s['min']:.4f} max={s['max']:.4f} r_bright={s['pearson_r_with_brightness']:+.3f}")


if __name__ == '__main__':
    main()
