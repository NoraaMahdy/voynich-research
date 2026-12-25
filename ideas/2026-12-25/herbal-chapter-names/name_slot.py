#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""name_slot.py — الخطوة ٢ من خطة الاسم: قالب الافتتاح وخانة الاسم في القسم الهيربالي.

بيقيس، على الصفحات الهيربالية المؤهلة بس:
  تركيز T1 وT2 وT3 وT4 · عدد أنواع خانة الاسم · D(x) لكل موضع
  الضابط أ (موضع T3) · الضابط ب (قسم recipes)
وبعدها بيطبّق معايير Stage A وStage A2 المقفولة في البروتوكول والملحقين.

مفيش توليد نص، ومفيش تعديل على inputs/، ومفيش تفسير معنى.

التشغيل من جذر المستودع:
    python3 ideas/2026-12-25/herbal-chapter-names/name_slot.py \
        --md-out ideas/2026-12-25/herbal-chapter-names/RESULT-name-slot.md \
        --json-out ideas/2026-12-25/herbal-chapter-names/result-name-slot.json
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ZL = os.path.join(ROOT, "inputs", "ZL3b-n.txt")
MAP = os.path.join(ROOT, "inputs", "section-map-pages.csv")
INVARIANTS = os.path.join(ROOT, "scripts", "invariants.py")
CENSUS = os.path.join(ROOT, "outputs", "instinct", "label_vs_text_census.py")

# التصريح اللي preflight_check.py بيقارنه بالبروتوكول. أي تعديل هنا لازم يتطابق مع نص البروتوكول.
PROTOCOL_BINDINGS = {
    "token_normalizer_source": "outputs/instinct/label_vs_text_census.py",
    "unit_function": "su",
    "unit_source": "scripts/invariants.py",
    "opening_line_prefixes": ["@", "*"],
    "opening_line_type": "P",
    "min_tokens_opening": 4,
    "min_tokens_prose": 4,
    "min_eligible_pages": 100,
    "name_slot_conc_threshold": 0.40,
    "concentration_formula": "share_of_eligible_pages_with_top_type_at_position",
    "A_success_conc": 0.40,
    "A_success_ratio_T3": 3.0,
    "A_success_ratio_recipes": 3.0,
    "A_fail_conc": 0.20,
    "A_fail_ratio_T3": 1.5,
    "B_control_min_eligible": 10,
    "A2_success_D": 0.70,
    "A2_fail_D": 0.50,
    "A2_fail_ratio": 0.80,
    "SB_min_pairs": 8,
    "SB_min_chain": 3,
    "SB_success_ratio": 0.60,
    "SB_fail_ratio": 0.40,
    "chain_rule": "longest_only",
    "chain_function": "longest_chain",
    "name_normalization": "lower_strip_space_punct",
}
B = PROTOCOL_BINDINGS


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


census = load_module("label_vs_text_census", CENSUS)
invariants = load_module("invariants", INVARIANTS)
norm_tokens = census.norm_tokens   # نفس التطبيع المسجل، مستورد مش معاد كتابته
su = invariants.su


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_section_map():
    import csv
    rows = list(csv.DictReader(open(MAP, encoding="utf-8")))
    order = {}
    herbal, recipes = [], []
    for i, r in enumerate(rows):
        page = r["page"]
        order[page] = i
        if r["section"] == "herbal":
            herbal.append(page)
        elif r["section"] == "recipes":
            recipes.append(page)
    return herbal, recipes


def load_pages():
    """صفحة → قائمة (locus, code, tokens) لأسطر المتن P بس."""
    pages = {}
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
        if len(code) < 2 or code[1] != B["opening_line_type"]:
            continue
        pages.setdefault(page, []).append((parts[0], code, norm_tokens(body)))
    return pages


def page_profile(pages, page):
    lines = pages.get(page, [])
    prose_tokens = sum(len(t) for _, _, t in lines)
    opening = next((l for l in lines if l[1][:1] in B["opening_line_prefixes"]), None)
    return {
        "opening_locus": opening[0] if opening else None,
        "opening_tokens": opening[2] if opening else [],
        "prose_tokens": prose_tokens,
    }


def eligible(profile):
    return (profile["opening_locus"] is not None
            and len(profile["opening_tokens"]) >= B["min_tokens_opening"]
            and profile["prose_tokens"] >= B["min_tokens_prose"])


def position_stats(rows, pos):
    """تركيز(x) وD(x) على الصفحات المؤهلة. pos = 0..3 (T1..T4)."""
    toks = [r["opening_tokens"][pos] for r in rows]
    n = len(toks)
    c = Counter(toks)
    top, top_n = c.most_common(1)[0]
    return {
        "position": "T%d" % (pos + 1),
        "n": n,
        "top_type": top,
        "top_count": top_n,
        "concentration": round(top_n / n, 6),
        "distinct_types": len(c),
        "D": round(len(c) / n, 6),
    }


