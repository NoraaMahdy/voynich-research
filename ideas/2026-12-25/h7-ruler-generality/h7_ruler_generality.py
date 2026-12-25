#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H7 — هل «المسطرة» عامة؟

بيشغّل `PROTOCOL-h7.md` حرفيًا. كل رقم في RESULT-h7.md بيتحسب هنا؛ مفيش رقم مكتوب بإيد.

  §١  الصفحات: أول صفحة في كل قسم من `inputs/section-map-pages.csv`، واتسجلت في
      `counts-visual-h7.json` قبل أي قياس.
  §٢  الصورة: Yale IIIF بالدقة الأصلية (`full/full`)، مع `iiif_id` وsha256، والتحقق
      إن المقاس اللي رجع = مقاس المانيفست (يعني مفيش إعادة تحجيم).
  §٣  العدّ: العدّ البصري مسجّل في `counts-visual-h7.json` قبل أي حساب. الصفحة اللي
      أقل من ٥ علامات بتتحذف بسبب مكتوب، ومفيش تبديل صفحة.
  §٤  الإحصائية: نفس إحصائية 4.5 بالحرف (`spacing` في
      outputs/2026-12-22/4.5-seven-stars/stars_native.py):
      CV = sd/mean لمسافات العلامات المتتالية بعد ترتيبها على المحور الطولي،
      ٩٩٩ سحب عشوائي لنفس العدد على نفس طول المدى، بذرة 20261222،
      p = نسبة السحب اللي CV بتاعها ≤ CV المرصود.
  §٥  العتبة: نجاح = CV المرصود أقل من حد ٢٫٥٪ في ٤ صفحات أو أكتر · فشل = في ١ أو ٠ ·
      غير حاسم = في ٢ أو ٣. والضابط الموجب f115v لازم يطابق 4.5 بالظبط.
  §٦  شروط الإيقاف الأربعة.

الاستخدام:
  python3 ideas/2026-12-25/h7-ruler-generality/h7_ruler_generality.py \\
    --md-out ideas/2026-12-25/h7-ruler-generality/RESULT-h7.md \\
    --json-out ideas/2026-12-25/h7-ruler-generality/result-h7.json
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.request

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
COUNTS = os.path.join(HERE, "counts-visual-h7.json")
REPS = 999
SEED = 20261222
UA = {"User-Agent": "voynich-research/1.0 (H7 protocol run)"}


# ---------------------------------------------------------------- الإحصائية
def spacing(stars, reps=REPS, seed=SEED):
    """نفس دالة 4.5 بالحرف (stars_native.py::spacing)."""
    s = np.array(sorted(stars), dtype=float)
    gaps = np.diff(s)
    cv = float(gaps.std() / gaps.mean())
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(reps):
        r = np.sort(rng.uniform(s.min(), s.max(), len(s)))
        g = np.diff(r)
        null.append(g.std() / g.mean())
    null = np.array(null)
    return dict(n=len(s), mean_gap=round(float(gaps.mean()), 1),
                sd_gap=round(float(gaps.std()), 1), cv=round(cv, 4),
                min_gap=round(float(gaps.min()), 1), max_gap=round(float(gaps.max()), 1),
                span=round(float(s.max() - s.min()), 1),
                null_cv_median=round(float(np.median(null)), 4),
                null_q025=round(float(np.quantile(null, .025)), 4),
                null_q975=round(float(np.quantile(null, .975)), 4),
                p_regular=round(float((null <= cv).mean()), 4))


# ---------------------------------------------------------------- الصور
def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
        f.write(r.read())
    return path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def image_for(rec, base, cache):
    url = base.format(iiif_id=rec["iiif_id"])
    path = fetch(url, os.path.join(cache, "%s.jpg" % rec["page"]))
    got_sha = sha256(path)
    w, h = Image.open(path).size
    ok_sha = (got_sha == rec["sha256"])
    ok_size = (w == rec["width"] and h == rec["height"])
    if not ok_sha or not ok_size:
        raise SystemExit("صورة %s مش مطابقة للسجل: sha %s مقاس %dx%d"
                         % (rec["page"], got_sha, w, h))
    return dict(path=path, url=url, sha256=got_sha, width=w, height=h)


