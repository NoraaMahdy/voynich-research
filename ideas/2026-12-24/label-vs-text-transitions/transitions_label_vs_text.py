#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""انتقالات EVA داخل الكلمة: label مقابل النص المتصل — نفس قسم، بضبط الطول.

التصميم مقفول في prereg.md في نفس المجلد، ومكتوب ومودَع قبل أي تشغيل.
لا توليد نص من المخطوط، ولا تعديل على inputs/. قراءة وحساب بس.

التشغيل من جذر المستودع:
    python3 ideas/2026-12-24/label-vs-text-transitions/transitions_label_vs_text.py

المخرجات (بايتات ثابتة: بلا وقت تشغيل، بلا مسارات مطلقة، مفاتيح مرتّبة):
    ideas/2026-12-24/label-vs-text-transitions/result.json
"""
import csv
import hashlib
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

ZL = 'inputs/ZL3b-n.txt'
MAP = 'inputs/section-map-pages.csv'
OUT = 'ideas/2026-12-24/label-vs-text-transitions/result.json'

SECTIONS = ['astronomical', 'biological', 'cosmological', 'pharmaceutical']
NPERM = 9999
SEED = 20261224
MIN_LABEL_TRANS = 200      # شرط الأهلية: انتقالات داخليّة فعليّة في كلمات label
ALPHA = 0.01               # عتبة p
Q99_INDEX = int(0.99 * NPERM)   # 9899 at 9999 permutations

# نفس تعبيرات label_vs_text_census.py / load_zl بالحرف
RE_TAG = re.compile(r"^<([^>]+)>\s*(.*)$")
RE_OPT = re.compile(r"\[([^:\]]*):[^\]]*\]")
RE_BRACE = re.compile(r"\{[^}]*\}")
RE_ANGLE = re.compile(r"<[^>]*>")
RE_ATNUM = re.compile(r"@\d+;?")
RE_DIGIT = re.compile(r"\d+")
RE_SEP = re.compile(r"[.,\-]")
RE_PUNCT = re.compile(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]")
RE_CODE = re.compile(r"^[@+*=~&/]([A-Za-z])")
RE_L = re.compile(r"\$L=([A-Za-z])")

FAMILY = {'P': 'running', 'L': 'label', 'C': 'circular', 'R': 'radial'}

# تعريف الوحدة: scripts/invariants.py::su بالحرف
LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")


def su(w):
    out = []
    i = 0
    while i < len(w):
        for g in LIG:
            if w.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(w[i])
            i += 1
    return tuple(out)


def norm_tokens(body):
    b = RE_OPT.sub(r"\1", body)
    b = RE_BRACE.sub("", b)
    b = RE_ANGLE.sub("", b)
    b = RE_ATNUM.sub("", b)
    b = RE_DIGIT.sub("", b)
    b = RE_SEP.sub(" ", b)
    b = RE_PUNCT.sub("", b)
    return " ".join(b.split()).split()


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def parse():
    page_section = {}
    with open(MAP, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            page_section[row['page'].strip()] = row['section'].strip()

    page_l = {}
    recs = []   # (page, family, currier-language, units-tuple)
    with open(ZL, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = RE_TAG.match(line.rstrip('\n'))
            if not m:
                continue
            tag, body = m.groups()
            if ',' not in tag:
                ml = RE_L.search(body)
                if ml:
                    page_l[tag.strip()] = ml.group(1).upper()
                continue
            locus_id, code = tag.rsplit(',', 1)
            mc = RE_CODE.match(code.strip())
            if not mc:
                continue
            fam = FAMILY.get(mc.group(1).upper())
            if fam is None:
                continue
            page = locus_id.split('.')[0]
            for tok in norm_tokens(body):
                recs.append((page, fam, page_l.get(page), su(tok)))
    return page_section, recs


def trans_counter(words):
    c = Counter()
    for u in words:
        for i in range(len(u) - 1):
            c[(u[i], u[i + 1])] += 1
    return c


def n_trans(words):
    return sum(len(u) - 1 for u in words if len(u) > 1)


def entropy_bits(counts, n):
    s = 0.0
    for v in counts.values():
        if v > 0:
            p = v / n
            s -= p * math.log2(p)
    return s


def js_distance_naive(lc, tc):
    """حساب مباشر كامل — يُستخدم للتحقق من الحساب السريع."""
    tl = sum(lc.values())
    tq = sum(tc.values())
    keys = set(lc) | set(tc)
    p = {k: lc.get(k, 0) / tl for k in keys}
    q = {k: tc.get(k, 0) / tq for k in keys}
    m = {k: (p[k] + q[k]) / 2.0 for k in keys}
    jsd = entropy_bits(m, 1) - (entropy_bits(p, 1) + entropy_bits(q, 1)) / 2.0
    if jsd < 0.0:
        jsd = 0.0
    return math.sqrt(jsd), jsd


class JSEngine(object):
    """حساب JS بالتصحيح على حامل الـlabel فقط.

    t = مجموع عدّ الانتقالات (label + نص متصل) في الطبقات المؤهلة، TQ = مجموع عدّ النص المتصل.
    التوزيعان الأساسيان Q0 = t/TQ و M0 = t/(2*TQ) ثابتان، فالفرق عن المرصود محصور في
    مفاتيح الـlabel. الهوية الجبرية تتحقق مقابل الحساب المباشر في analyse_cell.
    """

    def __init__(self, total_counts, tq):
        self.t = dict(total_counts)
        self.tq = float(tq)
        self.bq = {}
        self.bm = {}
        hq0 = 0.0
        hm0 = 0.0
        for k, c in self.t.items():
            q0 = c / self.tq
            a = q0 * math.log2(q0)
            self.bq[k] = a
            hq0 -= a
            m0 = c / (2.0 * self.tq)
            b = m0 * math.log2(m0)
            self.bm[k] = b
            hm0 -= b
        self.hq0 = hq0
        self.hm0 = hm0

    def distance(self, lc, tl):
        tl = float(tl)
        hp = 0.0
        hq = self.hq0
        hm = self.hm0
        t = self.t
        tq = self.tq
        for k, v in lc.items():
            p = v / tl
            hp -= p * math.log2(p)
            c = t[k]
            q = (c - v) / tq
            hq += self.bq[k] - (q * math.log2(q) if q > 0.0 else 0.0)
            m = (p + q) / 2.0
            hm += self.bm[k] - (m * math.log2(m) if m > 0.0 else 0.0)
        jsd = hm - (hp + hq) / 2.0
        if jsd < 0.0:
            jsd = 0.0
        return math.sqrt(jsd), jsd


def cell_seed(cell_id):
    h = hashlib.sha256(("%d|%s" % (SEED, cell_id)).encode('utf-8')).hexdigest()
    return int(h[:16], 16)


def analyse_cell(cell_id, label_words, text_words):
    """خلية واحدة: قسم واحد، أو (قسم × لغة كورييه) في القراءة الثانوية."""
    lab_all = len(label_words)
    txt_all = len(text_words)
    lab_tokens = lab_all
    lab_trans_all = n_trans(label_words)
    txt_trans_all = n_trans(text_words)

    cell = {
        'cell': cell_id,
        'label_words': lab_all,
        'label_transitions_total': lab_trans_all,
        'text_words': txt_all,
        'text_transitions_total': txt_trans_all,
        'eligible': lab_trans_all >= MIN_LABEL_TRANS,
    }
    if not cell['eligible']:
        cell['status'] = 'not_testable'
        cell['reason'] = 'label_transitions_below_%d' % MIN_LABEL_TRANS
        return cell

    strata = defaultdict(lambda: {'label': [], 'text': []})
    for w in label_words:
        strata[len(w)]['label'].append(w)
    for w in text_words:
        strata[len(w)]['text'].append(w)

    elig_strata = []
    excl_lab = 0
    excl_lab_trans = 0
    excl_txt = 0
    excl_txt_trans = 0
    for ln in sorted(strata):
        s = strata[ln]
        if ln >= 2 and s['label'] and s['text']:
            elig_strata.append(ln)
        else:
            excl_lab += len(s['label'])
            excl_lab_trans += n_trans(s['label'])
            excl_txt += len(s['text'])
            excl_txt_trans += n_trans(s['text'])

    lab_used = [w for ln in elig_strata for w in strata[ln]['label']]
    txt_used = [w for ln in elig_strata for w in strata[ln]['text']]

    lc = trans_counter(lab_used)
    tc = trans_counter(txt_used)
    tl = sum(lc.values())
    tq = sum(tc.values())

    cell.update({
        'status': 'testable',
        'eligible_strata': elig_strata,
        'strata': [
            {'units': ln,
             'label_words': len(strata[ln]['label']),
             'text_words': len(strata[ln]['text']),
             'label_transitions': n_trans(strata[ln]['label']),
             'text_transitions': n_trans(strata[ln]['text'])}
            for ln in elig_strata
        ],
        'label_words_used': len(lab_used),
        'label_transitions_used': tl,
        'text_words_used': len(txt_used),
        'text_transitions_used': tq,
        'label_words_excluded_length': excl_lab,
        'label_transitions_excluded_length': excl_lab_trans,
        'text_words_excluded_length': excl_txt,
        'text_transitions_excluded_length': excl_txt_trans,
        'label_transition_types': len(lc),
        'text_transition_types': len(tc),
    })

    if tl == 0 or tq == 0:
        cell['status'] = 'not_testable'
        cell['reason'] = 'empty_transition_distribution'
        return cell

    total = Counter(lc)
    total.update(tc)
    engine = JSEngine(total, tq)

    obs_dist, obs_jsd = engine.distance(lc, tl)
    nv_dist, nv_jsd = js_distance_naive(lc, tc)
    cell['js_distance'] = round(obs_dist, 6)
    cell['js_divergence_bits'] = round(obs_jsd, 6)
    cell['check_observed_vs_naive'] = abs(obs_dist - nv_dist) <= 1e-12

    # ---- الضابط: إعادة تعيين التسمية داخل كل طبقة طول ----
    pools = []
    for ln in elig_strata:
        words = list(strata[ln]['label']) + list(strata[ln]['text'])
        bigrams = [[(w[i], w[i + 1]) for i in range(len(w) - 1)] for w in words]
        pools.append({'n': len(words), 'k': len(strata[ln]['label']),
                      'words': words, 'bigrams': bigrams})
    # تحقق: الاختيار المرصود يعطي نفس عدّ الـlabel
    check = Counter()
    for p in pools:
        for i in range(p['k']):
            for pr in p['bigrams'][i]:
                check[pr] += 1
    cell['check_selection_matches_observed'] = (check == lc)

    rng = random.Random(cell_seed(cell_id))
    null = []
    for _ in range(NPERM):
        lcp = {}
        for p in pools:
            for i in rng.sample(range(p['n']), p['k']):
                for pr in p['bigrams'][i]:
                    lcp[pr] = lcp.get(pr, 0) + 1
        null.append(engine.distance(lcp, tl)[0])

    # تحقق الحساب السريع مقابل المباشر على أول ٣ تباديل
    ok3 = True
    rng2 = random.Random(cell_seed(cell_id))
    for _ in range(3):
        lcp = {}
        for p in pools:
            for i in rng2.sample(range(p['n']), p['k']):
                for pr in p['bigrams'][i]:
                    lcp[pr] = lcp.get(pr, 0) + 1
        fast = engine.distance(lcp, tl)[0]
        tcp = Counter({k: total[k] - lcp.get(k, 0) for k in total})
        slow, _j = js_distance_naive(lcp, tcp)
        if abs(fast - slow) > 1e-12:
            ok3 = False
    cell['check_null_vs_naive'] = ok3

    ge = sum(1 for x in null if x >= obs_dist)
    p_value = (1.0 + ge) / (NPERM + 1.0)
    srt = sorted(null)
    q99 = srt[Q99_INDEX]
    cell.update({
        'n_permutations': NPERM,
        'null_ge_observed': ge,
        'p_value': round(p_value, 6),
        'p_numerator': 1 + ge,
        'p_denominator': NPERM + 1,
        'null_q99': round(q99, 6),
        'null_median': round(srt[NPERM // 2], 6),
        'null_max': round(srt[-1], 6),
        'passes_p': p_value <= ALPHA,
        'passes_q99': obs_dist >= q99,
    })
    cell['success'] = bool(cell['passes_p'] and cell['passes_q99'])
    return cell


def main():
    for p in (ZL, MAP):
        if not os.path.exists(p):
            sys.stderr.write('run from the repository root: %s not found\n' % p)
            return 2

    page_section, recs = parse()

    # تجميع كلمات كل قسم
    per_section = {}
    cr_lines = defaultdict(lambda: {'circular_lines': 0, 'circular_words': 0,
                                    'radial_lines': 0, 'radial_words': 0})
    for sec in SECTIONS:
        per_section[sec] = {'label': [], 'text': []}

    seen_lines = set()
    for page, fam, q, units in recs:
        sec = page_section.get(page)
        if sec not in per_section:
            continue
        if fam in ('label', 'running'):
            per_section[sec]['label' if fam == 'label' else 'text'].append((q, units))
        else:
            key = 'circular' if fam == 'circular' else 'radial'
            cr_lines[sec][key + '_words'] += 1

    # عدّ أسطر C/R (على مستوى السطر، مش الكلمة) — إعادة قراءة مستقلة
    line_fam = []
    with open(ZL, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = RE_TAG.match(line.rstrip('\n'))
            if not m:
                continue
            tag, body = m.groups()
            if ',' not in tag:
                continue
            locus_id, code = tag.rsplit(',', 1)
            mc = RE_CODE.match(code.strip())
            if not mc:
                continue
            fam = FAMILY.get(mc.group(1).upper())
            if fam is None:
                continue
            line_fam.append((locus_id.split('.')[0], fam))
    for page, fam in line_fam:
        sec = page_section.get(page)
        if sec not in per_section:
            continue
        if fam == 'circular':
            cr_lines[sec]['circular_lines'] += 1
        elif fam == 'radial':
            cr_lines[sec]['radial_lines'] += 1

    cells = []
    for sec in SECTIONS:
        lw = [u for (_q, u) in per_section[sec]['label']]
        tw = [u for (_q, u) in per_section[sec]['text']]
        c = analyse_cell(sec, lw, tw)
        c['circular_lines'] = cr_lines[sec]['circular_lines']
        c['circular_words'] = cr_lines[sec]['circular_words']
        c['radial_lines'] = cr_lines[sec]['radial_lines']
        c['radial_words'] = cr_lines[sec]['radial_words']
        cells.append(c)

    # ---- قراءة ثانوية: قسم × لغة كورييه (قاعدة الفريق ٧) ----
    secondary = []
    missing = []
    for sec in SECTIONS:
        groups = sorted({l for (l, _u) in per_section[sec]['label'] + per_section[sec]['text']
                         if l is not None})
        by_group = {}
        for l in groups:
            by_group[l] = {
                'label': [u for (ll, u) in per_section[sec]['label'] if ll == l],
                'text': [u for (ll, u) in per_section[sec]['text'] if ll == l],
            }
        for l in groups:
            cid = '%s|L=%s' % (sec, l)
            c = analyse_cell(cid, by_group[l]['label'], by_group[l]['text'])
            c['section'] = sec
            c['currier'] = l
            secondary.append(c)
        sec_missing = {
            'section': sec,
            'label_words_without_currier': sum(1 for (l, _u) in per_section[sec]['label'] if l is None),
            'text_words_without_currier': sum(1 for (l, _u) in per_section[sec]['text'] if l is None),
        }
        missing.append(sec_missing)

    success_cells = [c['cell'] for c in cells if c.get('success')]
    eligible_cells = [c['cell'] for c in cells if c.get('status') == 'testable']
    if len(eligible_cells) < 2:
        verdict = 'inconclusive'
    elif len(success_cells) >= 2:
        verdict = 'difference'
    else:
        verdict = 'no_evidence'

    out = {
        'design': 'prereg.md in this folder (committed before the run)',
        'params': {
            'sections': SECTIONS,
            'n_permutations': NPERM,
            'seed': SEED,
            'seed_derivation': 'int(sha256("<seed>|<cell_id>").hexdigest()[:16], 16)',
            'min_label_transitions': MIN_LABEL_TRANS,
            'alpha': ALPHA,
            'q99_index': Q99_INDEX,
            'statistic': 'Jensen-Shannon distance in bits (sqrt of JSD), label vs length-matched running text',
            'unit': 'glyph unit from scripts/invariants.py::su; word = EVA token after norm_tokens',
        },
        'inputs': {
            'inputs/ZL3b-n.txt': sha256(ZL),
            'inputs/section-map-pages.csv': sha256(MAP),
            'scripts/invariants.py': sha256('scripts/invariants.py'),
            'ideas/2026-12-24/label-vs-text-transitions/prereg.md': sha256(
                'ideas/2026-12-24/label-vs-text-transitions/prereg.md'),
        },
        'cells': cells,
        'secondary_currier': secondary,
        'secondary_words_without_currier': missing,
        'verdict': verdict,
        'success_cells': success_cells,
        'eligible_cells': eligible_cells,
    }

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write('\n')

    # ملخص على الشاشة
    for c in cells:
        print('%-15s status=%-12s label_words=%-4d label_trans=%-4d text_words=%-5d '
              'excl_label=%-4d js=%s p=%s q99=%s success=%s' % (
                  c['cell'], c.get('status'), c['label_words'], c['label_transitions_total'],
                  c['text_words'], c.get('label_words_excluded_length', -1),
                  c.get('js_distance'), c.get('p_value'), c.get('null_q99'),
                  c.get('success')))
    for c in secondary:
        print('  [secondary] %-22s status=%-12s label_trans=%-4d js=%s p=%s success=%s' % (
            c['cell'], c.get('status'), c['label_transitions_total'],
            c.get('js_distance'), c.get('p_value'), c.get('success')))
    print('verdict:', verdict, '| success cells:', success_cells, '| eligible:', eligible_cells)
    print('sha256 result.json:', sha256(OUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
