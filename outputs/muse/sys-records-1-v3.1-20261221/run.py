#!/usr/bin/env python3
"""SYS-RECORDS-1 v3.1 single pipeline run.
v3.1 = v3.0 + supervisor decisions 36 + 37.
v3.1 تحل محل v3.0 في §4 و§8 و§9 حيث تتعارض
spec PDF received hash eb695e3e ≠ a43ff268، الحجم 96512 مطابق، يُعامل كأثر نقل؛ الحاكم هو نص v3.1 في الشات والـlock
تشغيلة ٢٠ ديسمبر على v3.0 طلعت INVALID بسبب فشل K1a على المعايرة، ومالهاش حكم، وما استهلكتش MAX_PIPELINE_RUNS. التشغيلة المحسوبة هي تشغيلة v3.1.
Implementation definitions (lock-v3.1.md, before run):
- No degenerate-zero: template with no closed slot prints DEGENERATE=true;
  coverage computed on length condition L*+/-1 (closed-slot violations <=1).
- TEMPLATE_COVERAGE = parseable / eligible. Eligible = entries containing
  at least one value from the document's own inventory (normalized values in
  that document's learn entries); separators (no such value) leave denominator.
  Each calibration document analysed with its own inventory, not manuscript's.
- K1a on positive control (coverage>0.8 passes; failure = INVALID).
  Index/ledger are negative controls: printed, not procedure failure.
- K1b on manuscript (same >0.8 extraction criterion; failure = track gives
  no verdict). A1/A2 numbers still printed; overall verdict withheld.
- A3 NOT_APPLICABLE with reason when manuscript has no closed slot.
- Decision 37: before K2, per metric, if EFFECTIVE-Bar_q difference is zero
  print DEGENERATE and stop judgment on that metric (equality does not fire K2).
- Controls serialization: sha_text("\n".join(flattened control words)+"\n").
- Transitional: old-definition coverage printed under قبل ٣٦ beside new.
- DELTA kept over the five v3.0 calibration datasets (unchanged clause);
  positive control run 20 times for K1a only.
"""
import collections, csv, hashlib, json, math, re, statistics
from pathlib import Path

BASE = Path(__file__).resolve().parent
HOME = Path.home()
UF = HOME / "workspace/user/files"
INP = BASE.parent / "sys-records-1-v3-20261221" / "inputs"  # repo inputs, unchanged files
MAX_PIPELINE_RUNS = 1
BINDING_LINE = "spec PDF received hash eb695e3e ≠ a43ff268، الحجم 96512 مطابق، يُعامل كأثر نقل؛ الحاكم هو نص v3.1 في الشات والـlock"
REPLACEMENT_LINE = "v3.1 تحل محل v3.0 في §4 و§8 و§9 حيث تتعارض"
RUN_LOG = BASE / "run.log"
REPORT = BASE / "report.md"
if (BASE / "output.json").exists():
    raise SystemExit("MAX_PIPELINE_RUNS=1: output.json already exists, refusing second run")
OUT = BASE / "output.json"
RAW = BASE / "raw-output.md"
DELTA_SMOOTH = 0.1
COMPOUNDS = ("cth", "ckh", "cph", "cfh", "ch", "sh")

def sha(b): return hashlib.sha256(b).hexdigest()
def sha_text(t): return sha(t.encode("utf-8"))
def sha_file(p): return sha(Path(p).read_bytes())

MISMATCH = []
def check(name, got, expected):
    if got != expected:
        MISMATCH.append({"item": name, "got": got, "expected": expected})
    return got == expected

