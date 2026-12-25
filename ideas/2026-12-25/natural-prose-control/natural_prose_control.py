#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""natural_prose_control.py — ضابط النثر الطبيعي لقياس أعلى الفقرة (المشنقة)

بيطبق `PROTOCOL-natural-prose-control.md` حرفيًا.

قاعدة التصميم: **الإحصائية نفسها مش بتتكتب تاني**. السكربت بيستورد
`stafford_paragraph_position.py` بتاع ٢٤ ديسمبر ويستخدم `features()` و`stat()`
و`SEED` و`NPERM` و`GALLOWS` منه بالحرف. اللي بيتكتب هنا هو **محمّلات** بتحوّل
كل كوربس لنفس الشكل اللي `features()` بتستناه (فقرات، كل فقرة سطور، كل سطر كلمات).

بوابة قبل أي رقم جديد: نفس السكربت على `inputs/ZL3b-n.txt` لازم يطلع أرقام
٢٤ ديسمبر المنشورة بالحرف، وإلا مفيش مخرَج.

التشغيل من جذر المستودع:
    python3 ideas/2026-12-25/natural-prose-control/natural_prose_control.py \\
        --md-out ideas/2026-12-25/natural-prose-control/RESULT-natural-prose-control.md \\
        --json-out ideas/2026-12-25/natural-prose-control/result-natural-prose-control.json
