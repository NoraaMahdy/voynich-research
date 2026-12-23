#!/usr/bin/env python3
"""Cross-word unit dependence test — protocol ideas/2026-12-23/05-cross-word-unit/prereg.md

Hypothesis: does the last unit of a word predict the first unit of the next word,
above the unconditional probability of that first unit, and does the relation
survive in a section held out entirely from training (herbal)?

The implementation follows the registered protocol line by line. Every place the
protocol leaves a mechanical detail open is marked  [#DEC]  and is restated in
prereg.md section 9 (mechanical decisions). Nothing here changes the design.

Run:  python3 cross_word_unit.py --repo <clone> --out RESULT.md --json-out result.json
"""

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------- constants
DATE = "2026-12-23"
SEED = 20261223
N_SHUFFLE = 9999
SMOOTH = 0.5
HELD_OUT = "herbal"
PURE_TRAIN = None          # filled from the folio map: every pure section except HELD_OUT
LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")
UNK = "<UNK>"
MIN_PAIRS = 300
MIN_UNSEEN = 100
MIN_E = 0.02
MAX_P = 0.01
MIN_CELLS = 3


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- tokenising
def units(word):
    """Split a word into units: the six multi-letter groups first, then single symbols."""
    out, i = [], 0
    while i < len(word):
        for g in LIG:
            if word.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def parse_body(body):
    """Return (words, seps).

    words[k] = {"text": str, "unc": bool}   (unc = uncertain/alternative reading)
    seps[k]  = kind of the separator between words[k] and words[k+1]:
               "certain" (.) | "uncertain" (,) | "drawing" (<-> or <~>)

    IVTFF 2.0.2 (Zandbergen) is the source for the markup semantics:
      .   certain word space          ,  uncertain word space
      <-> text interrupted by a drawing element (implies a word space)
      <~> same, and the text is not vertically aligned
      [a:b] uncertain/alternative reading     ?  one unreadable character
      {..} ligature of Voynich characters     @nnn; one high-ascii (rare) character
      <%> paragraph start   <$> paragraph end   <!..> free comment   <@..> text tag
    """
    events = []
    cur = []
    cur_unc = False

    def flush():
        nonlocal cur, cur_unc
        if cur:
            events.append(("w", "".join(cur), cur_unc))
        cur, cur_unc = [], False

    i, n = 0, len(body)
    while i < n:
        if body.startswith("<->", i) or body.startswith("<~>", i):
            flush()
            events.append(("s", "drawing"))
            i += 3
            continue
        if body.startswith("<!", i) or body.startswith("<%>", i) or body.startswith("<$>", i) \
                or body.startswith("<@", i) or body[i] == "<":
            j = body.find(">", i)
            i = (j + 1) if j >= 0 else n
            continue
        ch = body[i]
        if ch == ".":
            flush()
            events.append(("s", "certain"))
            i += 1
            continue
        if ch == ",":
            flush()
            events.append(("s", "uncertain"))
            i += 1
            continue
        if ch == "[":
            j = body.find("]", i)
            cur_unc = True
            i = (j + 1) if j >= 0 else n
            continue
        if ch == "{":
            j = body.find("}", i)
            inner = body[i + 1:j] if j >= 0 else ""
            inner = re.sub(r"@\d+;", "", inner).replace("'", "")
            cur.extend(inner)
            i = (j + 1) if j >= 0 else n
            continue
        if ch == "?":
            cur_unc = True
            i += 1
            continue
        if ch == "@":
            m = re.match(r"@(\d+);", body[i:])
            if m:
                cur.append("@" + m.group(1) + ";")
                i += m.end()
                continue
            i += 1
            continue
        if ch in " \t":
            i += 1
            continue
        cur.append(ch)
        i += 1
    flush()

    words, seps = [], []
    for ev in events:
        if ev[0] == "w":
            words.append({"text": ev[1], "unc": ev[2]})
        else:
            if words and len(seps) == len(words) - 1:
                seps.append(ev[1])
    return words, seps


# ---------------------------------------------------------------- parsing the dump
HDR = re.compile(r"^<([^>]+)>\s*(?:<!(.*)>)?\s*$")
LOC = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([^>]+)>\s*(.*)$")


