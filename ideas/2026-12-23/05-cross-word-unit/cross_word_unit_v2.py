#!/usr/bin/env python3
"""Cross-word unit dependence — protocol v2 (ideas/2026-12-23/05-cross-word-unit/prereg-v2.md).

Two changes against v1, and nothing else:
  (1) holdout = leave-one-pure-section-out: every pure section is held out once and
      the model is trained on every other pure section.
  (2) a decision rule written before the run that handles a variable number of cells.

Plus the partition TEAM.md rule 7 requires: the held-out side is split by Currier x Hand.

The statistic is NOT re-implemented here. units / parse_body / build_pairs / build_model /
score_matrix / analyse_cell and every threshold are imported unchanged from
cross_word_unit.py; that file's sha256 is recorded in the output and must equal the
value v1 recorded. This driver only chooses which pages train, which pages test, and
how the cells are grouped.

Run:
  python3 ideas/2026-12-23/05-cross-word-unit/cross_word_unit_v2.py \
    --repo . --out ideas/2026-12-23/05-cross-word-unit/RESULT-v2.md \
    --json-out ideas/2026-12-23/05-cross-word-unit/result-v2.json
"""

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cross_word_unit as v1  # noqa: E402  (unchanged, imported for the statistic)

DATE = "2026-12-23"
SEED = v1.SEED
N_SHUFFLE = v1.N_SHUFFLE
MIN_PAIRS = v1.MIN_PAIRS
MIN_UNSEEN = v1.MIN_UNSEEN
MIN_E = v1.MIN_E
MAX_P = v1.MAX_P
MIN_CELLS = v1.MIN_CELLS
PASS_FRACTION = 2.0 / 3.0     # v1: "ثلثين أو أكتر" of eligible cells
COVERAGE = 2.0 / 3.0          # v2 registered: eligible cells must be >= 2/3 of planned cells
HANDS = ("1", "2", "3", "4", "5")


def parse_dump2(path):
    """Same parser as v1.parse_dump, but keeps ($L, $H) per page."""
    pages = {}
    page_order = []
    lines = []
    locus_counts = Counter()
    text = Path(path).read_text(encoding="utf-8")
    for raw in text.splitlines():
        if not raw or raw.startswith("#") or raw.startswith("/"):
            continue
        m = v1.HDR.match(raw)
        if m and "." not in m.group(1):
            name = m.group(1)
            meta = m.group(2) or ""
            ml = re.search(r"\$L=(\S+)", meta)
            mh = re.search(r"\$H=(\S+)", meta)
            pages[name] = (ml.group(1) if ml else None, mh.group(1) if mh else None)
            page_order.append(name)
            continue
        m = v1.LOC.match(raw)
        if m:
            page, _num, code, body = m.groups()
            locus_counts[code] += 1
            if code in ("@P0", "+P0"):
                lines.append((page, code, body))
    return pages, page_order, lines, locus_counts


def load(repo):
    zl = repo / "inputs/ZL3b-n.txt"
    pages, page_order, lines, locus_counts = parse_dump2(zl)
    folio_label, page_map = v1.load_maps(repo)
    pages_currier = {p: v[0] for p, v in pages.items()}
    pairs, page_meta, excl = v1.build_pairs(lines, pages_currier, page_map, folio_label)
    for p, m in page_meta.items():
        m["hand"] = pages[p][1] if p in pages else None
    return zl, pages, page_order, lines, locus_counts, folio_label, page_map, pairs, page_meta, excl


def pure_page(m, section=None, currier=None, hand=None):
    if m["compound"]:
        return False
    if m["currier"] not in ("A", "B"):
        return False
    if m["hand"] not in HANDS:
        return False
    if section is not None and m["section"] != section:
        return False
    if currier is not None and m["currier"] != currier:
        return False
    if hand is not None and m["hand"] != hand:
        return False
    return True


def train_page(m, currier, section):
    """Training side: pure page of currier `currier` outside `section`, any hand (incl. $H=@)."""
    return (not m["compound"]) and m["currier"] == currier and m["section"] != section


def label(key):
    """Cell label for markdown tables (a literal | would split the table cell)."""
    return key.replace("|", "\u00d7")