def longest_chain(pairs):
    """أطول سلسلة: تتابع فيه كل خطوة +1 في d و+1 في c. بيرجع (الطول, السلسلة)."""
    pairs = sorted(pairs, key=lambda p: p[0])
    by_d = {p[0]: p for p in pairs}
    best_len, best_end = 1, pairs[0][0]
    L = {}
    for d, c in pairs:
        prev = by_d.get(d - 1)
        L[d] = 1 + L.get(d - 1, 0) if prev and prev[1] + 1 == c else 1
        if L[d] > best_len:
            best_len, best_end = L[d], d
    chain, d = [], best_end
    while d in L:
        chain.append(by_d[d])
        prev = by_d.get(d - 1)
        if prev and prev[1] + 1 == by_d[d][1]:
            d -= 1
        else:
            break
    return best_len, list(reversed(chain))


def normalize_name(name):
    return re.sub(r"[^a-z]", "", name.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md-out", default=None)
    ap.add_argument("--json-out", default=None)
    ap.add_argument("--pairs", default=None, help="ملف الأزواج المؤكدة للـStage B (مش موجود دلوقتي)")
    a = ap.parse_args()

    herbal, recipes = load_section_map()
    pages = load_pages()

    rows = []
    for page in herbal:
        prof = page_profile(pages, page)
        if eligible(prof):
            rows.append(dict(page=page, **prof))

    out = {
        "inputs": {"ZL3b-n.txt": sha256(ZL), "section-map-pages.csv": sha256(MAP)},
        "bindings": B,
        "herbal_pages": len(herbal),
        "herbal_pages_with_opening": sum(1 for p in herbal if page_profile(pages, p)["opening_locus"]),
        "eligible_pages": len(rows),
        "positions": [position_stats(rows, i) for i in range(4)],
    }

    if len(rows) < B["min_eligible_pages"]:
        out["verdict"] = {"stage_a": "غير قابل للتنفيذ", "reason": "الصفحات المؤهلة أقل من الحد"}
        emit(out, a)
        return 0

    p1, p2, p3, p4 = out["positions"]
    slot_pos = 1 if p1["concentration"] >= B["name_slot_conc_threshold"] else 0
    slot = out["positions"][slot_pos]
    out["name_slot"] = {
        "position": slot["position"],
        "rule_applied": "T2_if_conc_T1_ge_threshold_else_T1",
        "distinct_types": slot["distinct_types"],
        "D": slot["D"],
        "share_of_pages_with_distinct_type": slot["D"],
    }

    # الضابط ب — recipes، بنفس شرط الأهلية
    r_rows = []
    for page in recipes:
        prof = page_profile(pages, page)
        if eligible(prof):
            r_rows.append(dict(page=page, **prof))
    out["control_recipes"] = {
        "pages_in_section": len(recipes),
        "eligible_pages": len(r_rows),
        "executable": len(r_rows) >= B["B_control_min_eligible"],
    }
    if r_rows:
        rc = position_stats(r_rows, 0)
        out["control_recipes"]["T1"] = rc
    else:
        out["control_recipes"]["T1"] = None

    # Stage A
    c1, c3 = p1["concentration"], p3["concentration"]
    ratio_t3 = c1 / c3 if c3 else None
    stage_a = {
        "conc_T1": c1,
        "conc_T3": c3,
        "ratio_T1_over_T3": round(ratio_t3, 6) if ratio_t3 else None,
        "control_b_executable": out["control_recipes"]["executable"],
    }
    if out["control_recipes"]["executable"] and out["control_recipes"]["T1"]:
        cr = out["control_recipes"]["T1"]["concentration"]
        stage_a["conc_recipes_T1"] = cr
        stage_a["ratio_T1_over_recipes"] = round(c1 / cr, 6) if cr else None
        success = (c1 >= B["A_success_conc"] and c1 >= B["A_success_ratio_T3"] * c3
                   and c1 >= B["A_success_ratio_recipes"] * cr)
        fail = (c1 < B["A_fail_conc"] or c1 < B["A_fail_ratio_T3"] * c3
                or c1 < B["A_fail_ratio_T3"] * cr)
    else:
        success = (c1 >= B["A_success_conc"] and c1 >= B["A_success_ratio_T3"] * c3)
        fail = (c1 < B["A_fail_conc"] or c1 < B["A_fail_ratio_T3"] * c3)
    stage_a["verdict"] = "فشل" if fail else ("نجاح" if success else "غير حاسم")
    out["stage_a"] = stage_a

    # Stage A2 — بيتحسب بس لو Stage A نجح
    a2 = {"computed": stage_a["verdict"] == "نجاح"}
    if a2["computed"]:
        D_name, D3, D4 = slot["D"], p3["D"], p4["D"]
        a2.update({
            "D_name": D_name, "D_T1": p1["D"], "D_T3": D3, "D_T4": D4,
            "success": D_name >= B["A2_success_D"] and D_name >= D3 and D_name >= D4,
            "fail": D_name < B["A2_fail_D"] or D_name < B["A2_fail_ratio"] * D3,
        })
        a2["verdict"] = "فشل" if a2["fail"] else ("نجاح" if a2["success"] else "غير حاسم")
    else:
        a2["verdict"] = "ما اتحسبش — Stage A مش نجاح"
    out["stage_a2"] = a2

    # Stage B — محتاج أزواج مؤكدة من محاذاة عمياء
    if not a.pairs or not os.path.exists(a.pairs):
        out["stage_b"] = {"verdict": "غير قابل للتنفيذ", "reason": "مفيش ملف أزواج مؤكدة"}
    else:
        pairs = json.load(open(a.pairs, encoding="utf-8"))
        clean, seen = [], {}
        for page, name in pairs:
            key = normalize_name(name)
            if page in seen:
                continue
            seen[page] = key
            clean.append((page, key))
        P = len(clean)
        if P < B["SB_min_pairs"]:
            out["stage_b"] = {"verdict": "غير قابل للتنفيذ", "P": P, "reason": "الأزواج أقل من الحد"}
        else:
            chapters = {}
            for page, key in clean:
                chapters.setdefault(key, len(chapters) + 1)
            order = {p: i + 1 for i, p in enumerate([x for x in herbal])}
            seq = [(order[p], chapters[k]) for p, k in clean]
            L_max, chain = longest_chain(seq)
            ratio = round(L_max / P, 6)
            if L_max < B["SB_min_chain"] or ratio < B["SB_fail_ratio"]:
                verdict = "فشل"
            elif ratio >= B["SB_success_ratio"]:
                verdict = "نجاح"
            else:
                verdict = "غير حاسم"
            out["stage_b"] = {"P": P, "L_max": L_max, "ratio": ratio, "chain": chain, "verdict": verdict}

    emit(out, a)
    return 0


def emit(out, a):
    if a.json_out:
        json.dump(out, open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    L = []
    L.append("# نتيجة: قالب الافتتاح وخانة الاسم — القسم الهيربالي")
    L.append("")
    L.append("كل رقم في الملف ده طالع من `name_slot.py`، مفيش رقم مكتوب بإيد.")
    L.append("")
    L.append("## الأهلية")
    L.append("")
    L.append("- صفحات هيربالية: **%d** · منها بسطر افتتاح: **%d** · مؤهلة: **%d**"
             % (out["herbal_pages"], out["herbal_pages_with_opening"], out["eligible_pages"]))
    L.append("")
    L.append("## المواضع")
    L.append("")
    L.append("| الموضع | n | النوع الأكثر تكرارًا | عدده | تركيز | أنواع | D |")
    L.append("|---|---|---|---|---|---|---|")
    for p in out["positions"]:
        L.append("| %s | %d | `%s` | %d | **%.6f** | %d | %.6f |"
                 % (p["position"], p["n"], p["top_type"], p["top_count"], p["concentration"], p["distinct_types"], p["D"]))
    L.append("")
    L.append("## الحكم")
    L.append("")
    if "stage_a" not in out:
        L.append("- **Stage A:** %s — %s" % (out["verdict"]["stage_a"], out["verdict"]["reason"]))
    else:
        sa = out["stage_a"]
        L.append("- **Stage A:** **%s** · تركيز T1 = %.6f · تركيز T3 = %.6f · النسبة = %s · الضابط ب %s"
                 % (sa["verdict"], sa["conc_T1"], sa["conc_T3"], sa["ratio_T1_over_T3"],
                    "قابل للتنفيذ" if sa["control_b_executable"] else "غير قابل للتنفيذ (اتشال من المعيار)"))
        if "conc_recipes_T1" in sa:
            L.append("  - recipes: تركيز T1 = %.6f · النسبة = %s" % (sa["conc_recipes_T1"], sa["ratio_T1_over_recipes"]))
        ns = out["name_slot"]
        L.append("- **خانة الاسم:** %s (قاعدة: %s) · أنواع %d · D = %.6f"
                 % (ns["position"], ns["rule_applied"], ns["distinct_types"], ns["D"]))
        a2 = out["stage_a2"]
        if a2["computed"]:
            L.append("- **Stage A2:** **%s** · D(name) = %.6f · D(T1) = %.6f · D(T3) = %.6f · D(T4) = %.6f"
                     % (a2["verdict"], a2["D_name"], a2["D_T1"], a2["D_T3"], a2["D_T4"]))
        else:
            L.append("- **Stage A2:** %s" % a2["verdict"])
        L.append("- **Stage B:** %s" % out["stage_b"]["verdict"])
    L.append("")
    L.append("## إعادة التشغيل")
    L.append("")
    L.append("```")
    L.append("python3 ideas/2026-12-25/herbal-chapter-names/name_slot.py \\")
    L.append("  --md-out ideas/2026-12-25/herbal-chapter-names/RESULT-name-slot.md \\")
    L.append("  --json-out ideas/2026-12-25/herbal-chapter-names/result-name-slot.json")
    L.append("```")
    text = "\n".join(L) + "\n"
    if a.md_out:
        open(a.md_out, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