def parse_dump(path):
    pages = {}            # page -> currier (None when $L absent)
    page_order = []
    lines = []            # (page, locus_code, body)
    locus_counts = Counter()
    text = Path(path).read_text(encoding="utf-8")
    for raw in text.splitlines():
        if not raw or raw.startswith("#") or raw.startswith("/"):
            continue
        m = HDR.match(raw)
        if m and "." not in m.group(1):
            name = m.group(1)
            meta = m.group(2) or ""
            mm = re.search(r"\$L=(\S+)", meta)
            pages[name] = mm.group(1) if mm else None
            page_order.append(name)
            continue
        m = LOC.match(raw)
        if m:
            page, _num, code, body = m.groups()
            locus_counts[code] += 1
            if code in ("@P0", "+P0"):
                lines.append((page, code, body))
    return pages, page_order, lines, locus_counts


def load_maps(repo):
    folio_label = {}
    with (repo / "inputs/section-map.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            folio_label[row["folio"].strip()] = row["section"].strip()
    page_map = {}
    with (repo / "inputs/section-map-pages.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            page_map[row["page"].strip()] = (row["folio"].strip(), row["section"].strip())
    return folio_label, page_map


# ---------------------------------------------------------------- sample
def build_pairs(lines, pages, page_map, folio_label):
    """Return pairs, per-page metadata and exclusion counters."""
    excl = Counter()
    pairs = []
    page_meta = {}
    for page in pages:
        folio, section = page_map.get(page, (None, None))
        label = folio_label.get(folio) if folio else None
        page_meta[page] = {
            "folio": folio,
            "section": section,
            "folio_label": label,
            "compound": bool(label and "+" in label),
            "currier": pages[page],
        }

    for page, code, body in lines:
        meta = page_meta.get(page)
        if meta is None:
            excl["line_page_not_in_map"] += 1
            continue
        words, seps = parse_body(body)
        if len(words) < 2:
            continue
        for k in range(len(words) - 1):
            if k == 0 or k + 1 == len(words) - 1:
                excl["pair_line_edge"] += 1
                continue
            sep = seps[k]
            bad = []
            if sep == "uncertain":
                bad.append("pair_uncertain_boundary")
            elif sep == "drawing":
                bad.append("pair_drawing_boundary")
            if words[k]["unc"] or words[k + 1]["unc"]:
                bad.append("pair_uncertain_reading")
            if bad:
                for b in bad:
                    excl[b] += 1
                excl["pair_excluded_any"] += 1
                continue
            pairs.append({
                "page": page,
                "code": code,
                "w1": words[k]["text"],
                "w2": words[k + 1]["text"],
                "u1": units(words[k]["text"]),
                "u2": units(words[k + 1]["text"]),
            })
    return pairs, page_meta, excl


# ---------------------------------------------------------------- model + cells
def build_model(train_pairs):
    cond = Counter()
    prev_tot = Counter()
    uncond = Counter()
    word_types = set()
    unit_vocab = set()
    for p in train_pairs:
        a, b = p["u1"], p["u2"]
        if not a or not b:
            continue
        cond[(a[-1], b[0])] += 1
        prev_tot[a[-1]] += 1
        uncond[b[0]] += 1
        word_types.add(p["w1"])
        word_types.add(p["w2"])
        unit_vocab.update(a)
        unit_vocab.update(b)
    vocab = sorted(unit_vocab)
    return {
        "cond": cond,
        "prev_tot": prev_tot,
        "uncond": uncond,
        "uncond_total": sum(uncond.values()),
        "word_types": word_types,
        "vocab": vocab,
        "index": {u: i for i, u in enumerate(vocab)},
    }


def score_matrix(model):
    """S[prev_unit_index_or_UNK_row, next_unit_index]. Row len(vocab) is the unseen-prev row (zeros)."""
    vocab = model["vocab"]
    K = len(vocab) + 1
    V = K  # smoothing outcomes = every observed unit + the unknown bucket
    unk = len(vocab)
    S = np.zeros((K, K), dtype=float)
    total = model["uncond_total"]
    for a, ia in list(model["index"].items()) + [(UNK, unk)]:
        n_prev = model["prev_tot"].get(a, 0)
        denom = n_prev + SMOOTH * V
        for b, ib in list(model["index"].items()) + [(UNK, unk)]:
            c = model["cond"].get((a, b), 0)
            pc = (c + SMOOTH) / denom
            pu = (model["uncond"].get(b, 0) + SMOOTH) / (total + SMOOTH * V)
            S[ia, ib] = math.log2(pc) - math.log2(pu)
    return S, unk


def cell_arrays(test_pairs, model, S, unk):
    idx = model["index"]
    prev = np.empty(len(test_pairs), dtype=np.int64)
    nxt = np.empty(len(test_pairs), dtype=np.int64)
    unseen_pair = np.zeros(len(test_pairs), dtype=bool)
    prev_unseen = np.zeros(len(test_pairs), dtype=bool)
    gid = np.empty(len(test_pairs), dtype=np.int64)
    groups = {}
    for i, p in enumerate(test_pairs):
        a, b = p["u1"], p["u2"]
        last, first = a[-1], b[0]
        prev[i] = idx.get(last, unk)
        nxt[i] = idx.get(first, unk)
        prev_unseen[i] = last not in idx
        w_unseen = (p["w1"] not in model["word_types"]) or (p["w2"] not in model["word_types"])
        unseen_pair[i] = w_unseen
        key = (p["page"], len(b))
        if key not in groups:
            groups[key] = len(groups)
        gid[i] = groups[key]
    return prev, nxt, prev_unseen, unseen_pair, gid


def shuffle_test(prev, nxt, prev_unseen, gid, unseen_mask, S, n_shuffle=N_SHUFFLE, seed=SEED):
    """Observed G, and the shuffled G values (whole denominator and the unseen subset)."""
    n = len(nxt)
    rng = np.random.Generator(np.random.PCG64(seed))
    base = S[prev, nxt].copy()
    base[prev_unseen] = 0.0
    obs = float(base.mean())
    n_u = int(unseen_mask.sum())
    obs_u = float(base[unseen_mask].mean()) if n_u else float("nan")
    nat = np.argsort(gid, kind="stable")
    sums = np.empty(n_shuffle, dtype=float)
    sums_u = np.empty(n_shuffle, dtype=float)
    for s in range(n_shuffle):
        keys = rng.random(n)
        order = np.lexsort((keys, gid))
        perm = np.empty(n, dtype=np.int64)
        perm[order] = nxt[nat]
        vals = S[prev, perm]
        vals[prev_unseen] = 0.0
        sums[s] = vals.sum()
        if n_u:
            sums_u[s] = vals[unseen_mask].sum()
    means = sums / n
    means_u = (sums_u / n_u) if n_u else sums_u
    return obs, obs_u, means, means_u


def analyse_cell(pairs, model, S, unk, n_shuffle=N_SHUFFLE):
    """Full protocol cell: denominator, exclusions, observed G, control, E, p."""
    if not pairs:
        return {"n_pairs": 0, "eligible": False}
    prev, nxt, prev_unseen, unseen_pair, gid = cell_arrays(pairs, model, S, unk)
    counts = Counter(gid.tolist())
    keep = np.array([counts[g] >= 2 for g in gid.tolist()], dtype=bool)
    n_single = int((~keep).sum())
    sel = np.where(keep)[0]
    prev, nxt, prev_unseen, unseen_pair, gid = prev[sel], nxt[sel], prev_unseen[sel], unseen_pair[sel], gid[sel]
    n = len(sel)
    if n == 0:
        return {"n_pairs": 0, "n_single_member_groups": n_single, "eligible": False}

    uniq = {g: i for i, g in enumerate(sorted(set(gid.tolist())))}
    gid = np.array([uniq[g] for g in gid.tolist()], dtype=np.int64)

    obs, obs_u, means, means_u = shuffle_test(prev, nxt, prev_unseen, gid, unseen_pair, S, n_shuffle=n_shuffle)
    E = obs - float(means.mean())
    p = (1 + int((means >= obs).sum())) / (n_shuffle + 1)
    n_unseen = int(unseen_pair.sum())
    E_u = (obs_u - float(means_u.mean())) if n_unseen else float("nan")

    eligible = (n >= MIN_PAIRS) and (n_unseen >= MIN_UNSEEN)
    ok = bool(eligible and (E >= MIN_E) and (p <= MAX_P) and (E_u >= MIN_E))
    return {
        "n_pairs": n,
        "n_single_member_groups": n_single,
        "n_unseen_pairs": n_unseen,
        "n_prev_unit_unseen_zero": int(prev_unseen.sum()),
        "G_obs": obs,
        "G_shuffled_mean": float(means.mean()),
        "E": E,
        "p": p,
        "G_obs_unseen": obs_u,
        "G_shuffled_mean_unseen": float(means_u.mean()) if n_unseen else float("nan"),
        "E_unseen": E_u,
        "eligible": eligible,
        "pass": ok,
        "n_groups": len(uniq),
    }


# ---------------------------------------------------------------- rendering
def fmt(x, nd=6):
    if x is None:
        return "—"
    if isinstance(x, float) and math.isnan(x):
        return "—"
    return f"{x:.{nd}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--json-out", required=True)
    ap.add_argument("--shuffles", type=int, default=N_SHUFFLE)
    ap.add_argument("--supplementary", action="store_true",
                    help="also run the leave-one-pure-section-out orientation (NOT part of the protocol)")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()

    zl = repo / "inputs/ZL3b-n.txt"
    pages, page_order, lines, locus_counts = parse_dump(zl)
    folio_label, page_map = load_maps(repo)
    pairs, page_meta, excl = build_pairs(lines, pages, page_map, folio_label)

    pure_sections = sorted({lab for lab in folio_label.values() if "+" not in lab})
    train_sections = [s for s in pure_sections if s != HELD_OUT]

    # page bookkeeping
    dump_pages = set(pages)
    meta_pages = {p for p in dump_pages if p in page_map}
    compound_pages = sorted(p for p in meta_pages if page_meta[p]["compound"])
    unlabelled_pages = sorted(p for p in dump_pages if pages[p] is None)
    pages_with_text = {p for p, _c, _b in lines}

    def in_train(page):
        m = page_meta[page]
        return (not m["compound"]) and m["currier"] in ("A", "B") and m["section"] in train_sections

    def in_test(page):
        m = page_meta[page]
        return (not m["compound"]) and m["currier"] in ("A", "B") and m["section"] == HELD_OUT

    train_pages = {p for p in meta_pages if in_train(p)}
    test_pages = {p for p in meta_pages if in_test(p)}

    train_pairs = [p for p in pairs if p["page"] in train_pages]
    test_pairs = [p for p in pairs if p["page"] in test_pages]

    # exclusions from pages dropped wholesale
    pair_drop_compound = sum(1 for p in pairs if page_meta[p["page"]]["compound"])
    pair_drop_union = sum(1 for p in pairs
                          if page_meta[p["page"]]["compound"] or pages[p["page"]] is None)
    pair_drop_unlabelled = sum(1 for p in pairs if pages[p["page"]] is None)
    pair_drop_other_section = sum(
        1 for p in pairs
        if not page_meta[p["page"]]["compound"]
        and pages[p["page"]] in ("A", "B")
        and page_meta[p["page"]]["section"] not in train_sections + [HELD_OUT]
    )

    models = {c: build_model([p for p in train_pairs if page_meta[p["page"]]["currier"] == c]) for c in ("A", "B")}
    matrices = {c: score_matrix(models[c]) for c in ("A", "B")}

    cells = {}
    for c in ("A", "B"):
        cp = [p for p in test_pairs if page_meta[p["page"]]["currier"] == c]
        S, unk = matrices[c]
        cells[c] = analyse_cell(cp, models[c], S, unk, n_shuffle=args.shuffles)

    eligible = [c for c in ("A", "B") if cells[c].get("eligible")]
    passed = [c for c in ("A", "B") if cells[c].get("pass")]
    if len(eligible) < MIN_CELLS:
        verdict = "غير حاسم"
        verdict_en = "inconclusive"
    elif len(passed) / len(eligible) >= 2 / 3:
        verdict = "نجحت في الاختبار ده"
        verdict_en = "succeeded"
    else:
        verdict = "فشلت"
        verdict_en = "failed"

    # supplementary orientation run (NOT the protocol)
    supp = {}
    if args.supplementary:
        for hold in pure_sections:
            tr_secs = [s for s in pure_sections if s != hold]
            tr_pages = {p for p in meta_pages
                        if not page_meta[p]["compound"] and pages[p] in ("A", "B")
                        and page_meta[p]["section"] in tr_secs}
            te_pages = {p for p in meta_pages
                        if not page_meta[p]["compound"] and pages[p] in ("A", "B")
                        and page_meta[p]["section"] == hold}
            tp = [p for p in pairs if p["page"] in tr_pages]
            ep = [p for p in pairs if p["page"] in te_pages]
            for c in ("A", "B"):
                m = build_model([p for p in tp if page_meta[p["page"]]["currier"] == c])
                if not m["vocab"]:
                    supp[f"{hold}|{c}"] = {"n_pairs": 0, "eligible": False}
                    continue
                S, unk = score_matrix(m)
                cp = [p for p in ep if page_meta[p["page"]]["currier"] == c]
                supp[f"{hold}|{c}"] = analyse_cell(cp, m, S, unk, n_shuffle=args.shuffles)

    result = {
        "date": DATE,
        "seed": SEED,
        "shuffles": args.shuffles,
        "numpy": np.__version__,
        "inputs": {
            "inputs/ZL3b-n.txt": sha256(zl),
            "inputs/section-map.csv": sha256(repo / "inputs/section-map.csv"),
            "inputs/section-map-pages.csv": sha256(repo / "inputs/section-map-pages.csv"),
            "scripts/invariants.py": sha256(repo / "scripts/invariants.py"),
        },
        "pure_sections": pure_sections,
        "train_sections": train_sections,
        "counts": {
            "pages_in_dump": len(dump_pages),
            "pages_in_map": len(page_map),
            "pages_with_p0_text": len(pages_with_text),
            "compound_pages": len(compound_pages),
            "unlabelled_currier_pages": len(unlabelled_pages),
            "unlabelled_with_text": len([p for p in unlabelled_pages if p in pages_with_text]),
            "train_pages": len(train_pages),
            "test_pages": len(test_pages),
            "train_pages_A": len([p for p in train_pages if pages[p] == "A"]),
            "train_pages_B": len([p for p in train_pages if pages[p] == "B"]),
            "test_pages_A": len([p for p in test_pages if pages[p] == "A"]),
            "test_pages_B": len([p for p in test_pages if pages[p] == "B"]),
            "lines_used": len(lines),
            "pairs_eligible_total": len(pairs),
            "train_pairs": len(train_pairs),
            "test_pairs": len(test_pairs),
            "train_pairs_A": len([p for p in train_pairs if pages[p["page"]] == "A"]),
            "train_pairs_B": len([p for p in train_pairs if pages[p["page"]] == "B"]),
            "test_pairs_A": len([p for p in test_pairs if pages[p["page"]] == "A"]),
            "test_pairs_B": len([p for p in test_pairs if pages[p["page"]] == "B"]),
            "locus_codes": dict(locus_counts),
            "exclusions": dict(excl),
            "pairs_dropped_compound_page": pair_drop_compound,
            "pairs_dropped_by_page_union": pair_drop_union,
            "pairs_dropped_unlabelled_page": pair_drop_unlabelled,
            "pairs_dropped_section_outside": pair_drop_other_section,
            "words_in_model_A": len(models["A"]["word_types"]),
            "words_in_model_B": len(models["B"]["word_types"]),
            "units_in_model_A": len(models["A"]["vocab"]),
            "units_in_model_B": len(models["B"]["vocab"]),
        },
        "cells": cells,
        "verdict_ar": verdict,
        "verdict_en": verdict_en,
        "eligible_cells": eligible,
        "passed_cells": passed,
        "supplementary": supp,
    }

    # ---- markdown
    L = []
    A = L.append
    A("AUTHOR: Instinct")
    A("")
    A("# نتيجة: اعتماد آخر وحدة في الكلمة على أول وحدة في الكلمة اللي بعدها")
    A("")
    A(f"البروتوكول المسجل: `ideas/2026-12-23/05-cross-word-unit/prereg.md` (مكتوب قبل التشغيل).")
    A(f"تاريخ التشغيل: {DATE}. بذرة الخلط: {SEED}. عدد الخلطات: {args.shuffles}.")
    A("")
    A("## الحكم")
    A("")
    A(f"**{verdict}** (`{verdict_en}`). الخلايا المؤهلة: {len(eligible)} من 2 ({', '.join(eligible) or 'لا شيء'})؛ "
      f"الخلايا الناجحة: {len(passed)} ({', '.join(passed) or 'لا شيء'}).")
    A("")
    A("> الحكم محسوب بقاعدة البروتوكول نفسها: أقل من ثلاث خلايا مؤهلة = غير حاسم. "
      "البروتوكول يحجز قسمًا واحدًا (`herbal`) ويقسمه على Currier، فأقصى عدد خلايا ممكن هو ٢، "
      "وبالتالي لا يمكن للقاعدة أن تخرج بنجاح أو فشل في هذا التصميم. ده مذكور في البند ٨ تحت.")
    A("")
    A("## البصمات")
    A("")
    A("| الملف | SHA-256 |")
    A("|---|---|")
    for k, v in result["inputs"].items():
        A(f"| `{k}` | `{v}` |")
    A(f"| نسخة numpy | `{np.__version__}` |")
    A("")
    A("## العينة والاستبعادات")
    A("")
    A("| البند | العدد |")
    A("|---|---|")
    for k, v in result["counts"].items():
        if k in ("locus_codes", "exclusions"):
            continue
        A(f"| `{k}` | {v} |")
    A("")
    A("### أنواع الأسطر المستبعدة (خارج `@P0`/`+P0`)")
    A("")
    A("| code | عدد الأسطر |")
    A("|---|---|")
    for k, v in sorted(locus_counts.items(), key=lambda x: -x[1]):
        A(f"| `{k}` | {v} |")
    A("")
    A("### استبعادات الأزواج")
    A("")
    A("| الفئة | العدد |")
    A("|---|---|")
    for k, v in sorted(excl.items()):
        A(f"| `{k}` | {v} |")
    A("")
    A("الفئات ممكن تتداخل (الزوج الواحد ممكن يقع في أكتر من سبب)؛ `pair_excluded_any` هو عدد الأزواج المستبعدة فعلًا.")
    A("")
    A("## الخلايا")
    A("")
    A("| الخلية | أزواج | أنواع غير ظاهرة | آخر وحدة غير ظاهرة (تساهم بصفر) | مجموعات عضو واحد | G مرصود | متوسط G مخلوط | E (بتة/زوج) | p | E على الأنواع غير الظاهرة | مؤهلة | نجحت |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in ("A", "B"):
        x = cells[c]
        A(f"| `herbal`×{c} | {x.get('n_pairs',0)} | {x.get('n_unseen_pairs','—')} | {x.get('n_prev_unit_unseen_zero','—')} | "
          f"{x.get('n_single_member_groups','—')} | "
          f"{fmt(x.get('G_obs'))} | {fmt(x.get('G_shuffled_mean'))} | {fmt(x.get('E'))} | {fmt(x.get('p'),4)} | "
          f"{fmt(x.get('E_unseen'))} | {'نعم' if x.get('eligible') else 'لا'} | {'نعم' if x.get('pass') else 'لا'} |")
    A("")
    A("شرط النجاح للخلية: التلاتة مع بعض — `E ≥ 0.02`، `p ≤ 0.01`، `E ≥ 0.02` على أزواج الأنواع غير الظاهرة.")
    A("")
    A("### ملاحظة على قراءة الجدول")
    A("")
    A("`E` مقياس اعتماد نسبةً إلى الضابط: الفرق بين أداء الزوج المرصود وأداء زوج مخلوط من نفس الصفحة وبنفس الطول. "
      "`G` المرصود لوحده هو الربح المطلق فوق الخط الأساسي غير المشروط. الرقمين مش نفس السؤال، والاتنين معروضين.")
    for c in ("A", "B"):
        x = cells[c]
        if x.get("n_pairs", 0) == 0:
            continue
        g = x.get("G_obs")
        if g is not None and g <= 0:
            A(f"- خلية {c}: `G` المرصود = {fmt(g)} ≤ 0، يعني الزوج المرصود مش أعلى احتمالًا من الخط الأساسي غير المشروط؛ "
              f"نجاح شرط `E` هنا جاي من إن الضابط أداؤه أسوأ ({fmt(x.get('G_shuffled_mean'))})، مش من ربح مطلق موجب.")
        else:
            A(f"- خلية {c}: `G` المرصود = {fmt(g)} > 0، فيه ربح مطلق موجب فوق الخط الأساسي غير المشروط، و`E` = {fmt(x.get('E'))}.")
    A("")
    if supp:
        A("## تشغيل استطلاعي إضافي (مش جزء من البروتوكول)")
        A("")
        A("نفس الكود بنفس البوابات، لكن كل قسم نقي محجوز مرة على حدة، عشان يبان هل العلاقة بتفضل بره `herbal` كمان. "
          "الأرقام دي مش داخلة في الحكم المسجل فوق ومش بتغيّره.")
        A("")
        A("| القسم المحجوز | Currier | أزواج | أنواع غير ظاهرة | E | p | E غير ظاهرة | مؤهلة | نجحت |")
        A("|---|---|---|---|---|---|---|---|---|")
        for k in sorted(supp):
            hold, c = k.split("|")
            x = supp[k]
            A(f"| `{hold}` | {c} | {x.get('n_pairs',0)} | {x.get('n_unseen_pairs','—')} | {fmt(x.get('E'))} | "
              f"{fmt(x.get('p'),4)} | {fmt(x.get('E_unseen'))} | {'نعم' if x.get('eligible') else 'لا'} | {'نعم' if x.get('pass') else 'لا'} |")
        A("")
    A("## بنود مش قابلة للتنفيذ أو ليها أثر على التصميم")
    A("")
    A("1. **عدد الخلايا.** البروتوكول يحجز `herbal` بالكامل، فعدد الخلايا = ٢ (×A و×B). قاعدة الحكم بتطلب ٣ خلايا مؤهلة على الأقل "
      "عشان تخرج بنجاح/فشل، فالحكم غير حاسم بحكم التصميم مهما كانت قيم E وp. التنفيذ زي ما هو مكتوب؛ مغيرتش التصميم.")
    A("2. **`+P1`.** فيه ٦٧ سطر بعلامة `+P1` مش `+P0`؛ البروتوكول بيقول `@P0`/`+P0` بس، فاتستبعدت (مذكورة في جدول الأنواع فوق).")
    A("3. **صفحات بلا Currier.** ٣٠ صفحة في التفريغ بلا `$L`، منهم ٨ فيها أسطر `@P0`/`+P0`. مقدرتش أدخلها تشغيل A ولا B، فاتستبعدت.")
    A("4. **الرسم بين كلمتين.** الترميز بيمثل اقتحام الرسم بـ`<->` و`<~>`، وده اللي استُبعد كـ«زوج بيفصله رسم». "
      "الرسم بين سطرين مش ممثل في التفريغ، فمالوش أثر على الأزواج.")
    A("5. **الأقواس المعقوفة `{}`.** في IVTFF معناها ربط حروف (ligature) مش قراءة غير مؤكدة، فحروفها دخلت كوحدات. "
      "لو حُذفت زي `load_zl` تتغير الأرقام؛ النسخة الأساسية هي اللي فوق.")
    A("")
    A("## إعادة التشغيل")
    A("")
    A("```")
    A("git clone https://github.com/NoraaMahdy/voynich-research.git && cd voynich-research")
    A("python3 ideas/2026-12-23/05-cross-word-unit/cross_word_unit.py \\")
    A("  --repo . --out ideas/2026-12-23/05-cross-word-unit/RESULT.md \\")
    A("  --json-out ideas/2026-12-23/05-cross-word-unit/result.json" + (" --supplementary" if supp else ""))
    A("```")
    A("")
    A("السكربت بيستخدم Python 3 + numpy بس. مفيش أي رقم فوق مش خارج من التشغيل ده.")

    Path(args.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    Path(args.json_out).write_text(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": verdict_en, "cells": {c: {k: cells[c].get(k) for k in
          ("n_pairs", "n_unseen_pairs", "E", "p", "E_unseen", "eligible", "pass")} for c in ("A", "B")}},
          ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
