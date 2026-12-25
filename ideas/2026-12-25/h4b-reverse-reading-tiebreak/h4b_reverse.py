#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H4-b — القراءة بالعكس، بقاعدة حسم مقفولة. تنفيذ PROTOCOL-h4b.md.

مراحل منفصلة عشان التشغيل يتحفظ على دفعات:
  --prepare          يفحص الهاشات ويبني الحالة (توكنات، خلايا، شبكة) ويكتب state.npz/state.json
  --null A B         يشغّل الخلطات من A لـ B−1 ويكتب null_A_B.npz
  --finalize         يجمع الخلط ويطلع result.json والحكم
  --report           يكتب RESULT.md من result.json (مفيش رقم مكتوب بإيد)

البذرة 20261225 · ٩٩٩٩ خلطة · شبكة ٢٠×٢٠ من نصف الأسطر الأول.
S6: مُقدِّر متصلّح + فحص ثبات (بند ٥.١ من البروتوكول).
"""
import argparse
import glob
import hashlib
import json
import os
import re
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("H4B_REPO") or os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.environ.get("H4B_OUT") or HERE
SEED = 20261225
SHUFFLES = 9999
GRID = 20
MIN_LINES, MIN_TOKENS = 300, 5000

REL_PROTOCOL = "ideas/2026-12-25/h4b-reverse-reading-tiebreak/PROTOCOL-h4b.md"
REL_SCRIPT = "ideas/2026-12-25/h4b-reverse-reading-tiebreak/h4b_reverse.py"

EXPECT_PROTOCOL = "230e65ceeb8c743f4862ffec7a9b6fafb94df70b7b4b40ec9d5ef744ee59ccd8"

EXPECT = {
    "inputs/ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "inputs/section-map-pages.csv": "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d",
    "scripts/invariants.py": "49a62e1c02d615f7487a75bfa2f6cc608b23cb653f725fb7d05615a3b3c41dd0",
    "outputs/instinct/label_vs_text_census.py": "e0604bfe875c968f33e2d63fd2d4542737641b77d60d93d57355f0aa3a882b81",
}

LINEAGE = {
    "ideas/2026-12-25/h4-reverse-reading/PROTOCOL-h4.md": "9907b2410dd54fd2e80c53517cbf3f49c58d45d06e22113d1225cc14fd012d18",
    "ideas/2026-12-25/h4-reverse-reading/h4_reverse.py": "f4fa6faee2398b78b5e9a931ed7450f98970216b65e0baae56058df3dd92ca92",
    "ideas/2026-12-25/h4-reverse-reading/result.json": "e996843d04049cdb9f74fafcd7d14984db10e89c4c03d00e73bde4cb57d447d4",
}

AR = {"pass": "تمرير", "fail": "فشل", "inconclusive": "غير حاسم"}
RULE_TEXT = {
    "n=2": "n = ٢ → تمرير لو ٢/٢ نجاح · فشل لو أي واحد فيهم فشل · غير حاسم لو فيه تعارض ومفيش فشل. الأولوية: فشل > تعارض > تمرير.",
    "n=3": "n = ٣ → تمرير لو ٣/٣ نجاح · فشل لو أي فشل · غير حاسم لو فيه تعارض ومفيش فشل. الأولوية: فشل > تعارض > تمرير.",
    "n=4": "n = ٤ → تمرير لو ٤/٤ نجاح · فشل لو أي فشل · غير حاسم لو فيه تعارض ومفيش فشل. الأولوية: فشل > تعارض > تمرير.",
}
VN = {"success": "نجاح", "fail": "فشل", "conflict": "متعارض", "not_evaluable": "غير قابلة"}


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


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


def check_hashes():
    stop, hashes = [], {}
    for rel, exp in list(EXPECT.items()) + [(REL_PROTOCOL, EXPECT_PROTOCOL)]:
        p = os.path.join(REPO, rel)
        got = sha_file(p) if os.path.exists(p) else None
        hashes[rel] = {"sha256": got, "expected": exp, "match": got == exp}
        if got != exp:
            stop.append("hash mismatch: " + rel)
    lineage = {}
    for rel, exp in LINEAGE.items():
        p = os.path.join(REPO, rel)
        got = sha_file(p) if os.path.exists(p) else None
        lineage[rel] = {"sha256": got, "expected": exp, "match": got == exp}
        if got != exp:
            stop.append("lineage mismatch: " + rel)
    return stop, hashes, lineage


def _stop(reasons, extra=None):
    d = {"stopped": True, "reasons": reasons}
    if extra:
        d.update(extra)
    json.dump(d, open(os.path.join(OUT, "result.json"), "w"), ensure_ascii=False, indent=1)
    print("STOPPED", reasons)
    return 1


def prepare():
    stop, hashes, lineage = check_hashes()
    if stop:
        return _stop(stop, {"hashes": hashes, "lineage": lineage})

    su = load_units()
    lines, ids = load_lines(su)
    n_lines, n_tok = len(lines), sum(len(x) for x in lines)
    if n_lines < MIN_LINES or n_tok < MIN_TOKENS:
        return _stop(["corpus not eligible: lines=%d tokens=%d" % (n_lines, n_tok)])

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
    json.dump({"hashes": hashes, "lineage": lineage, "n_lines": int(n_lines), "n_tokens": int(n_tok),
               "n_types": int(len(types)), "n_cells": len(cell_ids), "ids": ids,
               "grid_top_prefix": sorted(top_p), "grid_top_suffix": sorted(top_s)},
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
    return 0.5 * float(np.abs(a - b).sum())


def _pair_table(t, pair_a, pair_b, V):
    a = t[pair_a].astype(np.int64); b = t[pair_b].astype(np.int64)
    ids = a * V + b
    u, c = np.unique(ids, return_counts=True)
    return u, c


def _mi_corrected(t, pair_a, pair_b, V):
    """MI plug-in بين نوع التوكن ونوع اللي بعده، والهامش من جدول الأزواج نفسه (بند ٥.١)."""
    u, c = _pair_table(t, pair_a, pair_b, V)
    N = float(c.sum())
    rows = (u // V).astype(np.int64); cols = (u % V).astype(np.int64)
    pr = np.bincount(rows, weights=c.astype(float), minlength=V)[rows] / N
    pc = np.bincount(cols, weights=c.astype(float), minlength=V)[cols] / N
    pij = c.astype(float) / N
    nz = (pij > 0) & (pr > 0) & (pc > 0)
    return float(np.sum(pij[nz] * np.log2(pij[nz] / (pr[nz] * pc[nz]))))


def _rs(t, pair_a, pair_b, V):
    """نسبة مرات الأزواج اللي نوعها اتكرر مرتين أو أكتر من إجمالي مرات الأزواج."""
    u, c = _pair_table(t, pair_a, pair_b, V)
    return float(c[c >= 2].sum() / c.sum())


def _mm_bits(t, pair_a, pair_b, V):
    """مقياس تصحيح Miller–Madow للانحياز: (K1−1)(K2−1)/(2N ln2). بيتسجل كدليل مش كتصحيح."""
    u, c = _pair_table(t, pair_a, pair_b, V)
    N = float(c.sum())
    k1 = int(np.unique(u // V).size); k2 = int(np.unique(u % V).size)
    return float((k1 - 1) * (k2 - 1) / (2.0 * N * np.log(2.0))), k1, k2, int(N)


def run_null(a_from, a_to):
    z, meta = _load_state()
    cells, tok_type = z["cells"], z["tok_type"]
    starts, lengths, line_of_tok = z["starts"], z["lengths"], z["line_of_tok"]
    V = int(z["V"][0]); n_tok = cells.size
    ids = meta["ids"]
    cell_counts = np.bincount(cells, minlength=meta["n_cells"]).astype(float)
    first_idx = starts
    last_idx = starts + lengths - 1
    pair_a = np.concatenate([np.arange(starts[i], starts[i] + lengths[i] - 1) for i in range(len(lengths))])
    pair_b = pair_a + 1
    seeds = np.array([int(hashlib.sha256(("%d|H4|%s" % (SEED, ids[i])).encode()).hexdigest()[:16], 16)
                      for i in range(len(ids))], dtype=np.uint64)
    S2, S3, MI, RS = [], [], [], []
    for it in range(a_from, a_to):
        keys = np.random.default_rng(seeds + np.uint64(it)).random(n_tok)
        perm = np.lexsort((keys, line_of_tok))
        c = cells[perm]; t = tok_type[perm]
        S2.append(_tv(np.bincount(c[first_idx], minlength=meta["n_cells"]), cell_counts))
        S3.append(_tv(np.bincount(c[last_idx], minlength=meta["n_cells"]), cell_counts))
        MI.append(_mi_corrected(t, pair_a, pair_b, V))
        RS.append(_rs(t, pair_a, pair_b, V))
    np.savez(os.path.join(OUT, "null_%05d_%05d.npz" % (a_from, a_to)),
             S2=np.array(S2), S3=np.array(S3), S6MI=np.array(MI), S6RS=np.array(RS))
    print(json.dumps({"done": [a_from, a_to], "n": a_to - a_from}))
    return 0


def stat_verdict(obs, rev, null):
    q = np.percentile(null, [2.5, 50, 97.5])
    W = float(q[2] - q[0])
    d = null - obs
    dq = np.percentile(d, [2.5, 50, 97.5])
    out = {"F": float(obs), "R": float(rev), "R_minus_F": float(rev - obs),
           "null_q2.5": float(q[0]), "null_q50": float(q[1]), "null_q97.5": float(q[2]),
           "null_width": W, "null_mean": float(null.mean()),
           "null_min": float(null.min()), "null_max": float(null.max()),
           "half_width": W / 2.0,
           "h4_style_diff_q2.5": float(dq[0]), "h4_style_diff_q97.5": float(dq[2]),
           "h4_style_diff_in_band": bool(dq[0] <= (rev - obs) <= dq[2]),
           "h4_style_note": "وصفي للمقارنة مع H4 — مش داخل الحكم"}
    if W == 0:
        out.update({"reading_A_applied": False, "reading_A_in_band": None,
                    "reading_B_within_half_width": None, "readings_used": [],
                    "verdict": "not_evaluable", "why": "عرض المدى صفر"})
        return out
    f_in = bool(q[0] <= obs <= q[2])
    used, vals = [], []
    if f_in:
        a = bool(q[0] <= rev <= q[2])
        out.update({"reading_A_applied": True, "reading_A_in_band": a})
        used.append("A"); vals.append(a)
    else:
        out.update({"reading_A_applied": False, "reading_A_in_band": None})
    b = bool(abs(rev - obs) <= W / 2.0)
    out.update({"reading_B_within_half_width": b})
    used.append("B"); vals.append(b)
    out["readings_used"] = used
    if all(vals):
        v, why = "success", "كل القراءات المنفذة نجاح"
    elif not any(vals):
        v, why = "fail", "كل القراءات المنفذة فشل"
    else:
        v, why = "conflict", "قراءة نجحت وقراءة فشلت"
    out.update({"verdict": v, "why": why})
    return out


def finalize():
    z, meta = _load_state()
    cells, tok_type = z["cells"], z["tok_type"]
    starts, lengths = z["starts"], z["lengths"]
    V = int(z["V"][0]); n_tok = cells.size
    cell_counts = np.bincount(cells, minlength=meta["n_cells"]).astype(float)
    tok_counts = np.bincount(tok_type, minlength=V).astype(float)
    H_tok = float(-np.sum((tok_counts / n_tok) * np.log2(tok_counts[tok_counts > 0] / n_tok)))
    first_idx = starts; last_idx = starts + lengths - 1
    pair_a = np.concatenate([np.arange(starts[i], starts[i] + lengths[i] - 1) for i in range(len(lengths))])
    pair_b = pair_a + 1
    order_r = np.concatenate([np.arange(starts[i], starts[i] + lengths[i])[::-1] for i in range(len(lengths))])
    tc = tok_type[order_r]; cc = cells[order_r]

    def stat(c, t):
        s2 = _tv(np.bincount(c[first_idx], minlength=meta["n_cells"]), cell_counts)
        s3 = _tv(np.bincount(c[last_idx], minlength=meta["n_cells"]), cell_counts)
        return s2, s3, _mi_corrected(t, pair_a, pair_b, V), _rs(t, pair_a, pair_b, V)

    f2, f3, f6, frs = stat(cells, tok_type)
    r2, r3, r6, rrs = stat(cc, tc)

    line_of_tok = z["line_of_tok"]
    lengths_r = np.bincount(line_of_tok[order_r], minlength=len(lengths))
    integrity = {
        "tokens_equal": bool(len(order_r) == n_tok),
        "type_multiset_equal": bool(np.array_equal(np.sort(tc), np.sort(tok_type))),
        "line_lengths_unchanged": bool(np.array_equal(lengths_r, lengths)),
        "S1_equal": bool(abs(float(lengths_r.mean()) - float(lengths.mean())) <= 1e-12),
    }
    mi_diff = abs(f6 - r6)
    s6 = {"mi_F": f6, "mi_R": r6, "mi_abs_diff": mi_diff, "mi_tolerance": 1e-9,
          "rs_F": frs, "rs_R": rrs, "rs_equal": bool(frs == rrs),
          "mi_over_H_F": f6 / H_tok, "mi_over_H_R": r6 / H_tok,
          "passed": bool(mi_diff <= 1e-9 and frs == rrs),
          "role": "فحص ثبات (بند ٥.١) — مش إحصائية بحكم"}

    parts = sorted(glob.glob(os.path.join(OUT, "null_*.npz")))
    S2 = np.concatenate([np.load(p)["S2"] for p in parts])
    S3 = np.concatenate([np.load(p)["S3"] for p in parts])
    S6MI = np.concatenate([np.load(p)["S6MI"] for p in parts])
    S6RS = np.concatenate([np.load(p)["S6RS"] for p in parts])
    n_null = int(len(S2))

    if not integrity["tokens_equal"] or not integrity["type_multiset_equal"]:
        return _stop(["transform integrity failed"], {"integrity": integrity})
    if not s6["passed"]:
        return _stop(["S6 invariance check failed (transform wrong)"], {"s6_check": s6})
    if n_null != SHUFFLES:
        return _stop(["null count %d != %d" % (n_null, SHUFFLES)])

    verdicts = {"S2": stat_verdict(f2, r2, S2), "S3": stat_verdict(f3, r3, S3)}
    mm, k1, k2, Np = _mm_bits(tok_type, pair_a, pair_b, V)
    s6.update({"shuffle_mean_mi": float(S6MI.mean()), "shuffle_min_mi": float(S6MI.min()),
               "shuffle_max_mi": float(S6MI.max()),
               "shuffle_mean_rs": float(S6RS.mean()),
               "miller_madow_bits": mm, "K_rows": k1, "K_cols": k2, "N_pairs": Np,
               "log2_N_pairs": float(np.log2(Np))})

    vals = {k: v["verdict"] for k, v in verdicts.items()}
    ev = [k for k, v in vals.items() if v != "not_evaluable"]
    n = len(ev)
    if "fail" in vals.values():
        overall, why = "fail", "إحصائية واحدة على الأقل فشلت في كل القراءات المنفذة"
    elif "conflict" in vals.values():
        overall, why = "inconclusive", "فيه إحصائية متعارضة ومفيش فشل"
    elif n >= 2 and all(v == "success" for v in vals.values()):
        overall, why = "pass", "كل الإحصاءات اللي ليها حكم نجحت"
    else:
        overall, why = "inconclusive", "أقل من إحصاءتين ليهم حكم (%d)" % n

    numeric = {"evaluable": False,
               "reason": ("محرّك القيم المقفول v3.4 بيثبت هاشات مدخلاته على مانيفست ثابت، وبيتشغّل مرة واحدة "
                          "بالتصميم (MAX_PIPELINE_RUNS: 1)، ومسار تفريغه مكتوب بالمسار الكامل. المواصفة المقفولة "
                          "مالهاش طريق لتشغيله على متن محوَّل، وتعديله بيكسر التجميد. الفرع غير قابل للتقييم هنا "
                          "ومحتاج بروتوكول رقمي منفصل — ومش بيعطّل الحكم (بند ٧.٢).")}

    result = {
        "protocol": REL_PROTOCOL,
        "protocol_sha256": sha_file(os.path.join(REPO, REL_PROTOCOL)),
        "script": REL_SCRIPT,
        "script_sha256": sha_file(os.path.join(REPO, REL_SCRIPT)),
        "seed": SEED, "shuffles": n_null, "grid": GRID,
        "n_lines": meta["n_lines"], "n_tokens": meta["n_tokens"],
        "n_types": meta["n_types"], "n_cells": meta["n_cells"],
        "hashes": meta["hashes"], "lineage": meta["lineage"],
        "integrity": integrity,
        "F": {"S1_mean_line_len": float(lengths.mean()), "S1_median_line_len": float(np.median(lengths)),
              "S1_cv_line_len": float(lengths.std() / lengths.mean()),
              "S2_tv_first": f2, "S3_tv_last": f3,
              "S6_mi_adjacent": f6, "S6_rs_repeated_pairs": frs,
              "S7_out_share_first": float((cells[first_idx] == 0).mean()),
              "S7_out_share_all": float((cells == 0).mean())},
        "R": {"S1_mean_line_len": float(lengths.mean()),
              "S2_tv_first": r2, "S3_tv_last": r3,
              "S6_mi_adjacent": r6, "S6_rs_repeated_pairs": rrs,
              "S7_out_share_first": float((cc[first_idx] == 0).mean()),
              "S7_out_share_all": float((cc == 0).mean())},
        "verdicts": verdicts,
        "descriptive": {
            "S4": {"gain_F": f2 - float(S2.mean()), "gain_R": r2 - float(S2.mean()),
                   "note": "وصفية؛ نفس ضابط S2"},
            "S5": {"gain_F": f3 - float(S3.mean()), "gain_R": r3 - float(S3.mean()),
                   "note": "وصفية؛ نفس ضابط S3"},
            "S7": {"out_share_first_F": float((cells[first_idx] == 0).mean()),
                   "out_share_first_R": float((cc[first_idx] == 0).mean()),
                   "out_share_all": float((cells == 0).mean())},
        },
        "s6_check": s6,
        "n_adjudicated": n,
        "rule_branch": "n=%d" % n,
        "overall": overall, "overall_reason": why,
        "numeric_branch": numeric,
        "stopped": False,
    }
    json.dump(result, open(os.path.join(OUT, "result.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"overall": overall, "why": why, "n": n,
                      "v": {k: (verdicts[k]["verdict"], round(verdicts[k]["F"], 6), round(verdicts[k]["R"], 6),
                                verdicts[k]["readings_used"]) for k in verdicts}}, ensure_ascii=False))
    return 0


def report():
    d = json.load(open(os.path.join(OUT, "result.json"), encoding="utf-8"))
    L = []
    L.append("AUTHOR: Instinct")
    L.append("")
    L.append("# نتيجة H4-b — القراءة بالعكس، بقاعدة حسم مقفولة")
    L.append("")
    L.append("البروتوكول: `%s` · هاشه `%s`." % (d["protocol"], d["protocol_sha256"]))
    L.append("السكربت: `%s` · هاشه `%s`." % (d["script"], d["script_sha256"]))
    L.append("البذرة `%d` · عدد الخلطات `%d` · شبكة الخلايا %d×%d من نصف الأسطر الأول." % (
        d["seed"], d["shuffles"], d["grid"], d["grid"]))
    L.append("")
    L.append("**إفصاح:** البروتوكول ده اتكتب بعد نتيجة H4 (`e418a38`)، ومكتوب صريح في أول ملف البروتوكول. القاعدة اتقفلت بهاشها قبل أي رقم من التشغيل ده.")
    L.append("")
    L.append("## الحكم")
    L.append("")
    L.append("**%s** — %s (فرع القاعدة: `%s`)." % (AR.get(d["overall"], d["overall"]), d["overall_reason"], d["rule_branch"]))
    L.append("")
    L.append("**معنى الحكم:** تمرير = الاتجاه مش حامل للمعلومة · فشل = الاتجاه حامل للمعلومة · غير حاسم = مفيش حكم (بند ٧).")
    L.append("")
    L.append("**القاعدة المنفذة (بند ٧.٣):** %s" % RULE_TEXT.get(d["rule_branch"], "—"))
    L.append("")
    L.append("**n = %d** إحصائية ليها حكم: %s." % (d["n_adjudicated"],
             " · ".join("%s = %s" % (k, VN.get(v["verdict"], v["verdict"])) for k, v in d["verdicts"].items())))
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
    L.append("## السلالة (خط الأساس H4)")
    L.append("")
    L.append("| الملف | SHA-256 | مطابق |")
    L.append("|---|---|---|")
    for k, v in d["lineage"].items():
        L.append("| `%s` | `%s` | %s |" % (k, v["sha256"], "أيوه" if v["match"] else "لأ"))
    L.append("")
    L.append("## فحص سلامة التحويل")
    L.append("")
    L.append("| الفحص | النتيجة |")
    L.append("|---|---|")
    for k, v in d["integrity"].items():
        L.append("| %s | %s |" % (k, "عدّى" if v else "فشل"))
    L.append("")
    s6 = d["s6_check"]
    L.append("## S6 — فحص الثبات (مش إحصائية بحكم)")
    L.append("")
    L.append("| البند | القيمة |")
    L.append("|---|---|")
    L.append("| MI المصحّح على الكتاب F | %.6f |" % s6["mi_F"])
    L.append("| MI المصحّح على المعكوس R | %.6f |" % s6["mi_R"])
    L.append("| \\|F − R\\| | %.3e |" % s6["mi_abs_diff"])
    L.append("| التسامح | %.0e |" % s6["mi_tolerance"])
    L.append("| نسبة الأزواج المتكرّرة F | %.6f |" % s6["rs_F"])
    L.append("| نسبة الأزواج المتكرّرة R | %.6f |" % s6["rs_R"])
    L.append("| متوسط الخلط (MI) | %.6f |" % s6["shuffle_mean_mi"])
    L.append("| أقل/أقصى الخلط (MI) | %.6f – %.6f |" % (s6["shuffle_min_mi"], s6["shuffle_max_mi"]))
    L.append("| متوسط الخلط (نسبة التكرار) | %.6f |" % s6["shuffle_mean_rs"])
    L.append("| مقياس Miller–Madow (بت) | %.1f |" % s6["miller_madow_bits"])
    L.append("| خلايا غير فاضية (صفوف × أعمدة) | %d × %d |" % (s6["K_rows"], s6["K_cols"]))
    L.append("| أزواج | %d |" % s6["N_pairs"])
    L.append("| log2(عدد الأزواج) | %.6f |" % s6["log2_N_pairs"])
    L.append("| نتيجة الفحص | %s |" % ("عدّى" if s6["passed"] else "فشل"))
    L.append("")
    L.append("## الإحصاءات والحكم")
    L.append("")
    L.append("| الإحصائية | الكتاب F | المعكوس R | R−F | مدى الخلط ٩٥٪ | عرض المدى | نصف العرض | قراءة أ منفذة؟ | قراءة أ: R جوه المدى؟ | قراءة ب: \\|R−F\\| ≤ نصف العرض؟ | الحكم |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    names = {"S2": "S2 انحراف أول السطر", "S3": "S3 انحراف آخر السطر"}
    for k in ("S2", "S3"):
        v = d["verdicts"][k]
        L.append("| %s | %.6f | %.6f | %+.6f | %.6f – %.6f | %.6f | %.6f | %s | %s | %s | **%s** |" % (
            names[k], v["F"], v["R"], v["R_minus_F"], v["null_q2.5"], v["null_q97.5"], v["null_width"],
            v["half_width"], "أيوه" if v["reading_A_applied"] else "لأ (F بره المدى)",
            "أيوه" if v["reading_A_in_band"] else ("لأ" if v["reading_A_applied"] else "—"),
            "أيوه" if v["reading_B_within_half_width"] else "لأ",
            VN.get(v["verdict"], v["verdict"])))
    L.append("")
    L.append("| الإحصائية | متوسط الخلط | وسيط الخلط | أقل | أقصى | مدى فروق الخلط ٩٥٪ (H4-style، وصفي) | R−F جوه مدى الفروق؟ (وصفي) |")
    L.append("|---|---|---|---|---|---|---|")
    for k in ("S2", "S3"):
        v = d["verdicts"][k]
        L.append("| %s | %.6f | %.6f | %.6f | %.6f | %.6f – %.6f | %s |" % (
            k, v["null_mean"], v["null_q50"], v["null_min"], v["null_max"],
            v["h4_style_diff_q2.5"], v["h4_style_diff_q97.5"],
            "أيوه" if v["h4_style_diff_in_band"] else "لأ"))
    L.append("")
    L.append("**S4/S5 (وصفية):** مكسب أول السطر في الكتاب `%.6f` وفي المعكوس `%.6f` · مكسب آخر السطر في الكتاب `%.6f` وفي المعكوس `%.6f`." % (
        d["descriptive"]["S4"]["gain_F"], d["descriptive"]["S4"]["gain_R"],
        d["descriptive"]["S5"]["gain_F"], d["descriptive"]["S5"]["gain_R"]))
    L.append("")
    L.append("**S7 (وصفي):** نسبة OUT في أول السطر `%.6f` في الكتاب و`%.6f` في المعكوس، والنسبة العامة `%.6f`." % (
        d["descriptive"]["S7"]["out_share_first_F"], d["descriptive"]["S7"]["out_share_first_R"],
        d["descriptive"]["S7"]["out_share_all"]))
    L.append("")
    L.append("## فرع القيم")
    L.append("")
    L.append("غير قابل للتقييم: %s" % d["numeric_branch"]["reason"])
    L.append("")
    L.append("## حدود التشغيل")
    L.append("")
    L.append("- الحكم على مستوى المتن، حسب بند ٧ من البروتوكول. مفيش حكم لكل قسم.")
    L.append("- S2 وS3 صورتين متعاكستين لنفس التماثل (R في S2 = F في S3)، وS6 ثابت بالبناء — فالحكم مش بيعتمد على عددهم (بند ٧.٣).")
    L.append("- كل رقم فوق طالع من `result.json` في نفس المجلد.")
    L.append("")
    open(os.path.join(OUT, "RESULT.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote RESULT.md", len(L), "lines")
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