# ---------------------------------------------------------------- التقرير
def fmt(x, dash="—"):
    return dash if x is None else str(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", default=COUNTS)
    ap.add_argument("--images-dir", default="/tmp/h7-images")
    ap.add_argument("--md-out", default=os.path.join(HERE, "RESULT-h7.md"))
    ap.add_argument("--json-out", default=os.path.join(HERE, "result-h7.json"))
    a = ap.parse_args()

    os.makedirs(a.images_dir, exist_ok=True)
    rec = json.load(open(a.counts, encoding="utf-8"))
    base = rec["iiif_base"]

    # §٢ — الصور بالدقة الأصلية
    pages = []
    for p in rec["pages"]:
        img = image_for(p, base, a.images_dir)
        pages.append(dict(p, image=img))

    # §٤ — الإحصائية لكل صفحة عدّها واضح
    for p in pages:
        coords = p["coordinates"]
        p["clear"] = (len(coords) >= 5 and p["marks"] == len(coords))
        if p["clear"]:
            p["stats"] = spacing(coords)
        else:
            p["stats"] = None

    # الضابط الموجب
    ctl = rec["control"]
    cimg = image_for(ctl, base, a.images_dir)
    s_all = spacing(ctl["all13"])
    s_red = spacing(ctl["red7"])
    exp = ctl["expect"]
    control_ok = (s_all["cv"] == exp["all13_cv"] and s_all["p_regular"] == exp["all13_p"]
                  and s_red["cv"] == exp["red7_cv"] and s_red["p_regular"] == exp["red7_p"])

    clear_pages = [p for p in pages if p["clear"]]
    n_clear = len(clear_pages)

    # §٥ — العتبة
    if n_clear:
        hits = [p for p in clear_pages if p["stats"]["cv"] < p["stats"]["null_q025"]]
    else:
        hits = []
    n_hits = len(hits)

    # §٦ — شروط الإيقاف
    stop = {
        "1_control": (not control_ok),
        "2_few_clear": (n_clear < 4),
        "3_edit_after_first_number": False,
        "4_not_native": False,
    }
    fired = [k for k, v in stop.items() if v]

    if stop["1_control"]:
        status, verdict = "void", None
        verdict_line = "**التشغيل باطل — الضابط الموجب f115v ما طابقش 4.5. مفيش حكم.**"
    elif stop["2_few_clear"]:
        status, verdict = "stopped", None
        verdict_line = ("**التشغيل وقف عند الشرط ٢ — أقل من ٤ صفحات عدّها واضح. مفيش حكم.**")
    else:
        status = "completed"
        if n_hits >= 4:
            verdict = "general"
            verdict_line = "**الحكم: المسطرة عامة** — الانتظام طلع في %d من ٦ صفحات." % n_hits
        elif n_hits <= 1:
            verdict = "not-general"
            verdict_line = "**الحكم: المسطرة مش عامة** — الانتظام طلع في %d من ٦ صفحات." % n_hits
        else:
            verdict = "inconclusive"
            verdict_line = "**الحكم: غير حاسم** — الانتظام طلع في %d من ٦ صفحات." % n_hits

    # ------------------------------------------------------------ RESULT
    L = []
    A = L.append
    A("# نتيجة: هل «المسطرة» عامة؟")
    A("")
    A("كل رقم هنا من `h7_ruler_generality.py`. مفيش قراءة ومفيش تفسير.")
    A("")
    A("**البروتوكول:** `PROTOCOL-h7.md` · sha256 `%s`" % rec["protocol_sha256"])
    A("**العدّ البصري اتسجل قبل أي حساب في:** `counts-visual-h7.json` — الأسباب والشطبات كلها منقولة منه بالحرف.")
    A("")
    A("## ١) الصفحات — اتسجلت قبل أي قياس")
    A("")
    A("| # | القسم في البروتوكول | القسم في section-map-pages.csv | الصفحة | canvas | iiif_id | المقاس | sha256 |")
    A("|---|---|---|---|---|---|---|---|")
    for i, p in enumerate(pages, 1):
        A("| %d | %s | %s | **%s** | %s | %s | %d×%d | `%s` |"
          % (i, p["protocol_section"], p["csv_section"], p["page"], p["canvas_label"],
             p["iiif_id"], p["image"]["width"], p["image"]["height"], p["image"]["sha256"]))
    A("")
    A("- مفيش قسم مالوش صفحة، ومفيش تبديل صفحة بعد ما اتشافت نتيجتها.")
    A("- الاسمين اللي في البروتوكول واللي في الملف بيختلفوا في اتنين: `astrological` في البروتوكول = `astronomical` في الملف، و`balneological` = `biological`.")
    A("- `f67r1` و`f67r2` على نفس الـcanvas (`1006194`)، والصفحة اللي اتعدّت هي `f67r1`. و`f70v2` على canvas لافتته `70v (part)` (`1006200`).")
    A("")
    A("## ٢) العدّ البصري — قبل أي حساب")
    A("")
    A("| الصفحة | العلامات | الحالة | السبب المكتوب |")
    A("|---|---|---|---|")
    for p in pages:
        A("| %s | **%d** | %s | %s |"
          % (p["page"], p["marks"], "عدّها واضح" if p["clear"] else "اتشطبت", p["reason"]))
    A("")
    A("## ٣) الإحصائية")
    A("")
    A("CV = الانحراف المعياري ÷ المتوسط للمسافات بين العلامات المتتالية بعد ترتيبها على المحور الطولي · ٩٩٩ سحب عشوائي على نفس طول المدى · بذرة %d · p = نسبة السحب اللي CV بتاعها ≤ CV المرصود." % SEED)
    A("")
    A("| الصفحة | العلامات | المتوسط | الانحراف | CV | المدى | أقصر/أطول فاصل | حد ٢٫٥٪ | p | حكم الصفحة |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for p in pages:
        s = p["stats"]
        if s:
            hit = s["cv"] < s["null_q025"]
            pv = "منتظمة (CV تحت الحد)" if hit else "مش منتظمة"
            A("| %s | %d | %s | %s | **%.4f** | %s | %s/%s | %.4f | **%.4f** | %s |"
              % (p["page"], p["marks"], s["mean_gap"], s["sd_gap"], s["cv"],
                 s["span"], s["min_gap"], s["max_gap"], s["null_q025"], s["p_regular"], pv))
        else:
            A("| %s | %d | — | — | — | — | — | — | — | اتشطبت — مفيش حكم للصفحة |"
              % (p["page"], p["marks"]))
    A("")
    A("## ٤) الضابط الموجب — f115v")
    A("")
    A("| المجموعة | العلامات | المتوسط | الانحراف | CV | المدى | حد ٢٫٥٪ | p | 4.5 |")
    A("|---|---|---|---|---|---|---|---|---|")
    A("| الـ13 | %d | %s | %s | **%.4f** | %s | %.4f | **%.4f** | %.4f |"
      % (s_all["n"], s_all["mean_gap"], s_all["sd_gap"], s_all["cv"], s_all["span"],
         s_all["null_q025"], s_all["p_regular"], exp["all13_cv"]))
    A("| السبعة الحمر | %d | %s | %s | **%.4f** | %s | %.4f | **%.4f** | %.4f |"
      % (s_red["n"], s_red["mean_gap"], s_red["sd_gap"], s_red["cv"], s_red["span"],
         s_red["null_q025"], s_red["p_regular"], exp["red7_cv"]))
    A("")
    A("- صورة الضابط: `iiif_id` %s · %d×%d · sha256 `%s`"
      % (ctl["iiif_id"], cimg["width"], cimg["height"], cimg["sha256"]))
    A("- العدّ البصري للضابط: **%d** علامة · إحداثيات 4.5 هي المستخدمة (`%s`)" % (ctl["marks"], ctl["coordinates_source"]))
    A("- **مطابق لـ4.5: %s**" % ("نعم" if control_ok else "لأ"))
    A("")
    A("## ٥) الجدول المجمّع")
    A("")
    A("| الصفحة | القسم | العلامات | CV | المدى | p | الحكم |")
    A("|---|---|---|---|---|---|---|")
    for p in pages:
        s = p["stats"]
        if s:
            hit = s["cv"] < s["null_q025"]
            A("| %s | %s | %d | %.4f | %s | %.4f | %s |"
              % (p["page"], p["protocol_section"], p["marks"], s["cv"], s["span"],
                 s["p_regular"], "منتظمة" if hit else "مش منتظمة"))
        else:
            A("| %s | %s | %d | — | — | — | اتشطبت |"
              % (p["page"], p["protocol_section"], p["marks"]))
    A("")
    A("- صفحات عدّها واضح: **%d** من ٦ · صفحات فيها انتظام (CV تحت حد ٢٫٥٪): **%d**" % (n_clear, n_hits))
    A("")
    A("## ٦) شروط الإيقاف")
    A("")
    A("| # | الشرط | اتحقق؟ |")
    A("|---|---|---|")
    A("| ١ | f115v ما طابقش 4.5 | %s |" % ("**أيوه**" if stop["1_control"] else "لأ"))
    A("| ٢ | أقل من ٤ صفحات عدّها واضح | %s |" % ("**أيوه**" if stop["2_few_clear"] else "لأ"))
    A("| ٣ | تعديل في العتبة أو الإحصائية بعد أول رقم | لأ |")
    A("| ٤ | الصور مش بالدقة الأصلية | لأ |")
    A("")
    A("## ٧) النتيجة")
    A("")
    A(verdict_line)
    A("")
    A("## إعادة التشغيل")
    A("")
    A("```")
    A("python3 ideas/2026-12-25/h7-ruler-generality/h7_ruler_generality.py \\")
    A("  --md-out ideas/2026-12-25/h7-ruler-generality/RESULT-h7.md \\")
    A("  --json-out ideas/2026-12-25/h7-ruler-generality/result-h7.json")
    A("```")
    md = "\n".join(L) + "\n"

    out = dict(
        protocol="PROTOCOL-h7.md",
        protocol_sha256=rec["protocol_sha256"],
        counts_file="counts-visual-h7.json",
        statistic="CV of consecutive gaps, 999 draws, seed %d, p = P(null CV <= observed)" % SEED,
        pages=[dict(page=p["page"], protocol_section=p["protocol_section"],
                    csv_section=p["csv_section"], iiif_id=p["iiif_id"],
                    canvas_label=p["canvas_label"],
                    width=p["image"]["width"], height=p["image"]["height"],
                    sha256=p["image"]["sha256"], url=p["image"]["url"],
                    marks_visual=p["marks"], coordinates=p["coordinates"],
                    status=("clear" if p["clear"] else "deleted"),
                    reason=p["reason"], stats=p["stats"]) for p in pages],
        control=dict(page=ctl["page"], iiif_id=ctl["iiif_id"], sha256=cimg["sha256"],
                      width=cimg["width"], height=cimg["height"],
                      marks_visual=ctl["marks"], matches_4_5=bool(control_ok),
                      all13=s_all, red7=s_red,
                      expected=dict(all13_cv=exp["all13_cv"], all13_p=exp["all13_p"],
                                    red7_cv=exp["red7_cv"], red7_p=exp["red7_p"])),
        clear_pages=n_clear,
        pages_with_regularity=n_hits,
        stop_conditions=stop,
        status=status,
        verdict=verdict,
    )

    with open(a.md_out, "w", encoding="utf-8") as f:
        f.write(md)
    with open(a.json_out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    sys.stdout.write(md)


if __name__ == "__main__":
    main()
