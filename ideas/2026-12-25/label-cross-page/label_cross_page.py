#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""label_cross_page.py — اللافتات من بعضها ولا كل صفحة بكلماتها؟

بيطبق `PROTOCOL-label-cross-page.md` حرفيًا: Stage A (تكرار عبر الصفحات فوق العشوائي)
و Stage B (نمط موضعي جوه الصفحة). مفيش قراءة ومفيش معنى ومفيش تفسير.

التشغيل من جذر المستودع:
    python3 ideas/2026-12-25/label-cross-page/label_cross_page.py \
        --md-out ideas/2026-12-25/label-cross-page/RESULT-label-cross-page.md \
        --json-out ideas/2026-12-25/label-cross-page/result-label-cross-page.json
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
    "token_normalizer_source": "outputs/instinct/label_vs_text_census.py",
    "unit_function": "su",
    "unit_source": "scripts/invariants.py",
    "min_label_tokens": 800,
    "min_pages": 40,
    "draws": 9999,
    "seed": 20261225,
    "A_alpha": 0.01,
    "A_success_ratio": 1.25,
    "A_fail_ratio": 1.10,
    "B_min_types": 5,
    "B_min_occurrences": 3,
    "B_alpha": 0.01,
    "B_success_effect": 0.15,
    "B_fail_effect": 0.05,
}
B = PROTOCOL_BINDINGS


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


norm_tokens = load_module("label_vs_text_census", CENSUS).norm_tokens


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load():
    section_of = {r["page"]: r["section"] for r in csv.DictReader(open(MAP, encoding="utf-8"))}
    pages = []          # صفحة لكل توكن لافتة، بترتيب الملف
    tokens = []
    per_page = defaultdict(list)
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line.rstrip("\n"))
        if not m:
            continue
        tag, body = m.groups()
        parts = tag.split(",")
        if len(parts) < 2:
            continue
        code = parts[1]
        if len(code) < 2 or code[1] != "L":
            continue
        page = parts[0].split(".")[0]
        for t in norm_tokens(body):
            pages.append(page)
            tokens.append(t)
            per_page[page].append(t)
    return pages, tokens, per_page, section_of


def cross_page_count(pages, tokens):
    seen = defaultdict(set)
    for p, t in zip(pages, tokens):
        seen[t].add(p)
    return sum(1 for t, s in seen.items() if len(s) >= 2), seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md-out", default=None)
    ap.add_argument("--json-out", default=None)
    a = ap.parse_args()

    pages, tokens, per_page, section_of = load()
    out = {
        "inputs": {"ZL3b-n.txt": sha256(ZL), "section-map-pages.csv": sha256(MAP)},
        "bindings": B,
        "label_tokens": len(tokens),
        "label_types": len(set(tokens)),
        "label_pages": len(per_page),
        "types_repeated_anywhere": sum(1 for t, c in Counter(tokens).items() if c >= 2),
    }

    if len(tokens) < B["min_label_tokens"] or len(per_page) < B["min_pages"]:
        out["verdict"] = {"result": "غير قابل للتنفيذ", "reason": "أقل من حد الأهلية"}
        emit(out, a)
        return 0

    R_obs, seen = cross_page_count(pages, tokens)
    out["stage_a"] = {
        "R_observed": R_obs,
        "types_same_page_only": sum(1 for t, s in seen.items() if len(s) == 1 and Counter(tokens)[t] >= 2),
    }

    # الضابط: خلط الصفحات مع الحفاظ على حجم كل صفحة وعلى توزيع الأنواع
    page_order = []
    for p in pages:
        if not page_order or page_order[-1] != p:
            page_order.append(p)
    sizes = [len(per_page[p]) for p in page_order]
    rng = random.Random(B["seed"])
    pool = list(tokens)
    null = []
    for _ in range(B["draws"]):
        rng.shuffle(pool)
        i = 0
        seen_n = defaultdict(set)
        for p, n in zip(page_order, sizes):
            for t in pool[i:i + n]:
                seen_n[t].add(p)
            i += n
        null.append(sum(1 for s in seen_n.values() if len(s) >= 2))
    mean_null = sum(null) / len(null)
    p_val = (1 + sum(1 for x in null if x >= R_obs)) / (len(null) + 1)
    ratio = R_obs / mean_null if mean_null else None
    out["stage_a"].update({
        "null_mean": round(mean_null, 6),
        "null_max": max(null),
        "ratio": round(ratio, 6) if ratio else None,
        "p": p_val,
    })
    if p_val <= B["A_alpha"] and ratio and ratio >= B["A_success_ratio"]:
        sa = "نجاح"
    elif p_val > B["A_alpha"] or not ratio or ratio <= B["A_fail_ratio"]:
        sa = "فشل"
    else:
        sa = "غير حاسم"
    out["stage_a"]["verdict"] = sa

    # Stage B
    if sa != "نجاح":
        out["stage_b"] = {"verdict": "ما اتحسبش — Stage A مش نجاح"}
    else:
        ranks = defaultdict(list)
        for p in page_order:
            for i, t in enumerate(per_page[p], start=1):
                ranks[t].append((p, i))
        eligible = {t: r for t, r in ranks.items()
                    if len({p for p, _ in r}) >= 2 and len(r) >= B["B_min_occurrences"]}
        out["stage_b"] = {"eligible_types": len(eligible)}
        if len(eligible) < B["B_min_types"]:
            out["stage_b"]["verdict"] = "غير قابل للتنفيذ — أقل من ٥ أنواع مؤهلة"
        else:
            def stat(sample):
                vals = []
                for t, rs in sample:
                    c = Counter(r for _, r in rs)
                    vals.append(c.most_common(1)[0][1] / len(rs))
                return sum(vals) / len(vals) if vals else 0.0

            obs = stat(list(eligible.items()))
            rng2 = random.Random(B["seed"])
            null_b = []
            for _ in range(B["draws"]):
                sample = []
                for t, rs in eligible.items():
                    fake = [(p, rng2.randint(1, len(per_page[p]))) for p, _ in rs]
                    sample.append((t, fake))
                null_b.append(stat(sample))
            mean_b = sum(null_b) / len(null_b)
            p_b = (1 + sum(1 for x in null_b if x >= obs)) / (len(null_b) + 1)
            eff = obs - mean_b
            out["stage_b"].update({
                "observed": round(obs, 6),
                "null_mean": round(mean_b, 6),
                "effect": round(eff, 6),
                "p": p_b,
            })
            if p_b <= B["B_alpha"] and eff >= B["B_success_effect"]:
                out["stage_b"]["verdict"] = "نجاح — نمط موضعي"
            elif p_b > B["B_alpha"] or eff < B["B_fail_effect"]:
                out["stage_b"]["verdict"] = "فشل — مفيش نمط موضعي"
            else:
                out["stage_b"]["verdict"] = "غير حاسم"

    emit(out, a)
    return 0