# ---- input hash verification (record MISMATCH, continue) ----
EXPECTED_INPUTS = {
    "ZL3b-n.txt": (INP/"ZL3b-n.txt", 411671, "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "dante_clean_v1.txt": (INP/"dante_clean_v1.txt", 504406, "45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8"),
    "bps1-schema-v5.json": (INP/"bps1-schema-v5.json", 8020, "33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076"),
    "voynich-italian-periodic-future-pipeline-20261217.py": (INP/"voynich-italian-periodic-future-pipeline-20261217.py", 37198, "7bb09a0a8f967b599acabe5d96314064e26c6e003ee19c4f2b4b9482c90fd8fc"),
    "spec-sys-records-v3-20261220.pdf": (UF/"spec-sys-records-v3-20261220.pdf", 96512, "a43ff268ffb098d5cd31d910e34c68703c689e85a1d9503a1a09a935d73c71c2"),
    "index-fixture.csv": (UF/"index-fixture.csv", 463, "84f8ac440bfe9cac18f8924af12a44f8ecae284edd5c3c617140c1e5ea9f1719"),
    "ledger-fixture.csv": (UF/"ledger-fixture.csv", 2097, "f71392c91a0c2407d4e4b187ea9ebb2c004c0aa9fba7b78aae915663923c821c"),
    "manuscript-entries-shuffled.txt": (UF/"manuscript-entries-shuffled.txt", 196338, "db1a9516b9deb33adc362bbd4f6eb35e7e2fbe5c62f58fe8f9fa88b300cec941"),
    "manuscript-words-shuffled.txt": (UF/"manuscript-words-shuffled.txt", 196338, "6eb208d94be2cf13a2175dbb1cd1bab9e9333d219c6dd80835b0de8802457549"),
    "reference-counts.json": (UF/"reference-counts.json", 465, "89bd8be75c9dd0c6baec2f643de85da8639c92ef8a7ed5887714df8ecf73693f"),
    "bps1-package.json": (UF/"bps1-package.json", 2129, "abdd01baa1c58ff502deb427cb9920b320bdd20930adb0068a3759ce3dc96b7c"),
    "calibration-manifest.json": (UF/"calibration-manifest.json", 1211, "7121c73ea6bcbb32c21bf572c2ed867fdf36e05ce3eb4224ae0fd569553c14ce"),
    "controls-manifest.json": (UF/"controls-manifest.json", 12493, "8e2d5cd8b18d22d41a0dce230ddfceb2b02fa10c98b2ab387ac94dc422a0a858"),
    "v22-section6.md": (UF/"v22-section6.md", 2130, "666ebea4096a53c9a79ee93ddfa14b075f618eaa5a5dcad88e544888161c378a"),
    "positive-control-record-20261221.csv": (BASE/"positive-control-record-20261221.csv", 13359, "3441f0c1b1d6ab8f58fd7c1b9a31c4ae64167553d1b1088466a4715ff4e8992c"),
    "MANIFEST.json": (BASE/"MANIFEST.json", 2547, "fd3e43bdc20e4636fb1e1f22e6cf0afd1a7875ecbe5b147cccf2986452498cb6"),
    "make_positive_control.py": (UF/"make_positive_control.py", 2241, "32bcd3d5aa5b33cdbb1d494c7623c459116396302e9e227b91d738ce50432e95"),
    "positive-control-manifest.json": (UF/"positive-control-manifest.json", 924, "205e6b3fc6d5d069e93b141e36bc59ef9330c55ed46714b12586c28360bbc95d"),
    "lock-v3.1.md": (BASE/"lock-v3.1.md", 5169, "189db603f14dd5c4c55d92b1cd838db58787ea416724ea43ad9cede959d9ff62"),
}
input_hashes = {}
for name, (path, exp_bytes, exp_hash) in EXPECTED_INPUTS.items():
    data = Path(path).read_bytes()
    h = sha(data)
    input_hashes[name] = {"bytes": len(data), "sha256": h}
    check(f"input {name} bytes", len(data), exp_bytes)
    check(f"input {name} sha256", h, exp_hash)

# BPS-1 fingerprint (spec section 11)
bps_pkg = json.loads((UF/"bps1-package.json").read_text(encoding="utf-8"))
schema_hash = sha_file(INP/"bps1-schema-v5.json")
print("BPS-1 SCHEMA HASH:", schema_hash)
bps1_hash = sha_text(schema_hash + "\n" + bps_pkg["cleaning_function_text"] + "\n" + bps_pkg["rules_json"])
check("BPS-1 HASH", bps1_hash, "e109803e67aa5f7e1e74d0a0216054dbb49e32cc2ef7d0854ee3434189e4de6a")
check("cleaning_function_sha256", sha_text(bps_pkg["cleaning_function_text"]), bps_pkg["cleaning_function_sha256"])
check("rules_json_sha256", sha_text(bps_pkg["rules_json"]), bps_pkg["rules_json_sha256"])

# cleaning functions exactly as in bps1-package cleaning_function_text, LIG = compounds
LIG = list(COMPOUNDS)
exec(bps_pkg["cleaning_function_text"], globals())

# ---- manuscript rows: v22 literal input ----
page_section = {}
rows = []  # (locus, section, kind, words[list[str]], word_units)
for line in (INP/"ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"<([^,>]+)>\s*<!\s*(.*?)>", line)
    if m and "$I=" in m.group(2):
        page_section[m.group(1)] = re.search(r"\$I=(\S+)", m.group(2)).group(1)
        continue
    m = re.match(r"<([^,>]+),([^>]+)>\s*(.*)", line)
    if m:
        locus, typ, raw = m.groups()
        if typ in ("@P0", "+P0"):
            words = clean_words(raw)
            if len(words) >= 4:
                page = locus.split(".")[0]
                rows.append((locus, page_section.get(page, "?"), typ, words,
                             [su(w) for w in words]))
unit_counts = collections.Counter(u for r in rows for w in r[4] for u in w)
totals = {"lines": len(rows), "words": sum(len(r[3]) for r in rows),
          "units": sum(unit_counts.values()),
          "pairs": sum(len(w)-1 for r in rows for w in r[4]),
          "alphabet": len(unit_counts)}
ref = json.loads((UF/"reference-counts.json").read_text(encoding="utf-8"))
for k in ("lines", "words", "units", "pairs", "alphabet"):
    check(f"reference-counts {k}", totals[k], ref["expected"][k])
check("inventory", sorted(unit_counts), sorted(ref["inventory"]))

# ---- split_rows copied literally from pipeline file line 97 (tuple rows) ----
def reserved_count(n):
    return (3 * n + 10) // 20
def learn_count(r):
    return (7 * r + 5) // 10
def membership_hash(loci):
    return sha_text("\n".join(sorted(loci)) + "\n")
def split_rows(kept, small_section_words=200):
    by_section = {}
    for r in kept:
        by_section.setdefault(r[1], []).append(r)
    parts = {"learn": [], "selection": [], "heldout": []}
    for section in sorted(by_section):
        rows = sorted(by_section[section],
                      key=lambda r: (sha_text(r[0] + "42"), r[0]))
        words = sum(len(r[3]) for r in rows)
        n_res = 0 if words < small_section_words else reserved_count(len(rows))
        # قاعدة القسم الصغير على الكلمات؛ الصناعي بيصغّر العتبة بنفس الصيغة.
        held, rest = rows[:n_res], rows[n_res:]
        n_learn = learn_count(len(rest))
        parts["heldout"] += held
        parts["learn"] += rest[:n_learn]
        parts["selection"] += rest[n_learn:]
    hashes = {k: membership_hash([r[0] for r in v]) for k, v in parts.items()}
    return parts, hashes

parts, split_hashes = split_rows(rows)
split_counts = {k: {"lines": len(v), "words": sum(len(r[3]) for r in v)} for k, v in parts.items()}
check("split learn lines", split_counts["learn"]["lines"], 2200)
check("split learn words", split_counts["learn"]["words"], 19341)
check("split selection lines", split_counts["selection"]["lines"], 943)
check("split selection words", split_counts["selection"]["words"], 8273)
check("split heldout lines", split_counts["heldout"]["lines"], 547)
check("split heldout words", split_counts["heldout"]["words"], 4782)
check("membership hash learn", split_hashes["learn"], "417c7dbaff748da0cb51cac85bb6c346771dbb14cc01b2f807fb7dccd583f416")
check("membership hash selection", split_hashes["selection"], "a703a8a0e898066c4229e9391af1201418f30cde11f8715d9357c78351bc1fab")
check("membership hash heldout", split_hashes["heldout"], "0ac0864a7dce50ed603ce197b3ec00aa256f8e698fea2249c6f3ac865a3eaba5")

# paragraph unit: consecutive lines on same page joined (second unit, printed)
def paragraph_entries(all_rows):
    out, cur, cur_page = [], [], None
    for r in all_rows:
        page = r[0].split(".")[0]
        if page != cur_page:
            if cur: out.append(cur)
            cur, cur_page = [], page
        cur.extend(r[3])
    if cur: out.append(cur)
    return out

# ---- template machinery (spec section 4) ----
def norm(v): return v.lower()
def extract_template(learn_entries):
    lens = collections.Counter(len(e) for e in learn_entries)
    maxfreq = max(lens.values())
    L = min(l for l, c in lens.items() if c == maxfreq)  # tie -> shorter
    same = [e for e in learn_entries if len(e) == L]
    slots = []
    for p in range(L):
        vals = collections.Counter(norm(e[p]) for e in same)
        total = sum(vals.values())
        ordered = sorted(vals.items(), key=lambda kv: (-kv[1], kv[0]))
        inv, acc = [], 0
        for v, c in ordered:
            inv.append(v); acc += c
            if acc >= 0.8 * total: break
        ent = -sum((c/total) * math.log2(c/total) for c in vals.values())
        slots.append({"slot": p+1, "n": total, "distinct": len(vals),
                      "inventory80": inv, "inventory80_size": len(inv),
                      "inventory80_share": acc/total,
                      "type": "closed" if len(inv) <= 30 else "open",
                      "entropy_bits": ent,
                      "top_value": ordered[0][0], "top_count": ordered[0][1]})
    degenerate = not any(s["type"] == "closed" for s in slots)
    return {"L_star": L, "length_counts_top": sorted(lens.items(), key=lambda kv: (-kv[1], kv[0]))[:10],
            "n_learn_L": len(same), "slots": slots, "degenerate": degenerate}

def document_inventory(learn_entries):
    return set(norm(v) for e in learn_entries for v in e)

def coverage(template, entries, inventory):
    # v3.1: no degenerate-zero; DEGENERATE printed, coverage on length
    # condition (plus <=1 closed-slot violation). Denominator = eligible.
    eligible = [e for e in entries if any(norm(v) in inventory for v in e)]
    L = template["L_star"]; covered = 0
    for e in eligible:
        if abs(len(e) - L) > 1: continue
        violations = 0
        for s in template["slots"]:
            p = s["slot"] - 1
            if s["type"] == "closed" and p < len(e) and norm(e[p]) not in s["inventory80"]:
                violations += 1
        if violations <= 1: covered += 1
    return (covered / len(eligible) if eligible else 0.0), covered, len(eligible)

def coverage_before36(template, entries):
    # transitional old definition: degenerate -> 0, denominator = all entries
    if template["degenerate"] or not entries:
        return 0.0, 0
    L = template["L_star"]; covered = 0
    for e in entries:
        if abs(len(e) - L) > 1: continue
        violations = 0
        for s in template["slots"]:
            p = s["slot"] - 1
            if s["type"] == "closed" and p < len(e) and norm(e[p]) not in s["inventory80"]:
                violations += 1
        if violations <= 1: covered += 1
    return covered / len(entries), covered

def prediction_gain(template, learn_entries, eval_entries):
    L = template["L_star"]
    same = [e for e in learn_entries if len(e) == L]
    vocab = set(norm(v) for e in learn_entries for v in e); V = len(vocab) + 1
    slot_counts = [collections.Counter(norm(e[p]) for e in same) for p in range(L)]
    slot_totals = [sum(c.values()) for c in slot_counts]
    trans = collections.defaultdict(collections.Counter)
    for e in learn_entries:
        for p in range(1, len(e)):
            trans[norm(e[p-1])][norm(e[p])] += 1
    def logp_slot(p, v):
        return math.log2((slot_counts[p].get(v, 0) + DELTA_SMOOTH) /
                         (slot_totals[p] + DELTA_SMOOTH * V))
    def logp_trans(prev, v):
        c = trans.get(prev, {})
        tot = sum(c.values()) if c else 0
        return math.log2(((c.get(v, 0) if c else 0) + DELTA_SMOOTH) /
                         (tot + DELTA_SMOOTH * V))
    gains, skipped = [], 0
    for e in eval_entries:
        g, used = 0.0, 0
        for p in range(min(len(e), L)):
            v = norm(e[p])
            if p == 0:
                continue  # no previous slot value; first-order undefined
            g += logp_slot(p, v) - logp_trans(norm(e[p-1]), v); used += 1
        if used: gains.append(g)
        else: skipped += 1
    return (sum(gains)/len(gains) if gains else 0.0), len(gains), skipped

def evaluate(learn_entries, selection_entries):
    t = extract_template(learn_entries)
    inventory = document_inventory(learn_entries)  # document's own inventory
    cov, cov_n, cov_den = coverage(t, selection_entries, inventory)
    cov_old, cov_old_n = coverage_before36(t, selection_entries)
    gain, gain_n, skipped = prediction_gain(t, learn_entries, selection_entries)
    return {"template": t, "DEGENERATE": t["degenerate"],
            "coverage": cov, "coverage_n": cov_n, "coverage_den": cov_den,
            "coverage_total_entries": len(selection_entries),
            "coverage_before36": cov_old, "coverage_before36_n": cov_old_n,
            "inventory_size": len(inventory),
            "prediction_gain": gain, "gain_n": gain_n, "gain_skipped": skipped}

def split_entries(entries):
    order = sorted(range(len(entries)), key=lambda i: (sha_text(str(i) + "42"), i))
    held = order[:reserved_count(len(entries))]
    rest = order[len(held):]
    learn = rest[:learn_count(len(rest))]
    return ([entries[i] for i in learn], [entries[i] for i in rest[len(learn):]],
            [entries[i] for i in held])

seeds = {j: int.from_bytes(hashlib.sha256(f"42|ascent|{j}".encode()).digest()[:8], "big")
         for j in range(1, 21)}

# manuscript line unit (primary) + paragraph unit (second, printed)
ms_learn = [r[3] for r in parts["learn"]]
ms_sel = [r[3] for r in parts["selection"]]
ms_held = [r[3] for r in parts["heldout"]]
ms = evaluate(ms_learn, ms_sel)
ms_reserved_cov, ms_reserved_n, ms_reserved_den = coverage(ms["template"], ms_held, document_inventory(ms_learn))
para_all = paragraph_entries(rows)
para_learn, para_sel, para_held = split_entries(para_all)
para = evaluate(para_learn, para_sel)
# per-section templates (note in spec section 9)
section_templates = {}
for sec in sorted(set(r[1] for r in rows)):
    sec_learn = [r[3] for r in parts["learn"] if r[1] == sec]
    if sec_learn:
        t = extract_template(sec_learn)
        section_templates[sec] = {"L_star": t["L_star"], "degenerate": t["degenerate"],
                                  "closed_slots": [s["slot"] for s in t["slots"] if s["type"] == "closed"]}

# ---- 95 scrambled bar controls, c=6..100 (v22 section 6 / controls manifest) ----
controls_manifest = json.loads((UF/"controls-manifest.json").read_text(encoding="utf-8"))
manifest_by_c = {c["c"]: c for c in controls_manifest["controls"]}
def scramble_word_units(word_units, c, i):
    w = list(word_units); rotated = 0
    for k in range(len(w)-1, 0, -1):
        h = hashlib.sha256(f"42|control|{c}|word|{i}|{k}".encode()).digest()
        j = int.from_bytes(h[:8], "big") % (k+1)
        w[k], w[j] = w[j], w[k]
    if w == list(word_units) and len(w) > 1 and len(set(w)) > 1:
        w = w[1:] + w[:1]; rotated = 1
    return w, rotated

locus_part = {}
for part_name, part_rows in parts.items():
    for r in part_rows: locus_part[r[0]] = part_name
bar = []
total_rotations_95 = 0
for c in range(6, 101):
    ctrl = {"learn": [], "selection": [], "heldout": []}
    all_lines, rotations, i = [], 0, 0
    for locus, section, kind, words, word_units in rows:
        new_words = []
        for wu in word_units:
            nw, rot = scramble_word_units(wu, c, i)
            new_words.append("".join(nw)); rotations += rot; i += 1
        all_lines.append(new_words)
        ctrl[locus_part[locus]].append(new_words)
    total_rotations_95 += rotations
    flat_words = [w for l in all_lines for w in l]
    h = sha_text("\n".join(flat_words) + "\n")  # v3.1: one word per line, LF
    if c in manifest_by_c:
        check(f"control {c} sha256 (word-per-line serialization)", h, manifest_by_c[c]["sha256"])
        check(f"control {c} words", sum(len(l) for l in all_lines), manifest_by_c[c]["words"])
    ev = evaluate(ctrl["learn"], ctrl["selection"])
    bar.append({"c": c, "sha256_word_per_line": h, "rotations": rotations,
                "coverage": ev["coverage"], "coverage_before36": ev["coverage_before36"],
                "prediction_gain": ev["prediction_gain"],
                "L_star": ev["template"]["L_star"], "DEGENERATE": ev["DEGENERATE"]})
def bar_q(vals): return sorted(vals, reverse=True)[4]  # fifth highest
bar_q_cov = bar_q([b["coverage"] for b in bar])
bar_q_gain = bar_q([b["prediction_gain"] for b in bar])

# ---- 5 calibration datasets, each run 20 times (seeds j=1..20) ----
def csv_entries(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [[norm(v) for v in row] for row in csv.reader(f)][1:]
def text_entries(path):
    return [l.split() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.split()]
calib_sources = {
    "positive_control": csv_entries(BASE/"positive-control-record-20261221.csv"),
    "index_fixture": csv_entries(UF/"index-fixture.csv"),
    "ledger_fixture": csv_entries(UF/"ledger-fixture.csv"),
    "dante": [l.split() for l in (INP/"dante_clean_v1.txt").read_text(encoding="utf-8").splitlines() if len(l.split()) >= 4],
    "manuscript_entries_shuffled": text_entries(UF/"manuscript-entries-shuffled.txt"),
    "manuscript_words_shuffled": text_entries(UF/"manuscript-words-shuffled.txt"),
}
calibration = {}
for name, entries in calib_sources.items():
    learn, sel, held = split_entries(entries)
    runs = []
    for j in range(1, 21):
        ev = evaluate(learn, sel)
        runs.append({"j": j, "seed": seeds[j], "coverage": ev["coverage"],
                     "coverage_before36": ev["coverage_before36"],
                     "DEGENERATE": ev["DEGENERATE"],
                     "prediction_gain": ev["prediction_gain"], "L_star": ev["template"]["L_star"]})
    calibration[name] = {"role": ("positive_control_K1a" if name == "positive_control"
                                  else "negative_control" if name in ("index_fixture", "ledger_fixture")
                                  else "calibration"),
                         "n_entries": len(entries),
                         "split": {"learn": len(learn), "selection": len(sel), "heldout": len(held)},
                         "runs": runs,
                         "coverage_max": max(r["coverage"] for r in runs),
                         "gain_max": max(r["prediction_gain"] for r in runs)}
DELTA_DATASETS = ["index_fixture", "ledger_fixture", "dante",
                  "manuscript_entries_shuffled", "manuscript_words_shuffled"]
def delta_for(metric):
    ds = []
    for name in DELTA_DATASETS:
        cal = calibration[name]
        vals = [r[metric] for r in cal["runs"]]
        ds.append(max(vals) - statistics.median(vals))
    delta = sum(ds)/len(ds)
    return {"per_calibration": ds, "DELTA": delta, "range": max(ds)-min(ds),
            "invalid": delta > 0.3 or (max(ds)-min(ds)) > delta/2}
delta_cov = delta_for("coverage")
delta_gain = delta_for("prediction_gain")
effective_cov = ms["coverage"] - delta_cov["DELTA"]
effective_gain = ms["prediction_gain"] - delta_gain["DELTA"]

# ---- K / A verdicts (v3.1) ----
K1a_fired = not (calibration["positive_control"]["coverage_max"] > 0.8)
K1b_fired = not (ms["coverage"] > 0.8)
# decision 37 degeneracy check before K2, per metric
deg37 = {"coverage": {"effective": effective_cov, "bar_q": bar_q_cov,
                      "difference": effective_cov - bar_q_cov,
                      "DEGENERATE": (effective_cov - bar_q_cov) == 0},
         "gain": {"effective": effective_gain, "bar_q": bar_q_gain,
                  "difference": effective_gain - bar_q_gain,
                  "DEGENERATE": (effective_gain - bar_q_gain) == 0}}
k2_judged = [m for m in deg37.values() if not m["DEGENERATE"]]
K2_fired = any(m["difference"] < 0 for m in k2_judged) if k2_judged else False
K2_degenerate = not k2_judged
k3_ctrl = calibration["manuscript_entries_shuffled"]
K3_fired = (abs(k3_ctrl["coverage_max"] - ms["coverage"]) <= 0.05 or
            abs(k3_ctrl["gain_max"] - ms["prediction_gain"]) <= 0.05)
A1 = "DEGENERATE" if K2_degenerate else ("فشل" if K2_fired else "نجح")
A2 = "فشل" if K3_fired else "نجح"
closed_fields = [s for s in ms["template"]["slots"]
                 if s["type"] == "closed" and s["inventory80_size"] <= 30
                 and s["inventory80_share"] >= 0.8]
if not closed_fields:
    A3 = "NOT_APPLICABLE"
    A3_reason = "manuscript template has no closed slot (DEGENERATE=true); A3 not counted (decision 28)"
else:
    A3 = "نجح" if ms_reserved_cov >= 0.6 else "فشل"
    A3_reason = "closed slot present; reserved coverage vs 60%"
invalid = delta_cov["invalid"] or delta_gain["invalid"] or K1a_fired
overall = ("INVALID" if invalid else
           "NO_VERDICT_K1b" if K1b_fired else
           "DEGENERATE_K2" if K2_degenerate else "VERDICT")

output = {
    "rule": "SYS-RECORDS-1", "version": "3.1", "max_pipeline_runs": MAX_PIPELINE_RUNS,
    "binding_line": BINDING_LINE, "replacement_line": REPLACEMENT_LINE,
    "previous_run_note": "تشغيلة ٢٠ ديسمبر على v3.0 طلعت INVALID بسبب فشل K1a على المعايرة، ومالهاش حكم، وما استهلكتش MAX_PIPELINE_RUNS. التشغيلة المحسوبة هي تشغيلة v3.1.",
    "script_sha256_before_run": sha_file(Path(__file__)),
    "input_hashes": input_hashes,
    "bps1_schema_hash": schema_hash, "bps1_hash": bps1_hash,
    "unit_list": sorted(unit_counts), "unit_counts": dict(sorted(unit_counts.items())),
    "totals": totals, "split_counts": split_counts, "membership_hashes": split_hashes,
    "seeds": {str(j): seeds[j] for j in seeds},
    "manuscript_line_unit": ms,
    "manuscript_reserved_coverage": ms_reserved_cov,
    "manuscript_reserved_coverage_n": ms_reserved_n,
    "manuscript_reserved_den": ms_reserved_den, "manuscript_reserved_total": len(ms_held),
    "manuscript_reserved_examples_20": ms_held[:20],
    "manuscript_paragraph_unit": {"n_entries": len(para_all), **para},
    "section_templates": section_templates,
    "bar_controls": bar, "bar_q_coverage": bar_q_cov, "bar_q_gain": bar_q_gain,
    "total_rotations_95": total_rotations_95,
    "controls_manifest_total_rotations": controls_manifest["total_rotations"],
    "calibration": calibration,
    "delta_coverage": delta_cov, "delta_gain": delta_gain,
    "effective_coverage": effective_cov, "effective_gain": effective_gain,
    "K1a": {"fired": K1a_fired, "criterion": "positive_control coverage_max > 0.8",
            "positive_control_coverage": calibration["positive_control"]["coverage_max"],
            "failure_meaning": "INVALID"},
    "K1b": {"fired": K1b_fired, "criterion": "manuscript coverage > 0.8",
            "manuscript_coverage": ms["coverage"],
            "failure_meaning": "track gives no verdict"},
    "negative_controls": {"index_coverage": calibration["index_fixture"]["coverage_max"],
                          "ledger_coverage": calibration["ledger_fixture"]["coverage_max"],
                          "counted_as_procedure_failure": False},
    "decision37_degeneracy_before_K2": deg37,
    "K2": {"fired": K2_fired, "DEGENERATE": K2_degenerate,
           "effective_coverage": effective_cov, "bar_q_coverage": bar_q_cov,
           "effective_gain": effective_gain, "bar_q_gain": bar_q_gain},
    "K3": {"fired": K3_fired, "control": "manuscript_entries_shuffled",
           "control_coverage": k3_ctrl["coverage_max"], "manuscript_coverage": ms["coverage"],
           "control_gain": k3_ctrl["gain_max"], "manuscript_gain": ms["prediction_gain"]},
    "A1": A1, "A2": A2, "A3": A3, "A3_reason": A3_reason,
    "A3_closed_fields": [s["slot"] for s in closed_fields],
    "INVALID_delta": delta_cov["invalid"] or delta_gain["invalid"],
    "INVALID": invalid, "overall": overall,
    "transitional_before36": {
        "manuscript_coverage_new": ms["coverage"],
        "manuscript_coverage_before36": ms["coverage_before36"],
        "paragraph_coverage_new": para["coverage"],
        "paragraph_coverage_before36": para["coverage_before36"],
        "bar_q_coverage_new": bar_q_cov,
        "bar_q_coverage_before36": bar_q([b["coverage_before36"] for b in bar]),
        "calibration_coverage_max_new": {n: c["coverage_max"] for n, c in calibration.items()},
        "calibration_coverage_max_before36": {n: max(r["coverage_before36"] for r in c["runs"]) for n, c in calibration.items()},
    },
    "mismatch": MISMATCH,
}
OUT.write_text(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
lines = [BINDING_LINE, "# SYS-RECORDS-1 v3.1 raw output", REPLACEMENT_LINE, "",
         f"script_sha256_before_run {output['script_sha256_before_run']}",
         f"BPS-1 SCHEMA HASH {schema_hash}", f"BPS-1 HASH {bps1_hash}",
         f"totals {totals}", f"split {split_counts}", f"membership {split_hashes}",
         f"unit_list {sorted(unit_counts)}",
         f"manuscript L* {ms['template']['L_star']} coverage {ms['coverage']!r} gain {ms['prediction_gain']!r}",
         f"reserved coverage {ms_reserved_cov!r} ({ms_reserved_n}/{ms_reserved_den} eligible of {len(ms_held)}) non-blind secondary",
         f"manuscript DEGENERATE {ms['DEGENERATE']} coverage_den eligible {ms['coverage_den']} of {ms['coverage_total_entries']}",
         f"paragraph L* {para['template']['L_star']} coverage {para['coverage']!r} gain {para['prediction_gain']!r}",
         f"Bar_q coverage {bar_q_cov!r} gain {bar_q_gain!r}",
         f"DELTA coverage {delta_cov} gain {delta_gain}",
         f"EFFECTIVE coverage {effective_cov!r} gain {effective_gain!r}",
         f"K1a {output['K1a']}", f"K1b {output['K1b']}",
         f"negative_controls {output['negative_controls']}",
         f"decision37 {deg37}", f"K2 {output['K2']}", f"K3 {output['K3']}",
         f"A1 {A1} A2 {A2} A3 {A3} ({A3_reason}) INVALID {invalid} overall {overall}", "",
         "## قبل ٣٦ (transitional, both definitions)",
         f"{output['transitional_before36']}", "",
         "## slot table (manuscript, learn)"]
for s in ms["template"]["slots"]:
    lines.append(f"slot {s['slot']} type {s['type']} distinct {s['distinct']} "
                 f"inv80 {s['inventory80_size']} share {s['inventory80_share']!r} "
                 f"entropy {s['entropy_bits']!r} top {s['top_value']} {s['top_count']}")
lines += ["", "## bar controls c coverage gain L* rotations sha256"]
for b in bar:
    lines.append(f"{b['c']} {b['coverage']!r} {b['prediction_gain']!r} {b['L_star']} {b['rotations']} {b['sha256_word_per_line']}")
lines += ["", "## calibration"]
for name, cal in calibration.items():
    lines.append(f"{name} n {cal['n_entries']} split {cal['split']} cov_max {cal['coverage_max']!r} gain_max {cal['gain_max']!r}")
lines += ["", "## mismatch"]
for m in MISMATCH:
    lines.append(f"MISMATCH {m['item']} got {m['got']} expected {m['expected']}")
RAW.write_text("\n".join(lines) + "\n", encoding="utf-8")
REPORT.write_text("\n".join([BINDING_LINE, "# SYS-RECORDS-1 v3.1 report", REPLACEMENT_LINE, "",
    f"overall {overall} A1 {A1} A2 {A2} A3 {A3} ({A3_reason})",
    f"K1a fired {K1a_fired} positive {calibration['positive_control']['coverage_max']!r}",
    f"K1b fired {K1b_fired} manuscript coverage {ms['coverage']!r} DEGENERATE {ms['DEGENERATE']}",
    f"decision37 {deg37}", f"K2 fired {K2_fired} DEGENERATE {K2_degenerate}",
    f"K3 fired {K3_fired}", f"mismatch_count {len(MISMATCH)}"]) + "\n", encoding="utf-8")
RUN_LOG.write_text("\n".join([BINDING_LINE, "SYS-RECORDS-1 v3.1 run log", REPLACEMENT_LINE,
    f"script_sha256_before_run {output['script_sha256_before_run']}",
    f"BPS-1 SCHEMA HASH {schema_hash}", f"overall {overall}",
    f"A1 {A1} A2 {A2} A3 {A3} K1a {K1a_fired} K1b {K1b_fired} K2 {K2_fired} K3 {K3_fired}",
    f"mismatch_count {len(MISMATCH)}", "completed"]) + "\n", encoding="utf-8")
print(json.dumps({"version": "3.1", "overall": overall, "A1": A1, "A2": A2, "A3": A3,
                  "K1a": K1a_fired, "K1b": K1b_fired, "K2": K2_fired, "K3": K3_fired,
                  "ms_coverage": ms["coverage"], "ms_gain": ms["prediction_gain"],
                  "bar_q_cov": bar_q_cov, "bar_q_gain": bar_q_gain,
                  "mismatch_count": len(MISMATCH)}, ensure_ascii=False))
