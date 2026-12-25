#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H7-c — قص شرائط الهوامش + حد الجَدْلة + تقسيم الألواح. **مفيش عدّ ومفيش حساب هنا.**

بيعمل اللي في §٤ و§٤-ب و§٥ من PROTOCOL-h7c.md:
  - أربع شرائط هوامش بمقاسات ثابتة، بمقياس ١:١، مقسّمة لسِجِلات ≤ ١٥٠٠ بكسل بتراكب ١٠٠.
  - صفحة كاملة بمقياس ٠٫٥٥.
  - حد الجَدْلة: على ناحية الجَدْلة (يمين للـverso، شمال للـrecto) الشريط الخارجي ٨٪ من العرض
    بيتعتم (× ٠٫٣٥) وبيترسم عليه خط ٢ بكسل — لأنه شريط الورقة اللي قصادها، مش الصفحة دي.
  - §٤-ب: الكانفس اللي بيخدم أكتر من صفحة (ليبل «A and B» أو «A (part) B») بيتقسم بعرض متساوي
    على عدد الصفحات اللي في الليبل، بالترتيب من الشمال لليمين. مقاسات §٤ بتتطبق على اللوح نفسه،
    والتعتيم وخط الجَدْلة بيتشالوا خالص (حد اللوح هو الحد).

الاستخدام:
  python3 make_strips.py --page f115v --images-dir /tmp/h7c-images --out-dir /tmp/h7c-strips
