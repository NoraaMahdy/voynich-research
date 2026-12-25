#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""label_form_or_lexicon.py — هل اللافتات صيغة مختصرة من مفردات المتن، ولا مفردات تانية؟

بيطبق بروتوكول `ideas/2026-12-25/label-form/PROTOCOL-label-form-or-lexicon.md` حرفيًا.
مفيش قراءة، ومفيش معنى، ومفيش تفسير: أرقام وحكم بالمعيار المقفول بس.

التشغيل:
    python3 ideas/2026-12-25/label-form/label_form_or_lexicon.py --dry-run   # عدّادات بس، بلا نِسَب
    python3 ideas/2026-12-25/label-form/label_form_or_lexicon.py \
        --md-out ideas/2026-12-25/label-form/RESULT-label-form.md \
        --json-out ideas/2026-12-25/label-form/result-label-form.json
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ZL = os.path.join(ROOT, "inputs", "ZL3b-n.txt")
MAP = os.path.join(ROOT, "inputs", "section-map-pages.csv")
CENSUS = os.path.join(ROOT, "outputs", "instinct", "label_vs_text_census.py")
INVARIANTS = os.path.join(ROOT, "scripts", "invariants.py")

PROTOCOL_BINDINGS = {
    "transformations": ["drop_first_unit", "drop_last_unit", "drop_first_and_last_units"],
    "token_normalizer_source": "outputs/instinct/label_vs_text_census.py",
    "unit_function": "su",
    "unit_source": "scripts/invariants.py",
    "unmatched_min": 300,
    "stratum_min_pool": 20,
    "draws": 9999,
    "seed": 20261225,
    "alpha_primary": 0.0033,
    "alpha_secondary": 0.01,
    "effect_primary": 0.10,
    "effect_secondary": 0.05,
    "effect_fail": 0.05,
    "match_scope": "same_section",
    "null1_pool": "all_prose_same_section_same_length",
    "null2_pool": "single_token_line_prose_same_section_same_length",
    "null2_fallback_pool": "line_initial_prose_same_section_same_length",
}
B = PROTOCOL_BINDINGS
TRANSFORMS = ("drop_first_unit", "drop_last_unit", "drop_first_and_last_units")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


census = load_module("label_vs_text_census", CENSUS)
invariants = load_module("invariants", INVARIANTS)
norm_tokens = census.norm_tokens
su = invariants.su


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def transform(units, kind):
    if kind == "drop_first_unit":
        return "".join(units[1:]) if len(units) > 1 else ""
    if kind == "drop_last_unit":
        return "".join(units[:-1]) if len(units) > 1 else ""
    if kind == "drop_first_and_last_units":
        return "".join(units[1:-1]) if len(units) > 2 else ""
    raise ValueError(kind)


def load():
    section_of = {r["page"]: r["section"] for r in csv.DictReader(open(MAP, encoding="utf-8"))}
    labels = []            # (section, token)
    prose_types = defaultdict(set)
    pool1 = defaultdict(list)   # (section, len) -> tokens
    pool2 = defaultdict(list)   # single-token prose lines
    pool2b = defaultdict(list)  # line-initial prose tokens
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line.rstrip("\n"))
        if not m:
            continue
        tag, body = m.groups()
        parts = tag.split(",")
        if len(parts) < 2:
            continue
        page = parts[0].split(".")[0]
        code = parts[1]
        if len(code) < 2:
            continue
        kind = code[1]
        sec = section_of.get(page, "?")
        toks = norm_tokens(body)
        if kind == "L":
            for t in toks:
                labels.append((sec, t))
        elif kind == "P":
            for i, t in enumerate(toks):
                prose_types[sec].add(t)
                L = len(su(t))
                pool1[(sec, L)].append(t)
                if len(toks) == 1:
                    pool2[(sec, L)].append(t)
                if i == 0:
                    pool2b[(sec, L)].append(t)
    return labels, prose_types, pool1, pool2, pool2b