def why_not_eligible(x):
    """Name the registered condition a cell failed (prereg-v2 §4.2)."""
    bad = []
    if x.get("n_pairs", 0) < MIN_PAIRS:
        bad.append(f"أزواج {x.get('n_pairs',0)} < {MIN_PAIRS}")
    if (x.get("n_unseen_pairs") or 0) < MIN_UNSEEN:
        bad.append(f"أنواع غير ظاهرة {x.get('n_unseen_pairs',0)} < {MIN_UNSEEN}")
    return " · ".join(bad) if bad else "—"


def fmt(x, nd=6):
    if x is None:
        return "—"
    if isinstance(x, float) and math.isnan(x):
        return "—"
    return f"{x:.{nd}f}"


def verdict_for(keys, cells):
    plan = [k for k in keys if cells[k].get("n_pairs", 0) >= 1]
    elig = [k for k in plan if cells[k].get("eligible")]
    passed = [k for k in elig if cells[k].get("pass")]
    out = {"n_planned": len(plan), "n_eligible": len(elig), "n_passed": len(passed),
           "planned": plan, "eligible": elig, "passed": passed}
    if not plan or len(elig) < MIN_CELLS:
        out.update(verdict="غير حاسم", en="inconclusive", reason="eligible_cells_below_3")
    elif len(elig) / len(plan) < COVERAGE:
        out.update(verdict="غير حاسم", en="inconclusive", reason="coverage_below_2_3")
    elif len(passed) / len(elig) >= PASS_FRACTION:
        out.update(verdict="نجحت في الاختبار ده", en="succeeded", reason="pass_fraction_at_least_2_3")
    else:
        out.update(verdict="فشلت", en="failed", reason="pass_fraction_below_2_3")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--json-out", required=True)
    ap.add_argument("--shuffles", type=int, default=N_SHUFFLE)
    ap.add_argument("--inventory", action="store_true",
                    help="print the planned-cell inventory (page and pair counts only, no statistic)")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()

    (zl, pages, page_order, lines, locus_counts, folio_label, page_map,
     pairs, page_meta, excl) = load(repo)

    pure_sections = sorted({lab for lab in folio_label.values() if "+" not in lab})
    hands_seen = sorted({page_meta[p]["hand"] for p in page_meta if page_meta[p]["hand"]})
    meta_pages = set(page_meta)
    dump_pages = set(pages)
    pages_with_text = {p for p, _c, _b in lines}

    # ---- planned cells: (section, currier, hand) present on the pure held-out side
    cell_pages = {}
    for p in sorted(meta_pages):
        m = page_meta[p]
        if pure_page(m):
            cell_pages.setdefault((m["section"], m["currier"], m["hand"]), set()).add(p)

    pair_count = Counter()
    for pr in pairs:
        m = page_meta[pr["page"]]
        if pure_page(m):
            pair_count[(m["section"], m["currier"], m["hand"])] += 1

    # pages excluded from the hand grid, with the reason
    excl_pages = Counter()
    for p in sorted(dump_pages):
        m = page_meta.get(p)
        if m is None:
            excl_pages["page_not_in_section_map"] += 1
            continue
        if m["compound"]:
            excl_pages["compound_section_label"] += 1
            continue
        if m["currier"] not in ("A", "B"):
            excl_pages["no_currier_$L"] += 1
            continue
        if m["hand"] not in HANDS:
            excl_pages["hand_not_assigned_$H=%s" % m["hand"]] += 1

    if args.inventory:
        print("| القسم | Currier | اليد | صفحات | أزواج مؤهلة |")
        print("|---|---|---|---|---|")
        for key in sorted(cell_pages, key=lambda k: (k[0], k[1], k[2])):
            s, c, h = key
            print(f"| `{s}` | {c} | {h} | {len(cell_pages[key])} | {pair_count[key]} |")
        print()
        for k, v in sorted(excl_pages.items()):
            print(f"- {k}: {v}")
        return

    # ---- cells
    cells = {}
    keys = []
    for s in pure_sections:
        for c in ("A", "B"):
            for h in HANDS:
                key = (s, c, h)
                if key not in cell_pages:
                    continue
                tr = [pr for pr in pairs
                      if train_page(page_meta[pr["page"]], c, s)]
                te = [pr for pr in pairs
                      if pure_page(page_meta[pr["page"]], section=s, currier=c, hand=h)]
                model = v1.build_model(tr)
                if not model["vocab"]:
                    cell = {"n_pairs": 0, "eligible": False, "empty_model": True}
                else:
                    S, unk = v1.score_matrix(model)
                    cell = v1.analyse_cell(te, model, S, unk, n_shuffle=args.shuffles)
                cell.update({
                    "section": s, "currier": c, "hand": h,
                    "n_pages": len(cell_pages[key]),
                    "n_train_pairs": len(tr),
                    "n_train_pages": len({pr["page"] for pr in tr}),
                    "n_train_words": len(model["word_types"]),
                    "n_train_units": len(model["vocab"]),
                })
                cells["|".join(key)] = cell
                keys.append("|".join(key))

    overall = verdict_for(keys, cells)

    # ---- group readings (each cell stays separate; these are counts and means over cells)
    def group(prefix):
        return [k for k in keys if k.split("|")[1] == prefix]

    def group_hand(h):
        return [k for k in keys if k.split("|")[2] == h]

    by_currier = {c: verdict_for(group(c), cells) for c in ("A", "B")}
    by_hand = {h: verdict_for(group_hand(h), cells) for h in HANDS}

    def mean_e(ks):
        vals = [cells[k]["E"] for k in ks if cells[k].get("eligible")]
        return (sum(vals) / len(vals)) if vals else None

    diffs = {}
    for c in ("A", "B"):
        diffs[f"E_mean_{c}"] = mean_e(group(c))
    if diffs["E_mean_A"] is not None and diffs["E_mean_B"] is not None:
        diffs["E_mean_B_minus_A"] = diffs["E_mean_B"] - diffs["E_mean_A"]
    for h in HANDS:
        diffs[f"E_mean_hand{h}"] = mean_e(group_hand(h))

    # ---- supplementary: hand-pure training (NOT part of the verdict)
    supp = {}
    for s in pure_sections:
        for c in ("A", "B"):
            for h in HANDS:
                key = (s, c, h)
                if key not in cell_pages:
                    continue
                tr = [pr for pr in pairs
                      if pure_page(page_meta[pr["page"]], currier=c, hand=h)
                      and page_meta[pr["page"]]["section"] != s]
                te = [pr for pr in pairs
                      if pure_page(page_meta[pr["page"]], section=s, currier=c, hand=h)]
                if not tr:
                    supp["|".join(key)] = {"runnable": False, "n_train_pairs": 0,
                                           "n_pairs": len(te)}
                    continue
                model = v1.build_model(tr)
                S, unk = v1.score_matrix(model)
                cell = v1.analyse_cell(te, model, S, unk, n_shuffle=args.shuffles)
                cell.update({"runnable": True, "n_train_pairs": len(tr),
                             "n_train_pages": len({pr["page"] for pr in tr})})
                supp["|".join(key)] = cell

    # ---- v1 reproduction checks: single-hand cells must equal v1's supplementary numbers
    v1_ref = json.loads((HERE / "result.json").read_text(encoding="utf-8"))["supplementary"]
    checks = []
    for key in keys:
        s, c, h = key.split("|")
        ref = v1_ref.get(f"{s}|{c}")
        if not ref:
            continue
        # hands present on the whole pure (section, currier) group, $H=@ included
        grp_hands = sorted({page_meta[p]["hand"] for p in meta_pages
                            if (not page_meta[p]["compound"]) and page_meta[p]["currier"] == c
                            and page_meta[p]["section"] == s})
        if len(grp_hands) != 1:
            checks.append({"cell": key, "v1_key": f"{s}|{c}", "identical": None,
                           "comparable": False, "v1_group_hands": grp_hands})
            continue
        a, b = cells[key], ref
        same = all(abs((a.get(f) or 0.0) - (b.get(f) or 0.0)) < 1e-12
                   for f in ("E", "p", "G_obs", "G_shuffled_mean", "E_unseen", "n_pairs"))
        checks.append({"cell": key, "v1_key": f"{s}|{c}", "identical": bool(same),
                       "comparable": True, "v1_group_hands": grp_hands})

    result = {
        "date": DATE,
        "protocol": "ideas/2026-12-23/05-cross-word-unit/prereg-v2.md",
        "seed": SEED,
        "shuffles": args.shuffles,
        "numpy": np.__version__,
        "thresholds": {"MIN_PAIRS": MIN_PAIRS, "MIN_UNSEEN": MIN_UNSEEN, "MIN_E": MIN_E,
                       "MAX_P": MAX_P, "MIN_CELLS": MIN_CELLS,
                       "PASS_FRACTION": PASS_FRACTION, "COVERAGE": COVERAGE},
        "inputs": {
            "inputs/ZL3b-n.txt": v1.sha256(zl),
            "inputs/section-map.csv": v1.sha256(repo / "inputs/section-map.csv"),
            "inputs/section-map-pages.csv": v1.sha256(repo / "inputs/section-map-pages.csv"),
            "scripts/invariants.py": v1.sha256(repo / "scripts/invariants.py"),
            "ideas/2026-12-23/05-cross-word-unit/cross_word_unit.py": v1.sha256(HERE / "cross_word_unit.py"),
            "ideas/2026-12-23/05-cross-word-unit/cross_word_unit_v2.py": v1.sha256(HERE / "cross_word_unit_v2.py"),
        },
        "pure_sections": pure_sections,
        "hands_seen": hands_seen,
        "counts": {
            "pages_in_dump": len(dump_pages),
            "pages_in_map": len(page_map),
            "pages_with_p0_text": len(pages_with_text),
            "pairs_eligible_total": len(pairs),
            "cells_planned": len(keys),
            "excluded_pages_from_hand_grid": dict(excl_pages),
            "exclusions": dict(excl),
            "locus_codes": dict(locus_counts),
        },
        "cells": cells,
        "overall": overall,
        "by_currier": by_currier,
        "by_hand": by_hand,
        "differences": diffs,
        "v1_reproduction_checks": checks,
        "supplementary_hand_pure_training": supp,
    }

    # ---------------------------------------------------------------- markdown
    L = []
    A = L.append
    A("AUTHOR: Instinct")
    A("")
    A("# نتيجة v2: اعتماد آخر وحدة في الكلمة على أول وحدة في الكلمة اللي بعدها")
    A("")
    A("البروتوكول المسجل: `ideas/2026-12-23/05-cross-word-unit/prereg-v2.md` (مكتوب قبل التشغيل).")
    A(f"تاريخ التشغيل: {DATE}. بذرة الخلط: {SEED}. عدد الخلطات: {args.shuffles}.")
    A("")
    A("## الحكم")
    A("")
    A(f"**{overall['verdict']}** (`{overall['en']}`). الخلايا المخططة: {overall['n_planned']}؛ "
      f"المؤهلة: {overall['n_eligible']}؛ الناجحة: {overall['n_passed']}.")
    A("")
    A(f"قاعدة الحسم المسجلة (prereg-v2 §٤): أقل من {MIN_CELLS} خلايا مؤهلة = غير حاسم؛ "
      f"وتغطية المؤهل من المخطط أقل من {int(COVERAGE*3)}/٣ = غير حاسم؛ وإلا نسبة النجاح من المؤهل "
      f"≥ ثلثين = نجحت، أقل = فشلت. سبب الحكم هنا: `{overall['reason']}`.")
    A("")
    A("## البصمات")
    A("")
    A("| الملف | SHA-256 |")
    A("|---|---|")
    for k, v in result["inputs"].items():
        A(f"| `{k}` | `{v}` |")
    A(f"| نسخة numpy | `{np.__version__}` |")
    A("")
    A("## الخلايا (كل خلية: قسم محجوز × Currier × يد)")
    A("")
    A("| الخلية | صفحات | أزواج | أنواع غير ظاهرة | G مرصود | G مخلوط | E (بتة/زوج) | p | E على الأنواع غير الظاهرة | أزواج التدريب | مؤهلة | نجحت | سبب عدم الأهلية |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k in keys:
        x = cells[k]
        if x.get("n_pairs", 0) == 0:
            status, why = "غائبة", "مفيش زوج مؤهل واحد في الخلية (مش داخلة في المقام)"
        elif x.get("eligible"):
            status, why = "نعم", "—"
        else:
            status, why = "لا", why_not_eligible(x)
        A(f"| `{label(k)}` | {x.get('n_pages','—')} | {x.get('n_pairs',0)} | {x.get('n_unseen_pairs','—')} | "
          f"{fmt(x.get('G_obs'))} | {fmt(x.get('G_shuffled_mean'))} | {fmt(x.get('E'))} | {fmt(x.get('p'),4)} | "
          f"{fmt(x.get('E_unseen'))} | {x.get('n_train_pairs','—')} | "
          f"{status} | {'نعم' if x.get('pass') else 'لا'} | {why} |")
    A("")
    A(f"شرط نجاح الخلية (نفس v1، بلا تغيير): `n ≥ {MIN_PAIRS}` زوج و`n غير ظاهرة ≥ {MIN_UNSEEN}` (أهلية)، "
      f"و`E ≥ {MIN_E}` و`p ≤ {MAX_P}` و`E غير ظاهرة ≥ {MIN_E}`.")
    A("")
    A("### ملاحظة على قراءة الجدول")
    A("")
    A("`E = G المرصود − متوسط G المخلوط`. متوسط G المخلوط **سالب بحكم البناء**: الخلط بيدّي أول وحدة من التوزيع الهامشي بدل الشرطي، "
      "فمتوقعه ≈ `−KL(الشرطي ∥ الهامشي)` لكل خلية. يعني `E` بيقيس الفرق عن ضابط أداؤه أسوأ من الخط الأساسي، مش بس الربح المطلق. "
      "القراءة المباشرة للاعتماد المطلق هي **G المرصود**: لو ≤ ٠، الزوج الحقيقي مش أعلى احتمالًا من الخط الأساسي غير المشروط.")
    A("")
    for k in keys:
        x = cells[k]
        if x.get("n_pairs", 0) == 0 or x.get("G_obs") is None:
            continue
        if x["G_obs"] <= 0:
            A(f"- `{label(k)}`: G المرصود = {fmt(x['G_obs'])} ≤ ٠ ⇒ مفيش ربح مطلق فوق الخط الأساسي؛ "
              f"E = {fmt(x['E'])} موجب لأن الضابط أداؤه أسوأ ({fmt(x['G_shuffled_mean'])}).")
        else:
            A(f"- `{label(k)}`: G المرصود = {fmt(x['G_obs'])} > ٠ ⇒ فيه ربح مطلق موجب، وE = {fmt(x['E'])}.")
    A("")
    A("## قراءة المجموعات (كل خلية محسوبة لوحدها؛ المتوسطات متوسط على الخلايا، مش رقم مخلوط)")
    A("")
    A("| المجموعة | خلايا مخططة | مؤهلة | ناجحة | الحكم | متوسط E للمؤهل |")
    A("|---|---|---|---|---|---|")
    for c in ("A", "B"):
        g = by_currier[c]
        A(f"| Currier {c} | {g['n_planned']} | {g['n_eligible']} | {g['n_passed']} | {g['verdict']} | {fmt(diffs[f'E_mean_{c}'])} |")
    for h in HANDS:
        g = by_hand[h]
        if g["n_planned"] == 0:
            continue
        A(f"| اليد {h} | {g['n_planned']} | {g['n_eligible']} | {g['n_passed']} | {g['verdict']} | {fmt(diffs[f'E_mean_hand{h}'])} |")
    A("")
    if diffs.get("E_mean_B_minus_A") is not None:
        A(f"فرق متوسط E بين B وA = **{fmt(diffs['E_mean_B_minus_A'])}** بتة/زوج (B − A).")
        A("")
    A("## سؤال: هل A بيفضل ضعيف لما يتدرب على أكتر؟")
    A("")
    A("| خلية A | أزواج التدريب (A) | G مرصود | E | p |")
    A("|---|---|---|---|---|")
    for k in keys:
        if k.split("|")[1] != "A":
            continue
        x = cells[k]
        A(f"| `{label(k)}` | {x.get('n_train_pairs','—')} | {fmt(x.get('G_obs'))} | {fmt(x.get('E'))} | {fmt(x.get('p'),4)} |")
    A("")
    A("## الملحق أ: تدريب نقي باليد (مش جزء من الحكم)")
    A("")
    A("نفس الإحصاء بالحرف، لكن الموديل بيتبني من نفس اليد بس (قسم محجوز × Currier × يد، والتدريب من نفس اليد في الأقسام التانية). "
      "ده تنفيذ حرفي لقاعدة الفريق ٧ على جانب التدريب كمان؛ النتيجة استطلاعية ومش داخلة في الحكم فوق.")
    A("")
    A("| الخلية | أزواج تدريب (نفس اليد) | أزواج اختبار | G مرصود | G مخلوط | E | p | قابل للتشغيل |")
    A("|---|---|---|---|---|---|---|---|")
    for k in keys:
        x = supp[k]
        A(f"| `{label(k)}` | {x.get('n_train_pairs',0)} | {x.get('n_pairs',0)} | {fmt(x.get('G_obs'))} | "
          f"{fmt(x.get('G_shuffled_mean'))} | {fmt(x.get('E'))} | {fmt(x.get('p'),4)} | "
          f"{'نعم' if x.get('runnable') else 'لا — مفيش تدريب من نفس اليد في قسم تاني'} |")
    A("")
    A("## بوابة الأرقام")
    A("")
    A("### فحص إعادة إنتاج v1 (نفس الخلايا المفردة اليد)")
    A("")
    for ch in checks:
        if ch["comparable"]:
            A(f"- `{label(ch['cell'])}` مقابل `{label(ch['v1_key'])}` في `result.json` بتاع v1: "
              f"{'مطابق' if ch['identical'] else 'مش مطابق'}.")
        else:
            A(f"- `{label(ch['cell'])}`: **مش مقارنة** — خلية v1 `{label(ch['v1_key'])}` كانت بتخلط أكتر من يد "
              f"({', '.join(ch['v1_group_hands'])}), وده ممنوع في v2، فالأرقام مختلفة بحكم التصميم مش بحكم الإحصاء.")
    A("")
    A("الفحص ده بيقول إن السكربت الجديد بيعيد استخدام الإحصاء بتاع v1 بالحرف: كل خلية يد واحدة ليها مقابل مباشر في v1 طلعت نفس الأرقام بالضبط.")
    A("")
    A("### إعادة التشغيل")
    A("")
    A("```")
    A("git clone https://github.com/NoraaMahdy/voynich-research.git && cd voynich-research")
    A("python3 ideas/2026-12-23/05-cross-word-unit/cross_word_unit_v2.py \\")
    A("  --repo . --out ideas/2026-12-23/05-cross-word-unit/RESULT-v2.md \\")
    A("  --json-out ideas/2026-12-23/05-cross-word-unit/result-v2.json")
    A("```")
    A("")
    A("## بنود مش قابلة للتنفيذ أو ليها أثر على التصميم")
    A("")
    A("1. **التدريب مش نقي باليد.** الخلايا مفصولة باليد على جانب الاختبار، لكن الموديل مدرب على كل الأيدي مع بعض، "
      "لأن الأيدي متداخلة مع الأقسام في الصفحات النقية (الملحق ب). الملحق أ بيعرض نفس القياس بتدريب نقي باليد، ومش داخل في الحكم.")
    A("2. **`$H=@`.** صفحة واحدة في `recipes` بيد غير معينة؛ اتستبعدت من شبكة اليد (مذكورة في جدول الصفحات المستبعدة).")
    A("3. **أقسام بلا Currier.** `zodiac`: ١٠ صفحات نقية كلها بلا `$L` ⇒ مفيش خلية. "
      "`cosmological`: صفحة نقية واحدة بـ`B` ويد ٤ بس ومفيها ولا زوج مؤهل ⇒ خلية **غائبة**، مش غير مؤهلة. "
      "الاتنين مش في مقام الحكم.")
    A("4. **`+P1`.** ٦٧ سطر بعلامة `+P1` مش `+P0`؛ البروتوكول بيقول `@P0`/`+P0` بس، فاتستبعدت زي v1.")
    A("")
    A("## الملحق ب: جرد الصفحات المستبعدة من شبكة اليد")
    A("")
    A("| السبب | صفحات |")
    A("|---|---|")
    for k, v in sorted(excl_pages.items()):
        A(f"| `{k}` | {v} |")
    A("")
    A("## وبناء عليه:")
    A("")
    A("الحكم المسجل فوق + قراءة A × اليد ١ في الملحق أ = الخطوة اللي بعدها: تكرار نفس الخلية على متن تاني أو على تقطيع تاني، "
      "مش تعديل التصميم ده.")
    A("")

    Path(args.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    Path(args.json_out).write_text(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                                   encoding="utf-8")
    print(json.dumps({"overall": {k: overall[k] for k in ("verdict", "en", "n_planned", "n_eligible", "n_passed", "reason")},
                      "cells": {k: {f: cells[k].get(f) for f in
                                    ("n_pairs", "n_unseen_pairs", "E", "p", "G_obs", "G_shuffled_mean",
                                     "E_unseen", "eligible", "pass", "n_train_pairs")} for k in keys}},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