def emit(out, a):
    if a.json_out:
        json.dump(out, open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    L = ["# نتيجة: اللافتات من بعضها ولا كل صفحة بكلماتها؟", "",
         "كل رقم هنا من `label_cross_page.py`. مفيش قراءة ومفيش تفسير.", "",
         "## الأعداد", "",
         "- توكنات لافتة: **%d** · أنواع: **%d** · صفحات عليها لافتات: **%d** · أنواع متكررة أصلاً: **%d**"
         % (out["label_tokens"], out["label_types"], out["label_pages"], out["types_repeated_anywhere"]), ""]
    if "R_observed" in out.get("stage_a", {}):
        sa = out["stage_a"]
        L += ["## Stage A — تكرار عبر الصفحات", "",
              "- R المرصود (أنواع على صفحتين أو أكتر): **%d**" % sa["R_observed"],
              "- أنواع بتتكرر على نفس الصفحة بس: **%d**" % sa["types_same_page_only"],
              "- متوسط الضابط: **%.6f** · أقصى الضابط: **%d** · النسبة: **%s** · p = **%.4f**"
              % (sa["null_mean"], sa["null_max"], sa["ratio"], sa["p"]),
              "", "**الحكم: %s**" % sa["verdict"], ""]
    if "stage_b" in out:
        sb = out["stage_b"]
        L += ["## Stage B — نمط موضعي", ""]
        if "observed" in sb:
            L += ["- أنواع مؤهلة: **%d** · المرصود: **%.6f** · متوسط الضابط: **%.6f** · الفرق: **%.6f** · p = **%.4f**"
                  % (sb["eligible_types"], sb["observed"], sb["null_mean"], sb["effect"], sb["p"])]
        else:
            L += ["- أنواع مؤهلة: **%d**" % sb.get("eligible_types", 0)]
        L += ["", "**الحكم: %s**" % sb["verdict"], ""]
    if "verdict" in out:
        L += ["**الحكم: %s** — %s" % (out["verdict"]["result"], out["verdict"].get("reason", "")), ""]
    L += ["## إعادة التشغيل", "", "```",
          "python3 ideas/2026-12-25/label-cross-page/label_cross_page.py \\",
          "  --md-out ideas/2026-12-25/label-cross-page/RESULT-label-cross-page.md \\",
          "  --json-out ideas/2026-12-25/label-cross-page/result-label-cross-page.json", "```"]
    text = "\n".join(L) + "\n"
    if a.md_out:
        open(a.md_out, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