def build_hits(prose_types, pool1):
    """لكل (قسم، توكن) → إصابة/لا لكل تحويل، على أنواع متن نفس القسم."""
    hits = {}
    for key, toks in pool1.items():
        sec = key[0]
        types = prose_types[sec]
        for t in toks:
            k = (sec, t)
            if k in hits:
                continue
            units = su(t)
            hits[k] = tuple(transform(units, kk) in types if transform(units, kk) else False for kk in TRANSFORMS)
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md-out", default=None)
    ap.add_argument("--json-out", default=None)
    ap.add_argument("--dry-run", action="store_true", help="عدّادات الأهلية بس، بلا أي نسبة أو حكم")
    a = ap.parse_args()

    labels, prose_types, pool1, pool2, pool2b = load()
    out = {
        "inputs": {"ZL3b-n.txt": sha256(ZL), "section-map-pages.csv": sha256(MAP)},
        "bindings": B,
        "label_tokens": len(labels),
        "label_types": len(set(t for _, t in labels)),
        "prose_types_total": sum(len(s) for s in prose_types.values()),
    }

    unmatched = [(sec, t) for sec, t in labels if t not in prose_types[sec]]
    out["unmatched"] = len(unmatched)
    out["unmatched_types"] = len(set(t for _, t in unmatched))
    out["exact_match_share"] = round(1 - len(unmatched) / len(labels), 6)

    # الأهلية: طبقات (قسم × طول) فيها ٢٠ كلمة متن على الأقل
    kept, dropped = [], Counter()
    for sec, t in unmatched:
        L = len(su(t))
        if len(pool1[(sec, L)]) >= B["stratum_min_pool"]:
            kept.append((sec, t, L))
        else:
            dropped[sec] += 1
    out["kept"] = len(kept)
    out["dropped_by_section"] = dict(sorted(dropped.items()))
    out["strata_kept"] = len({(s, L) for s, _, L in kept})

    if len(unmatched) < B["unmatched_min"]:
        out["verdict"] = {"result": "غير قابل للتنفيذ", "reason": "المجموعة غير المطابقة أقل من الحد"}
        emit(out, a)
        return 0
    if a.dry_run:
        print(json.dumps({k: out[k] for k in ("label_tokens", "label_types", "unmatched", "unmatched_types",
                                              "exact_match_share", "kept", "strata_kept", "dropped_by_section")},
                         ensure_ascii=False, indent=1))
        return 0

    hits = build_hits(prose_types, pool1)
    kept.sort(key=lambda x: (x[0], x[2], x[1]))

    # النسب المرصودة
    denom = {k: 0 for k in TRANSFORMS}
    obs_hits = {k: 0 for k in TRANSFORMS}
    for sec, t, L in kept:
        units = su(t)
        for k in TRANSFORMS:
            cand = transform(units, k)
            if not cand:
                continue
            denom[k] += 1
            if cand in prose_types[sec]:
                obs_hits[k] += 1
    observed = {k: (obs_hits[k] / denom[k] if denom[k] else None) for k in TRANSFORMS}

    # الضابطان
    rng = random.Random(B["seed"])
    n1 = {k: [] for k in TRANSFORMS}
    n2 = {k: [] for k in TRANSFORMS}
    fallback_used = 0
    for _ in range(B["draws"]):
        h1 = {k: 0 for k in TRANSFORMS}
        h2 = {k: 0 for k in TRANSFORMS}
        for sec, t, L in kept:
            p1 = pool1[(sec, L)]
            tok1 = p1[rng.randrange(len(p1))]
            h = hits[(sec, tok1)]
            for i, k in enumerate(TRANSFORMS):
                if h[i]:
                    h1[k] += 1
            p2 = pool2.get((sec, L))
            if not p2 or len(p2) < B["stratum_min_pool"]:
                p2 = pool2b.get((sec, L)) or p1
            tok2 = p2[rng.randrange(len(p2))]
            h2i = hits.get((sec, tok2))
            if h2i is None:
                units = su(tok2)
                h2i = tuple(transform(units, k) in prose_types[sec] if transform(units, k) else False
                            for k in TRANSFORMS)
            for i, k in enumerate(TRANSFORMS):
                if h2i[i]:
                    h2[k] += 1
        for k in TRANSFORMS:
            if denom[k]:
                n1[k].append(h1[k] / denom[k])
                n2[k].append(h2[k] / denom[k])
    for (sec, L), toks in pool2.items():
        if len(toks) < B["stratum_min_pool"]:
            fallback_used += 1

    res = {}
    for k in TRANSFORMS:
        if not denom[k] or not n1[k]:
            res[k] = {"denominator": denom[k], "observed": None}
            continue
        m1 = sum(n1[k]) / len(n1[k])
        m2 = sum(n2[k]) / len(n2[k])
        p1 = (1 + sum(1 for x in n1[k] if x >= observed[k])) / (len(n1[k]) + 1)
        p2 = (1 + sum(1 for x in n2[k] if x >= observed[k])) / (len(n2[k]) + 1)
        res[k] = {
            "denominator": denom[k],
            "observed": round(observed[k], 6),
            "null1_mean": round(m1, 6),
            "effect1": round(observed[k] - m1, 6),
            "p1": p1,
            "null2_mean": round(m2, 6),
            "effect2": round(observed[k] - m2, 6),
            "p2": p2,
        }
    out["results"] = res
    out["null2_strata_fallback"] = fallback_used

    passes1 = [k for k in TRANSFORMS if k in res and res[k]["observed"] is not None
               and res[k]["p1"] <= B["alpha_primary"] and res[k]["effect1"] >= B["effect_primary"]]
    passes2 = [k for k in passes1 if res[k]["p2"] <= B["alpha_secondary"] and res[k]["effect2"] >= B["effect_secondary"]]
    fails = [k for k in TRANSFORMS if k in res and res[k]["observed"] is not None
             and (res[k]["p1"] > B["alpha_primary"] or res[k]["effect1"] < B["effect_fail"])]
    if passes2:
        verdict = {"result": "نجاح", "meaning": "الفرق شكلي", "transforms": passes2}
    elif passes1 and not passes2:
        verdict = {"result": "غير حاسم", "meaning": "الأثر مش خاص باللافتات — الضابط ٢ عدّى زي الضابط ١",
                   "transforms": passes1}
    elif len(fails) == len([k for k in TRANSFORMS if k in res and res[k]["observed"] is not None]):
        verdict = {"result": "فشل", "meaning": "الفرق مفردات"}
    else:
        verdict = {"result": "غير حاسم", "meaning": "بين المعيارين"}
    out["verdict"] = verdict

    emit(out, a)
    return 0


