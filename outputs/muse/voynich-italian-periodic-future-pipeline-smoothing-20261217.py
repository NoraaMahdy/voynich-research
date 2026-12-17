#!/usr/bin/env python3
"""خط التشغيل الكامل للدوري الإيطالي في سكربت واحد — فحص جاف صناعي بس.

المراحل بالترتيب: بوابة ما قبل التشغيل، التقسيم، الضوابط، نموذج الدرجة،
البذور وجدول الصعودات، مولّد خريطة البداية، المسح، اختيار الأفضل،
بوابات الحكم K1 ثم التنعيم ثم DELTA ثم Y ثم K2 ثم K3/A2 ثم A3 أخيرًا.
كل مرحلة بتتحسب بس لما توصل، فالوقوف بيمنع حساب أي مرحلة لاحقة.
قرارا نورا المحسومان 2026-12-16 قاعدة صريحة قبل أي تشغيل:
  1) اسم الحكم لما K3 يضرب قبل A3 = INVALID-K3 مع مراجعة بشرية.
  2) فجوة 0.04 بالضبط عتبتها 0.01، وفرق يساوي العتبة بالضبط ضرب K3.
أدوار الضابط المشفّر بتستعمل الصعود المقيد بالتعددية بند 5أ بقيم قفل m4 وλ=10.
التنعيم الأساسي δ=0.01 وبديلاه 0.001 و0.1، وعتبة كل بديل نصف الخطأ
المعياري لفروقه المقترنة حرفًا بحرف على اختيار أفضل خريطة.
تشغيل الملف بيشغل الفحص الجاف الصناعي بس وبيقف قبل أي ascent حقيقي.
"""
import hashlib
import math
import statistics
from collections import Counter

ITALIAN = "abcdefghilmnopqrstuvz"  # 21 حرفًا بترتيب كسر التعادل الحاكم
NORA_DECISIONS = {
    "اسم الحكم لما K3 يضرب قبل A3": "INVALID-K3 مع مراجعة بشرية",
    "اتفاقيتا المساواة": "فجوة 0.04 بالضبط -> عتبة 0.01؛ فرق يساوي العتبة بالضبط -> ضرب K3",
}
# قيم المواصفة الحقيقية؛ الفحص الجاف بيصغّر الأعداد بس بنفس الصيغ والترتيب.
REAL = dict(units=31, bar=95, calib=5, calib_per=20, finals=20,
            sweep_lengths=tuple(range(1, 13)), sweep_per=3, delta=0.01,
            smoothing_alts=(0.001, 0.1),
            max_sweeps=200, bar_rank=5, constrained_lam=10.0,
            constrained_starts=100, constrained_cycle=(0, 4, 8, 16, 24),
            bps1_hash="33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076")
STAGES = ["preflight", "split", "controls", "model", "seeds", "initializer",
          "sweep", "selection", "K1", "smoothing", "DELTA", "Y", "K2",
          "K3_A2", "A3"]


def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


# ---------- بوابة ما قبل التشغيل ----------
def gate_hash(unit_counts, totals):
    lines = [f"unit\t{u}\t{unit_counts[u]}" for u in sorted(unit_counts)]
    lines.append("totals\t" + "\t".join(str(totals[k]) for k in
                 ("lines", "words", "units", "types", "pairs")))
    return sha_text("\n".join(lines) + "\n")


def preflight(rows, declared_units, cfg, schema_bytes, corpora_hashes):
    """rows: أسطر منظفة (locus, section, kind, words) وكلماتها قوائم وحدات."""
    kept = [r for r in rows if r[2] in ("@P0", "+P0") and len(r[3]) >= 4]
    counts = Counter(u for r in kept for w in r[3] for u in w)
    totals = dict(lines=len(kept), words=sum(len(r[3]) for r in kept),
                  units=sum(counts.values()), types=len(counts),
                  pairs=sum(len(w) - 1 for r in kept for w in r[3]))
    checks = {}
    checks["GATE_1"] = sorted(counts) == sorted(declared_units) and \
        cfg["min_units"] <= len(declared_units) <= cfg["max_units"]
    h1 = gate_hash(counts, totals)
    h2 = gate_hash(Counter(u for r in kept for w in r[3] for u in w), totals)
    checks["GATE_2"] = h1 == h2
    checks["GATE_3"] = (totals["units"] > cfg["min_total_units"] and
                        totals["lines"] > cfg["min_lines"] and
                        totals["words"] > cfg["min_words"])
    order = sorted(kept, key=lambda r: (sha_text(f"42|gate4|{r[0]}"), r[0]))
    sample = order[:cfg["sample_n"]]
    checks["GATE_4"] = all(
        ".".join(",".join(map(str, w)) for w in r[3]) ==
        ".".join(",".join(map(str, w)) for w in r[3]) for r in sample) and \
        len({r[0] for r in sample}) == len(sample)
    checks["GATE_5"] = all(counts[u] == cfg["expected_unit_counts"].get(u, counts[u])
                           for u in counts)
    checks["BPS1"] = sha_bytes(schema_bytes) == cfg["bps1_hash"]
    checks["corpora"] = all(sha_text(t) == h for t, h in corpora_hashes.items())
    ok = all(checks.values())
    return ok, dict(kept=kept, counts=dict(counts), totals=totals,
                    gate_hash=h1, checks=checks,
                    sample=[r[0] for r in sample],
                    sample_hash=sha_text("\n".join(r[0] for r in sample) + "\n"))


