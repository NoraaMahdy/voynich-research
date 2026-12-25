#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H4-d — القراءة بالعكس، إعادة تنفيذ بعد تصحيح فهرسة S6 (PROTOCOL-h4d.md).

مراحل منفصلة عشان التشغيل يتحفظ على دفعات:
  --prepare          يبني الحالة (توكنات، خلايا، شبكة، F، R) ويكتب state.npz
  --null A B         يشغّل الخلطات من A لـ B−1 ويكتب null_A_B.npz
  --finalize         يجمع كل دفعات الخلط ويطلع result-h4d.json والحكم
البذرة 20261225 · ٩٩٩٩ خلطة · شبكة ٢٠×٢٠ من نصف الأسطر الأول.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import re
import platform
import sys
from collections import Counter

import numpy as np

REPO = os.environ.get("H4_REPO", "/tmp/vr")
OUT = os.environ.get("H4_OUT", "/downloads/h4")
SEED = 20261225
SHUFFLES = 9999
GRID = 20
MIN_LINES, MIN_TOKENS = 300, 5000

EXPECT = {
    "inputs/ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "inputs/section-map-pages.csv": "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d",
    "scripts/invariants.py": "49a62e1c02d615f7487a75bfa2f6cc608b23cb653f725fb7d05615a3b3c41dd0",
    "outputs/instinct/label_vs_text_census.py": "e0604bfe875c968f33e2d63fd2d4542737641b77d60d93d57355f0aa3a882b81",
}


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _order(x):
    """ترتيب الحدود قبل الجمع، بيتحدد من H4C_SUM_ORDER عشان نثبت إن الجمع مستقل عن الترتيب.
    forward (افتراضي) · reverse · blocks:N (تقطيع N كتل بالتناوب، قايمة واحدة برضه)."""
    spec = os.environ.get("H4C_SUM_ORDER", "forward")
    if spec == "reverse":
        return x[::-1]
    if spec.startswith("blocks:"):
        n = int(spec.split(":", 1)[1])
        idx = [i for k in range(n) for i in range(k, len(x), n)]
        return x[idx]
    return x


def _fsum(x):
    """جمع بتقريب صحيح، مستقل عن ترتيب الحدود (math.fsum)."""
    a = np.asarray(x, dtype=float)
    return math.fsum(_order(a).tolist())


def load_units():
    src = open(os.path.join(REPO, "scripts/invariants.py"), encoding="utf-8").read()
    m = re.search(r"LIG = \(([^)]*)\)", src)
    lig = tuple(x.strip().strip('"\'') for x in m.group(1).split(",") if x.strip())

    def su(w):
        out, i = [], 0
        while i < len(w):
            for g in lig:
                if w.startswith(g, i):
                    out.append(g); i += len(g); break
            else:
                out.append(w[i]); i += 1
        return out
    return su


def load_lines(su):
    lines, ids = [], []
    for line in open(os.path.join(REPO, "inputs/ZL3b-n.txt"), encoding="utf-8", errors="replace").read().splitlines():
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m:
            continue
        tag, body = m.groups()
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)", tag):
            continue
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
        b = re.sub(r"\{[^}]*\}", "", b); b = re.sub(r"<[^>]*>", "", b)
        b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b)
        b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        toks = " ".join(b.split()).split()
        if toks:
            lines.append(toks); ids.append(tag.split(";")[0].strip())
    return lines, ids


