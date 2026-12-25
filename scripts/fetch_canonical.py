#!/usr/bin/env python3
"""Fetch canonical Voynich page images from Yale Beinecke IIIF.

Source of truth
---------------
* IIIF manifest for MS 408: https://collections.library.yale.edu/manifests/2002046
  Every canvas carries a label (e.g. "2r") and an image service id. We never
  guess an image id: it is read from the manifest.
* Page list and section: inputs/section-map-pages.csv in NoraaMahdy/voynich-research
  (column `page` uses the repo's naming, e.g. f2r; column `section` filters herbal).

Output
------
* One JPEG per page at the canonical width of 2000 px, saved as <page>.jpg.
* A manifest CSV: file, covers, iiif_id, canvas_label, bytes, sha256, width,
  height, source_url, fetched. `covers` is the section-map page (or pages) the
  file serves; for the foldouts one canvas can cover several named parts.

Foldouts
--------
Nine herbal pages in the section map are parts of foldouts (f90r1, f90r2,
f90v1, f90v2, f94v, f95r1, f95r2, f95v1, f95v2). Yale does not publish one
canvas per part: it publishes combined or partial canvases whose labels say
"and" or "(part)". Those canvases are fetched as their own files and their
`covers` column names the parts, flagged with note=foldout-part-unverified.
Splitting them into per-part page files needs a visual check, not a guess.

Usage
-----
  python3 fetch_canonical.py --out /downloads/canonical --section herbal \
      [--offset 0] [--limit 40] [--only f1v,f2r] [--manifest-csv PATH]

Idempotent: a file that already exists with the expected width is skipped.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import time
import urllib.request

MANIFEST_URL = "https://collections.library.yale.edu/manifests/2002046"
SECTION_MAP_URL = ("https://raw.githubusercontent.com/NoraaMahdy/voynich-research/"
                   "main/inputs/section-map-pages.csv")
IIIF_TMPL = "https://collections.library.yale.edu/iiif/2/{iid}/full/2000,/0/default.jpg"
WIDTH = 2000

# Foldout canvases: (iiif id, canvas label, covers, note)
FOLDOUTS = [
    ("1006234", "89v (part)", [], "foldout-part-unverified"),
    ("1006235", "89v (part) and 90r", ["f90r1", "f90r2"], "foldout-part-unverified"),
    ("1006236", "90r", ["f90r1", "f90r2"], "foldout-part-unverified"),
    ("1006237", "90v (part)", ["f90v1", "f90v2"], "foldout-part-unverified"),
    ("1006241", "94v and 95r", ["f94v", "f95r1", "f95r2"], "foldout-part-unverified"),
    ("1006242", "95v (part)", ["f95v1", "f95v2"], "foldout-part-unverified"),
    ("1006243", "95v", ["f95v1", "f95v2"], "foldout-part-unverified"),
]
FOLDOUT_PAGES = {p for _, _, covers, _ in FOLDOUTS for p in covers}


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": "instinct-canonical-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def page_to_iiif():
    """label -> image service id, straight from the IIIF manifest."""
    m = json.loads(get(MANIFEST_URL))
    out = {}
    for cv in m.get("items", []):
        label = (cv.get("label", {}).get("none") or [None])[0]
        if not label:
            continue
        ann = cv["items"][0]["items"][0]
        body = ann["body"]
        blob = json.dumps(body)
        iid = None
        for tok in blob.replace('"', " ").split():
            if "/iiif/2/" in tok:
                iid = tok.split("/iiif/2/")[1].split("/")[0].strip(",;")
                break
        if iid:
            out[label.strip()] = iid
    return out


def herbal_pages(section):
    rows = list(csv.DictReader(io.StringIO(get(SECTION_MAP_URL).decode("utf-8"))))
    return [r["page"] for r in rows if r.get("section") == section]


def dims_and_hash(data):
    sha = hashlib.sha256(data).hexdigest()
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            w, h = im.size
    except Exception:
        w = h = 0
    return sha, w, h


def fetch_one(out_dir, name, iid, label, covers, note, rows):
    path = os.path.join(out_dir, name)
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        data = open(path, "rb").read()
        sha, w, h = dims_and_hash(data)
        if w == WIDTH:
            rows.append([name, ";".join(covers), iid, label, len(data), sha, w, h,
                         IIIF_TMPL.format(iid=iid), "", note])
            return "skip"
    url = IIIF_TMPL.format(iid=iid)
    data = get(url)
    sha, w, h = dims_and_hash(data)
    if w != WIDTH:
        return "bad-width:%s" % w
    with open(path, "wb") as f:
        f.write(data)
    rows.append([name, ";".join(covers), iid, label, len(data), sha, w, h, url,
                 time.strftime("%Y-%m-%d"), note])
    return "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/downloads/canonical")
    ap.add_argument("--section", default="herbal")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--manifest-csv", default="")
    ap.add_argument("--include-foldouts", action="store_true")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    p2i = page_to_iiif()
    pages = herbal_pages(a.section)
    if a.only:
        want = [x.strip() for x in a.only.split(",") if x.strip()]
        pages = [p for p in pages if p in want]
    else:
        pages = [p for p in pages if p not in FOLDOUT_PAGES]
        pages = pages[a.offset:] if a.limit == 0 else pages[a.offset:a.offset + a.limit]

    rows, counts = [], {}
    for p in pages:
        key = p.lstrip("f")
        iid = p2i.get(key)
        if not iid:
            counts["missing"] = counts.get("missing", 0) + 1
            print("MISSING", p, file=sys.stderr)
            continue
        res = fetch_one(a.out, p + ".jpg", iid, key, [p], "", rows)
        counts[res] = counts.get(res, 0) + 1
        time.sleep(0.4)

    if a.include_foldouts:
        for iid, label, covers, note in FOLDOUTS:
            name = "%s__%s.jpg" % (label.replace(" ", "-").replace("(", "").replace(")", ""), iid)
            res = fetch_one(a.out, name, iid, label, covers, note, rows)
            counts["foldout-" + res] = counts.get("foldout-" + res, 0) + 1
            time.sleep(0.4)

    if a.manifest_csv:
        exists = os.path.exists(a.manifest_csv)
        with open(a.manifest_csv, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if not exists:
                w.writerow(["file", "covers", "iiif_id", "canvas_label", "bytes",
                            "sha256", "width", "height", "source_url", "fetched", "note"])
            w.writerows(rows)
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
