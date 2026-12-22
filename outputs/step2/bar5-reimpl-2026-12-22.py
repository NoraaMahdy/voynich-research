#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bar5-reimpl-2026-12-22.py
=========================
إعادة بناء مستقلة لكود «البار الخامس» (spec-bar5.md, 2026-12-21) من المواصفة وحدها.
الكود الأصلي (run_registered5.py / base.py / mdl.py / corp.py) غير موجود في الريبو ولا
في أي فرع، فبُني هذا الملف من نص المواصفة فقط، لا من نسخة من الكود الأصلي.

ماذا يفعل (نفس المواصفة، البنود ٢-٤):
  * تحميل المخطوط ZL3b-n.txt وتقطيعه EVA مع اعتبار ch و sh و ee و ii شكلًا واحدًا.
  * بناء مخزون وحدات بالدمج الجشع داخل الكلمة، المرشح هو أكثر زوج متجاور تكرارًا،
    والدمج يتم فقط لو أنزل طول الوصف الكلي
        L = N * H_unit + Σ_u len(u) * log2(|Σ|)
    حيث N عدد الوحدات، H_unit إنتروبيا الوحدة بالبت، والمجموع تكلفة كتابة القاموس
    بأشكال الأبجدية (|Σ| = حجم مخزون الأشكال في النص).
  * التوقف: أول دمج لا ينزّل L، أو طول الوحدة 6 أشكال، أو 400 دمج.
  * H_shape = إنتروبيا الشكل الأحادية؛ bits_per_shape = H_unit / ℓ؛
    Δ = H_shape - bits_per_shape؛ Δ_frac = Δ / H_shape.

حالة المطابقة مع السجل (results-unit / bar5-results-2026-12-21):
  يطابق المسجّل في عدد الدمج (23) وفي مخزون الوحدات (52) وفي أكبر الوحدات،
  ويختلف في تحميل المخطوط بأربعة أشكال فقط:
        المسجّل 151,247 شكلًا وH_shape = 4.050227 وΔ/H = 0.226619
        هنا     151,251 شكلًا وH_shape = 4.050045 وΔ/H = 0.226532
  الفرق في Δ/H = 0.000087، وسببه الوحيد دالة تحميل المخطوط (أي السطور والكلمات
  التي تُدخل)، لأن كود base.load_manuscript غير متاح. لم يُعدَّل أي شيء في
  الخوارزمية أو المعاملات لكي «يطلع» الرقم المسجّل.

التشغيل:
    python3 bar5-reimpl-2026-12-22.py --manuscript inputs/ZL3b-n.txt
    python3 bar5-reimpl-2026-12-22.py --json
