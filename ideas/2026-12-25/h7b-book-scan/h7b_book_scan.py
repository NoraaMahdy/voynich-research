#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H7-b — مسح الكتاب كله على نوع العلامة اللي على f115v.

بيشغّل `PROTOCOL-h7b.md` حرفيًا. مرحلتين، والترتيب مقصود:

  scan     : (١) يختار العتبة من القايمة المقفولة على الضابط الموجب f115v
             (٢) الضابط السالب على الستة صفحات بتاعة H7
             (٣) المسح الكامل على كل canvas في مانيفست MS 2002046
             بيكتب scan-manifest-h7b.csv + candidates-h7b.json، ومابيقيسش أي CV.
  measure  : بيقرا العدّ المؤكد (counts-h7b.csv) اللي اتكتب بعد التأكيد البصري،
             وبعدين — وبس بعد كده — بيحسب CV وp ويكتب RESULT-h7b.md وresult-h7b.json.

ليه مرحلتين: عشان العدّ يتسجل قبل أي حساب (§٣.١٠)، والسكربت يمنع نفسه من القياس
قبل وجود ملف العدّ.

الاستخدام:
  python3 ideas/2026-12-25/h7b-book-scan/h7b_book_scan.py scan
  python3 ideas/2026-12-25/h7b-book-scan/h7b_book_scan.py measure
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import urllib.request

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_URL = "https://collections.library.yale.edu/manifests/2002046"
IIIF = "https://collections.library.yale.edu/iiif/2/%s/full/full/0/default.jpg"
UA = {"User-Agent": "voynich-research/1.0 (H7-b protocol run)"}

# §٣.٢ — تعريف العلامة زي H7، والستة صفحات السالبة من H7
NEGATIVE_PAGES = ["f1v", "f67r1", "f75r", "f88r", "f70v2", "f1r"]
CONTROL_PAGE = "f115v"
CONTROL_ALL13 = [280, 545, 695, 890, 1065, 1310, 1490, 1665, 1910, 2125, 2325, 2480, 2695]

# §٣.٢ — قايمة العتبات المقفولة، بالترتيب
THRESHOLD_CANDIDATES = ["otsu", "otsu-10", "otsu+10", "110", "120", "130"]

# §٦ — نفس إحصائية 4.5
REPS = 999
SEED = 20261222

SIZE_W = (0.005, 0.10)      # §٣.٥
SIZE_H = (0.005, 0.12)
SIZE_A = (1.5e-5, 3e-3)
ISO_FRAC = 0.017            # §٣.٦
ISO_AREA_FRAC = 2.5e-5
ARMS_MIN = 5                # §٣.٧
HOLE_FRAC = 0.01            # §٣.٨
CONTROL_DY_FRAC = 0.04      # §٤
RED_MIN_PIX = 15            # §٤
RED_CORE_FRAC = 0.6


# ---------------------------------------------------------------- مساعدات
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def otsu(gray_small):
    """Otsu على ٢٥٦ خانة."""
    hist = np.bincount(gray_small.ravel(), minlength=256).astype(np.float64)
    total = hist.sum()
    if total == 0:
        return 128
    p = hist / total
    omega = np.cumsum(p)
    mu = np.cumsum(p * np.arange(256))
    mu_t = mu[-1]
    denom = omega * (1.0 - omega)
    with np.errstate(divide="ignore", invalid="ignore"):
        sigma_b = (mu_t * omega - mu) ** 2 / denom
    sigma_b[~np.isfinite(sigma_b)] = -1
    return int(np.argmax(sigma_b))


def threshold_for(name, base_otsu):
    if name == "otsu":
        return base_otsu
    if name == "otsu-10":
        return int(round(base_otsu * 0.9))
    if name == "otsu+10":
        return int(round(base_otsu * 1.1))
    return int(name)