"""
import argparse
import json
import os
import re
import urllib.request

import numpy as np
from PIL import Image, ImageDraw

MANIFEST_URL = "https://collections.library.yale.edu/manifests/2002046"
IIIF = "https://collections.library.yale.edu/iiif/2/%s/full/full/0/default.jpg"
UA = {"User-Agent": "voynich-research/1.0 (H7-c protocol run)"}
SEG = 1500
OVERLAP = 100
WHOLE_SCALE = 0.55
GUTTER_FRAC = 0.08
DIM = 0.35
PAGE_RE = re.compile(r"(?<![\d-])(\d+[rv]\d*)(?![\d])")


def manifest(cache):
    path = os.path.join(cache, "manifest.json")
    if not os.path.exists(path):
        req = urllib.request.Request(MANIFEST_URL, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as r:
            open(path, "wb").write(r.read())
    return json.load(open(path, encoding="utf-8"))


def label_of(c):
    lab = c.get("label")
    if isinstance(lab, dict):
        lab = lab.get("none") or list(lab.values())[0]
    if isinstance(lab, list):
        lab = lab[0]
    return str(lab)


def pages_of(label):
    """§٤-ب: أسماء الصفحات اللي الكانفس بيخدمها، بترتيب ظهورها في الليبل، من غير تكرار."""
    out = []
    for m in PAGE_RE.findall(label):
        if m not in out:
            out.append(m)
    return out


def base_page(page):
    """§٤-ب: صفوف زي f70r2 و f89r1 = قسم تاني على نفس الصفحة، مش لوح تاني."""
    want = page[1:] if page.startswith("f") else page
    return re.sub(r"\d+$", "", want) if re.search(r"[rv]\d+$", want) else want


def find_canvas(m, page):
    want = base_page(page)
    for c in m["items"]:
        lab = label_of(c)
        pgs = pages_of(lab)
        if want in pgs:
            body = c["items"][0]["items"][0]["body"]
            svc = body.get("service") or []
            if isinstance(svc, dict):
                svc = [svc]
            iid = None
            if svc:
                sid = str(svc[0].get("id") or svc[0].get("@id") or "")
                iid = sid.rstrip("/").split("/")[-1]
            rec = dict(label=lab, iiif_id=iid or str(c["id"]).rstrip("/").split("/")[-1],
                       width=int(body["width"]), height=int(body["height"]),
                       pages=pgs, panel_index=pgs.index(want), panels=len(pgs))
            return rec
    raise SystemExit("الصفحة %s مش موجودة في المانيفست" % page)


def gutter_side(label):
    """§٥: verso ⇒ الجَدْلة يمين · recto ⇒ شمال. أول توكن في اللافتة."""
    tok = label.split()[0].lower()
    if tok.endswith("v"):
        return "right"
    if tok.endswith("r"):
        return "left"
    raise SystemExit("لافتة مش معروف ناحيتها: %r" % label)


def fetch(rec, cache):
    path = os.path.join(cache, "%s.jpg" % rec["iiif_id"])
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        req = urllib.request.Request(IIIF % rec["iiif_id"], headers=UA)
        with urllib.request.urlopen(req, timeout=300) as r:
            open(path, "wb").write(r.read())
    w, h = Image.open(path).size
    if (w, h) != (rec["width"], rec["height"]):
        raise SystemExit("مقاس %s مش مطابق للمانيفست: %dx%d" % (rec["label"], w, h))
    return path


def cut_and_dim(im, side):
    """§٥ (صفحة واحدة بس): بيرجع (صورة معتمة بره حد الجَدْلة, إحداثي الحد)."""
    W, H = im.size
    arr = np.asarray(im).astype(np.float32)
    if side == "right":
        x_cut = int(round((1.0 - GUTTER_FRAC) * W))
        arr[:, x_cut:] *= DIM
    else:
        x_cut = int(round(GUTTER_FRAC * W))
        arr[:, :x_cut] *= DIM
    return Image.fromarray(arr.astype(np.uint8)), x_cut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True)
    ap.add_argument("--images-dir", default="/tmp/h7c-images")
    ap.add_argument("--out-dir", default="/tmp/h7c-strips")
    a = ap.parse_args()
    os.makedirs(a.images_dir, exist_ok=True)
    os.makedirs(a.out_dir, exist_ok=True)

    rec = find_canvas(manifest(a.images_dir), a.page)
    path = fetch(rec, a.images_dir)
    im = Image.open(path).convert("RGB")
    W, H = im.size
    multi = rec["panels"] > 1

    if multi:
        # §٤-ب: تقسيم متساوي بعرض اللوح، بالترتيب، ومن غير تعتيم ولا خط جَدْلة.
        n, k = rec["panels"], rec["panel_index"]
        px0 = int(round(W * k / n))
        px1 = int(round(W * (k + 1) / n))
        marked, x_cut, side = im, None, None
        pw = px1 - px0
        boxes = {
            "left": (0, H, px0, px0 + int(round(0.22 * pw))),
            "right": (0, H, px0 + int(round(0.78 * pw)), px1),
            "top": (0, int(round(0.10 * H)), px0, px1),
            "bottom": (int(round(0.90 * H)), H, px0, px1),
        }
    else:
        side = gutter_side(rec["label"])
        marked, x_cut = cut_and_dim(im, side)
        px0, px1 = 0, W
        boxes = {
            "left": (0, H, 0, int(round(0.22 * W))),
            "right": (0, H, int(round(0.78 * W)), W),
            "top": (0, int(round(0.10 * H)), 0, W),
            "bottom": (int(round(0.90 * H)), H, 0, W),
        }

    made = []
    for name, (y0, y1, x0, x1) in boxes.items():
        crop = marked.crop((x0, y0, x1, y1))
        draw = ImageDraw.Draw(crop)
        if x_cut is not None and x0 <= x_cut < x1:
            draw.line([(x_cut - x0, 0), (x_cut - x0, crop.height - 1)], fill=(0, 200, 0), width=2)
        long_axis = crop.height if name in ("left", "right") else crop.width
        step = SEG - OVERLAP
        starts = list(range(0, max(1, long_axis - OVERLAP), step)) or [0]
        for k, s in enumerate(starts):
            e = min(long_axis, s + SEG)
            seg = crop.crop((0, s, crop.width, e)) if name in ("left", "right") \
                else crop.crop((s, 0, e, crop.height))
            out = os.path.join(a.out_dir, "%s_%s_%02d.png" % (a.page, name, k))
            seg.save(out)
            made.append(dict(view=name, segment=k, offset=s, size=list(seg.size), path=out))
            if e >= long_axis:
                break
    whole = marked.resize((int(W * WHOLE_SCALE), int(H * WHOLE_SCALE)), Image.LANCZOS)
    out = os.path.join(a.out_dir, "%s_whole.png" % a.page)
    whole.save(out)
    made.append(dict(view="whole", segment=0, offset=0, size=list(whole.size), path=out))

    print(json.dumps(dict(page=a.page, canvas_label=rec["label"], iiif_id=rec["iiif_id"],
                          width=W, height=H, pages=rec["pages"], panels=rec["panels"],
                          panel_index=rec["panel_index"], panel_x=[px0, px1],
                          gutter_side=side, gutter_cut_x=x_cut, dimmed=bool(x_cut is not None),
                          boxes={k: list(v) for k, v in boxes.items()},
                          views=made), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