"""
import argparse
import collections
import json
import math
import os
import re
import sys


# ---------------------------------------------------------------- مسارات محمولة
def find_manuscript(arg=None):
    """مسار المخطوط: من --manuscript، وإلا inputs/ZL3b-n.txt صعودًا من مكان السكربت."""
    if arg:
        return arg
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        cand = os.path.join(d, 'inputs', 'ZL3b-n.txt')
        if os.path.exists(cand):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    cand = os.path.join(os.getcwd(), 'inputs', 'ZL3b-n.txt')
    if os.path.exists(cand):
        return cand
    raise SystemExit('manuscript not found: pass --manuscript PATH (default: inputs/ZL3b-n.txt)')


def find_module(filename):
    """مسار سكربت مساعد: مجلد السكربت أولًا، ثم ../step2/."""
    d = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(d, filename),
                 os.path.join(d, '..', 'step2', filename),
                 os.path.join(d, '..', '..', 'step2', filename)):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    raise SystemExit('helper not found: %s (looked in script dir and ../step2/)' % filename)


COMPOUNDS = ['ch', 'sh', 'ee', 'ii']          # المواصفة، البند ٢: هذه المقاطع شكل واحد
MAX_UNIT_LEN = 6                              # أقصى طول وحدة (أشكال)
MAX_MERGES = 400                              # أقصى عدد دمج


# ---------------------------------------------------------------- التحميل
def load_manuscript(path):
    """يقرأ ZL3b-n.txt (IVTFF) ويعيد قائمة كلمات، كل كلمة نص EVA بحروف a-z فقط.

    قواعد التحميل هنا (هي موضع الفرق الأربعة أشكال الوحيد):
      * سطور النص فقط: التي في وسمها حقل من نوع P (فقرات)، مع تجاهل وسوم التعليقات.
      * الوسوم المضمّنة <...> تُحذف.
      * [س:ص] يأخذ البديل الأول، و{...} يُحذف قوساه ويبقى محتواه.
      * الكلمات التي فيها ? تُستبعد (حرف غير مقروء).
      * السطور التي فيها أقل من كلمتين تُستبعد.
      * الكلمات مفصولة بـ . أو , أو مسافة، ثم يُبقى a-z فقط.
    """
    words = []
    for line in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        m = re.match(r'^<([^>]+)>\s*(.*)$', line)
        if not m:
            continue
        tag, body = m.group(1), m.group(2)
        if ',' not in tag:
            continue
        code = tag.split(',', 1)[1].split(',')[0]
        if code[1:2] != 'P':
            continue
        body = re.sub(r'<[^>]*>', '', body)
        body = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', body)
        body = re.sub(r'[{}]', '', body)
        raw = [w for w in re.split(r'[.,\s]+', body) if w and '?' not in w]
        if len(raw) < 2:
            continue
        for w in raw:
            w = re.sub(r'[^a-z]', '', w)
            if w:
                words.append(w)
    return words


def tokenize(word):
    """EVA إلى أشكال، مع ch/sh/ee/ii شكلًا واحدًا."""
    out, i = [], 0
    while i < len(word):
        for c in COMPOUNDS:
            if word.startswith(c, i):
                out.append(c)
                i += len(c)
                break
        else:
            ch = word[i]
            if 'a' <= ch <= 'z':
                out.append(ch)
            i += 1
    return out


# ---------------------------------------------------------------- القياس
def entropy(counter):
    n = sum(counter.values())
    return -sum((v / n) * math.log2(v / n) for v in counter.values())


def measure(words, max_unit_len=MAX_UNIT_LEN, max_merges=MAX_MERGES):
    """قياس البار الخامس على قائمة كلمات (نصوص EVA)."""
    wl = [tokenize(w) for w in words]
    wl = [w for w in wl if w]

    alpha = collections.Counter(u for w in wl for u in w)
    n_shapes = sum(alpha.values())
    stock = len(alpha)
    h_shape = entropy(alpha)
    lg = math.log2(stock)

    def cost(units):
        c = collections.Counter(units)
        n = sum(c.values())
        h = entropy(c)
        return n * h + sum(len(u) * lg for u in c), h, n, c

    cur = wl
    L, H, n, c = cost([u for w in cur for u in w])
    merges = 0
    while merges < max_merges:
        pairs = collections.Counter()
        for w in cur:
            for i in range(len(w) - 1):
                pairs[(w[i], w[i + 1])] += 1
        if not pairs:
            break
        best = pairs.most_common(1)[0][0]
        if len(best[0]) + len(best[1]) > max_unit_len:
            break
        new = []
        for w in cur:
            out, i = [], 0
            while i < len(w):
                if i < len(w) - 1 and w[i] == best[0] and w[i + 1] == best[1]:
                    out.append(best[0] + best[1])
                    i += 2
                else:
                    out.append(w[i])
                    i += 1
            new.append(out)
        units = [u for w in new for u in w]
        L2, H2, n2, c2 = cost(units)
        if L2 < L - 1e-12:                     # الدمج يتم فقط لو أنزل L
            cur, L, H, n, c = new, L2, H2, n2, c2
            merges += 1
        else:
            break

    ell = n_shapes / n
    bits = H / ell
    delta = h_shape - bits
    return {
        'shapes': n_shapes,
        'shape_stock': stock,
        'H_shape': h_shape,
        'units': n,
        'unit_stock': len(c),
        'H_unit': H,
        'ell': ell,
        'bits_per_shape': bits,
        'delta': delta,
        'delta_frac': delta / h_shape,
        'merges': merges,
        'top_units': [u for u, _ in c.most_common(12)],
    }


RECORDED = {
    'shapes': 151247, 'shape_stock': 29, 'H_shape': 4.050227, 'units': 91913,
    'unit_stock': 52, 'H_unit': 5.154455, 'ell': 1.645545,
    'bits_per_shape': 3.132369, 'delta_frac': 0.226619, 'merges': 23,
}

COLS = ['shapes', 'shape_stock', 'H_shape', 'units', 'unit_stock',
        'H_unit', 'ell', 'bits_per_shape', 'delta_frac', 'merges']


def main(argv=None):
    ap = argparse.ArgumentParser(description='إعادة بناء البار الخامس من المواصفة')
    ap.add_argument('--manuscript', help='مسار ZL3b-n.txt (افتراضيًا inputs/ZL3b-n.txt صعودًا من السكربت)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)

    a.manuscript = find_manuscript(a.manuscript)
    words = load_manuscript(a.manuscript)
    r = measure(words)
    r['words'] = len(words)
    r['word_types'] = len(set(words))

    if a.json:
        print(json.dumps({'manuscript': r, 'recorded': RECORDED}, indent=1, ensure_ascii=False))
        return 0

    print('manuscript: %s' % a.manuscript)
    print('words %d · word types %d' % (r['words'], r['word_types']))
    print(' | '.join(COLS))
    print(' | '.join('%.6f' % r[k] if isinstance(r[k], float) else str(r[k]) for k in COLS))
    print('recorded  | ' + ' | '.join('%.6f' % RECORDED[k] if isinstance(RECORDED[k], float) else str(RECORDED[k]) for k in COLS))
    print('top units: ' + ' · '.join(r['top_units']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