def load_page(path):
    im = Image.open(path).convert("RGB")
    rgb = np.asarray(im, dtype=np.uint8)
    gray = np.asarray(im.convert("L"), dtype=np.uint8)
    return rgb, gray


def ink_mask(gray, t):
    ink = gray < t
    return ndimage.binary_closing(ink, structure=np.ones((5, 5), dtype=bool))


def candidates(rgb, gray, t):
    """§٣.٣–§٣.٩: بيرجع لستة المرشحات بإحداثياتها وخصائصها."""
    H, W = gray.shape
    ink = ink_mask(gray, t)
    lab, n = ndimage.label(ink, structure=np.ones((3, 3), dtype=bool))
    if n == 0:
        return [], dict(n_components=0)
    objs = ndimage.find_objects(lab)
    areas = ndimage.sum(ink, lab, index=np.arange(1, n + 1))

    wmin, wmax = SIZE_W[0] * W, SIZE_W[1] * W
    hmin, hmax = SIZE_H[0] * H, SIZE_H[1] * H
    amin, amax = SIZE_A[0] * W * H, SIZE_A[1] * W * H

    keep = []
    for i, sl in enumerate(objs):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        a = areas[i]
        if wmin <= w <= wmax and hmin <= h <= hmax and amin <= a <= amax:
            keep.append(i)

    iso_px = ISO_FRAC * W
    iso_area = ISO_AREA_FRAC * W * H

    out = []
    for i in keep:
        sl = objs[i]
        y0, y1 = sl[0].start, sl[0].stop
        x0, x1 = sl[1].start, sl[1].stop
        # §٣.٦ العزلة
        wy0, wy1 = max(0, int(y0 - iso_px)), min(H, int(y1 + iso_px))
        wx0, wx1 = max(0, int(x0 - iso_px)), min(W, int(x1 + iso_px))
        win = lab[wy0:wy1, wx0:wx1]
        others = np.unique(win)
        isolated = True
        for j in others:
            if j == 0 or j == i + 1:
                continue
            oj = objs[j - 1]
            if oj is None:
                continue
            # جوه الـbbox بتاع المرشح = مش جار
            if (oj[0].start >= y0 and oj[0].stop <= y1 and
                    oj[1].start >= x0 and oj[1].stop <= x1):
                continue
            if areas[j - 1] >= iso_area:
                isolated = False
                break
        if not isolated:
            continue
        # §٣.٧ عدد الأذرع
        sub = lab[y0:y1, x0:x1] == (i + 1)
        dt = ndimage.distance_transform_edt(sub)
        r_core = float(dt.max())
        if r_core <= 0:
            continue
        cy, cx = ndimage.center_of_mass(sub)
        yy, xx = np.ogrid[:sub.shape[0], :sub.shape[1]]
        disc = ((yy - cy) ** 2 + (xx - cx) ** 2) <= (0.8 * r_core) ** 2
        rest = sub & ~disc
        _, n_arms = ndimage.label(rest, structure=np.ones((3, 3), dtype=bool))
        if n_arms < ARMS_MIN:
            continue
        # §٤ الحمرة
        core = ((yy - cy) ** 2 + (xx - cx) ** 2) <= (RED_CORE_FRAC * r_core) ** 2
        crop = rgb[y0:y1, x0:x1]
        R = crop[:, :, 0].astype(np.int16)
        G = crop[:, :, 1].astype(np.int16)
        B = crop[:, :, 2].astype(np.int16)
        red = (R - G >= 30) & (R - B >= 30) & (R >= 90)
        red_px = int(np.count_nonzero(red & core))
        out.append(dict(x=int(round(x0 + cx)), y=int(round(y0 + cy)),
                        w=int(x1 - x0), h=int(y1 - y0), area=int(areas[i]),
                        arms=int(n_arms), r_core=round(r_core, 1),
                        red_px=red_px, red=(red_px >= RED_MIN_PIX)))
    return out, dict(n_components=int(n))