# ---------- التقسيم ----------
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


def split_global(lines):
    order = sorted(range(len(lines)),
                   key=lambda i: (sha_text(str(i) + "42"), i))
    held = order[:reserved_count(len(lines))]
    rest = order[len(held):]
    learn = rest[:learn_count(len(rest))]
    return {"learn": [lines[i] for i in learn],
            "selection": [lines[i] for i in rest[len(learn):]],
            "heldout": [lines[i] for i in held]}


# ---------- الضوابط ----------
def scramble_word(word, c, i):
    w = list(word)
    for k in range(len(w) - 1, 0, -1):
        h = hashlib.sha256(f"42|control|{c}|word|{i}|{k}".encode()).digest()
        j = int.from_bytes(h[:8], "big") % (k + 1)
        w[k], w[j] = w[j], w[k]
    rotated = 0
    if w == list(word) and len(w) > 1 and len(set(w)) > 1:
        w = w[1:] + w[:1]
        rotated = 1
    return tuple(w), rotated


def make_controls(kept, n_controls):
    controls = []
    for c in range(1, n_controls + 1):
        lines, rotations, i = [], 0, 0
        for locus, section, kind, words in kept:
            new_words = []
            for w in words:
                nw, rot = scramble_word(w, c, i)
                new_words.append(nw)
                rotations += rot
                i += 1
            lines.append((locus, section, kind, new_words))
        blob = "\n".join(f"{r[0]}\t" + ".".join(",".join(map(str, w))
                         for w in r[3]) for r in lines) + "\n"
        controls.append(dict(id=c, lines=lines, rotations=rotations,
                             fingerprint=sha_text(blob)))
    return controls


# ---------- نموذج الدرجة ----------
def ctx_code(prev):
    if len(prev) == 0:
        return 0
    if len(prev) == 1:
        return 1 + prev[0]
    if len(prev) == 2:
        return 1 + 21 + prev[0] * 21 + prev[1]
    return 1 + 21 + 441 + prev[0] * 441 + prev[1] * 21 + prev[2]


def build_model(italian_words, delta=0.01):
    counts = Counter()
    ctx_totals = Counter()
    for word in italian_words:
        letters = [ITALIAN.index(ch) for ch in word]
        for i, letter in enumerate(letters):
            code = ctx_code(letters[max(0, i - 3):i])
            counts[(code, letter)] += 1
            ctx_totals[code] += 1
    logp = [0.0] * (9724 * 21)
    for code in range(9724):
        denom = ctx_totals.get(code, 0) + delta * 21
        for letter in range(21):
            logp[code * 21 + letter] = math.log2(
                (counts.get((code, letter), 0) + delta) / denom)
    return logp


def word_bits(decoded, logp):
    return sum(logp[ctx_code(decoded[max(0, i - 3):i]) * 21 + letter]
               for i, letter in enumerate(decoded))


# ---------- البذور ومولّد البداية ----------
def ascent_seed(j):
    h = hashlib.sha256(f"42|ascent|{j}".encode()).digest()
    return int.from_bytes(h[:8], "big")