def emit(out, a):
    if a.json_out:
        json.dump(out, open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    L = ["# نتيجة: اللافتة شكل ولا مفردات؟", "",
         "كل رقم هنا من `label_form_or_lexicon.py`. مفيش قراءة ومفيش تفسير.", "",
         "## الأعداد", "",
         "- توكنات لافتة: **%d** · أنواع: **%d** · مطابق حرفي: **%.6f**"
         % (out["label_tokens"], out["label_types"], out["exact_match_share"]),
         "- غير مطابق: **%d** توكن (**%d** نوع) · داخل الطبقات المؤهلة: **%d** · طبقات: **%d**"
         % (out["unmatched"], out["unmatched_types"], out["kept"], out["strata_kept"]),
         ""]
    if "results" in out:
        L += ["## التحويلات", "",
              "| التحويل | المقام | المرصود | متوسط الضابط ١ | الأثر ١ | p1 | متوسط الضابط ٢ | الأثر ٢ | p2 |",
              "|---|---|---|---|---|---|---|---|---|"]
        for k in TRANSFORMS:
            r = out["results"][k]
            if r.get("observed") is None:
                L.append("| %s | %d | — | — | — | — | — | — | — |" % (k, r["denominator"]))
            else:
                L.append("| %s | %d | %.6f | %.6f | %.6f | %.4f | %.6f | %.6f | %.4f |"
                         % (k, r["denominator"], r["observed"], r["null1_mean"], r["effect1"], r["p1"],
                            r["null2_mean"], r["effect2"], r["p2"]))
        L += ["", "## الحكم", "",
              "- **%s** — %s" % (out["verdict"]["result"], out["verdict"].get("meaning", ""))]
        if out["verdict"].get("transforms"):
            L.append("- التحويلات: %s" % ", ".join(out["verdict"]["transforms"]))
        L += ["", "الضابط ٢ اتحول لمجموعة أول السطر في **%d** طبقة." % out["null2_strata_fallback"]]
    else:
        L += ["## الحكم", "", "- **%s** — %s" % (out["verdict"]["result"], out["verdict"].get("reason", ""))]
    L += ["", "## إعادة التشغيل", "", "```",
          "python3 ideas/2026-12-25/label-form/label_form_or_lexicon.py \\",
          "  --md-out ideas/2026-12-25/label-form/RESULT-label-form.md \\",
          "  --json-out ideas/2026-12-25/label-form/result-label-form.json", "```"]
    text = "\n".join(L) + "\n"
    if a.md_out:
        open(a.md_out, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
