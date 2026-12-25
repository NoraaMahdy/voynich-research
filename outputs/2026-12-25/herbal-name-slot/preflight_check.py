#!/usr/bin/env python3
"""preflight_check.py — بيقارن تنفيذ name_slot.py بالبروتوكول والملحقين.

مفيش أي حساب على بيانات المخطوطة هنا ومفيش أي رقم بيتطلع من المتن.
الشغل كله: (١) هاشات المدخلات، (٢) قراءة نصوص البروتوكول، (٣) قراءة تصريح
name_slot.py (PROTOCOL_BINDINGS) ومقارنة كل بند بالبند المقابل في البروتوكول.

  python3 outputs/2026-12-25/herbal-name-slot/preflight_check.py
  python3 outputs/2026-12-25/herbal-name-slot/preflight_check.py --script PATH --json-out OUT.json

كود الخروج: ٠ = مفيش fail · ١ = فيه fail · ٢ = خطأ في التشغيل نفسه.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

DOCS = [
    "ideas/2026-12-25/herbal-chapter-names/PROTOCOL-herbal-name-slot.md",
    "ideas/2026-12-25/herbal-chapter-names/ADDENDUM-01-herbal-name-slot.md",
    "ideas/2026-12-25/herbal-chapter-names/ADDENDUM-02-herbal-name-slot.md",
]
DEFAULT_SCRIPT = "ideas/2026-12-25/herbal-chapter-names/name_slot.py"

INPUTS = [
    "inputs/ZL3b-n.txt",
    "inputs/section-map-pages.csv",
    "ideas/2026-12-23/03-page-describes-drawing/name-table.md",
    "ideas/2026-12-25/herbal-chapter-names/herbal_openings.py",
]

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def ar2num(s):
    """يحوّل رقم عربي-هندي (٠٫٤٠) لـ float. بيرجع None لو مش رقم."""
    s = s.translate(AR_DIGITS).replace("٫", ".").replace("٬", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_docs():
    texts = {}
    for rel in DOCS:
        p = os.path.join(ROOT, rel)
        texts[rel] = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    return texts


def doc_text(texts):
    return "\n".join(t for t in texts.values() if t)


class Result:
    def __init__(self, cid, title):
        self.id = cid
        self.title = title
        self.status = None   # PASS / FAIL / MANUAL
        self.reason = ""

    def as_dict(self):
        return {"id": self.id, "title": self.title, "status": self.status, "reason": self.reason}


RESULTS = []


def record(cid, title, status, reason=""):
    r = Result(cid, title)
    r.status = status
    r.reason = reason
    RESULTS.append(r)


def doc_number(docs, pattern, label):
    """يستخرج رقم من نص البروتوكول. مفيش تطابق ⇒ None (بيتحول لتحقق يدوي)."""
    m = re.search(pattern, docs)
    if not m:
        return None
    return ar2num(m.group(1))


def check_hashes(texts):
    """البند ١ — هاشات المدخلات، والمتوقع مقروء من نص البروتوكول نفسه."""
    docs = doc_text(texts)
    for rel in INPUTS:
        base = os.path.basename(rel)
        line = next((l for l in docs.splitlines() if base in l and re.search(r"[0-9a-f]{64}", l)), None)
        if line is None:
            record("hash:" + base, "هاش " + base, "MANUAL", "الهاش المتوقع مش موجود في نص البروتوكول")
            continue
        expected = re.search(r"[0-9a-f]{64}", line).group(0)
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            record("hash:" + base, "هاش " + base, "FAIL", "الملف مش موجود: " + rel)
            continue
        actual = sha256(path)
        if actual == expected:
            record("hash:" + base, "هاش " + base, "PASS", actual[:16] + "…")
        else:
            record("hash:" + base, "هاش " + base, "FAIL",
                   "المتوقع " + expected[:16] + "… والموجود " + actual[:16] + "… — أي تعديل يتكتب في ملحق قبل التشغيل")


def load_bindings(script_path):
    src = open(script_path, encoding="utf-8").read()
    tree = ast.parse(src, filename=script_path)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "PROTOCOL_BINDINGS":
                    return src, ast.literal_eval(node.value), tree
    return src, None, tree


def func_names(tree):
    return {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def cmp_number(cid, title, docs, pattern, bindings, key, label_pattern):
    """يقارن رقم في البروتوكول بقيمة في تصريح الكود."""
    if bindings is None:
        record(cid, title, "FAIL", "مفيش PROTOCOL_BINDINGS في name_slot.py")
        return
    if key not in bindings:
        record(cid, title, "FAIL", "المفتاح " + key + " مش مصرّح بيه في الكود")
        return
    want = doc_number(docs, pattern, title)
    if want is None:
        record(cid, title, "MANUAL", "الرقم مش مقروء من نص البروتوكول بالشكل " + label_pattern)
        return
    got = bindings[key]
    try:
        gotf = float(got)
    except (TypeError, ValueError):
        record(cid, title, "FAIL", "قيمة الكود مش رقم: " + repr(got))
        return
    if abs(gotf - want) < 1e-9:
        record(cid, title, "PASS", "البروتوكول " + str(want) + " = الكود " + str(gotf))
    else:
        record(cid, title, "FAIL", "البروتوكول " + str(want) + " والكود " + str(gotf))


def cmp_string(cid, title, docs, needle, bindings, key, expected):
    if bindings is None:
        record(cid, title, "FAIL", "مفيش PROTOCOL_BINDINGS في name_slot.py")
        return
    if needle not in docs:
        record(cid, title, "MANUAL", "النص المطلوب مش موجود في البروتوكول: " + needle)
        return
    if key not in bindings:
        record(cid, title, "FAIL", "المفتاح " + key + " مش مصرّح بيه في الكود")
        return
    if bindings[key] == expected:
        record(cid, title, "PASS", repr(expected))
    else:
        record(cid, title, "FAIL", "المتوقع " + repr(expected) + " والموجود " + repr(bindings[key]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", default=DEFAULT_SCRIPT)
    ap.add_argument("--json-out", default=None)
    a = ap.parse_args()

    texts = load_docs()
    missing = [k for k, v in texts.items() if v is None]
    if missing:
        print("خطأ: نصوص البروتوكول مش موجودة: " + ", ".join(missing))
        return 2
    docs = doc_text(texts)

    script_path = os.path.join(ROOT, a.script)
    if not os.path.exists(script_path):
        record("script:exists", "name_slot.py موجود", "FAIL",
               "name_slot.py لسه ما اتكتبش على المسار " + a.script +
               " — مفيش أي بند تاني اتحقق. البروتوكول مقفول، والكود مش موجود.")
        return finish(a)

    src, bindings, tree = load_bindings(script_path)
    record("script:exists", "name_slot.py موجود", "PASS", a.script)
    record("script:bindings", "تصريح PROTOCOL_BINDINGS", "PASS" if bindings is not None else "FAIL",
           "موجود" if bindings is not None else "مفيش تصريح، فمفيش بند قابل للمقارنة")

    # البند ١ — هاشات المدخلات
    check_hashes(texts)

    # البند ٢ — تعريف التوكن والوحدة
    if "label_vs_text_census" in docs:
        if bindings and str(bindings.get("token_normalizer_source", "")).find("label_vs_text_census") >= 0:
            record("token:normalizer", "تعريف التوكن من السكربت المسجل", "PASS", bindings["token_normalizer_source"])
        elif re.search(r"^\s*def\s+norm\s*\(", src, re.M) or re.search(r"^\s*def\s+normalize\s*\(", src, re.M):
            record("token:normalizer", "تعريف التوكن من السكربت المسجل", "FAIL",
                   "الكود بيعرّف تطبيع جديد — البروتوكول بيمنع تطبيع جديد أو معدّل")
        else:
            record("token:normalizer", "تعريف التوكن من السكربت المسجل", "FAIL",
                   "مفيش تصريح بمصدر التطبيع")
    else:
        record("token:normalizer", "تعريف التوكن من السكربت المسجل", "MANUAL", "المرجع مش موجود في نص البروتوكول")

    cmp_string("token:unit", "الوحدة su() من scripts/invariants.py",
               docs, "مخرج `su()` من `scripts/invariants.py`", bindings,
               "unit_function", "su")
    if bindings and "unit_source" in bindings:
        ok = "scripts/invariants.py" in str(bindings["unit_source"]) and "invariants" in src
        record("token:unit_source", "مصدر الوحدة", "PASS" if ok else "FAIL",
               str(bindings.get("unit_source")))
    elif bindings is not None:
        record("token:unit_source", "مصدر الوحدة", "FAIL", "المفتاح unit_source مش مصرّح بيه")

    # البند ٣ — سطر الافتتاح والصفحة المؤهلة
    if "`@` أو `*`" in docs:
        ok = bindings is not None and list(bindings.get("opening_line_prefixes", [])) == ["@", "*"]
        record("opening:prefixes", "بادئات سطر الافتتاح", "PASS" if ok else "FAIL",
               repr(bindings.get("opening_line_prefixes")) if bindings else "مفيش تصريح")
    else:
        record("opening:prefixes", "بادئات سطر الافتتاح", "MANUAL", "النص مش موجود في البروتوكول")
    cmp_string("opening:type", "نوع سطر الافتتاح P", docs, "نوعه `P` وبادئته", bindings,
               "opening_line_type", "P")
    cmp_number("opening:min_tokens", "أقل عدد توكنات في سطر الافتتاح",
               docs, r"سطر افتتاح فيه \*\*([٠-٩]+) توكنات على الأقل\*\*", bindings,
               "min_tokens_opening", "٤ توكنات")
    cmp_number("page:min_prose_tokens", "أقل عدد توكنات متن في الصفحة المؤهلة",
               docs, r"فيها \*\*([٠-٩]+) توكنات متن على الأقل\*\*", bindings,
               "min_tokens_prose", "٤ توكنات")
    cmp_number("page:min_eligible", "أقل عدد صفحات مؤهلة",
               docs, r"الصفحات المؤهلة أقل من ([٠-٩]+)", bindings,
               "min_eligible_pages", "١٠٠")

    # البند ٤ — خانة الاسم وتركيز T1
    cmp_number("slot:rule", "قاعدة خانة الاسم (T2 لو القالب ثبت)",
               docs, r"تركيز T1 ≥ ([٠-٩٫]+)\)، وإلا T1", bindings,
               "name_slot_conc_threshold", "٠٫٤٠")
    cmp_string("conc:formula", "تعريف تركيز(x)", docs,
               "نسبة الصفحات المؤهلة اللي التوكن بتاعها في الموضع x هو النوع الأكثر تكرارًا",
               bindings, "concentration_formula", "share_of_eligible_pages_with_top_type_at_position")

    # البند ٥ — الضابط أ والضابط ب
    cmp_number("control:pos", "الضابط أ — تركيز T3 كمرجع",
               docs, r"تركيز T1 ≥ ([٠-٩]+)× تركيز T3", bindings,
               "A_success_ratio_T3", "٣×")
    cmp_number("control:recipes_min", "الضابط ب — أقل عدد صفحات recipes مؤهلة",
               docs, r"المؤهلة \*\*([٠-٩]+) أو أكتر\*\*", bindings,
               "B_control_min_eligible", "١٠")

    # البند ٦ — عتبات Stage A
    cmp_number("A:success_conc", "Stage A نجاح — تركيز T1",
               docs, r"نجاح:\*\* تركيز T1 ≥ ([٠-٩٫]+)", bindings, "A_success_conc", "٠٫٤٠")
    cmp_number("A:success_recipes", "Stage A نجاح — نسبة recipes",
               docs, r"تركيز T1 ≥ ([٠-٩]+)× تركيز أول توكن في recipes", bindings,
               "A_success_ratio_recipes", "٣×")
    cmp_number("A:fail_conc", "Stage A فشل — تركيز T1",
               docs, r"فشل:\*\* تركيز T1 < ([٠-٩٫]+)", bindings, "A_fail_conc", "٠٫٢٠")
    cmp_number("A:fail_ratio", "Stage A فشل — النسبة",
               docs, r"تركيز T1 < ([٠-٩٫]+)× تركيز T3", bindings, "A_fail_ratio_T3", "١٫٥×")

    # البند ٧ — عتبات Stage A2
    cmp_number("A2:success_D", "Stage A2 نجاح — D(name)",
               docs, r"`D\(name\) ≥ ([٠-٩٫]+)`", bindings, "A2_success_D", "٠٫٧٠")
    cmp_number("A2:fail_D", "Stage A2 فشل — D(name)",
               docs, r"`D\(name\) < ([٠-٩٫]+)`", bindings, "A2_fail_D", "٠٫٥٠")
    cmp_number("A2:fail_ratio", "Stage A2 فشل — النسبة لـD(T3)",
               docs, r"`D\(name\) < ([٠-٩٫]+) × D\(T3\)`", bindings, "A2_fail_ratio", "٠٫٨٠")

    # البند ٨ — عتبات Stage B وخوارزمية السلسلة
    cmp_number("B:min_pairs", "Stage B — أقل عدد أزواج", docs,
               r"`P ≥ ([٠-٩]+)`", bindings, "SB_min_pairs", "٨")
    cmp_number("B:min_chain", "Stage B — أقل طول سلسلة", docs,
               r"`L_max ≥ ([٠-٩]+)`", bindings, "SB_min_chain", "٣")
    cmp_number("B:success_ratio", "Stage B نجاح — L_max ÷ P", docs,
               r"`L_max ÷ P ≥ ([٠-٩٫]+)`", bindings, "SB_success_ratio", "٠٫٦٠")
    cmp_number("B:fail_ratio", "Stage B فشل — L_max ÷ P", docs,
               r"`L_max ÷ P < ([٠-٩٫]+)`", bindings, "SB_fail_ratio", "٠٫٤٠")
    cmp_string("B:rule", "Stage B — أطول سلسلة بس (مفيش اتحاد)", docs,
               "والقاعدة المقفولة هي الأولى: أطول سلسلة بس", bindings,
               "chain_rule", "longest_only")
    if bindings and "chain_function" in bindings:
        fn = bindings["chain_function"]
        if fn in func_names(tree):
            body_ok = re.search(r"\+\s*1", src) is not None
            record("B:chain_function", "دالة السلسلة موجودة والخطوة +١", "PASS" if body_ok else "FAIL",
                   "الدالة " + fn + (" موجودة" if body_ok else " موجودة بس مفيش خطوة +١"))
        else:
            record("B:chain_function", "دالة السلسلة موجودة والخطوة +١", "FAIL", "الدالة " + str(fn) + " مش موجودة")
    elif bindings is not None:
        record("B:chain_function", "دالة السلسلة موجودة والخطوة +١", "FAIL", "المفتاح chain_function مش مصرّح بيه")

    # البند ٩ — تطبيع الاسم
    cmp_string("name:normalization", "قاعدة تطبيع الاسم", docs,
               "توحيد حالة الحروف وحذف المسافات والترقيم", bindings,
               "name_normalization", "lower_strip_space_punct")
    if bindings is not None and bindings.get("name_normalization") == "lower_strip_space_punct":
        uses = re.search(r"lower\(\)", src) and re.search(r"sub\(", src)
        record("name:normalization_impl", "التطبيع متنفذ في الكود", "PASS" if uses else "FAIL",
               "الكود فيه lower() وsub()" if uses else "مفيش أثر لتنفيذ التطبيع (lower + sub)")

    # البند ١٠ — مفيش علامة شغل مؤجل ولا تنفيذ مؤجل في الكود المقارن
    marks = ["TO" + "DO", "FIX" + "ME", "X" * 3, "NotImplemented" + "Error"]
    bad = [w for w in marks if w in src]
    record("code:no_todo", "مفيش علامة شغل مؤجل ولا تنفيذ مؤجل", "FAIL" if bad else "PASS",
           "موجود: " + ", ".join(bad) if bad else "نضيف")

    return finish(a)


def finish(a):
    fails = [r for r in RESULTS if r.status == "FAIL"]
    manual = [r for r in RESULTS if r.status == "MANUAL"]
    passes = [r for r in RESULTS if r.status == "PASS"]
    print("preflight — مقارنة التنفيذ بالبروتوكول")
    print("=" * 60)
    for r in RESULTS:
        print(f"[{r.status:6s}] {r.id:26s} {r.title}" + ((" — " + r.reason) if r.reason else ""))
    print("=" * 60)
    print(f"pass {len(passes)} · fail {len(fails)} · تحقق يدوي مطلوب {len(manual)}")
    if manual:
        print("\nتحقق يدوي مطلوب (مش fail، بس لازم حد يبصّ عليه قبل التشغيل):")
        for r in manual:
            print("  - " + r.id + ": " + r.reason)
    if fails:
        print("\nالحكم: FAIL — مينفعش التشغيل يبدأ.")
    else:
        print("\nالحكم: مفيش fail." + (" فيه بنود يدوية لسه." if manual else " كل البنود الآلية عدّت."))
    if a.json_out:
        json.dump({"results": [r.as_dict() for r in RESULTS],
                   "pass": len(passes), "fail": len(fails), "manual": len(manual)},
                  open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