def drawing_regions(ink, W, H):
    """§٣.٨: المناطق المقفولة اللي مساحتها ≥ ١٪ من الصفحة."""
    r = max(1, int(round(0.01 * W)))
    dist = ndimage.distance_transform_edt(~ink)
    dil = dist <= r
    holes = ndimage.binary_fill_holes(dil) & ~dil
    hlab, hn = ndimage.label(holes, structure=np.ones((3, 3), dtype=bool))
    if hn == 0:
        return hlab, set()
    areas = ndimage.sum(holes, hlab, index=np.arange(1, hn + 1))
    big = {i + 1 for i in range(hn) if areas[i] >= 0.01 * W * H}
    return hlab, big


def scan_page(path, rgb, gray, t, want_regions=True):
    cands, info = candidates(rgb, gray, t)
    if cands and want_regions:
        H, W = gray.shape
        ink = ink_mask(gray, t)
        hlab, big = drawing_regions(ink, W, H)
        if big:
            kept = []
            for c in cands:
                lab_id = int(hlab[c["y"], c["x"]])
                if lab_id in big:
                    c["in_drawing"] = True
                    continue
                kept.append(c)
            info["rejected_in_drawing"] = len(cands) - len(kept)
            cands = kept
    return cands, info


# ---------------------------------------------------------------- المانيفست
def fetch_manifest(cache):
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    req = urllib.request.Request(MANIFEST_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        m = json.loads(r.read().decode("utf-8"))
    json.dump(m, open(cache, "w", encoding="utf-8"))
    return m


def canvases(m):
    out = []
    for c in m["items"]:
        lab = c.get("label")
        if isinstance(lab, dict):
            lab = lab.get("none") or list(lab.values())[0]
        if isinstance(lab, list):
            lab = lab[0]
        body = c["items"][0]["items"][0]["body"]
        cid = str(body.get("id") or body.get("@id") or c["items"][0]["items"][0].get("id"))
        # iiif image id = آخر رقم في مسار الخدمة
        service = body.get("service") or []
        if isinstance(service, dict):
            service = [service]
        iiif_id = None
        if service:
            sid = str(service[0].get("id") or service[0].get("@id") or "")
            iiif_id = sid.rstrip("/").split("/")[-1]
        if not iiif_id:
            iiif_id = str(c["id"]).rstrip("/").split("/")[-1]
        out.append(dict(label=str(lab), iiif_id=iiif_id,
                        width=int(body["width"]), height=int(body["height"])))
    return out


def download(rec, cache_dir):
    path = os.path.join(cache_dir, "%s.jpg" % rec["iiif_id"])
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    req = urllib.request.Request(IIIF % rec["iiif_id"], headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
        f.write(r.read())
    return path


def page_ready(rec, cache_dir):
    """بينزّل ويتحقق من المقاس والـsha؛ بيرجع (path, sha, err)."""
    try:
        path = download(rec, cache_dir)
        w, h = Image.open(path).size
        if (w, h) != (rec["width"], rec["height"]):
            return path, None, "size_mismatch %dx%d != %dx%d" % (w, h, rec["width"], rec["height"])
        return path, sha256(path), None
    except Exception as e:  # noqa: BLE001
        return None, None, "download_failed: %s" % e


# ---------------------------------------------------------------- scan
def cmd_scan(a):
    cache = a.images_dir
    os.makedirs(cache, exist_ok=True)
    m = fetch_manifest(os.path.join(cache, "manifest.json"))
    cvs = canvases(m)
    by_label = {}
    for c in cvs:
        by_label.setdefault(c["label"], c)

    def find(page):
        """مطابقة اسم الصفحة (f115v) مع لافتة الـcanvas في المانيفست (115v · 67r · 70v (part))."""
        want = page[1:] if page.startswith("f") else page
        if page in by_label:
            return by_label[page]
        if want in by_label:
            return by_label[want]
        for lab, c in by_label.items():
            if lab.split()[0] == want:
                return c
        for lab, c in by_label.items():
            if want.startswith(lab.split()[0]):
                return c
        raise SystemExit("الصفحة %s مش موجودة في المانيفست" % page)

    # ---------- (١) الضابط الموجب: اختيار العتبة
    ctl = find(CONTROL_PAGE)
    cpath, csha, cerr = page_ready(ctl, cache)
    if cerr:
        raise SystemExit("صورة الضابط فشلت: %s" % cerr)
    crgb, cgray = load_page(cpath)
    base = otsu(cgray[::4, ::4])
    H = ctl["height"]
    chosen = None
    ctl_log = []
    for name in THRESHOLD_CANDIDATES:
        t = threshold_for(name, base)
        cands, info = scan_page(cpath, crgb, cgray, t)
        n = len(cands)
        n_red = sum(1 for c in cands if c["red"])
        match_ok, maxdy = False, None
        if n == len(CONTROL_ALL13):
            ys = sorted(c["y"] for c in cands)
            dys = [abs(y - r) for y, r in zip(ys, sorted(CONTROL_ALL13))]
            maxdy = max(dys)
            match_ok = maxdy <= CONTROL_DY_FRAC * H
        ok = (n == 13 and n_red == 7 and match_ok)
        ctl_log.append(dict(threshold_name=name, threshold=t, n=len(cands), n_red=n_red,
                            max_dy=(None if maxdy is None else round(float(maxdy), 1)),
                            match=bool(match_ok), ok=bool(ok)))
        print("control %-7s t=%3d  n=%2d  red=%d  maxdy=%s  ok=%s"
              % (name, t, len(cands), n_red, maxdy, ok), file=sys.stderr)
        if ok:
            chosen = dict(name=name, threshold=t, candidates=cands, otsu=base)
            break
    if chosen is None:
        out = dict(status="scan_failed", stop_condition=1, otsu_base=int(base),
                   control_attempts=ctl_log)
        json.dump(out, open(os.path.join(HERE, "scan-state-h7b.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("SCAN FAILED: الضابط الموجب ما اتحققش بأي عتبة في القايمة", file=sys.stderr)
        return 1

    # ---------- (٢) الضابط السالب
    neg = []
    for p in NEGATIVE_PAGES:
        rec = find(p)
        path, sha, err = page_ready(rec, cache)
        if err:
            neg.append(dict(page=p, error=err))
            continue
        rgb, gray = load_page(path)
        cands, info = scan_page(path, rgb, gray, chosen["threshold"])
        neg.append(dict(page=p, iiif_id=rec["iiif_id"], sha256=sha,
                        candidates=len(cands), detail=cands, info=info))
        print("negative %-6s candidates=%d" % (p, len(cands)), file=sys.stderr)

    # ---------- وقفة اختيارية بعد الضابطين (قبل المسح الكامل)
    if a.control_only:
        state = dict(status="controls_ok", threshold=chosen["name"],
                     threshold_value=chosen["threshold"], otsu_base=int(base),
                     control_attempts=ctl_log, control_candidates=chosen["candidates"],
                     negative=neg, canvases=len(cvs))
        json.dump(state, open(os.path.join(HERE, "control-h7b.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(json.dumps(dict(status="controls_ok", threshold=chosen["name"],
                              threshold_value=chosen["threshold"],
                              control_n=len(chosen["candidates"]),
                              control_red=sum(1 for c in chosen["candidates"] if c["red"]),
                              negative=[dict(page=n["page"], candidates=n.get("candidates"))
                                        for n in neg]),
                         ensure_ascii=False, indent=1))
        return 0

    # ---------- (٣) المسح الكامل
    rows = []
    all_cands = {}
    for k, rec in enumerate(cvs, 1):
        path, sha, err = page_ready(rec, cache)
        if err:
            rows.append(dict(canvas_label=rec["label"], iiif_id=rec["iiif_id"],
                             width=rec["width"], height=rec["height"], sha256="",
                             status=err, n_candidates=0))
            print("[%3d/%3d] %-10s %s" % (k, len(cvs), rec["label"], err), file=sys.stderr)
            continue
        rgb, gray = load_page(path)
        cands, info = scan_page(path, rgb, gray, chosen["threshold"])
        all_cands[rec["label"]] = cands
        rows.append(dict(canvas_label=rec["label"], iiif_id=rec["iiif_id"],
                         width=rec["width"], height=rec["height"], sha256=sha,
                         status="ok", n_candidates=len(cands)))
        if cands:
            print("[%3d/%3d] %-10s candidates=%d" % (k, len(cvs), rec["label"], len(cands)),
                  file=sys.stderr)

    with open(os.path.join(HERE, "scan-manifest-h7b.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    state = dict(status="scanned", threshold=chosen, otsu_base=int(base),
                 control_attempts=ctl_log, control_candidates=chosen["candidates"],
                 negative=neg, canvases=len(cvs),
                 failures=sum(1 for r in rows if r["status"] != "ok"),
                 pages_with_candidates={k: v for k, v in all_cands.items() if v},
                 candidates=all_cands)
    json.dump(state, open(os.path.join(HERE, "candidates-h7b.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("scan done: %d canvases, %d failures, threshold %s=%d"
          % (len(cvs), state["failures"], chosen["name"], chosen["threshold"]), file=sys.stderr)
    return 0


# ---------------------------------------------------------------- measure
def spacing(vals, reps=REPS, seed=SEED):
    """نفس دالة 4.5 (stars_native.py::spacing)."""
    s = np.array(sorted(vals), dtype=float)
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
                span=round(float(s.max() - s.min()), 1),
                null_q025=round(float(np.quantile(null, .025)), 4),
                p_regular=round(float((null <= cv).mean()), 4))


def cmd_measure(a):
    st = json.load(open(os.path.join(HERE, "candidates-h7b.json"), encoding="utf-8"))
    counts_path = os.path.join(HERE, "counts-h7b.csv")
    if not os.path.exists(counts_path):
        raise SystemExit("مفيش counts-h7b.csv — العدّ المؤكد لازم يتسجل قبل أي قياس (§٣.١٠)")
    confirmed = {}
    with open(counts_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            confirmed[r["canvas_label"]] = r

    L, A = [], None
    rows = []
    for lab, cands in st["candidates"].items():
        if not cands:
            continue
        row = confirmed.get(lab)
        if row is None or row.get("confirmed", "").strip() == "":
            raise SystemExit("الصفحة %s فيها مرشحين ومفيش لها عدّ مؤكد في counts-h7b.csv" % lab)
        n = int(row["confirmed"])
        axis = row.get("axis", "y")
        if n >= 5:
            vals = [c[axis] for c in cands][:n] if row.get("use_candidates", "1") == "1" else None
            s = spacing(vals)
            rows.append(dict(canvas_label=lab, n=n, axis=axis, stats=s,
                             hit=bool(s["cv"] < s["null_q025"])))
        else:
            rows.append(dict(canvas_label=lab, n=n, axis=axis, stats=None, hit=False))
    return st, rows, confirmed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["scan", "measure"])
    ap.add_argument("--images-dir", default="/tmp/h7b-images")
    ap.add_argument("--control-only", action="store_true",
                    help="يوقف بعد الضابطين الموجب والسالب، قبل المسح الكامل")
    a = ap.parse_args()
    if a.phase == "scan":
        return cmd_scan(a)
    # measure ما اتنفذش: المسح وقف عند الضابط الموجب (§٨.١)، فمفيش عدّ مؤكد يتقاس.
    print("measure: ما اتنفذش — H7-b وقف عند الضابط الموجب، مفيش قياس", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
