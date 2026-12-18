#!/usr/bin/env python3
"""تنفيذ تسجيل تصفير طور الدورة عند حدود الكلمة phase-reset-delta1-prereg-20261218.

البنود الثمانية: السؤال، تعريف الطور، الطول، δ، عدد الصعودات، البذور،
البوابات بترتيبها، معيار الحكم وبنود القتل. الفحص الافتراضي تركيبي فقط:
صفر تشغيل مخطوط وصفر صعود حقيقي.
"""
import hashlib
import math
import statistics

SPEC = "phase-reset-delta1-prereg-20261218"
GATE_CHANGES_TODAY = 1
QUESTION = "هل طور الدورة بيتصفر عند حدود الكلمة بدل الطور العام"
# المدخلات الثابتة
WORDS, UNITS, LETTERS = 32396, 31, 21
LINES, TOTAL_UNITS, SELECTION_DENOM = 3690, 146741, 37597
NGRAM, CONTEXT_MAX, LAMBDA = 4, 3, 10.0
CONSTRAINED_ASCENT = True  # حفظ تعدد الحروف لكل موضع
# الطول وδ
SCAN_LENGTHS = list(range(1, 13))
DELTA_BASE, DELTA_ALTERNATIVES = 1.0, (0.1, 10.0)
DELTA_POST_DATA_LABEL = True  # اختيار δ بعد رؤية نتيجة تشخيص التنعيم
# عدد الصعودات والبذور
SCAN_ASCENTS, FINALS = 5, 20
BAR_CONTROLS, CALIBRATION_CONTROLS = 95, 5
BLOCKS = {"ms_scan": (1, 60), "ms_complete": (61, 75), "cipher_scan": (76, 135),
          "cipher_complete": (136, 150), "bar": (151, 2050), "calibration": (2051, 2150)}
# البوابات
GATES = ["preflight", "K1", "smoothing", "Y", "K2", "K3_A2", "A3"]
K1_LENGTHS, K1_MIN_X, K1_DENOM = (5, 10, 15), 0.90, 1017617
Y_MIN = 0.70
BAR_Q_RANK = 5  # خامس أعلى أفضل ضابط بار من 95
NO_DELTA_GATE = True


def phase(position_in_word, length):
    """الطور = الموضع جوه الكلمة modulo L، بيتصفر عند أول كل كلمة."""
    return position_in_word % length


def word_phases(word_units, length):
    return [phase(i, length) for i in range(len(word_units))]


def seed(j):
    return hashlib.sha256(f"42|ascent|{j}".encode()).hexdigest()


def plan():
    return {name: list(range(a, b + 1)) for name, (a, b) in BLOCKS.items()}


def best(candidates):
    """تعادل أفضل خريطة بالبذرة ثم برقم الصعود."""
    return min(candidates, key=lambda c: (-c["score"], seed(c["j"]), c["j"]))


def gate_preflight(lines, words, units):
    return (lines, words, units) == (LINES, WORDS, TOTAL_UNITS)


def gate_k1(length, x_num):
    return length in K1_LENGTHS and x_num / K1_DENOM >= K1_MIN_X


def gate_smoothing(diffs_by_alt):
    """تحسن كل بديل لا يتجاوز نصف الخطأ المعياري، والمساواة تعدي."""
    for alt, diffs in diffs_by_alt.items():
        threshold = 0.5 * statistics.stdev(diffs) / math.sqrt(len(diffs))
        if statistics.fmean(diffs) > threshold:
            return False
    return True


def gate_y(num, denom):
    return num / denom >= Y_MIN


def gate_k2(manuscript_max, bar_bests):
    bar_q = sorted(bar_bests, reverse=True)[BAR_Q_RANK - 1]
    return manuscript_max > bar_q, bar_q


def gate_k3(gap1, gap2, diff1, diff2):
    """عتبة المواصفة المستقبلية المسجلة: فجوة 0.04 بالضبط عتبتها 0.01،
    وفرق يساوي العتبة بالضبط يعني K3 ضربت."""
    threshold = 0.02 if (gap1 > 0.04 and gap2 > 0.04) else 0.01
    # K3 تضرب (توقف INVALID-K3) لو الفرقين أصغر من العتبة أو يساوياها؛
    # القيمة المرجعة هي نجاح البوابة، فالتساوي يرجع False ويوقف.
    fires = diff1 <= threshold and diff2 <= threshold
    return (not fires), threshold