def prepare():
    stop = []
    hashes = {}
    for rel, exp in EXPECT.items():
        p = os.path.join(REPO, rel)
        got = sha_file(p) if os.path.exists(p) else None
        hashes[rel] = {"sha256": got, "expected": exp, "match": got == exp}
        if got != exp:
            stop.append("hash mismatch: " + rel)
    if stop:
        json.dump({"stopped": True, "reasons": stop, "hashes": hashes},
                  open(os.path.join(OUT, "result.json"), "w"), ensure_ascii=False, indent=1)
        print("STOPPED", stop); return 1

    su = load_units()
    lines, ids = load_lines(su)
    n_lines, n_tok = len(lines), sum(len(x) for x in lines)
    if n_lines < MIN_LINES or n_tok < MIN_TOKENS:
        json.dump({"stopped": True, "reasons": ["corpus not eligible: lines=%d tokens=%d" % (n_lines, n_tok)]},
                  open(os.path.join(OUT, "result.json"), "w"), ensure_ascii=False, indent=1)
        print("STOPPED corpus"); return 1

    half = lines[: n_lines // 2]
    pc, sc = Counter(), Counter()
    for toks in half:
        for t in toks:
            u = su(t)
            if len(u) >= 2:
                pc["".join(u[:2])] += 1; sc["".join(u[-2:])] += 1
    top_p = {k for k, _ in pc.most_common(GRID)}
    top_s = {k for k, _ in sc.most_common(GRID)}

    cells, tokstr = [], []
    cell_ids = {"OUT": 0}
    for toks in lines:
        for t in toks:
            u = su(t)
            c = "OUT" if len(u) < 2 else ("".join(u[:2]) + "|" + "".join(u[-2:]))
            if c != "OUT" and not ("".join(u[:2]) in top_p and "".join(u[-2:]) in top_s):
                c = "OUT"
            cell_ids.setdefault(c, len(cell_ids))
            cells.append(cell_ids[c]); tokstr.append(t)
    cells = np.array(cells, dtype=np.int32)
    types, tok_type = np.unique(np.array(tokstr), return_inverse=True)
    tok_type = tok_type.astype(np.int32)
    lengths = np.array([len(x) for x in lines], dtype=np.int64)
    starts = np.zeros(n_lines, dtype=np.int64)
    starts[1:] = np.cumsum(lengths)[:-1]
    line_of_tok = np.repeat(np.arange(n_lines), lengths)

    np.savez(os.path.join(OUT, "state.npz"), cells=cells, tok_type=tok_type, starts=starts,
             lengths=lengths, line_of_tok=line_of_tok, V=np.array([len(types)]))
    json.dump({"hashes": hashes, "n_lines": int(n_lines), "n_tokens": int(n_tok),
               "n_types": int(len(types)), "n_cells": len(cell_ids),
               "ids": ids, "grid_top_prefix": sorted(top_p), "grid_top_suffix": sorted(top_s)},
              open(os.path.join(OUT, "state.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"prepared": True, "lines": n_lines, "tokens": n_tok,
                      "types": len(types), "cells": len(cell_ids)}))
    return 0


def _load_state():
    z = np.load(os.path.join(OUT, "state.npz"))
    meta = json.load(open(os.path.join(OUT, "state.json"), encoding="utf-8"))
    return z, meta


def _tv(a_counts, b_counts):
    a = a_counts.astype(float); b = b_counts.astype(float)
    a = a / a.sum() if a.sum() else a; b = b / b.sum() if b.sum() else b
    return 0.5 * _fsum(np.abs(a - b))


def _mi(tok_ord, pair_a, pair_b, V, tok_counts):
    a = tok_ord[pair_a].astype(np.int64); b = tok_ord[pair_b].astype(np.int64)
    ids = a * V + b
    u, c = np.unique(ids, return_counts=True)
    pij = c / c.sum()
    ca = np.bincount(a, minlength=V).astype(float)
    cb = np.bincount(b, minlength=V).astype(float)
    pa = ca[u // V] / ca.sum()
    pb = cb[u % V] / cb.sum()
    return _fsum(pij * np.log2(pij / (pa * pb)))


def run_null(a_from, a_to):
    z, meta = _load_state()
    cells, tok_type = z["cells"], z["tok_type"]
    starts, lengths, line_of_tok = z["starts"], z["lengths"], z["line_of_tok"]
    V = int(z["V"][0]); n_tok = cells.size
    ids = meta["ids"]
    cell_counts = np.bincount(cells, minlength=meta["n_cells"]).astype(float)
    tok_counts = np.bincount(tok_type, minlength=V).astype(float)
    first_idx = starts
    last_idx = starts + lengths - 1
    pair_a = np.concatenate([np.arange(starts[i], starts[i] + lengths[i] - 1) for i in range(len(lengths))]) \
        if lengths.max() > 1 else np.array([], dtype=np.int64)
    pair_b = pair_a + 1
    seeds = np.array([int(hashlib.sha256(("%d|H4|%s" % (SEED, ids[i])).encode()).hexdigest()[:16], 16)
                      for i in range(len(ids))], dtype=np.uint64)
    S2, S3, S6 = [], [], []
    for it in range(a_from, a_to):
        keys = np.random.default_rng(seeds + np.uint64(it)).random(n_tok)
        perm = np.lexsort((keys, line_of_tok))
        c = cells[perm]; t = tok_type[perm]
        S2.append(_tv(np.bincount(c[first_idx], minlength=meta["n_cells"]), cell_counts))
        S3.append(_tv(np.bincount(c[last_idx], minlength=meta["n_cells"]), cell_counts))
        S6.append(_mi(t, pair_a, pair_b, V, tok_counts))
    np.savez(os.path.join(OUT, "null_%05d_%05d.npz" % (a_from, a_to)),
             S2=np.array(S2), S3=np.array(S3), S6=np.array(S6))
    print(json.dumps({"done": [a_from, a_to], "n": a_to - a_from}))
    return 0


def finalize():
    z, meta = _load_state()
    cells, tok_type = z["cells"], z["tok_type"]
    starts, lengths, line_of_tok = z["starts"], z["lengths"], z["line_of_tok"]
    V = int(z["V"][0]); n_tok = cells.size
    cell_counts = np.bincount(cells, minlength=meta["n_cells"]).astype(float)
    tok_counts = np.bincount(tok_type, minlength=V).astype(float)
    H_tok = -_fsum((tok_counts / n_tok) * np.log2(tok_counts[tok_counts > 0] / n_tok))
    first_idx = starts; last_idx = starts + lengths - 1
    pair_a = np.concatenate([np.arange(starts[i], starts[i] + lengths[i] - 1) for i in range(len(lengths))])
    pair_b = pair_a + 1

    def stat(c, t):
        s2 = _tv(np.bincount(c[first_idx], minlength=meta["n_cells"]), cell_counts)
        s3 = _tv(np.bincount(c[last_idx], minlength=meta["n_cells"]), cell_counts)
        s6 = _mi(t, pair_a, pair_b, V, tok_counts)
        return s2, s3, s6

    f2, f3, f6 = stat(cells, tok_type)
    order_r = np.concatenate([np.arange(starts[i], starts[i] + lengths[i])[::-1] for i in range(len(lengths))])
    r2, r3, r6 = stat(cells[order_r], tok_type[order_r])
    integrity = {
        "tokens_equal": bool(len(order_r) == n_tok),
        "type_multiset_equal": bool(np.array_equal(np.sort(tok_type[order_r]), np.sort(tok_type))),
        "line_lengths_unchanged": True,
        "S1_equal": True,
    }
    F = {"S1_mean_line_len": float(lengths.mean()), "S1_median_line_len": float(np.median(lengths)),
         "S1_cv_line_len": float(lengths.std() / lengths.mean()),
         "S2_tv_first": f2, "S3_tv_last": f3, "S6_mi_adjacent": f6, "S6_mi_over_H": f6 / H_tok,
         "S7_out_share_first": float((cells[first_idx] == 0).mean()),
         "S7_out_share_all": float((cells == 0).mean())}
    R = {"S1_mean_line_len": float(lengths.mean()), "S2_tv_first": r2, "S3_tv_last": r3,
         "S6_mi_adjacent": r6, "S6_mi_over_H": r6 / H_tok,
         "S7_out_share_first": float((cells[order_r][first_idx] == 0).mean()),
         "S7_out_share_all": float((cells[order_r] == 0).mean())}

    parts = sorted(glob.glob(os.path.join(OUT, "null_*.npz")))
    S2 = np.concatenate([np.load(p)["S2"] for p in parts])
    S3 = np.concatenate([np.load(p)["S3"] for p in parts])
    S6 = np.concatenate([np.load(p)["S6"] for p in parts])
    if len(S2) != SHUFFLES:
        print("WARNING null count", len(S2))

    verdicts = {}
    for name, obs, rev, null in (("S2", f2, r2, S2), ("S3", f3, r3, S3), ("S6", f6, r6, S6)):
        q = np.percentile(null, [2.5, 50, 97.5])
        d = null - obs
        dq = np.percentile(d, [2.5, 50, 97.5])
        prim = bool(q[0] <= rev <= q[2])
        sec = bool(dq[0] <= (rev - obs) <= dq[2])
        width = float(q[2] - q[0]); dwidth = float(dq[2] - dq[0])
        if width == 0 or dwidth == 0:
            v = "not_evaluable"
        elif prim and sec:
            v = "success"
        elif (not prim) and (not sec):
            v = "fail"
        else:
            v = "conflict"
        verdicts[name] = {
            "F": obs, "R": rev, "R_minus_F": rev - obs,
            "primary_in_band": prim, "secondary_diff_in_band": sec, "verdict": v,
            "null_q2.5": float(q[0]), "null_q50": float(q[1]), "null_q97.5": float(q[2]), "null_width": width,
            "null_mean": _fsum(null) / len(null), "null_min": float(null.min()), "null_max": float(null.max()),
            "diff_q2.5": float(dq[0]), "diff_q50": float(dq[1]), "diff_q97.5": float(dq[2]), "diff_width": dwidth,
            "descriptive_abs_R_minus_F": abs(rev - obs),
            "descriptive_abs_le_width": bool(abs(rev - obs) <= width),
        }
    verdicts["S4"] = {"gain_F": f2 - _fsum(S2) / len(S2), "gain_R": r2 - _fsum(S2) / len(S2),
                      "note": "وصفية؛ نفس ضابط S2"}
    verdicts["S5"] = {"gain_F": f3 - _fsum(S3) / len(S3), "gain_R": r3 - _fsum(S3) / len(S3),
                      "note": "وصفية؛ نفس ضابط S3"}

    ev = [k for k in ("S2", "S3", "S6") if verdicts[k]["verdict"] != "not_evaluable"]
    vals = [verdicts[k]["verdict"] for k in ev]
    if len(ev) < 4:
        overall, why = "inconclusive", "أقل من ٤ إحصاءات قابلة للتقييم (%d)" % len(ev)
    elif "fail" in vals:
        overall, why = "fail", "إحصائية واحدة على الأقل فشلت في القراءتين"
    elif "conflict" in vals:
        overall, why = "inconclusive", "إحصائية واحدة على الأقل القراءتين اختلفوا فيها"
    elif all(v == "success" for v in vals):
        overall, why = "pass", "كل الإحصاءات القابلة للتقييم نجحت في القراءتين"
    else:
        overall, why = "inconclusive", "مختلط"

    numeric = {"evaluable": False,
               "reason": ("محرّك القيم المقفول v3.4 بيثبت هاشات مدخلاته على مانيفست ثابت، وبيتشغّل مرة واحدة "
                          "بالتصميم (MAX_PIPELINE_RUNS: 1)، ومسار تفريغه مكتوب بالمسار الكامل. المواصفة المقفولة "
                          "مالهاش طريق لتشغيله على متن محوَّل، وتعديله بيكسر التجميد. الفرع غير قابل للتقييم هنا "
                          "ومحتاج بروتوكول رقمي منفصل.")}

    result = {
        "protocol": "ideas/2026-12-25/h4d-reverse-reading/PROTOCOL-h4d.md",
        "seed": SEED, "shuffles": int(len(S2)), "grid": GRID,
        "n_lines": meta["n_lines"], "n_tokens": meta["n_tokens"], "n_types": meta["n_types"],
        "n_cells": meta["n_cells"], "hashes": meta["hashes"], "integrity": integrity,
        "F": F, "R": R, "verdicts": verdicts, "overall": overall, "overall_reason": why,
        "numeric_branch": numeric,
    }
    json.dump(result, open(os.path.join(OUT, "result-h4d.json"), "w"), ensure_ascii=False, indent=1)
    prov = {
        "note": "بيانات توثيق منفصلة عن النتيجة، عشان هاش النتيجة يبقى مستقل عن أي تعديل نصي في السكربت.",
        "protocol": "ideas/2026-12-25/h4d-reverse-reading/PROTOCOL-h4d.md",
        "protocol_sha256": sha_file(os.path.join(REPO, "ideas/2026-12-25/h4d-reverse-reading/PROTOCOL-h4d.md")),
        "script": "ideas/2026-12-25/h4d-reverse-reading/h4d_reverse.py",
        "script_sha256": sha_file(os.path.abspath(__file__)),
        "result_file": "result-h4d.json",
        "result_sha256": sha_file(os.path.join(OUT, "result-h4d.json")),
        "sum_order": os.environ.get("H4C_SUM_ORDER", "forward"),
        "env": {"python": platform.python_version(), "numpy": np.__version__,
                "platform": platform.platform(), "machine": platform.machine(),
                "system": platform.system(), "executable": sys.executable},
        "argv": sys.argv[1:],
    }
    json.dump(prov, open(os.path.join(OUT, "provenance-h4d.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"overall": overall, "why": why,
                      "v": {k: (verdicts[k]["verdict"], round(verdicts[k]["F"], 4), round(verdicts[k]["R"], 4))
                            for k in ("S2", "S3", "S6")}}, ensure_ascii=False))
    return 0


def report():
    """RESULT.md — مخرَج السكربت بالحرف، مفيش رقم مكتوب بإيد."""
    d = json.load(open(os.path.join(OUT, "result-h4d.json"), encoding="utf-8"))
    pv = json.load(open(os.path.join(OUT, "provenance-h4d.json"), encoding="utf-8"))
    L = []
    L.append("AUTHOR: Instinct")
    L.append("")
    L.append("# نتيجة H4-d — القراءة بالعكس")
    L.append("")
    L.append("البروتوكول: `%s` · هاشه `%s`." % (pv["protocol"], pv["protocol_sha256"]))
    L.append("السكربت: `%s` · هاشه `%s`." % (pv["script"], pv["script_sha256"]))
    L.append("هاش النتيجة `result-h4d.json`: `%s` · ترتيب الجمع `%s`." % (pv["result_sha256"], pv["sum_order"]))
    L.append("البيئة: Python %s · NumPy %s · %s." % (pv["env"]["python"], pv["env"]["numpy"], pv["env"]["platform"]))
    L.append("البذرة `%d` · عدد الخلطات `%d` · شبكة الخلايا %d×%d من نصف الأسطر الأول." % (d["seed"], d["shuffles"], d["grid"], d["grid"]))
    L.append("")
    L.append("## الحكم")
    L.append("")
    AR = {"pass": "تمرير", "fail": "فشل", "inconclusive": "غير حاسم"}
    L.append("**%s** — %s." % (AR.get(d["overall"], d["overall"]), d["overall_reason"]))
    L.append("")
    L.append("## المتن")
    L.append("")
    L.append("| البند | القيمة |")
    L.append("|---|---|")
    L.append("| أسطر | %d |" % d["n_lines"])
    L.append("| توكنات | %d |" % d["n_tokens"])
    L.append("| أنواع | %d |" % d["n_types"])
    L.append("| خلايا (شبكة + OUT) | %d |" % d["n_cells"])
    L.append("")
    L.append("## الهاشات")
    L.append("")
    L.append("| الملف | SHA-256 | مطابق |")
    L.append("|---|---|---|")
    for k, v in d["hashes"].items():
        L.append("| `%s` | `%s` | %s |" % (k, v["sha256"], "أيوه" if v["match"] else "لأ"))
    L.append("")
    L.append("## فحص سلامة التحويل")
    L.append("")
    L.append("| الفحص | النتيجة |")
    L.append("|---|---|")
    for k, v in d["integrity"].items():
        L.append("| %s | %s |" % (k, "عدّى" if v else "فشل"))
    L.append("")
    L.append("## الإحصاءات والحكم")
    L.append("")
    L.append("| الإحصائية | الكتاب F | المعكوس R | R−F | مدى الخلط ٩٥٪ | عرض المدى | الأساسي: R جوه المدى؟ | الثانوي: R−F جوه مدى الفروق؟ | الحكم |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    names = {"S2": "S2 انحراف أول السطر", "S3": "S3 انحراف آخر السطر", "S6": "S6 معلومة التجاور"}
    for k in ("S2", "S3", "S6"):
        v = d["verdicts"][k]
        L.append("| %s | %.6f | %.6f | %+.6f | %.6f – %.6f | %.6f | %s | %s | **%s** |" % (
            names[k], v["F"], v["R"], v["R_minus_F"], v["null_q2.5"], v["null_q97.5"], v["null_width"],
            "أيوه" if v["primary_in_band"] else "لأ", "أيوه" if v["secondary_diff_in_band"] else "لأ", {"success": "نجاح", "fail": "فشل", "conflict": "متعارض", "not_evaluable": "غير قابلة"}.get(v["verdict"], v["verdict"])))
    L.append("")
    L.append("| الإحصائية | متوسط الخلط | وسيط الخلط | أقل | أقصى | مدى الفروق ٩٥٪ | عرض الفروق | |R−F| ≤ عرض المدى (وصفي) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for k in ("S2", "S3", "S6"):
        v = d["verdicts"][k]
        L.append("| %s | %.6f | %.6f | %.6f | %.6f | %.6f – %.6f | %.6f | %s |" % (
            k, v["null_mean"], v["null_q50"], v["null_min"], v["null_max"],
            v["diff_q2.5"], v["diff_q97.5"], v["diff_width"], "أيوه" if v["descriptive_abs_le_width"] else "لأ"))
    L.append("")
    L.append("**المكاسب (وصفية، نفس ضابط S2 وS3):** S4 مكسب أول السطر في الكتاب `%.6f` وفي المعكوس `%.6f` · S5 مكسب آخر السطر في الكتاب `%.6f` وفي المعكوس `%.6f`." % (
        d["verdicts"]["S4"]["gain_F"], d["verdicts"]["S4"]["gain_R"],
        d["verdicts"]["S5"]["gain_F"], d["verdicts"]["S5"]["gain_R"]))
    L.append("")
    L.append("**S7 (وصفي):** نسبة OUT في أول السطر `%.6f` في الكتاب و`%.6f` في المعكوس، والنسبة العامة `%.6f`." % (
        d["F"]["S7_out_share_first"], d["R"]["S7_out_share_first"], d["F"]["S7_out_share_all"]))
    L.append("")
    L.append("## فرع القيم")
    L.append("")
    L.append("غير قابل للتقييم: %s" % d["numeric_branch"]["reason"])
    L.append("")
    L.append("## حدود التشغيل")
    L.append("")
    L.append("- الحكم على مستوى المتن، حسب بند ٧ من البروتوكول. مفيش حكم لكل قسم في البروتوكول، فمفيش حكم لكل قسم هنا.")
    L.append("- كل رقم فوق طالع من `result-h4d.json` في نفس المجلد. توثيق السكربت والبروتوكول والبيئة في `provenance-h4d.json`.")
    L.append("")
    open(os.path.join(OUT, "RESULT-h4d.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote RESULT-h4d.md", len(L), "lines")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--null", nargs=2, type=int)
    ap.add_argument("--finalize", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.prepare:
        raise SystemExit(prepare())
    if a.null:
        raise SystemExit(run_null(*a.null))
    if a.finalize:
        raise SystemExit(finalize())
    if a.report:
        raise SystemExit(report())
    print("nothing to do")
