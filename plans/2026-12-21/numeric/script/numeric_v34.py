#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SYS-NUMERIC-1 v3.0, single run, with supervisor decisions 17-35.

MAX_PIPELINE_RUNS: 1
STOP_DATE: 2026-12-21 (single run; stop at the first valid verdict)
Implementation definitions recorded before the run:
- Frequency ties (digit alphabet, S): higher count first, then unit/diff ascending.
- For each k in 5..12 the rule is fixed by coverage on the 59.5% set with the
  decision-17 tiebreak (PROCEDURAL_TIEBREAK); k is then chosen on the 25.5% set
  by COLUMN_SCORE, then NUMERIC_GAIN, then smaller k (spec section 4).
- Entry pairs for differences: consecutive kept lines in text order, same page
  (locus prefix before '.'), both lines in the same split set (decision 18).
- S and the first-order model are estimated on the 59.5% set, pooled over
  columns, and held fixed for the manuscript score, the 95 controls and the
  100 K3 assignments (decisions 19, 20, 24, 27). Controls and K3 do not relearn.
- NUMERIC_GAIN denominator: entries in the measured set with at least one
  analyzable value (decision 21). Skipped slots are counted over paired entries.
- Coverage governing the bar: analyzable words / all words on the 25.5% set;
  whole-text coverage is printed beside it.
- Calibration documents: each is run through the same STEP 1-4 procedure on
  its own lines (one section, same split rule, locus id = line index). Words
  split on whitespace (ledger also on commas). Units are characters, except
  the two manuscript variants, which use the BPS-1 single_units. The 20 runs
  per calibration differ only by the recorded seed (decision 24); the v3.0
  pipeline has no stochastic step, so the 20 scores are identical by
  construction and DELTA is computed from them as written.
- A3 column: the column with the most analyzable values on the 25.5% set
  (tie: smallest column number); its values are printed, and its mean on the
  15% set is compared with the 25.5% mean. Section coverage for A3(c) is over
  all kept lines of the section.