"""
import argparse
import hashlib
import importlib.util
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SPEC_DIR = os.path.join(ROOT, "ideas", "2026-12-24", "greshko-seriation-and-stafford-vertical")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, SPEC_DIR)

from invariants import itoks                      # noqa: E402
import stafford_paragraph_position as SP          # noqa: E402

# ---------------------------------------------------------------------------
# البروتوكول: كل ثابت هنا مقفول قبل التشغيل
# ---------------------------------------------------------------------------
PROTOCOL = {
    "unit_function": "su() of scripts/invariants.py (unchanged)",
    "gallows": list(SP.GALLOWS),                       # ('p','t','k','f')
    "statistic_source": "ideas/2026-12-24/greshko-seriation-and-stafford-vertical/stafford_paragraph_position.py",
    "min_lines": 3,
    "permutations": SP.NPERM,                          # 1000
    "seed": SP.SEED,                                   # 20261224
    "primary": "T_init_first_mid",
    # عتبة الحكم: نص قيمة المخطوط في أي من التلاتة
    "threshold_T1": 0.336,          # 0.6712 / 2
    "threshold_gallows_first": 0.430,   # 0.861 / 2
    "threshold_gallows_gap": 0.332,     # (0.861 - 0.197) / 2
}

# أرقام ٢٤ ديسمبر المنشورة — بوابة الإخلاص، مش رقم جديد
PUBLISHED = {
    "T_init_first_mid": 0.671187,
    "T_init_last_mid": 0.199188,
    "T_fin_first_mid": 0.146677,
    "T_fin_last_mid": 0.12265,
    "gallows_first": 0.860987,
    "gallows_mid": 0.197311,
    "gallows_last": 0.076233,
    "paragraphs_eligible": 223,
    "lines": 3644,
}

INPUTS = {
    "inputs/ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "inputs/manzoni_1840_ia_scan_ocr.txt": "004131f8ea82b39f94601fc335dfa1c415b9ed08c981150a2b38719c6ed0f458",
    "inputs/dante_petrocchi_commedia_raw.txt": "0ddcc1b09fb79716dab6284702b4b1a32d57d797f9f8d3c0e8bbc224afd9cbb6",
    "corpora/fr_candide.txt": "1cc10ab3268a76aa01bd3f9722ae2ae0e5e36b869a18b0bb0832b75bc0327806",
    "corpora/es_quijote.txt": "8a3738c61aa507f2319fad526a886c2de74c17c7ba1d64726c53d3591fa62321",
}

CORPORA = [
    {"key": "manzoni_1840_ocr", "path": "inputs/manzoni_1840_ia_scan_ocr.txt",
     "label": "مانزوني ١٨٤٠ — سطر مطبوع (OCR سكان)", "lang": "it", "genre": "prose",
     "loader": "manzoni"},
    {"key": "dante_petrocchi", "path": "inputs/dante_petrocchi_commedia_raw.txt",
     "label": "دانتي — بتروتشي (شعر، تفعيلة)", "lang": "it", "genre": "verse",
     "loader": "dante"},
    {"key": "candide", "path": "corpora/fr_candide.txt",
     "label": "فولتير — كانديد (نثر فرنسي)", "lang": "fr", "genre": "prose",
     "loader": "gutenberg", "drop_prefix": "chapitre"},
    {"key": "quijote", "path": "corpora/es_quijote.txt",
     "label": "ثربانتس — دون كيخوته (نثر إسباني)", "lang": "es", "genre": "prose",
     "loader": "gutenberg"},
]

GUT = re.compile(r"\*\*\* ?START OF[^\n]*\n(.*?)\*\*\* ?END OF", re.S)
DANTE_HEAD = re.compile(r"^(inferno|purgatorio|paradiso) canto [ivxlcdm]+$")
MANZONI_FURNITURE = {"digitized by", "google", "digitized by google"}


def sha256(path):
    h = hashlib.sha256()
    with open(os.path.join(ROOT, path), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_lines(path):
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as fh:
        return fh.read().splitlines()


def _edge_strip(s):
    a = 0
    while a < len(s) and not s[a].isalpha():
        a += 1
    b = len(s)
    while b > a and not s[b - 1].isalpha():
        b -= 1
    return s[a:b]


def load_manzoni(path):
    """مانزوني OCR: قواعد ١-٦ في البروتوكول §٤."""
    started = False
    items = []                 # ('sep', None) | ('line', text)
    pending_hyphen = False
    for raw in read_lines(path):
        if not started:
            if " ".join(itoks(raw)).startswith("capitolo primo"):
                started = True
            else:
                continue
        s = raw.strip()
        j = " ".join(itoks(raw))
        if not s or not j:
            items.append(("sep", None))
            pending_hyphen = False
            continue
        if j.split()[-3:] == ["i", "promessi", "sposi"] or j in MANZONI_FURNITURE:
            continue
        hyphen = s.endswith("-")
        s = _edge_strip(s)
        if not s:
            items.append(("sep", None))
            pending_hyphen = False
            continue
        ws = s.split()
        if len(ws) > 1 and ws[0] == "j":          # قاعدة ٥: شوائب السكان
            s = s[len(ws[0]):].lstrip()
        if pending_hyphen and items and items[-1][0] == "line":
            items[-1] = ("line", items[-1][1] + s)
        else:
            items.append(("line", s))
        pending_hyphen = hyphen
    return items


def load_dante(path):
    """دانتي: سطر = تفعيلة، الفقرة = المقطع (٣ سطور بين سطرين فاضيين)."""
    items = []
    for raw in read_lines(path):
        j = " ".join(itoks(raw))
        if j.startswith("tavola dei caratteri speciali"):
            break
        if DANTE_HEAD.match(j):
            continue
        if not raw.strip():
            items.append(("sep", None))
        else:
            items.append(("line", raw))
    return items


def load_gutenberg(path, drop_prefix=None):
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    m = GUT.search(text)
    if m:
        text = m.group(1)
    items = []
    for raw in text.splitlines():
        j = " ".join(itoks(raw))
        if not raw.strip():
            items.append(("sep", None))
            continue
        if drop_prefix and j.startswith(drop_prefix):
            continue
        items.append(("line", raw))
    return items


def paragraphs(items):
    """يحوّل عناصر المحمّل لفقرات بالشكل اللي features() بتستناه."""
    out, cur = [], []
    for kind, text in items:
        if kind == "sep":
            if cur:
                out.append({"page": None, "lines": cur})
                cur = []
            continue
        words = itoks(text)
        if not words:
            if cur:
                out.append({"page": None, "lines": cur})
                cur = []
            continue
        cur.append(words)
    if cur:
        out.append({"page": None, "lines": cur})
    return out


def gallows_baseline(paras):
    """نصيب حروف المشنقة كأول وحدة في **كل** كلمة (خط أساس، مش إحصائية الموضع)."""
    tot = hit = 0
    for p in paras:
        for ws in p["lines"]:
            for w in ws:
                tot += 1
                if SP.su(w)[0] in SP.GALLOWS:
                    hit += 1
    return (hit / tot if tot else None), tot


def null_distribution(keep, keys):
    """نفس حلقة الضابط بتاعة ٢٤ ديسمبر: خلط ترتيب سطور كل فقرة جوه نفسها."""
    rng = random.Random(SP.SEED)
    null = defaultdict(list)
    for _ in range(SP.NPERM):
        shuffled = []
        for f in keep:
            g = f[:]
            rng.shuffle(g)
            shuffled.append(g)
        s = SP.stat(shuffled)
        for k in keys:
            null[k].append(s[k])
    return null


KEYS = ["T_init_first_mid", "T_init_last_mid", "T_fin_first_mid", "T_fin_last_mid"]


def run_corpus(spec):
    paras = paragraphs(
        load_manzoni(spec["path"]) if spec["loader"] == "manzoni"
        else load_dante(spec["path"]) if spec["loader"] == "dante"
        else load_gutenberg(spec["path"], spec.get("drop_prefix"))
    )
    keep = SP.features(paras)
    obs = SP.stat(keep)
    null = null_distribution(keep, KEYS)
    base, n_words = gallows_baseline(paras)
    row = {
        "key": spec["key"],
        "path": spec["path"],
        "label": spec["label"],
        "lang": spec["lang"],
        "genre": spec["genre"],
        "sha256": sha256(spec["path"]),
        "paragraphs_total": len(paras),
        "paragraphs_eligible": len(keep),
        "lines": sum(len(f) for f in keep),
        "words": n_words,
        "observed": {k: round(obs[k], 6) for k in
                     ("T_init_first_mid", "T_init_last_mid", "T_fin_first_mid", "T_fin_last_mid",
                      "gallows_first", "gallows_mid", "gallows_last")},
        "n_first": obs["n_first"], "n_mid": obs["n_mid"], "n_last": obs["n_last"],
        "gallows_all_words": round(base, 6) if base is not None else None,
        "null": {k: {"mean": round(sum(v) / len(v), 6),
                     "p95": round(sorted(v)[int(0.95 * len(v))], 6),
                     "max": round(max(v), 6)} for k, v in null.items()},
        "p": {k: round((1 + sum(1 for v in null[k] if v >= obs[k])) / (SP.NPERM + 1), 4)
              for k in KEYS},
        "top_init_shift_first_minus_mid": dict(
            # ترتيب ثابت: القيمة المطلقة تنازليًا، والتعادل أبجديًا على اسم الحرف
            # (set iteration order بيتغير مع PYTHONHASHSEED، فالتعادل لازم يتكسر بالحرف)
            sorted(obs["_top"].items(), key=lambda kv: (-abs(kv[1]), kv[0]))[:10]),
    }
    return row


def gate_row():
    """نفس محمّل المخطوط ونفس الإحصائية — لازم يطلع أرقام ٢٤ ديسمبر بالحرف."""
    paras = SP.paragraphs()
    keep = SP.features(paras)
    obs = SP.stat(keep)
    got = {
        "T_init_first_mid": round(obs["T_init_first_mid"], 6),
        "T_init_last_mid": round(obs["T_init_last_mid"], 6),
        "T_fin_first_mid": round(obs["T_fin_first_mid"], 6),
        "T_fin_last_mid": round(obs["T_fin_last_mid"], 6),
        "gallows_first": round(obs["gallows_first"], 6),
        "gallows_mid": round(obs["gallows_mid"], 6),
        "gallows_last": round(obs["gallows_last"], 6),
        "paragraphs_eligible": len(keep),
        "lines": sum(len(f) for f in keep),
    }
    ok = all(abs(got[k] - PUBLISHED[k]) < 1e-9 if isinstance(PUBLISHED[k], float)
             else got[k] == PUBLISHED[k] for k in PUBLISHED)
    return got, ok


def verdict(rows):
    hits = []
    for r in rows:
        o = r["observed"]
        gap = o["gallows_first"] - o["gallows_mid"]
        reasons = []
        if o["T_init_first_mid"] >= PROTOCOL["threshold_T1"]:
            reasons.append("T1 %.6f ≥ %.3f" % (o["T_init_first_mid"], PROTOCOL["threshold_T1"]))
        if o["gallows_first"] >= PROTOCOL["threshold_gallows_first"]:
            reasons.append("مشنقة أول %.4f ≥ %.3f" % (o["gallows_first"], PROTOCOL["threshold_gallows_first"]))
        if gap >= PROTOCOL["threshold_gallows_gap"]:
            reasons.append("فرق أول−وسط %.4f ≥ %.3f" % (gap, PROTOCOL["threshold_gallows_gap"]))
        if reasons:
            hits.append({"corpus": r["key"], "reasons": reasons})
    return {
        "rule": "التجمّع ظهر لو أي كوربس حقق أي شرط من التلاتة (نص قيمة المخطوط)",
        "thresholds": {"T1": PROTOCOL["threshold_T1"],
                       "gallows_first": PROTOCOL["threshold_gallows_first"],
                       "gallows_gap": PROTOCOL["threshold_gallows_gap"]},
        "hits": hits,
        "verdict": ("not distinctive — the clustering appears in natural prose"
                    if hits else
                    "stands — the clustering does not appear in any natural corpus"),
        "max_T1": max(r["observed"]["T_init_first_mid"] for r in rows),
        "max_gallows_first": max(r["observed"]["gallows_first"] for r in rows),
        "max_gallows_gap": max(r["observed"]["gallows_first"] - r["observed"]["gallows_mid"]
                               for r in rows),
    }


def fmt(x, n=4):
    return ("%%.%df" % n) % x


def render_md(gate, rows, v):
    L = []
    A = L.append
    A("# نتيجة: ضابط النثر الطبيعي لقياس أعلى الفقرة (المشنقة)")
    A("")
    A("كل رقم هنا مخرَج `natural_prose_control.py`. مفيش قراءة ومفيش تفسير — التفسير في `ADDENDUM-01-natural-prose-control.md`.")
    A("")
    A("## ٠. البوابة — نفس السكربت على المخطوط")
    A("")
    A("| المفتاح | المطلوب (٢٤ ديسمبر) | اللي طلع | مطابق |")
    A("|---|---|---|---|")
    for k in ("T_init_first_mid", "T_init_last_mid", "T_fin_first_mid", "T_fin_last_mid",
              "gallows_first", "gallows_mid", "gallows_last", "paragraphs_eligible", "lines"):
        want = PUBLISHED[k]
        got = gate[k]
        same = (abs(got - want) < 1e-9) if isinstance(want, float) else (got == want)
        A("| `%s` | %s | %s | %s |" % (k, want, got, "أيوه" if same else "لأ"))
    A("")
    A("## ١. الجدول")
    A("")
    A("T1 = مسافة TV بين توزيع أول وحدة في أول كلمة، سطور **أعلى** الفقرة مقابل سطور **وسطها**. T2 = آخر مقابل وسط. T3/T4 = آخر وحدة في آخر كلمة.")
    A("")
    A("| الكوربس | النوع | فقرات مؤهلة | سطور | T1 | T2 | T3 | T4 | مشنقة: أول | وسط | آخر | مشنقة في كل الكلمات |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        o = r["observed"]
        A("| %s | %s | %d | %d | **%s** | %s | %s | %s | **%s** | %s | %s | %s |" % (
            r["label"], r["genre"], r["paragraphs_eligible"], r["lines"],
            fmt(o["T_init_first_mid"]), fmt(o["T_init_last_mid"]),
            fmt(o["T_fin_first_mid"]), fmt(o["T_fin_last_mid"]),
            fmt(o["gallows_first"]), fmt(o["gallows_mid"]), fmt(o["gallows_last"]),
            fmt(r["gallows_all_words"]) if r["gallows_all_words"] is not None else "—"))
    A("| **المخطوط (٢٤ ديسمبر)** | verse | 223 | 3644 | **0.671187** | 0.199188 | 0.146677 | 0.122650 | **0.860987** | 0.197311 | 0.076233 | — |")
    A("")
    A("## ٢. ضابط كل كوربس (خلط سطور الفقرة جوه نفسها)")
    A("")
    A("| الكوربس | T1 مرصود | ضابط: متوسط · ٩٥٪ · أقصى | p(T1) | p(T2) |")
    A("|---|---|---|---|---|")
    for r in rows:
        n = r["null"]["T_init_first_mid"]
        A("| %s | %s | %s · %s · %s | %s | %s |" % (
            r["label"], fmt(r["observed"]["T_init_first_mid"]),
            fmt(n["mean"]), fmt(n["p95"]), fmt(n["max"]),
            r["p"]["T_init_first_mid"], r["p"]["T_init_last_mid"]))
    A("")
    A("## ٣. أكبر تحرّكات أول وحدة (أعلى ناقص وسط)")
    A("")
    for r in rows:
        pairs = " · ".join("`%s` %+0.4f" % (k, v) for k, v in
                           r["top_init_shift_first_minus_mid"].items())
        A("- **%s:** %s" % (r["label"], pairs))
    A("")
    A("## ٤. الحكم")
    A("")
    A("العتبة المقفولة: أي كوربس يوصل **T1 ≥ %.3f** أو **مشنقة أول ≥ %.3f** أو **فرق أول−وسط ≥ %.3f** ⇒ التجمّع ظهر في النثر الطبيعي." % (
        PROTOCOL["threshold_T1"], PROTOCOL["threshold_gallows_first"], PROTOCOL["threshold_gallows_gap"]))
    A("")
    A("- أعلى T1 في النثر الطبيعي: **%s** (المخطوط 0.671187)" % fmt(v["max_T1"]))
    A("- أعلى نصيب مشنقة في أول الفقرة: **%s** (المخطوط 0.860987)" % fmt(v["max_gallows_first"]))
    A("- أعلى فرق أول−وسط: **%s** (المخطوط 0.663676)" % fmt(v["max_gallows_gap"]))
    A("")
    if v["hits"]:
        A("**الحكم: التجمّع ظهر في النثر الطبيعي — النتيجة مش مميزة.**")
        for h in v["hits"]:
            A("- %s: %s" % (h["corpus"], " · ".join(h["reasons"])))
    else:
        A("**الحكم: التجمّع ما ظهرش في أي كوربس طبيعي — النتيجة تقف.**")
    A("")
    A("## ٥. الأعداد والبصمات")
    A("")
    A("| الملف | SHA-256 |")
    A("|---|---|")
    for p, h in sorted(INPUTS.items()):
        A("| `%s` | `%s` |" % (p, h))
    for r in rows:
        A("| `%s` | `%s` |" % (r["path"], r["sha256"]))
    A("")
    A("| الكوربس | فقرات كلها | فقرات مؤهلة | سطور | كلمات |")
    A("|---|---|---|---|---|")
    for r in rows:
        A("| %s | %d | %d | %d | %d |" % (r["label"], r["paragraphs_total"],
                                          r["paragraphs_eligible"], r["lines"], r["words"]))
    A("")
    A("## ٦. إعادة التشغيل")
    A("")
    A("```")
    A("python3 ideas/2026-12-25/natural-prose-control/natural_prose_control.py \\")
    A("  --md-out ideas/2026-12-25/natural-prose-control/RESULT-natural-prose-control.md \\")
    A("  --json-out ideas/2026-12-25/natural-prose-control/result-natural-prose-control.json")
    A("```")
    A("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md-out", default=os.path.join(HERE, "RESULT-natural-prose-control.md"))
    ap.add_argument("--json-out", default=os.path.join(HERE, "result-natural-prose-control.json"))
    args = ap.parse_args()

    gate, ok = gate_row()
    if not ok:
        sys.stderr.write("GATE FAILED: the manuscript row does not reproduce the 24 Dec numbers\n")
        sys.stderr.write(json.dumps(gate, ensure_ascii=False, indent=1) + "\n")
        return 2

    rows = [run_corpus(spec) for spec in CORPORA]
    v = verdict(rows)

    payload = {
        "protocol": "PROTOCOL-natural-prose-control.md",
        "design": PROTOCOL,
        "gate": {"published": PUBLISHED, "recomputed": gate, "identical": ok},
        "inputs_sha256": dict(sorted(INPUTS.items())),
        "corpora": rows,
        "verdict": v,
    }
    with open(args.json_out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    with open(args.md_out, "w", encoding="utf-8") as fh:
        fh.write(render_md(gate, rows, v))
    print(json.dumps({"gate": ok, "verdict": v["verdict"],
                      "max_T1": v["max_T1"], "max_gallows_first": v["max_gallows_first"]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