def verdict(providers):
    """بوابات كسولة بترتيبها: الوقوف عند أول ساقطة من غير حساب اللي بعدها."""
    trace = []
    for gate in GATES:
        trace.append(gate)
        ok, name = providers[gate]()
        if not ok:
            return name, trace
    return "قبول ناجح", trace


def synthetic_checks():
    checks = []
    def add(name, cond): checks.append((name, bool(cond)))
    add("phase_reset_word_start", word_phases("abcde", 5) == [0, 1, 2, 3, 4]
        and word_phases("ab", 5) == [0, 1])
    add("phase_modulo", word_phases("abcdefg", 5) == [0, 1, 2, 3, 4, 0, 1])
    add("delta_base_post_data", DELTA_BASE == 1.0 and DELTA_ALTERNATIVES == (0.1, 10.0) and DELTA_POST_DATA_LABEL)
    add("scan_lengths", SCAN_LENGTHS == list(range(1, 13)))
    p = plan()
    add("plan_total_2150", sum(len(v) for v in p.values()) == 2150)
    add("plan_blocks", p["bar"] == list(range(151, 2051))
        and p["calibration"] == list(range(2051, 2151)))
    add("seeds_distinct", len({seed(j) for j in range(1, 2151)}) == 2150)
    add("symmetric_ascents", FINALS == 20 and BAR_CONTROLS == 95)
    add("no_delta_gate", NO_DELTA_GATE and "DELTA" not in GATES)
    add("gate_order", GATES == ["preflight", "K1", "smoothing", "Y", "K2", "K3_A2", "A3"])
    add("preflight_exact", gate_preflight(3690, 32396, 146741)
        and not gate_preflight(3690, 32396, 146740))
    add("k1_pass_fail", gate_k1(5, 1017617) and not gate_k1(4, 1017617)
        and not gate_k1(5, 100000))
    add("smoothing_equality_passes", gate_smoothing({0.1: [0.0, 0.0], 10.0: [0.0, 0.0]}))
    add("y_gate", gate_y(70, 100) and not gate_y(69, 100))
    ok, q = gate_k2(10.0, [float(i) for i in range(95)])
    add("k2_bar_q_fifth", q == 90.0 and not ok and gate_k2(91.0, [float(i) for i in range(95)])[0])
    add("k3_equality_stops", gate_k3(0.05, 0.06, 0.02, 0.02)[0] is False)
    add("k3_above_threshold_passes", gate_k3(0.05, 0.06, 0.021, 0.02)[0] is True)
    add("k3_gap_eq_threshold", gate_k3(0.04, 0.06, 0.015, 0.0)[1] == 0.01)
    # وقوف كسول: K1 ساقطة فلا بوابة بعدها تتحسب
    called = []
    def prov(name, ok, verdict_name):
        def f():
            called.append(name); return ok, verdict_name
        return f
    providers = {g: prov(g, True, "") for g in GATES}
    providers["K1"] = prov("K1", False, "STOP-K1")
    v, trace = verdict(providers)
    add("lazy_stop_k1", v == "STOP-K1" and trace == ["preflight", "K1"]
        and called == ["preflight", "K1"])
    providers = {g: prov(g, True, "") for g in GATES}
    v, trace = verdict(providers)
    add("full_pass_trace", v == "قبول ناجح" and trace == GATES)
    add("spec_and_changes", SPEC == "phase-reset-delta1-prereg-20261218" and GATE_CHANGES_TODAY == 1 and DELTA_POST_DATA_LABEL)
    return checks


if __name__ == "__main__":
    checks = synthetic_checks()
    failed = [n for n, ok in checks if not ok]
    print(f"synthetic {len(checks) - len(failed)}/{len(checks)} failed={failed}")
    print("real_ascents=0 manuscript_runs=0")
    raise SystemExit(1 if failed else 0)