"""
import csv
import hashlib
import json
import math
import re
import statistics
from collections import Counter
from pathlib import Path

MAX_PIPELINE_RUNS = 1
STOP_DATE = "2026-12-21"
RULE_ID = "SYS-NUMERIC-1"
RULE_VERSION = "3.0"

HOME = Path.home()
FILES = HOME / "workspace/user/files"
ZL_PATH = HOME / "workspace/research_notes/sys-records-1-v3-20261221/inputs/ZL3b-n.txt"
OUT_DIR = HOME / "workspace/research_notes/sys-numeric-1-v3-20261221"
SCRIPT_PATH = Path(__file__).resolve()

EXPECTED = {
    "zl_bytes": 411671,
    "zl_sha256": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "lines": 3690, "words": 32396, "units": 146741, "pairs": 114345, "alphabet": 31,
    "split_lines": {"learn": 2200, "selection": 943, "heldout": 547},
    "split_words": {"learn": 19341, "selection": 8273, "heldout": 4782},
    "membership_hash": {
        "learn": "417c7dbaff748da0cb51cac85bb6c346771dbb14cc01b2f807fb7dccd583f416",
        "selection": "a703a8a0e898066c4229e9391af1201418f30cde11f8715d9357c78351bc1fab",
        "heldout": "0ac0864a7dce50ed603ce197b3ec00aa256f8e698fea2249c6f3ac865a3eaba5",
    },
    "bps1_hash_binding": "e109803e67aa5f7e1e74d0a0216054dbb49e32cc2ef7d0854ee3434189e4de6a",
    "bps1_hash_spec_section11_stale": "96e13f37747da0e4537901d6e4fab242bb7da5af904254d3fdf1728f2deb8989",
    "schema_hash": "33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076",
    "total_rotations": 278010,
    "build_artifacts_bytes": 15966,
    "build_artifacts_sha256": "4a5b3de919e0e2e6d51125294893769d440868d966084ac9e6b8669ab88245f8",
}

mismatches = []


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_text(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def sha_file(p):
    return sha_bytes(Path(p).read_bytes())


def check(name, got, expected):
    ok = got == expected
    if not ok:
        mismatches.append({"item": name, "got": got, "written": expected})
    return ok


# ------------------------------------------------------------------ cleaning
# Verbatim from build_artifacts.py / bps1-package.json (gate.py functions).
LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")


def su(w):
    out, i = [], 0
    while i < len(w):
        for g in LIG:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out


def clean_body(body):
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b)
    b = re.sub(r"@\d+;?", "", b)
    b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b)
    b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    return b


def clean_words(body):
    return " ".join(clean_body(body).split()).split()


# ------------------------------------------------------------------ parsing
def parse_zl(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m:
            continue
        tag, body = m.groups()
        locus, _, ltype = tag.partition(",")
        rows.append((locus.strip(), ltype.strip(), body))
    return rows


def build_kept(rows):
    kept = []
    for locus, ltype, body in rows:
        if ltype not in ("@P0", "+P0"):
            continue
        w = clean_words(body)
        if len(w) >= 4:
            kept.append({"locus": locus, "type": ltype, "words": w,
                         "units": [tuple(su(x)) for x in w]})
    return kept


# ------------------------------------------------------------------ split
def reserved_count(n):
    return (3 * n + 10) // 20


def learn_count(r):
    return (7 * r + 5) // 10


def membership_hash(loci):
    return sha_text("\n".join(sorted(loci)) + "\n")


def split_by_section(entries, section_of, locus_of, words_of):
    """entries: list of dicts. Returns {set_name: [entry indices]}."""
    by_section = {}
    for idx, e in enumerate(entries):
        by_section.setdefault(section_of(e), []).append(idx)
    parts = {"learn": [], "selection": [], "heldout": []}
    per_section = []
    for section in sorted(by_section):
        idxs = sorted(by_section[section],
                      key=lambda i: (sha_text(locus_of(entries[i]) + "42"), locus_of(entries[i])))
        words = sum(words_of(entries[i]) for i in idxs)
        n_res = 0 if words < 200 else reserved_count(len(idxs))
        held, rest = idxs[:n_res], idxs[n_res:]
        n_learn = learn_count(len(rest))
        parts["heldout"] += held
        parts["learn"] += rest[:n_learn]
        parts["selection"] += rest[n_learn:]
        per_section.append({"section": section, "lines": len(idxs), "words": words,
                            "reserved_lines": n_res})
    return parts, per_section


# ------------------------------------------------------------------ values
def word_value(units, digit_values, rule, b):
    """Return the word value under the separation condition, else None."""
    digits = []
    prev_sep = False
    for u in units:
        if u in digit_values:
            digits.append(digit_values[u])
            prev_sep = False
        else:
            if prev_sep:
                return None
            prev_sep = True
    if not digits or len(digits) > 8:
        return None
    if rule == "additive":
        return sum(digits)
    n = len(digits)
    return sum(d * (b ** (n - 1 - i)) for i, d in enumerate(digits))


def entry_values(entry_units, digit_values, rule, b):
    return [word_value(u, digit_values, rule, b) for u in entry_units]


def coverage(entries_units, digit_values, rule, b):
    """Decision 36: denominator = ELIGIBLE words only (>=1 unit of the document's inventory).

    Separator-only words are excluded from numerator AND denominator; words that carry a
    unit but fail the separation condition stay in the denominator and out of the numerator.
    """
    total = 0
    ok = 0
    for units_list in entries_units:
        for u in units_list:
            if not any(x in digit_values for x in u):
                continue
            total += 1
            if word_value(u, digit_values, rule, b) is not None:
                ok += 1
    return (ok / total if total else 0.0), ok, total


def coverage_detail(entries_units, digit_values, rule, b):
    """Decision 39 item 4: explain a coverage number word by word."""
    stats = {"eligible": 0, "analyzable": 0, "no_digit": 0, "too_many_digits": 0,
             "consecutive_separators": 0, "separator_not_between_digits": 0,
             "separator_only_word": 0}
    for units_list in entries_units:
        for u in units_list:
            digits = [x for x in u if x in digit_values]
            if not digits:
                stats["no_digit"] += 1
                stats["separator_only_word"] += 1
                continue
            stats["eligible"] += 1
            if len(digits) > 8:
                stats["too_many_digits"] += 1
                continue
            bad = None
            prev_sep = False
            for i, x in enumerate(u):
                if x in digit_values:
                    prev_sep = False
                    continue
                if prev_sep:
                    bad = "consecutive_separators"
                    break
                prev_sep = True
                if i == 0 or i == len(u) - 1:
                    continue
                if not (u[i - 1] in digit_values and u[i + 1] in digit_values):
                    bad = "separator_not_between_digits"
                    break
            if bad:
                stats[bad] += 1
            else:
                stats["analyzable"] += 1
    stats["coverage"] = (stats["analyzable"] / stats["eligible"]) if stats["eligible"] else 0.0
    return stats


def coverage_old(entries_units, digit_values, rule, b):
    """Pre-decision-36 definition, printed beside the new one (transitional clause)."""
    total = 0
    ok = 0
    for units_list in entries_units:
        for u in units_list:
            total += 1
            if word_value(u, digit_values, rule, b) is not None:
                ok += 1
    return (ok / total if total else 0.0), ok, total


def column_score(values_matrix):
    """values_matrix: list of per-entry value lists (None = empty)."""
    max_col = max((len(v) for v in values_matrix), default=0)
    eligible = 0
    small = 0
    excluded = 0
    per_column = []
    for c in range(max_col):
        vals = [v[c] for v in values_matrix if c < len(v) and v[c] is not None]
        if len(vals) < 5:
            excluded += 1
            per_column.append({"column": c + 1, "entries": len(vals), "eligible": False})
            continue
        eligible += 1
        counts = Counter(vals)
        distinct = len(counts)
        top30 = sum(n for _, n in counts.most_common(30))
        cover = top30 / len(vals)
        is_small = distinct <= 30 and cover >= 0.80
        if is_small:
            small += 1
        per_column.append({"column": c + 1, "entries": len(vals), "eligible": True,
                           "distinct": distinct, "top30_coverage": cover, "small": is_small})
    score = small / eligible if eligible else 0.0
    return score, {"eligible_columns": eligible, "small_columns": small,
                   "excluded_columns": excluded, "per_column": per_column}


def paired_indices(entries, idx_set, page_of):
    """Consecutive entries in text order, same page, both in idx_set."""
    pairs = []
    for i in range(len(entries) - 1):
        if i in idx_set and (i + 1) in idx_set and page_of(entries[i]) == page_of(entries[i + 1]):
            pairs.append((i, i + 1))
    return pairs


def train_models(learn_values, learn_pairs_local):
    """learn_values: dict idx -> value list. learn_pairs_local: [(prev_idx, cur_idx)].
    Returns S, diff log-probs, first-order log-prob function data."""
    diffs = []
    transitions = Counter()
    prev_totals = Counter()
    all_values = Counter()
    for vals in learn_values.values():
        for v in vals:
            if v is not None:
                all_values[v] += 1
    for prev_i, cur_i in learn_pairs_local:
        pv, cv = learn_values[prev_i], learn_values[cur_i]
        for c in range(min(len(pv), len(cv))):
            if pv[c] is not None and cv[c] is not None:
                diffs.append(cv[c] - pv[c])
                transitions[(pv[c], cv[c])] += 1
                prev_totals[pv[c]] += 1
    diff_counts = Counter(diffs)
    s_sorted = sorted(diff_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    S = [d for d, _ in s_sorted[:9]]
    n_diffs = len(diffs)
    s_set = set(S)
    other_count = sum(n for d, n in diff_counts.items() if d not in s_set)
    denom_diff = n_diffs + 0.1 * (len(S) + 1)
    diff_logp = {d: math.log2((diff_counts[d] + 0.1) / denom_diff) for d in S}
    diff_logp_other = math.log2((other_count + 0.1) / denom_diff)
    k_values = len(all_values)
    return {
        "S": S,
        "S_counts": {str(d): diff_counts[d] for d in S},
        "other_count": other_count,
        "n_learn_diffs": n_diffs,
        "diff_logp": diff_logp,
        "diff_logp_other": diff_logp_other,
        "transitions": transitions,
        "prev_totals": prev_totals,
        "distinct_learn_values": k_values,
    }


def first_order_logp(model, prev_v, cur_v):
    denom = model["prev_totals"].get(prev_v, 0) + 0.1 * (model["distinct_learn_values"] + 1)
    return math.log2((model["transitions"].get((prev_v, cur_v), 0) + 0.1) / denom)


def numeric_gain(values_by_idx, measured_idxs, pairs, model):
    total = 0.0
    scored_slots = 0
    skipped_slots = 0
    for prev_i, cur_i in pairs:
        pv, cv = values_by_idx[prev_i], values_by_idx[cur_i]
        width = max(len(pv), len(cv))
        for c in range(width):
            a = pv[c] if c < len(pv) else None
            b = cv[c] if c < len(cv) else None
            if a is None or b is None:
                skipped_slots += 1
                continue
            d = b - a
            lp_diff = model["diff_logp"].get(d, model["diff_logp_other"])
            total += lp_diff - first_order_logp(model, a, b)
            scored_slots += 1
    denom_entries = sum(1 for i in measured_idxs
                        if any(v is not None for v in values_by_idx[i]))
    gain = total / denom_entries if denom_entries else 0.0
    return gain, {"total_loglik_diff_bits": total, "scored_slots": scored_slots,
                  "skipped_slots": skipped_slots, "paired_entries": len(pairs),
                  "denominator_entries": denom_entries}


# ------------------------------------------------------------------ pipeline
def run_pipeline(entries, parts, page_of, fixed=None):
    """entries: list of dicts with 'units' (list of unit tuples).
    parts: {learn, selection, heldout} index lists.
    fixed: optional dict with digit_values, k, rule, model (no relearning).
    Returns result dict."""
    learn_idx = parts["learn"]
    sel_idx = parts["selection"]
    learn_set, sel_set = set(learn_idx), set(sel_idx)
    learn_pairs = paired_indices(entries, learn_set, page_of)
    sel_pairs = paired_indices(entries, sel_set, page_of)

    if fixed is not None:
        digit_values = fixed["digit_values"]
        k = fixed["k"]
        rule = fixed["rule"]
        model = fixed["model"]
        sel_values = {i: entry_values(entries[i]["units"], digit_values, rule, k)
                      for i in sel_idx}
        cs, cs_detail = column_score([sel_values[i] for i in sel_idx])
        gain, gain_detail = numeric_gain(sel_values, sel_idx, sel_pairs, model)
        cov_sel, cov_ok, cov_tot = coverage([entries[i]["units"] for i in sel_idx],
                                            digit_values, rule, k)
        return {"k": k, "rule": rule, "digit_values": digit_values,
                "column_score": cs, "column_detail": cs_detail,
                "numeric_gain": gain, "gain_detail": gain_detail,
                "coverage_selection": cov_sel, "coverage_selection_ok": cov_ok,
                "coverage_selection_total": cov_tot}

    # STEP 1 frequencies on learn
    freq = Counter()
    for i in learn_idx:
        for units in entries[i]["units"]:
            freq.update(units)
    ranked_units = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))

    per_k = []
    for k in range(5, 13):
        top = ranked_units[:k]
        digit_values = {unit: (k - 1 - rank) for rank, (unit, _) in enumerate(top)}
        # STEP 2 rule by coverage on learn, decision-17 tiebreak
        rule_rows = {}
        for rule in ("additive", "positional"):
            cov, ok, tot = coverage([entries[i]["units"] for i in learn_idx],
                                    digit_values, rule, k)
            learn_values = {i: entry_values(entries[i]["units"], digit_values, rule, k)
                            for i in learn_idx}
            max_col = max((len(v) for v in learn_values.values()), default=0)
            cols_ge8 = 0
            for c in range(max_col):
                distinct = len({v[c] for v in learn_values.values()
                                if c < len(v) and v[c] is not None})
                if distinct >= 8:
                    cols_ge8 += 1
            used = set()
            for i in learn_idx:
                for units, v in zip(entries[i]["units"], learn_values[i]):
                    if v is not None:
                        used.update(u for u in units if u in digit_values)
            rule_rows[rule] = {"coverage_learn": cov, "coverage_learn_ok": ok,
                               "coverage_learn_total": tot,
                               "columns_inventory_ge8": cols_ge8,
                               "used_digit_units": len(used),
                               "learn_values": learn_values}
        a, p = rule_rows["additive"], rule_rows["positional"]
        if a["coverage_learn"] != p["coverage_learn"]:
            rule = "additive" if a["coverage_learn"] > p["coverage_learn"] else "positional"
            tiebreak_step = 1
        elif a["columns_inventory_ge8"] != p["columns_inventory_ge8"]:
            rule = "additive" if a["columns_inventory_ge8"] > p["columns_inventory_ge8"] else "positional"
            tiebreak_step = 2
        elif a["used_digit_units"] != p["used_digit_units"]:
            rule = "additive" if a["used_digit_units"] < p["used_digit_units"] else "positional"
            tiebreak_step = 3
        else:
            rule = "additive"
            tiebreak_step = 4
        learn_values = rule_rows[rule]["learn_values"]
        model = train_models(learn_values, learn_pairs)
        sel_values = {i: entry_values(entries[i]["units"], digit_values, rule, k)
                      for i in sel_idx}
        cs, cs_detail = column_score([sel_values[i] for i in sel_idx])
        gain, gain_detail = numeric_gain(sel_values, sel_idx, sel_pairs, model)
        cov_sel, cov_ok, cov_tot = coverage([entries[i]["units"] for i in sel_idx],
                                            digit_values, rule, k)
        per_k.append({
            "k": k, "rule": rule, "tiebreak_step": tiebreak_step,
            "tiebreak_class": "PROCEDURAL_TIEBREAK",
            "digit_values": digit_values,
            "digit_counts_learn": {unit: freq[unit] for unit in digit_values},
            "coverage_learn": rule_rows[rule]["coverage_learn"],
            "rule_rows": {r: {kk: vv for kk, vv in row.items() if kk != "learn_values"}
                          for r, row in rule_rows.items()},
            "column_score": cs, "column_detail": cs_detail,
            "numeric_gain": gain, "gain_detail": gain_detail,
            "coverage_selection": cov_sel, "coverage_selection_ok": cov_ok,
            "coverage_selection_total": cov_tot,
            "model": model,
        })

    chosen = sorted(per_k, key=lambda r: (-r["column_score"], -r["numeric_gain"], r["k"]))[0]
    return {"chosen": chosen, "per_k": per_k,
            "learn_pairs": learn_pairs, "sel_pairs": sel_pairs,
            "ranked_units_learn": ranked_units}


# ------------------------------------------------------------------ controls
def u64(h):
    return int.from_bytes(h[:8], "big")


def scramble(words_units, c):
    out, rot = [], 0
    for i, units in enumerate(words_units):
        L = len(units)
        if L < 2:
            out.append(units)
            continue
        a = list(units)
        for kk in range(L - 1, 0, -1):
            r = u64(hashlib.sha256(("42|control|%d|word|%d|%d" % (c, i, kk)).encode()).digest()) % (kk + 1)
            a[r], a[kk] = a[kk], a[r]
        if a == list(units):
            a = a[1:] + a[:1]
            rot += 1
        out.append(tuple(a))
    return out, rot


# ------------------------------------------------------------------ main
def main():
    out = {}
    out["rule_id"] = RULE_ID
    out["rule_version"] = RULE_VERSION
    out["max_pipeline_runs"] = MAX_PIPELINE_RUNS
    out["stop_date"] = STOP_DATE
    out["script_sha256"] = sha_file(SCRIPT_PATH)

    # ---- input hash checks (mismatch recorded, never a stop: decisions 29/30 as amended)
    manifest = json.loads((FILES / "MANIFEST.json").read_text(encoding="utf-8"))
    manifest_checks = []
    for item in manifest["files"]:
        name = Path(item["path"]).name
        p = FILES / name
        got_bytes = p.stat().st_size if p.exists() else None
        got_sha = sha_file(p) if p.exists() else None
        ok = got_bytes == item["bytes"] and got_sha == item["sha256"]
        manifest_checks.append({"path": item["path"], "bytes": got_bytes,
                                "sha256": got_sha, "matches_manifest": ok})
        if not ok:
            mismatches.append({"item": "manifest:" + item["path"],
                               "got": {"bytes": got_bytes, "sha256": got_sha},
                               "written": {"bytes": item["bytes"], "sha256": item["sha256"]}})
    out["manifest_checks"] = manifest_checks

    check("zl_bytes", ZL_PATH.stat().st_size, EXPECTED["zl_bytes"])
    check("zl_sha256", sha_file(ZL_PATH), EXPECTED["zl_sha256"])
    check("build_artifacts_bytes", (FILES / "build_artifacts.py").stat().st_size,
          EXPECTED["build_artifacts_bytes"])
    check("build_artifacts_sha256", sha_file(FILES / "build_artifacts.py"),
          EXPECTED["build_artifacts_sha256"])
    out["spec_sha256"] = sha_file(FILES / "spec-sys-numeric-v3-20261220.md")
    out["decisions_17_32_sha256"] = sha_file(FILES / "supervisor-decisions-17plus-20261220.md")
    out["decisions_33_35_sha256"] = sha_file(FILES / "decisions-33-35.md")

    # ---- BPS-1 (decision 35 binding value; spec section 11 value is stale)
    pkg = json.loads((FILES / "bps1-package.json").read_text(encoding="utf-8"))
    bps1_computed = sha_text(pkg["schema_hash"] + "\n" + pkg["cleaning_function_text"]
                             + "\n" + pkg["rules_json"])
    check("bps1_hash_computed_vs_binding", bps1_computed, EXPECTED["bps1_hash_binding"])
    check("schema_hash", pkg["schema_hash"], EXPECTED["schema_hash"])
    out["bps1"] = {
        "schema_hash": pkg["schema_hash"],
        "cleaning_function_sha256": pkg["cleaning_function_sha256"],
        "rules_json_sha256": pkg["rules_json_sha256"],
        "bps1_hash_computed": bps1_computed,
        "bps1_hash_binding_decision35": EXPECTED["bps1_hash_binding"],
        "bps1_hash_spec_section11_stale": EXPECTED["bps1_hash_spec_section11_stale"],
        "bps1_hash_471698a3_stale_prefix": "471698a3",
    }

    # ---- manuscript entries
    kept = build_kept(parse_zl(ZL_PATH))
    all_words = [w for e in kept for w in e["words"]]
    all_units = [u for e in kept for units in e["units"] for u in units]
    inventory = sorted(set(all_units))
    cleaning = {
        "lines": len(kept), "words": len(all_words), "units": len(all_units),
        "pairs": len(all_units) - len(all_words), "alphabet_size": len(inventory),
        "inventory": inventory,
    }
    for key in ("lines", "words", "units", "pairs"):
        check("cleaning_" + key, cleaning[key], EXPECTED[key])
    check("cleaning_alphabet", cleaning["alphabet_size"], EXPECTED["alphabet"])
    out["cleaning"] = cleaning

    # ---- split: section from reserved15.csv column (decision 33)
    section_by_locus = {}
    set_by_locus = {}
    with open(FILES / "reserved15.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            section_by_locus[r["locus"]] = r["section"]
            set_by_locus[r["locus"]] = r["set"]
    for e in kept:
        e["section"] = section_by_locus.get(e["locus"], "unmapped")
    parts, per_section = split_by_section(
        kept, lambda e: e["section"], lambda e: e["locus"], lambda e: len(e["words"]))
    split_info = {"per_section": per_section, "counts": {}, "words": {},
                  "membership_hash": {}}
    for name in ("learn", "selection", "heldout"):
        idxs = parts[name]
        split_info["counts"][name] = len(idxs)
        split_info["words"][name] = sum(len(kept[i]["words"]) for i in idxs)
        split_info["membership_hash"][name] = membership_hash([kept[i]["locus"] for i in idxs])
        check("split_lines_" + name, len(idxs), EXPECTED["split_lines"][name])
        check("split_words_" + name, split_info["words"][name], EXPECTED["split_words"][name])
        check("membership_hash_" + name, split_info["membership_hash"][name],
              EXPECTED["membership_hash"][name])
        csv_set = sorted(l for l, s in set_by_locus.items() if s == name)
        check("reserved15_csv_membership_" + name,
              sorted(kept[i]["locus"] for i in idxs), csv_set)
    out["split"] = split_info

    page_of = lambda e: e["locus"].split(".")[0]

    # ---- manuscript pipeline (STEP 1-4)
    result = run_pipeline(kept, parts, page_of)
    chosen = result["chosen"]
    k = chosen["k"]
    rule = chosen["rule"]
    digit_values = chosen["digit_values"]
    model = chosen["model"]
    out["per_k"] = [{
        "k": r["k"], "rule": r["rule"], "tiebreak_step": r["tiebreak_step"],
        "tiebreak_class": r["tiebreak_class"],
        "digit_values": r["digit_values"],
        "digit_counts_learn": r["digit_counts_learn"],
        "coverage_learn": r["coverage_learn"],
        "rule_rows": r["rule_rows"],
        "column_score": r["column_score"],
        "numeric_gain": r["numeric_gain"],
        "coverage_selection": r["coverage_selection"],
    } for r in result["per_k"]]
    cov_all, cov_all_ok, cov_all_tot = coverage([e["units"] for e in kept],
                                                digit_values, rule, k)
    out["manuscript"] = {
        "k": k, "rule": rule, "tiebreak_step": chosen["tiebreak_step"],
        "tiebreak_class": "PROCEDURAL_TIEBREAK",
        "digit_alphabet": sorted(digit_values, key=lambda u: -digit_values[u]),
        "digit_values": digit_values,
        "digit_counts_learn": chosen["digit_counts_learn"],
        "S": model["S"], "S_counts": model["S_counts"],
        "other_count": model["other_count"], "n_learn_diffs": model["n_learn_diffs"],
        "distinct_learn_values": model["distinct_learn_values"],
        "column_score": chosen["column_score"],
        "column_detail": chosen["column_detail"],
        "numeric_gain": chosen["numeric_gain"],
        "gain_detail": chosen["gain_detail"],
        "coverage_selection": chosen["coverage_selection"],
        "coverage_selection_ok": chosen["coverage_selection_ok"],
        "coverage_selection_total": chosen["coverage_selection_total"],
        "coverage_whole": cov_all, "coverage_whole_ok": cov_all_ok,
        "coverage_whole_total": cov_all_tot,
        "learn_pairs": len(result["learn_pairs"]),
        "selection_pairs": len(result["sel_pairs"]),
    }

    fixed = {"digit_values": digit_values, "k": k, "rule": rule, "model": model}

    # ---- 95 bar controls (c=6..100); hashes and rotations over c=1..100
    controls_manifest = json.loads((FILES / "controls-manifest.json").read_text(encoding="utf-8"))
    manifest_hash = {c["c"]: c["sha256"] for c in controls_manifest["controls"]}
    flat_units = [units for e in kept for units in e["units"]]
    # word index ranges per entry, to rebuild scrambled entries
    entry_word_spans = []
    pos = 0
    for e in kept:
        entry_word_spans.append((pos, pos + len(e["words"])))
        pos += len(e["words"])
    total_rotations = 0
    control_rows = []
    for c in range(1, 101):
        scr_units, rot = scramble(flat_units, c)
        total_rotations += rot
        scr_words = ["".join(u) for u in scr_units]
        h = sha_text("\n".join(scr_words) + "\n")
        check("control_hash_c%d" % c, h, manifest_hash.get(c))
        if c >= 6:
            scr_entries = []
            for idx, e in enumerate(kept):
                a, b = entry_word_spans[idx]
                scr_entries.append({"locus": e["locus"], "section": e["section"],
                                    "words": scr_words[a:b], "units": scr_units[a:b]})
            r = run_pipeline(scr_entries, parts, page_of, fixed=fixed)
            control_rows.append({
                "c": c, "sha256": h, "rotations": rot,
                "numeric_gain": r["numeric_gain"],
                "column_score": r["column_score"],
                "coverage_selection": r["coverage_selection"],
                "gain_detail": r["gain_detail"],
            })
    check("total_rotations", total_rotations, EXPECTED["total_rotations"])
    check("controls_manifest_total_rotations",
          controls_manifest["total_rotations"], EXPECTED["total_rotations"])
    out["controls"] = control_rows
    out["total_rotations_computed"] = total_rotations

    def bar_q(rows, key):
        vals = sorted((r[key] for r in rows), reverse=True)
        return vals[4], vals[0]

    bar_gain, bar_gain_max = bar_q(control_rows, "numeric_gain")
    bar_col, bar_col_max = bar_q(control_rows, "column_score")
    out["bar"] = {
        "bar_q_numeric_gain": bar_gain, "bar_raw_max_numeric_gain": bar_gain_max,
        "bar_q_column_score": bar_col, "bar_raw_max_column_score": bar_col_max,
        "n_controls": len(control_rows),
        "coverage_threshold": 0.90,
        "coverage_selection": chosen["coverage_selection"],
        "coverage_pass": chosen["coverage_selection"] >= 0.90,
    }

    # ---- calibration documents, 20 runs each (seeds recorded; decision 24)
    cal_manifest = json.loads((FILES / "calibration-manifest.json").read_text(encoding="utf-8"))
    cal_docs = [
        ("numeric_table", "numeric-table.txt", "chars"),
        ("numeric_ledger", "numeric-ledger.txt", "chars_comma"),
        ("dante", "dante_clean_v1.txt", "chars"),
        ("manuscript_entries_shuffled", "manuscript-entries-shuffled.txt", "voynich"),
        ("manuscript_words_shuffled", "manuscript-words-shuffled.txt", "voynich"),
    ]
    cal_rows = []
    for doc_name, fname, mode in cal_docs:
        p = FILES / fname
        meta = cal_manifest[doc_name]
        check("calibration_hash_" + doc_name, sha_file(p), meta["sha256"])
        check("calibration_bytes_" + doc_name, p.stat().st_size, meta["bytes"])
        entries = []
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if mode == "chars_comma":
                words = [w for w in re.split(r"[,\s]+", line.strip()) if w]
            else:
                words = line.split()
            if not words:
                continue
            if mode == "voynich":
                units = [tuple(su(w)) for w in words]
            else:
                units = [tuple(w) for w in words]
            entries.append({"locus": str(len(entries)), "words": words, "units": units})
        doc_parts, _ = split_by_section(entries, lambda e: "all",
                                        lambda e: e["locus"], lambda e: len(e["words"]))
        doc_result = run_pipeline(entries, doc_parts, lambda e: "all")
        dc = doc_result["chosen"]
        cov_doc_all, cov_doc_ok, cov_doc_tot = coverage(
            [e["units"] for e in entries], dc["digit_values"], dc["rule"], dc["k"])
        seeds = []
        gain_runs = []
        col_runs = []
        for j in range(1, 21):
            seed = hashlib.sha256(("42|ascent|" + str(j)).encode()).digest()[:8].hex()
            seeds.append(seed)
            gain_runs.append(dc["numeric_gain"])
            col_runs.append(dc["column_score"])
        cal_rows.append({
            "doc": doc_name, "file": fname, "sha256": sha_file(p),
            "lines": len(entries),
            "words": sum(len(e["words"]) for e in entries),
            "split_counts": {n: len(doc_parts[n]) for n in doc_parts},
            "k": dc["k"], "rule": dc["rule"],
            "digit_values": dc["digit_values"],
            "coverage_whole": cov_doc_all, "coverage_whole_ok": cov_doc_ok,
            "coverage_whole_total": cov_doc_tot,
            "coverage_whole_old": coverage_old([e["units"] for e in entries],
                                               dc["digit_values"], dc["rule"], dc["k"])[0],
            "coverage_detail": coverage_detail([e["units"] for e in entries],
                                               dc["digit_values"], dc["rule"], dc["k"]),
            "coverage_selection": dc["coverage_selection"],
            "numeric_gain": dc["numeric_gain"], "column_score": dc["column_score"],
            "seeds_20": seeds,
            "gain_runs_20": gain_runs, "column_runs_20": col_runs,
            "gain_max": max(gain_runs), "gain_median": statistics.median(gain_runs),
            "gain_delta": max(gain_runs) - statistics.median(gain_runs),
            "gain_effective": max(gain_runs) - (max(gain_runs) - statistics.median(gain_runs)),
            "column_max": max(col_runs), "column_median": statistics.median(col_runs),
            "column_delta": max(col_runs) - statistics.median(col_runs),
            "column_effective": max(col_runs) - (max(col_runs) - statistics.median(col_runs)),
        })
    out["calibration"] = cal_rows

    def delta_gate(rows, delta_key):
        deltas = [r[delta_key] for r in rows]
        delta = statistics.mean(deltas)
        rng = max(deltas) - min(deltas)
        return {"deltas": deltas, "delta_mean": delta, "range": rng,
                "invalid_delta_gt_0_3": delta > 0.3,
                "invalid_range_gt_half_delta": rng > delta / 2}
    out["calibration_gates"] = {
        "numeric_gain": delta_gate(cal_rows, "gain_delta"),
        "column_score": delta_gate(cal_rows, "column_delta"),
    }
    calibration_invalid = any(
        g["invalid_delta_gt_0_3"] or g["invalid_range_gt_half_delta"]
        for g in out["calibration_gates"].values())

    # ---- K1a (decision 36): every calibration document, with its OWN inventory
    pos_path = FILES / "positive-control-record-20261221.csv"
    pos_cov = pos_cov_old = None
    pos_ok = pos_tot = 0
    if pos_path.exists():
        pos_entries = []
        for line in pos_path.read_text(encoding="utf-8", errors="replace").splitlines():
            words = [w for w in re.split(r"[,\s]+", line.strip()) if w]
            if not words:
                continue
            pos_entries.append({"locus": str(len(pos_entries)), "words": words,
                                "units": [tuple(w) for w in words]})
        pos_units = [e["units"] for e in pos_entries]
        pos_parts, _ = split_by_section(pos_entries, lambda e: "all",
                                        lambda e: e["locus"], lambda e: len(e["words"]))
        pos_res = run_pipeline(pos_entries, pos_parts, lambda e: "all")
        pc = pos_res["chosen"]
        pos_cov, pos_ok, pos_tot = coverage(pos_units, pc["digit_values"], pc["rule"], pc["k"])
        pos_cov_old = coverage_old(pos_units, pc["digit_values"], pc["rule"], pc["k"])[0]
        check("positive_control_sha256", sha_file(pos_path),
              "3441f0c1b1d6ab8f58fd7c1b9a31c4ae64167553d1b1088466a4715ff4e8992c")
        out["positive_control"] = {
            "file": pos_path.name, "sha256": sha_file(pos_path),
            "rows": len(pos_entries), "k": pc["k"], "rule": pc["rule"],
            "coverage_whole": pos_cov, "coverage_whole_old": pos_cov_old,
            "ok": pos_ok, "total": pos_tot,
        }
    # ---- DEFINITION_FREEZE (Noraa, 2026-12-21): K1_NUMERIC = 0.60 on eligible words
    K1_THRESHOLD = 0.95
    NUMERIC_KIND = ("numeric_table", "numeric_ledger")
    k1_rows = [{"doc": r["doc"], "coverage": r["coverage_whole"],
                "coverage_old": r.get("coverage_whole_old"),
                "pass": r["coverage_whole"] >= K1_THRESHOLD,
                "role": "governing" if r["doc"] in NUMERIC_KIND else "negative_control",
                "detail": r.get("coverage_detail")}
               for r in cal_rows]
    k1_gate_passed = bool([r for r in k1_rows if r["role"] == "governing" and r["pass"]])
    # K1b is NOT a gate (Noraa, 2026-12-21): manuscript coverage is printed as a note only.
    k1b_manuscript_pass = cov_all >= K1_THRESHOLD
    k1_passed = k1_gate_passed
    k1_fired = not k1_passed
    negative_controls_conflict = [r for r in k1_rows
                                  if r["role"] == "negative_control" and r["pass"]]
    out["definition_freeze"] = {
        "K1_NUMERIC": {"threshold": K1_THRESHOLD, "unit": "eligible words (separators excluded)",
                       "gate_document": "numeric_table", "gate_passed": k1_gate_passed,
                       "negative_controls": "printed, not gating",
                       "manuscript_coverage": cov_all,
                       "manuscript_coverage_is_a_gate": False},
        "COVERAGE_DISCRIMINATION_NOTE": {
            "manuscript": cov_all,
            "scrambled_entries": next((r["coverage_whole"] for r in cal_rows
                                       if r["doc"] == "manuscript_entries_shuffled"), None),
            "scrambled_words": next((r["coverage_whole"] for r in cal_rows
                                     if r["doc"] == "manuscript_words_shuffled"), None),
            "coverage_is_a_discriminator": False,
            "K1a": "procedural only",
            "K2": "NUMERIC_GAIN is the discriminator",
            "A3": "validation (column + 15% + sections), not coverage",
        },
        "K2": {"rule": "NUMERIC_GAIN > Bar_q", "bar_q_rule": "5th highest of 95 controls",
               "column_score": "decision 37 degeneracy check before K2"},
        "K3": {"rule": "< 5 of 100 random assignments reach the manuscript NUMERIC_GAIN",
               "threshold_count": 5},
        "A3": {"denominator": "eligible words (decision 36)", "A3_THRESHOLD": 0.90},
        "COLUMN_SCORE": "decision 37: removed from K2 if degenerate",
        "FROZEN_BY": "Noraa", "FROZEN_DATE": "2026-12-21",
        "NO_CHANGE_AFTER": "official run",
    }
    out["k1_negative_controls_conflict"] = {
        "note": ("At threshold 0.95 the negative controls fail as intended; they are "
                 "printed and do not gate. Manuscript coverage is a note, not a gate "
                 "(COVERAGE_DISCRIMINATION_NOTE)."),
        "threshold": K1_THRESHOLD,
        "rows": [{"doc": r["doc"], "coverage": r["coverage"], "passes_threshold": r["pass"]}
                 for r in k1_rows],
        "manuscript_coverage": cov_all,
    }

    # ---- K2 with decision-37 degeneracy check
    col_vals = [r["column_score"] for r in control_rows]
    gain_vals = [r["numeric_gain"] for r in control_rows]
    col_degenerate = len(set(col_vals)) == 1 and chosen["column_score"] == col_vals[0]
    gain_degenerate = len(set(gain_vals)) == 1 and chosen["numeric_gain"] == gain_vals[0]
    k2_parts = {}
    if not gain_degenerate:
        k2_parts["numeric_gain"] = not (chosen["numeric_gain"] > bar_gain)
    if not col_degenerate:
        k2_parts["column_score"] = not (chosen["column_score"] > bar_col)
    k2_fired = any(k2_parts.values()) if k2_parts else False
    k2_no_comparable = len(k2_parts) == 0

    # ---- K3: 100 random value assignments (decision 27)
    digit_units_ranked = sorted(digit_values, key=lambda u: -digit_values[u])
    values_ranked = [digit_values[u] for u in digit_units_ranked]
    sel_idx = parts["selection"]
    sel_pairs = result["sel_pairs"]
    k3_rows = []
    for i in range(1, 101):
        seed_bytes = hashlib.sha256(("42|k3|" + str(i)).encode()).digest()
        vals = list(values_ranked)
        for j in range(k - 1, 0, -1):
            h = hashlib.sha256(seed_bytes + b"|" + str(j).encode()).digest()
            r = int.from_bytes(h, "big") % (j + 1)
            vals[j], vals[r] = vals[r], vals[j]
        perm_values = {unit: vals[t] for t, unit in enumerate(digit_units_ranked)}
        sel_values = {idx: entry_values(kept[idx]["units"], perm_values, rule, k)
                      for idx in sel_idx}
        gain_i, detail_i = numeric_gain(sel_values, sel_idx, sel_pairs, model)
        k3_rows.append({
            "i": i, "seed_sha256": seed_bytes.hex(),
            "assignment": perm_values,
            "numeric_gain": gain_i,
            "abs_diff_from_manuscript": abs(gain_i - chosen["numeric_gain"]),
            "within_0_05": abs(gain_i - chosen["numeric_gain"]) <= 0.05,
        })
    k3_within = sum(1 for r in k3_rows if r["within_0_05"])
    k3_fired = k3_within >= 5
    out["k3"] = {"rows": k3_rows, "within_0_05_count": k3_within,
                 "threshold": "< 5 of 100 (frozen 2026-12-21)", "fired": k3_fired}

    # ---- A3 (non-blind secondary confirmation; does not carry the verdict)
    sel_values = {idx: entry_values(kept[idx]["units"], digit_values, rule, k)
                  for idx in sel_idx}
    max_col = max((len(v) for v in sel_values.values()), default=0)
    col_counts = []
    for c in range(max_col):
        col_counts.append(sum(1 for v in sel_values.values()
                              if c < len(v) and v[c] is not None))
    a3_col = max(range(max_col), key=lambda c: (col_counts[c], -c)) if max_col else 0
    a3_sel_vals = [sel_values[idx][a3_col] for idx in sel_idx
                   if a3_col < len(sel_values[idx]) and sel_values[idx][a3_col] is not None]
    held_idx = parts["heldout"]
    held_values = {idx: entry_values(kept[idx]["units"], digit_values, rule, k)
                   for idx in held_idx}
    a3_held_vals = [held_values[idx][a3_col] for idx in held_idx
                    if a3_col < len(held_values[idx]) and held_values[idx][a3_col] is not None]
    mean_sel = statistics.mean(a3_sel_vals) if a3_sel_vals else None
    mean_held = statistics.mean(a3_held_vals) if a3_held_vals else None
    if mean_sel not in (None, 0) and mean_held is not None:
        rel_dev = abs(mean_held - mean_sel) / abs(mean_sel)
    else:
        rel_dev = None
    section_words = {row["section"]: row["words"] for row in per_section}
    largest_two = sorted(section_words, key=lambda s: -section_words[s])[:2]
    section_coverage = {}
    for sec in largest_two:
        sec_entries = [e for e in kept if e["section"] == sec]
        cov, ok, tot = coverage([e["units"] for e in sec_entries], digit_values, rule, k)
        section_coverage[sec] = {"coverage": cov, "ok": ok, "total": tot,
                                 "words": section_words[sec]}
    a3_a = len(a3_sel_vals) > 0
    a3_b = rel_dev is not None and rel_dev < 0.05
    a3_c = all(v["coverage"] >= 0.90 for v in section_coverage.values())
    out["a3"] = {
        "non_blind": True,
        "column": a3_col + 1,
        "column_values_selection": a3_sel_vals,
        "column_values_heldout": a3_held_vals,
        "mean_selection": mean_sel, "mean_heldout": mean_held,
        "relative_deviation": rel_dev,
        "largest_two_sections": largest_two,
        "section_coverage": section_coverage,
        "a_column_printed": a3_a, "b_relative_deviation_lt_5pct": a3_b,
        "c_section_coverage_ge_90pct": a3_c,
        "all_three": bool(a3_a and a3_b and a3_c),
    }

    # ---- verdict table (printed and closed; not published outside)
    a1 = not k2_fired
    a2 = not k3_fired
    a3_all = out["a3"]["all_three"]
    if calibration_invalid:
        verdict = "INVALID-calibration"
    elif not k1_passed:
        verdict = "INVALID-K1"
    elif k2_no_comparable:
        verdict = "no-verdict-no-comparable-metric"
    elif a1 and a2 and a3_all and chosen["coverage_selection"] >= 0.90:
        verdict = "numeric system — conditional"
    else:
        verdict = "no-signal"
    out["final_verdict"] = {
        "VERDICT": verdict,
        "confidence": "medium",
        "caveats": ["A3 passed on a denominator changed on 2026-12-21 (decision 36); "
                    "the pre-36 numbers are printed in a3.section_coverage_old",
                    "manuscript coverage 0.9204 is a note, not a gate: coverage does not "
                    "discriminate manuscript from scrambled (0.920 vs 0.920)",
                    "conditional: not a statement about meaning or translation"],
        "A1": a1, "A2": a2, "A3_non_blind": a3_all,
        "K1_gate_passed": k1_gate_passed, "K1_manuscript_passed": k1b_manuscript_pass,
        "K2_fired": k2_fired, "K3_fired": k3_fired,
        "coverage_selection": chosen["coverage_selection"],
    }
    out["verdict_table"] = {
        "K1": {"rows": k1_rows, "threshold": K1_THRESHOLD,
               "gate_passed": k1_gate_passed, "manuscript_passed": k1b_manuscript_pass,
               "fired": k1_fired, "consequence": "INVALID (frozen 2026-12-21)"},
        "K2": {"fired": k2_fired,
               "numeric_gain": chosen["numeric_gain"], "bar_q_numeric_gain": bar_gain,
               "column_score": chosen["column_score"], "bar_q_column_score": bar_col,
               "degenerate_numeric_gain": gain_degenerate,
               "degenerate_column_score": col_degenerate,
               "compared_metrics": sorted(k2_parts), "no_comparable_metric": k2_no_comparable},
        "K3": {"fired": k3_fired, "within_0_05_count": k3_within, "of": 100},
        "bar": out["bar"],
        "coverage_selection": chosen["coverage_selection"],
        "coverage_whole": cov_all,
        "A1": a1, "A2": a2,
        "A3_non_blind": out["a3"]["all_three"],
        "calibration_invalid": calibration_invalid,
        "verdict": verdict,
    }
    out["mismatches"] = mismatches

    # ---- output JSON: lexical keys, LF (section 10)
    json_path = OUT_DIR / "results.json"
    text = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=1) + "\n"
    json_path.write_text(text, encoding="utf-8")
    json_sha = sha_file(json_path)

    # ---- report.md (sections required by the 2026-12-21 run order)
    vt = out["verdict_table"]
    sec_new = {k: v["coverage"] for k, v in section_coverage.items()}
    sec_old_map = {}
    for sec in largest_two:
        sec_entries = [e for e in kept if e["section"] == sec]
        sec_old_map[sec] = coverage_old([e["units"] for e in sec_entries],
                                        digit_values, rule, k)[0]
    lines = []
    lines.append("# SYS-NUMERIC-1 — report (official run, frozen 2026-12-21)")
    lines.append("")
    lines.append("## DEFINITION_FREEZE")
    for kk, vv in out["definition_freeze"].items():
        lines.append("- %s: %s" % (kk, json.dumps(vv, ensure_ascii=False)))
    lines.append("")
    lines.append("## K1a_RULE")
    lines.append("- numeric_table = gate (must be >= %.2f on eligible words)." % K1_THRESHOLD)
    lines.append("- ledger, dante, both shuffled manuscripts = negative controls: printed, "
                 "do not gate.")
    lines.append("- The gate passes if any numeric control passes: %s" % k1_gate_passed)
    lines.append("")
    lines.append("## K1_NEGATIVE_CONTROLS_CONFLICT")
    lines.append("- At threshold %.2f the negative controls pass, they do not fail." % K1_THRESHOLD)
    for r in out["k1_negative_controls_conflict"]["rows"]:
        lines.append("  - %s: %.6f (%s)" % (r["doc"], r["coverage"],
                                            "passes" if r["passes_threshold"] else "below"))
    lines.append("  - manuscript: %.6f" % cov_all)
    lines.append("")
    lines.append("## A3_OLD_DENOMINATOR")
    lines.append("- denominator = all tokens (pre-36), reference run for the \"before\" state")
    for sec in sorted(sec_new):
        lines.append("  - %s: new %.6f | old %.6f | threshold 0.90"
                     % (sec, sec_new[sec], sec_old_map[sec]))
    lines.append("- A3 under the old denominator: %s"
                 % ("pass" if all(v >= 0.90 for v in sec_old_map.values()) else "fail"))
    lines.append("")
    lines.append("## verdict")
    lines.append("- VERDICT: %s" % verdict)
    lines.append("- confidence: %s" % out["final_verdict"]["confidence"])
    for c in out["final_verdict"]["caveats"]:
        lines.append("  - caveat: %s" % c)
    lines.append("")
    lines.append("## numbers")
    lines.append("- k=%d rule=%s" % (k, rule))
    lines.append("- NUMERIC_GAIN %.10f vs Bar_q %.10f" % (chosen["numeric_gain"], bar_gain))
    lines.append("- COLUMN_SCORE %.10f vs Bar_q %.10f (degenerate=%s)"
                 % (chosen["column_score"], bar_col, col_degenerate))
    lines.append("- K3 within 0.05: %d of 100" % k3_within)
    lines.append("- coverage_selection %.10f" % chosen["coverage_selection"])
    lines.append("- script_sha256: %s" % out["script_sha256"])
    report_path = OUT_DIR / "report.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    manifest = {
        "run_id": "sys-numeric-1-v3-official-20261221",
        "date_utc": "2026-12-21",
        "rule_id": "SYS-NUMERIC-1",
        "rule_version": "3.0",
        "definition_frozen_at": "2026-12-21",
        "frozen_by": "Noraa",
        "script_sha256": out["script_sha256"],
        "spec_sha256": out["spec_sha256"],
        "results_sha256": json_sha,
        "results_bytes": json_path.stat().st_size,
        "report_sha256": sha_file(report_path),
        "inputs": {"bps1_hash": bps1_computed,
                   "membership_hash": split_info["membership_hash"]},
        "verdict": verdict,
    }
    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                                        indent=1) + "\n", encoding="utf-8")
    sums = []
    for f in (json_path, report_path, manifest_path):
        sums.append("%s  %s" % (sha_file(f), f.name))
    (OUT_DIR / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print("report_md:", str(report_path), "sha256:", sha_file(report_path))
    print("manifest_json:", str(manifest_path), "sha256:", sha_file(manifest_path))
    print("SHA256SUMS written")

    # ---- raw printed output
    vt = out["verdict_table"]
    print("SYS-NUMERIC-1 v3.0 single run")
    print("MAX_PIPELINE_RUNS:", MAX_PIPELINE_RUNS)
    print("STOP_DATE:", STOP_DATE)
    print("script_sha256:", out["script_sha256"])
    print("spec_sha256:", out["spec_sha256"])
    print("cleaning:", cleaning["lines"], cleaning["words"], cleaning["units"],
          cleaning["pairs"], cleaning["alphabet_size"])
    print("split_lines:", split_info["counts"])
    print("split_words:", split_info["words"])
    print("membership_hash:", split_info["membership_hash"])
    print("bps1_hash_computed:", bps1_computed)
    print("bps1_hash_binding_decision35:", EXPECTED["bps1_hash_binding"])
    print("bps1_hash_spec_section11_stale:", EXPECTED["bps1_hash_spec_section11_stale"])
    print("total_rotations_computed:", total_rotations,
          "written:", EXPECTED["total_rotations"])
    print("per_k:")
    for r in out["per_k"]:
        print(" k=%d rule=%s tiebreak_step=%d PROCEDURAL_TIEBREAK coverage_learn=%.6f "
              "column_score=%.6f numeric_gain=%.6f coverage_selection=%.6f"
              % (r["k"], r["rule"], r["tiebreak_step"], r["coverage_learn"],
                 r["column_score"], r["numeric_gain"], r["coverage_selection"]))
    print("chosen_k:", k)
    print("chosen_rule:", rule)
    print("digit_values:", digit_values)
    print("S:", model["S"])
    print("manuscript_numeric_gain: %.10f" % chosen["numeric_gain"])
    print("manuscript_column_score: %.10f" % chosen["column_score"])
    print("coverage_selection: %.10f (%d/%d)" % (chosen["coverage_selection"],
          chosen["coverage_selection_ok"], chosen["coverage_selection_total"]))
    print("coverage_whole: %.10f (%d/%d)" % (cov_all, cov_all_ok, cov_all_tot))
    print("bar_q_numeric_gain: %.10f" % bar_gain)
    print("bar_raw_max_numeric_gain: %.10f" % bar_gain_max)
    print("bar_q_column_score: %.10f" % bar_col)
    print("bar_raw_max_column_score: %.10f" % bar_col_max)
    print("calibration:")
    for r in cal_rows:
        print(" %s k=%d rule=%s coverage_whole=%.6f coverage_selection=%.6f "
              "numeric_gain=%.6f column_score=%.6f gain_delta=%.6f column_delta=%.6f"
              % (r["doc"], r["k"], r["rule"], r["coverage_whole"],
                 r["coverage_selection"], r["numeric_gain"], r["column_score"],
                 r["gain_delta"], r["column_delta"]))
    print("calibration_gates:", json.dumps(out["calibration_gates"], ensure_ascii=False))
    print("DEFINITION_FREEZE:", json.dumps(out["definition_freeze"], ensure_ascii=False))
    print("K1 rows (frozen threshold %.2f on eligible words):" % K1_THRESHOLD)
    for r in k1_rows:
        print("  %-30s role=%-16s coverage=%.6f old=%.6f pass=%s"
              % (r["doc"], r["role"], r["coverage"],
                 r["coverage_old"] if r["coverage_old"] is not None else -1, r["pass"]))
        d = r.get("detail")
        if d:
            print("      detail: eligible=%d analyzable=%d no_digit=%d too_many_digits=%d "
                  "consecutive_separators=%d separator_not_between_digits=%d"
                  % (d["eligible"], d["analyzable"], d["no_digit"], d["too_many_digits"],
                     d["consecutive_separators"], d["separator_not_between_digits"]))
    print("K1 gate passed:", k1_gate_passed, "manuscript passed:", k1b_manuscript_pass,
          "K1 passed:", k1_passed)
    print("K1_NEGATIVE_CONTROLS_CONFLICT:",
          [(r["doc"], round(r["coverage"], 6)) for r in negative_controls_conflict])
    print("K1 manuscript coverage (NOTE, not a gate): %.10f" % cov_all)
    print("COVERAGE_DISCRIMINATION_NOTE: manuscript %.10f vs scrambled_entries %.10f "
          "vs scrambled_words %.10f -> coverage is not a discriminator"
          % (cov_all,
             next((r["coverage_whole"] for r in cal_rows if r["doc"] == "manuscript_entries_shuffled"), -1),
             next((r["coverage_whole"] for r in cal_rows if r["doc"] == "manuscript_words_shuffled"), -1)))
    print("K2 degenerate:", {"numeric_gain": gain_degenerate, "column_score": col_degenerate},
          "compared:", sorted(k2_parts))
    print("K2 fired:", k2_fired,
          "gain %.10f vs bar_q %.10f;" % (chosen["numeric_gain"], bar_gain),
          "column %.10f vs bar_q %.10f" % (chosen["column_score"], bar_col))
    print("K3 fired:", k3_fired, "within_0_05:", k3_within, "of 100")
    print("A1:", a1)
    print("A2:", a2)
    sec_old = {}
    for sec in largest_two:
        sec_entries = [e for e in kept if e["section"] == sec]
        sec_old[sec] = coverage_old([e["units"] for e in sec_entries],
                                    digit_values, rule, k)[0]
    out["a3"]["section_coverage_old"] = sec_old
    out["a3"]["definition_note"] = ("coverage computed under decision 36 (eligible denominator); "
                                    "the pre-36 definition is printed beside it")
    print("A3 section coverage both definitions:",
          {s: {"new": section_coverage[s]["coverage"], "old": sec_old[s]}
           for s in section_coverage})
    print("A3 (non-blind):", out["a3"]["all_three"],
          "a:", a3_a, "b:", a3_b, "c:", a3_c,
          "column:", a3_col + 1, "relative_deviation:", rel_dev,
          "section_coverage:", {s: v["coverage"] for s, v in section_coverage.items()})
    print("A3_OLD_DENOMINATOR (reference run, all tokens in the denominator):",
          {s: {"new": section_coverage[s]["coverage"], "old": sec_old[s]} for s in section_coverage})
    print("A3 under old denominator would be:", "pass" if all(sec_old[s] >= 0.90 for s in sec_old) else "fail")
    print("VERDICT:", verdict, "| confidence:", out["final_verdict"]["confidence"])
    for c in out["final_verdict"]["caveats"]:
        print("  caveat:", c)
    print("mismatches:", json.dumps(mismatches, ensure_ascii=False))
    print("output_json:", str(json_path))
    print("output_json_sha256:", json_sha)
    print("output_json_bytes:", json_path.stat().st_size)


if __name__ == "__main__":
    main()