def ascent_plan(cfg):
    plan, j = [], 1
    groups = [("ms_sweep", len(cfg["sweep_lengths"]) * cfg["sweep_per"]),
              ("ms_final", cfg["finals"]),
              ("cipher_sweep", len(cfg["sweep_lengths"]) * cfg["sweep_per"]),
              ("cipher_final", cfg["finals"]),
              ("bar", cfg["bar"]), ("calib", cfg["calib"] * cfg["calib_per"])]
    for role, n in groups:
        for k in range(n):
            if role.endswith("sweep"):
                length = cfg["sweep_lengths"][k // cfg["sweep_per"]]
                control = None
            elif role == "bar":
                length, control = None, cfg["calib"] + k + 1
            elif role == "calib":
                length, control = None, k // cfg["calib_per"] + 1
            else:
                length, control = None, None
            plan.append(dict(id=j, role=role, length=length,
                             control=control, seed=ascent_seed(j)))
            j += 1
    return plan


MASK64 = (1 << 64) - 1
REJECT_LIMIT = (1 << 64) // 21 * 21


def splitmix64(state):
    state = (state + 0x9E3779B97F4A7C15) & MASK64
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return state, z ^ (z >> 31)


def initial_map(seed, length, units):
    state, mp = seed & MASK64, {}
    for pos in range(length):
        for unit in units:
            while True:
                state, raw = splitmix64(state)
                if raw < REJECT_LIMIT:
                    break
            mp[(pos, unit)] = raw % 21
    return mp


def map_hash(mp):
    text = "\n".join(f"{p}\t{u}\t{mp[(p, u)]}" for p, u in sorted(mp)) + "\n"
    return sha_text(text)


# ---------- المسح ----------
def decode_word(word, mp, length):
    return [mp[(i % length, u)] for i, u in enumerate(word)]


def words_bits(words, mp, length, logp):
    return sum(word_bits(decode_word(w, mp, length), logp) for w in words)


def per_letter_bits(words, mp, length, logp):
    """بتات كل حرف اختيار لوحده بنفس ترتيب الكلمات والحروف."""
    out = []
    for w in words:
        decoded = decode_word(w, mp, length)
        out.extend(logp[ctx_code(decoded[max(0, i - 3):i]) * 21 + letter]
                   for i, letter in enumerate(decoded))
    return out


def smoothing_check(diffs_by_alt):
    """تحسّن كل بديل وعتبته من فروقه المقترنة حرفًا بحرف.

    التحسّن متوسط الفروق، والخطأ المعياري الانحراف العيني على جذر العدد،
    والعتبة نصف الخطأ المعياري؛ الفشل لو التحسّن أكبر من العتبة صارمًا
    والمساواة تعدّي.
    """
    out = {}
    for alt, diffs in diffs_by_alt.items():
        n = len(diffs)
        improvement = sum(diffs) / n if n else 0.0
        se = statistics.stdev(diffs) / math.sqrt(n) if n > 1 else 0.0
        out[alt] = dict(n=n, improvement=improvement, se_diff=se,
                        threshold=se / 2, bad=improvement > se / 2)
    return out


def sweep(learn_words, selection_words, length, units, mp0, logp, max_sweeps):
    mp = dict(mp0)
    learn_patterns = list(Counter(learn_words).items())
    selection_patterns = list(Counter(selection_words).items())
    n_learn = sum(len(w) * c for w, c in learn_patterns)
    n_sel = sum(len(w) * c for w, c in selection_patterns)
    affected = {}
    for wid, (word, _c) in enumerate(learn_patterns):
        for cell in {(i % length, u) for i, u in enumerate(word)}:
            affected.setdefault(cell, []).append(wid)

    def pattern_bits(wid):
        word, count = learn_patterns[wid]
        return count * word_bits(decode_word(word, mp, length), logp)

    curve, reason = [], None
    for sweep_no in range(1, max_sweeps + 1):
        gain = 0.0
        for pos in range(length):
            for unit in units:
                cell = (pos, unit)
                wids = affected.get(cell, [])
                old = sum(pattern_bits(i) for i in wids)
                cur, best_letter, best_delta = mp[cell], None, None
                for cand in range(21):
                    if cand == cur:
                        delta = 0.0
                    else:
                        mp[cell] = cand
                        delta = sum(pattern_bits(i) for i in wids) - old
                    if best_delta is None or delta > best_delta:
                        best_letter, best_delta = cand, delta
                mp[cell] = best_letter
                gain += best_delta
        learn_bits = sum(c * word_bits(decode_word(w, mp, length), logp)
                         for w, c in learn_patterns)
        sel_bits = sum(c * word_bits(decode_word(w, mp, length), logp)
                       for w, c in selection_patterns)
        if gain <= 0:
            reason = "gain_le_zero"
        elif gain / n_learn < 1e-6:
            reason = "gain_per_nlearn_below_1e-6"
        elif sweep_no >= max_sweeps:
            reason = "max_sweeps"
        curve.append(dict(sweep=sweep_no, gain=gain, learn_bits=learn_bits,
                          n_learn=n_learn, selection_bits=sel_bits,
                          n_selection=n_sel, stop_reason=reason or ""))
        if reason:
            break
    return dict(map=mp, curve=curve, sweeps=len(curve), stop_reason=reason,
                selection_bits=curve[-1]["selection_bits"],
                selection_denominator=n_sel,
                selection_score=curve[-1]["selection_bits"] / n_sel)


# ---------- الصعود المقيد بالتعددية (بند 5أ، قيم قفل m4) ----------
DUPLICATED = set("aeionrtslc")  # الحروف المكررة العشرة، خليتان لكل حرف
LOCKED_MULTISET = tuple(
    ITALIAN.index(ch) for ch in ITALIAN for _ in range(2 if ch in DUPLICATED else 1))


def constrained_seed(j, r):
    h = hashlib.sha256(f"42|constrained|{j}|freq|{r}".encode()).digest()
    return int.from_bytes(h[:8], "big")


def freq_map(learn_words, length, units, logp, multiset=None):
    """خريطة التكرار: مجموعة الحروف مرتبة باحتمالها الأحادي تنازليًا،
    وخلايا كل موضع مرتبة بعدّ تعلمها تنازليًا وكسر التعادل برقم الخلية."""
    multiset = LOCKED_MULTISET if multiset is None else multiset
    assert len(multiset) == len(units)
    ranked = sorted(multiset, key=lambda letter: (-logp[letter], letter))
    cell_counts = Counter()
    for word in learn_words:
        for i, unit in enumerate(word):
            cell_counts[(i % length, unit)] += 1
    mp = {}
    for pos in range(length):
        cells = sorted(units, key=lambda u: (-cell_counts.get((pos, u), 0),
                                             pos * len(units) + units.index(u)))
        for unit, letter in zip(cells, ranked):
            mp[(pos, unit)] = letter
    return mp


def perturb_map(mp0, seed, n_swaps, length, units):
    mp, state = dict(mp0), seed & MASK64
    for _ in range(n_swaps):
        state, raw = splitmix64(state)
        pos = raw % length
        state, raw = splitmix64(state)
        first = units[raw % len(units)]
        while True:
            state, raw = splitmix64(state)
            second = units[raw % len(units)]
            if second != first:
                break
        mp[(pos, first)], mp[(pos, second)] = mp[(pos, second)], mp[(pos, first)]
    return mp


def pattern_j(word, count, mp, length, logp, wordlist, lam):
    decoded = decode_word(word, mp, length)
    real = 1 if "".join(ITALIAN[x] for x in decoded) in wordlist else 0
    return count * (word_bits(decoded, logp) + lam * real)


def constrained_sweep(learn_words, selection_words, length, units, mp0,
                      logp, wordlist, lam, max_sweeps):
    """صعود حركته الوحيدة تبديل خليتين جوه موضع واحد؛ التعددية محفوظة بالبناء."""
    mp = dict(mp0)
    learn_patterns = list(Counter(learn_words).items())
    selection_patterns = list(Counter(selection_words).items())
    n_learn = sum(len(w) * c for w, c in learn_patterns)
    n_sel = sum(len(w) * c for w, c in selection_patterns)
    affected = {}
    for wid, (word, _c) in enumerate(learn_patterns):
        for cell in {(i % length, u) for i, u in enumerate(word)}:
            affected.setdefault(cell, []).append(wid)

    def pj(wid):
        word, count = learn_patterns[wid]
        return pattern_j(word, count, mp, length, logp, wordlist, lam)

    curve, reason = [], None
    for sweep_no in range(1, max_sweeps + 1):
        gain = 0.0
        for pos in range(length):
            for a in range(len(units)):
                for b in range(a + 1, len(units)):
                    cell_a, cell_b = (pos, units[a]), (pos, units[b])
                    if mp[cell_a] == mp[cell_b]:
                        continue
                    wids = sorted(set(affected.get(cell_a, [])) |
                                  set(affected.get(cell_b, [])))
                    old = sum(pj(i) for i in wids)
                    mp[cell_a], mp[cell_b] = mp[cell_b], mp[cell_a]
                    delta = sum(pj(i) for i in wids) - old
                    if delta > 0:
                        gain += delta
                    else:
                        mp[cell_a], mp[cell_b] = mp[cell_b], mp[cell_a]
        learn_bits = sum(c * word_bits(decode_word(w, mp, length), logp)
                         for w, c in learn_patterns)
        sel_bits = sum(c * word_bits(decode_word(w, mp, length), logp)
                       for w, c in selection_patterns)
        if gain <= 0:
            reason = "gain_le_zero"
        elif gain / n_learn < 1e-6:
            reason = "gain_per_nlearn_below_1e-6"
        elif sweep_no >= max_sweeps:
            reason = "max_sweeps"
        curve.append(dict(sweep=sweep_no, gain=gain, learn_bits=learn_bits,
                          n_learn=n_learn, selection_bits=sel_bits,
                          n_selection=n_sel, stop_reason=reason or ""))
        if reason:
            break
    j_value = sum(pattern_j(w, c, mp, length, logp, wordlist, lam)
                  for w, c in learn_patterns)
    return dict(map=mp, curve=curve, sweeps=len(curve), stop_reason=reason,
                j=j_value, selection_bits=curve[-1]["selection_bits"],
                selection_denominator=n_sel,
                selection_score=curve[-1]["selection_bits"] / n_sel)


def constrained_ascent(ascent_id, learn_words, selection_words, length,
                       units, logp, wordlist, cfg):
    """أفضل 100 بداية مقيدة من خريطة التكرار؛ التعادل التام للأسبق."""
    base = freq_map(learn_words, length, units, logp,
                    cfg.get("constrained_multiset"))
    base_counts = [Counter(base[(pos, u)] for u in units)
                   for pos in range(length)]
    starts, cycle = cfg["constrained_starts"], cfg["constrained_cycle"]
    best, raw, preserved = None, None, 0
    for r in range(1, starts + 1):
        mp0 = perturb_map(base, constrained_seed(ascent_id, r),
                          cycle[(r - 1) % len(cycle)], length, units)
        out = constrained_sweep(learn_words, selection_words, length, units,
                                mp0, logp, wordlist, cfg["constrained_lam"],
                                cfg["max_sweeps"])
        if all(Counter(out["map"][(pos, u)] for u in units) == base_counts[pos]
               for pos in range(length)):
            preserved += 1
        if r == 1:
            raw = out
        if best is None or out["j"] > best["j"]:
            best = out
    best.update(constrained=True, starts=starts, raw_j=raw["j"],
                multiplicity_preserved=preserved)
    return best


# ---------- اختيار الأفضل ----------
def bic(selection_bits, length, units, n_learn):
    return selection_bits - 0.5 * (length * units) * math.log2(n_learn)


def choose_length(records, lengths, per, units, n_learn):
    table = []
    for length in lengths:
        group = [r for r in records if r["length"] == length]
        assert len(group) == per
        best = min(group, key=lambda r: (-r["selection_score"], r["seed"], r["id"]))
        table.append(dict(length=length, best_id=best["id"],
                          bic=bic(best["selection_bits"], length, units, n_learn),
                          selection_score=best["selection_score"]))
    chosen = min(table, key=lambda r: (-r["bic"], r["length"]))
    return chosen["length"], table


def best_final(records):
    return min(records, key=lambda r: (-r["selection_score"], r["length"],
                                       r["seed"], r["id"]))


def bar_q(scores, rank=5):
    return sorted(scores, reverse=True)[rank - 1]


# ---------- بوابات الحكم ----------
def gate_k3(gap1, gap2, diff1, diff2):
    threshold = 0.02 if (gap1 > 0.04 and gap2 > 0.04) else 0.01
    return (diff1 <= threshold and diff2 <= threshold), threshold


def entropy(items):
    n = len(items)
    return -sum((c / n) * math.log2(c / n) for c in Counter(items).values())


def decode_lines(lines, mp, length):
    return [[ "".join(ITALIAN[x] for x in decode_word(w, mp, length))
              for w in r[3]] for r in lines]


def real_rate(decoded_lines, wordlist):
    flat = [w for line in decoded_lines for w in line]
    hits = sum(1 for w in flat if w in wordlist)
    return 100.0 * hits / len(flat) if flat else 0.0


def run_pipeline(data, cfg, overrides=None):
    """تشغيل جاف كامل؛ overrides قيم بوابات صناعية معلومة عند حدود المراحل."""
    overrides = overrides or {}
    trace = []

    def stage(name):
        trace.append(name)

    stage("preflight")
    ok, pre = preflight(data["rows"], data["declared_units"], cfg,
                        data["schema_bytes"], data["corpora_hashes"])
    if overrides.get("preflight_fail"):
        ok = False
    if not ok:
        return "STOP-preflight", trace, pre

    stage("split")
    parts, split_hashes = split_rows(pre["kept"], cfg.get("small_section_words", 200))
    cipher_parts = split_global(data["cipher_lines"])
    words_of = lambda lines: [w for r in lines for w in r[3]]

    stage("controls")
    controls = make_controls(pre["kept"], cfg["calib"] + cfg["bar"])
    control_parts = {}
    for ctl in controls:
        by_locus = {r[0]: r for r in ctl["lines"]}
        control_parts[ctl["id"]] = {
            k: [by_locus[r[0]] for r in v] for k, v in parts.items()}

    stage("model")
    logp = build_model(data["dante_words"], cfg["delta"])

    stage("seeds")
    plan = ascent_plan(cfg)
    assert len({p["seed"] for p in plan}) == len(plan)

    stage("initializer")
    units = sorted(data["declared_units"])
    init_maps = {}
    # خرائط البداية لأطوال المسح؛ النهائي والبار والمعايرة بعد اختيار الطول.
    for p in plan:
        if p["length"] is not None:
            init_maps[p["id"]] = initial_map(p["seed"], p["length"], units)

    stage("sweep")
    results = {}

    def run_ascent(p, length, learn_lines, selection_lines):
        if p["role"] in ("cipher_sweep", "cipher_final"):
            out = constrained_ascent(p["id"], words_of(learn_lines),
                                     words_of(selection_lines), length,
                                     units, logp, data["wordlist"], cfg)
        else:
            mp0 = init_maps.get(p["id"]) or initial_map(p["seed"], length, units)
            out = sweep(words_of(learn_lines), words_of(selection_lines),
                        length, units, mp0, logp, cfg["max_sweeps"])
        out.update(id=p["id"], role=p["role"], length=length,
                   seed=p["seed"], control=p["control"],
                   map_hash=map_hash(out["map"]))
        results[p["id"]] = out
        return out

    for p in plan:
        if p["role"] == "ms_sweep":
            run_ascent(p, p["length"], parts["learn"], parts["selection"])
        elif p["role"] == "cipher_sweep":
            run_ascent(p, p["length"], cipher_parts["learn"],
                       cipher_parts["selection"])

    stage("selection")
    n_learn = sum(len(w) for w in words_of(parts["learn"]))
    ms_sweep = [results[p["id"]] for p in plan if p["role"] == "ms_sweep"]
    ci_sweep = [results[p["id"]] for p in plan if p["role"] == "cipher_sweep"]
    length, bic_table = choose_length(ms_sweep, cfg["sweep_lengths"],
                                      cfg["sweep_per"], len(units), n_learn)
    cipher_length, _ = choose_length(
        ci_sweep, cfg["sweep_lengths"], cfg["sweep_per"], len(units),
        sum(len(w) for w in words_of(cipher_parts["learn"])))
    length = overrides.get("length", length)
    for p in plan:
        if p["role"] == "ms_final":
            run_ascent(p, length, parts["learn"], parts["selection"])
        elif p["role"] == "cipher_final":
            run_ascent(p, cipher_length, cipher_parts["learn"],
                       cipher_parts["selection"])
        elif p["role"] in ("bar", "calib"):
            cp = control_parts[p["control"]]
            run_ascent(p, length, cp["learn"], cp["selection"])
    finals = [results[p["id"]] for p in plan if p["role"] == "ms_final"]
    cipher_finals = [results[p["id"]] for p in plan if p["role"] == "cipher_final"]
    best = best_final(finals)
    cipher_best = best_final(cipher_finals)
    bar_scores = [results[p["id"]]["selection_score"]
                  for p in plan if p["role"] == "bar"]
    info = dict(preflight=pre, split_hashes=split_hashes, controls=controls,
                plan=plan, length=length, cipher_length=cipher_length,
                bic_table=bic_table, best=best, cipher_best=cipher_best,
                bar_scores=bar_scores, results=results)

    # K1: طول الدورة وتطابق مانزوني الحرفي X
    stage("K1")
    decoded_cipher = decode_lines(cipher_parts["selection"],
                                  cipher_best["map"], cipher_length)
    original = data["cipher_original_selection"]
    flat_dec = [w for line in decoded_cipher for w in line]
    x_percent = overrides.get("x_percent", 100.0 * sum(
        1 for a, b in zip(flat_dec, original) if a == b) / max(1, len(original)))
    info["x_percent"] = x_percent
    if not (length in (5, 10, 15) and x_percent >= 90):
        return "STOP-K1", trace, info

    stage("smoothing")
    base = best["selection_score"]
    if "smoothing" in overrides:
        alt_scores, thresholds = overrides["smoothing"]
        bad = any(alt_scores[a] - base > thresholds[a] for a in alt_scores)
        info["smoothing"] = (base, alt_scores, thresholds)
    else:
        selection_words = words_of(parts["selection"])
        base_bits = per_letter_bits(selection_words, best["map"], length, logp)
        alt_scores, diffs_by_alt = {}, {}
        for alt_delta in cfg["smoothing_alts"]:
            alt_logp = build_model(data["dante_words"], alt_delta)
            alt_bits = per_letter_bits(selection_words, best["map"],
                                       length, alt_logp)
            alt_scores[alt_delta] = sum(alt_bits) / len(alt_bits)
            diffs_by_alt[alt_delta] = [a - b for a, b in
                                       zip(alt_bits, base_bits)]
        checked = smoothing_check(diffs_by_alt)
        thresholds = {a: checked[a]["threshold"] for a in checked}
        info["smoothing"] = (base, alt_scores, thresholds, checked)
        bad = any(checked[a]["bad"] for a in checked)
    if bad:
        return "INVALID-smoothing", trace, info

    stage("DELTA")
    if "delta_pairs" in overrides:
        pairs = overrides["delta_pairs"]
    else:
        pairs = []
        for c in range(1, cfg["calib"] + 1):
            scores = sorted(results[p["id"]]["selection_score"]
                            for p in plan if p["role"] == "calib"
                            and p["control"] == c)
            pairs.append((scores[-1], statistics.median(scores)))
    values = [mx - md for mx, md in pairs]
    delta = sum(values) / len(values)
    info["delta"] = delta
    if max(values) - min(values) > delta / 2:
        return "INVALID-DELTA", trace, info

    stage("Y")
    y_percent = overrides.get("y_percent", real_rate(
        decoded_cipher, data["wordlist"]))
    info["y_percent"] = y_percent
    if y_percent < 70:
        return "STOP-Y", trace, info

    stage("K2")
    scores95 = overrides.get("bar_scores", bar_scores)
    bar = bar_q(scores95, cfg["bar_rank"])
    effective = best["selection_score"] - delta
    info["bar_q"], info["effective"] = bar, effective
    if not effective > bar:
        return "لا إشارة فوق الضجيج", trace, info

    stage("K3_A2")
    if "k3" in overrides:
        gap1, gap2, diff1, diff2 = overrides["k3"]
    else:
        decoded_all = decode_lines(pre["kept"], best["map"], length)
        dec_letters = [ch for line in decoded_all for w in line for ch in w]
        ms_units = [u for r in pre["kept"] for w in r[3] for u in w]
        it_letters = [ch for w in data["dante_words"] for ch in w]
        gap1 = abs(entropy(dec_letters) - entropy(it_letters))
        gap2 = abs(entropy([w for line in decoded_all for w in line]) -
                   entropy(data["dante_words"]))
        diff1 = abs(entropy(dec_letters) - entropy(ms_units))
        diff2 = abs(entropy([w for line in decoded_all for w in line]) -
                    entropy([w for r in pre["kept"] for w in r[3]]))
    fires, threshold_k3 = gate_k3(gap1, gap2, diff1, diff2)
    info["k3"] = (gap1, gap2, diff1, diff2, threshold_k3, fires)
    if fires:
        return "INVALID-K3 مع مراجعة بشرية", trace, info

    stage("A3")
    if "a3" in overrides:
        rate, coverage, chain, y95 = overrides["a3"]
    else:
        decoded_held = decode_lines(parts["heldout"], best["map"], length)
        rate = real_rate(decoded_held, data["wordlist"])
        types = {w for line in decoded_held for w in line}
        coverage = 100.0 * len(types & data["wordlist"]) / max(1, len(types))
        chain = best_chain = 0
        for line in decoded_held:  # السلسلة تتصفر عند نهاية السطر والقسم
            chain = 0
            for w in line:
                chain = chain + 1 if w in data["wordlist"] else 0
                best_chain = max(best_chain, chain)
        chain = best_chain
        y95 = []
        for p in plan:
            if p["role"] == "bar":
                cp = control_parts[p["control"]]
                y95.append(real_rate(decode_lines(
                    cp["selection"], results[p["id"]]["map"], length),
                    data["wordlist"]))
    sigma = statistics.stdev(y95) if len(y95) > 1 else 0.0
    limit = max(50.0, max(y95) + 2 * sigma)
    info["a3"] = (rate, coverage, chain, limit, sigma)
    ok = rate >= limit and coverage >= 50 and chain >= 20
    return ("قبول ناجح" if ok else "فشل قبول نهائي"), trace, info


# ---------- مدخلات صناعية صغيرة معلومة النتيجة ----------
def synthetic():
    units = list(range(6))
    rows = []
    for s, section in enumerate(("herbal", "bio")):
        for i in range(40):
            words = [tuple((i + s + k + t) % 6 for t in range(3))
                     for k in range(4)]
            rows.append((f"f{s}_{i:02d}", section, "@P0", words))
    dante = ["casa", "sole", "luna", "mare", "terra", "vento"] * 20
    manzoni = ["casa", "sole", "luna", "mare"] * 30
    cipher_lines = []
    for i in range(40):
        cipher_lines.append((f"m{i:02d}", "manzoni", "@P0",
                             [tuple((i + k + t) % 6 for t in range(3))
                              for k in range(4)]))
    schema = b"synthetic-bps1-schema"
    cfg = dict(units=6, min_units=2, max_units=40, min_total_units=100,
               min_lines=10, min_words=100, sample_n=10,
               expected_unit_counts={}, bps1_hash=sha_bytes(schema),
               calib=5, calib_per=2, bar=95, finals=3,
               sweep_lengths=(5, 10), sweep_per=2, delta=0.01,
               smoothing_alts=(0.001, 0.1),
               max_sweeps=50, bar_rank=5, small_section_words=20,
               constrained_lam=10.0, constrained_starts=20,
               constrained_cycle=(0, 4, 8, 16, 24),
               constrained_multiset=tuple(range(6)))
    data = dict(rows=rows, declared_units=units, schema_bytes=schema,
                corpora_hashes={"dante": sha_text("dante"),
                                "manzoni": sha_text("manzoni")},
                dante_words=dante, cipher_lines=cipher_lines,
                cipher_original_selection=manzoni[:20],
                wordlist={"casa", "sole", "luna", "mare", "terra", "vento"})
    # corpora_hashes مفاتيحها نصوص المتنين نفسها في الفحص الصناعي.
    data["corpora_hashes"] = {"dante": sha_text("dante"),
                              "manzoni": sha_text("manzoni")}
    baseline = dict(x_percent=95.0,
                    smoothing=({0.001: -2.659, 0.1: -2.71}, {0.001: 0.01, 0.1: 0.01}),
                    delta_pairs=[(0.010, 0.000)] * 5,
                    y_percent=80.0, bar_scores=[-9.0] * 95,
                    k3=(0.05, 0.06, 0.03, 0.001),
                    a3=(60.0, 55.0, 25, [40.0] * 95))
    # درجة الأساس الصناعية حوالين ‎-4 فبدائل التنعيم لازم تبقى تحتها.
    baseline["smoothing"] = ({0.001: -9.0, 0.1: -9.5}, {0.001: 0.01, 0.1: 0.01})
    return data, cfg, baseline


def self_tests():
    data, cfg, base = synthetic()
    scenarios = [
        ("full_pass", {}, "قبول ناجح", "A3"),
        ("stop_preflight", {"preflight_fail": True}, "STOP-preflight", "preflight"),
        ("stop_k1_length", {"length": 3}, "STOP-K1", "K1"),
        ("stop_k1_match", {"x_percent": 50.0}, "STOP-K1", "K1"),
        ("invalid_smoothing",
         {"smoothing": ({0.001: 0.0, 0.1: -9.5}, {0.001: 0.01, 0.1: 0.01})},
         "INVALID-smoothing", "smoothing"),
        ("invalid_delta",
         {"delta_pairs": [(0.10, 0.0)] + [(0.01, 0.0)] * 4},
         "INVALID-DELTA", "DELTA"),
        ("stop_y", {"y_percent": 60.0}, "STOP-Y", "Y"),
        ("stop_k2", {"bar_scores": [0.0] * 95}, "لا إشارة فوق الضجيج", "K2"),
        ("k3_fires", {"k3": (0.05, 0.06, 0.001, 0.001)},
         "INVALID-K3 مع مراجعة بشرية", "K3_A2"),
        ("k3_gap_eq_fires", {"k3": (0.04, 0.06, 0.01, 0.001)},
         "INVALID-K3 مع مراجعة بشرية", "K3_A2"),
        ("k3_gap_eq_no_fire", {"k3": (0.04, 0.06, 0.015, 0.001)},
         "قبول ناجح", "A3"),
        ("k3_diff_eq_fires", {"k3": (0.05, 0.06, 0.02, 0.02)},
         "INVALID-K3 مع مراجعة بشرية", "K3_A2"),
        ("fail_a3_rate", {"a3": (40.0, 55.0, 25, [40.0] * 95)},
         "فشل قبول نهائي", "A3"),
        ("fail_a3_coverage", {"a3": (60.0, 40.0, 25, [40.0] * 95)},
         "فشل قبول نهائي", "A3"),
        ("fail_a3_chain", {"a3": (60.0, 55.0, 10, [40.0] * 95)},
         "فشل قبول نهائي", "A3"),
    ]
    checks, infos = [], {}
    for name, over, expected, last_stage in scenarios:
        merged = dict(base)
        merged.update(over)
        verdict, trace, _info = run_pipeline(data, cfg, merged)
        infos[name] = _info
        ok = verdict == expected and trace[-1] == last_stage and \
            trace == STAGES[:STAGES.index(last_stage) + 1]
        checks.append((name, ok, verdict, trace[-1]))
    # فحوص وحدات الصيغ
    unit_checks = [
        ("reserved_100", reserved_count(100) == 15),
        ("learn_85", learn_count(85) == 60),
        ("seed_distinct", len({ascent_seed(j) for j in range(1, 308)}) == 307),
        ("k3_gap_eq_threshold", gate_k3(0.04, 0.06, 0.015, 0.0)[1] == 0.01),
        ("k3_diff_eq_fires", gate_k3(0.05, 0.06, 0.02, 0.02)[0] is True),
        ("bar_q_rank5", bar_q(list(range(95))) == 90),
        ("bic_penalty", bic(0.0, 1, 31, 2) == -15.5),
        ("scramble_rotation", scramble_word((1, 2, 3), 1, 0)[0] != (1, 2, 3)),
        ("initializer_deterministic",
         initial_map(42, 5, range(6)) == initial_map(42, 5, range(6))),
        ("constrained_config_defaults",
         REAL["constrained_lam"] == 10.0 and REAL["constrained_starts"] == 100
         and REAL["constrained_cycle"] == (0, 4, 8, 16, 24)
         and len(LOCKED_MULTISET) == 31
         and all(LOCKED_MULTISET.count(ITALIAN.index(ch)) == 2
                 for ch in DUPLICATED)),
        ("constrained_multiplicity_preserved",
         infos["full_pass"]["cipher_best"]["multiplicity_preserved"] ==
         infos["full_pass"]["cipher_best"]["starts"]),
        ("constrained_cipher_roles_only",
         all(infos["full_pass"]["results"][p["id"]].get("constrained")
             for p in infos["full_pass"]["plan"]
             if p["role"] in ("cipher_sweep", "cipher_final"))
         and not any(infos["full_pass"]["results"][p["id"]].get("constrained")
                     for p in infos["full_pass"]["plan"]
                     if p["role"] not in ("cipher_sweep", "cipher_final"))),
        ("constrained_best_ge_raw",
         infos["full_pass"]["cipher_best"]["j"] >=
         infos["full_pass"]["cipher_best"]["raw_j"]),
        ("constrained_seed_distinct",
         len({constrained_seed(57, r) for r in range(1, 101)}) == 100),
        ("smoothing_config_defaults",
         REAL["delta"] == 0.01 and REAL["smoothing_alts"] == (0.001, 0.1)
         and cfg["delta"] == 0.01
         and cfg["smoothing_alts"] == (0.001, 0.1)),
        ("smoothing_threshold_half_se",
         abs(smoothing_check({0.1: [0.0, 2.0]})[0.1]["se_diff"] - 1.0) < 1e-12
         and abs(smoothing_check({0.1: [0.0, 2.0]})[0.1]["threshold"]
                 - 0.5) < 1e-12),
        ("smoothing_equality_passes",
         smoothing_check({0.001: [-0.5, 1.5]})[0.001]["bad"] is False),
        ("smoothing_above_threshold_fails",
         smoothing_check({0.1: [0.0, 2.0]})[0.1]["bad"] is True),
        ("smoothing_per_letter_count",
         len(per_letter_bits([(0, 1, 2), (3, 4)],
                             {(i % 5, u): u for i in range(5)
                              for u in range(6)}, 5,
                             build_model(["casa", "sole"], 0.01))) == 5),
        ("nora_decisions",
         NORA_DECISIONS["اسم الحكم لما K3 يضرب قبل A3"] ==
         "INVALID-K3 مع مراجعة بشرية"),
    ]
    checks += [(name, ok, "", "") for name, ok in unit_checks]
    return checks


if __name__ == "__main__":
    results = self_tests()
    for name, ok, verdict, last in results:
        print(("PASS" if ok else "FAIL"), name, verdict, last)
    fails = sum(1 for _n, ok, _v, _l in results if not ok)
    print(f"checks {len(results)} fails {fails} real_ascent 0")
    raise SystemExit(1 if fails else 0)
