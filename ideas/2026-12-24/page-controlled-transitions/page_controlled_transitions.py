#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ضبط الصفحة: انتقالات EVA داخل الكلمة — label مقابل النص المتصل جوه نفس الصفحة.

التصميم مقفول في prereg.md في نفس المجلد، ومكتوب ومودَع قبل أي تشغيل.
لا توليد نص من المخطوط، ولا تعديل على inputs/. قراءة وحساب بس.

التشغيل من جذر المستودع:
    python3 ideas/2026-12-24/page-controlled-transitions/page_controlled_transitions.py

المخرجات (بايتات ثابتة: بلا وقت تشغيل، بلا مسارات مطلقة، مفاتيح مرتّبة):
    ideas/2026-12-24/page-controlled-transitions/result.json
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
OUT = 'ideas/2026-12-24/page-controlled-transitions/result.json'
PREREG = 'ideas/2026-12-24/page-controlled-transitions/prereg.md'

NPERM = 9999
SEED = 20261224
MIN_TRANS = 20              # شرط الأهلية: ٢٠ انتقال داخلي في كل جهة، لكل صفحة
ALPHA = 0.01
Q99_INDEX = int(0.99 * NPERM)   # 9899 صفريّ الفهرس على ٩٩٩٩ قيمة
MIN_PAGES = 5               # أقل من كده = غير حاسم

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

FAMILY = {'P': 'text', 'L': 'label', 'C': 'circular', 'R': 'radial'}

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

    per_page = defaultdict(lambda: {'label': [], 'text': []})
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
            if fam not in ('label', 'text'):   # C و R مستبعدين من الأول
                continue
            page = locus_id.split('.')[0]
            for tok in norm_tokens(body):
                per_page[page][fam].append(su(tok))
    return page_section, per_page


def n_trans(words):
    return sum(len(u) - 1 for u in words)


def bigrams(u):
    return [(u[i], u[i + 1]) for i in range(len(u) - 1)]


def js_distance(lcounts, total, tl):
    """مسافة JS بين توزيع الـlabel (lcounts) والنص المتصل (total - lcounts)."""
    tq = float(sum(total) - tl)
    tl = float(tl)
    hp = 0.0
    hq = 0.0
    hm = 0.0
    for i in range(len(total)):
        l = lcounts[i]
        p = l / tl
        q = (total[i] - l) / tq
        m = (p + q) / 2.0
        if p > 0.0:
            hp -= p * math.log2(p)
        if q > 0.0:
            hq -= q * math.log2(q)
        if m > 0.0:
            hm -= m * math.log2(m)
    jsd = hm - (hp + hq) / 2.0
    if jsd < 0.0:
        jsd = 0.0
    return math.sqrt(jsd), jsd


def js_distance_independent(lc, tc):
    """حساب مستقل تمامًا (قاموسين + دالة إنتروبيا) — للتحقق من الحساب السريع."""
    tl = float(sum(lc.values()))
    tq = float(sum(tc.values()))
    if tl == 0.0 or tq == 0.0:
        return None
    keys = set(lc) | set(tc)

    def ent(counts, n):
        s = 0.0
        for k in keys:
            v = counts.get(k, 0)
            if v > 0:
                p = v / n
                s -= p * math.log2(p)
        return s

    hp = ent(lc, tl)
    hq = ent(tc, tq)
    m = {k: (lc.get(k, 0) / tl + tc.get(k, 0) / tq) / 2.0 for k in keys}
    hm = 0.0
    for k in keys:
        v = m[k]
        if v > 0:
            hm -= v * math.log2(v)
    jsd = hm - (hp + hq) / 2.0
    if jsd < 0.0:
        jsd = 0.0
    return math.sqrt(jsd), jsd


def page_seed(page_id, tag=None):
    ident = page_id if tag is None else '%s|%s' % (page_id, tag)
    h = hashlib.sha256(("%d|%s" % (SEED, ident)).encode('utf-8')).hexdigest()
    return int(h[:16], 16)


def build_state(label_words, text_words):
    """حالة صفحة: مفاتيح مرقّمة، عدّ كلي، عدّ الـlabel المرصود، أوزان."""
    words = list(label_words) + list(text_words)
    k = len(label_words)
    key_index = {}
    word_idx = []
    for w in words:
        idxs = []
        for pr in bigrams(w):
            j = key_index.get(pr)
            if j is None:
                j = len(key_index)
                key_index[pr] = j
            idxs.append(j)
        word_idx.append(idxs)
    K = len(key_index)
    total = [0] * K
    for idxs in word_idx:
        for j in idxs:
            total[j] += 1
    lcounts = [0] * K
    for i in range(k):
        for j in word_idx[i]:
            lcounts[j] += 1
    return {
        'n': len(words),
        'k': k,
        'K': K,
        'word_idx': word_idx,
        'total': total,
        'total_transitions': sum(total),
        'observed_counts': lcounts,
        'keys': [None] * K,
    }


def null_distribution(state, page_id, tag=None, nperm=NPERM):
    """توزيع الضابط لصفحة واحدة: إعادة تعيين التسمية جوه الصفحة."""
    total = state['total']
    n = state['n']
    k = state['k']
    word_idx = state['word_idx']
    K = state['K']
    tl_obs = sum(state['observed_counts'])
    out = []
    rng = random.Random(page_seed(page_id, tag))
    for _ in range(nperm):
        lcounts = [0] * K
        tl = 0
        for i in rng.sample(range(n), k):
            for j in word_idx[i]:
                lcounts[j] += 1
                tl += 1
        if tl == 0 or tl == state['total_transitions']:
            out.append(None)
            continue
        out.append(js_distance(lcounts, total, tl)[0])
    return out


def matched_words(label_words, text_words):
    """المطابقة بالطول (نفس تعريف الشغل السابق): طبقات طول فيها الطرفين."""
    strata = defaultdict(lambda: {'label': [], 'text': []})
    for w in label_words:
        strata[len(w)]['label'].append(w)
    for w in text_words:
        strata[len(w)]['text'].append(w)
    elig = [ln for ln in sorted(strata) if ln >= 2 and strata[ln]['label'] and strata[ln]['text']]
    lab = [w for ln in elig for w in strata[ln]['label']]
    txt = [w for ln in elig for w in strata[ln]['text']]
    excl_lab = sum(len(strata[ln]['label']) for ln in strata if ln not in elig)
    excl_txt = sum(len(strata[ln]['text']) for ln in strata if ln not in elig)
    return lab, txt, elig, excl_lab, excl_txt


def main():
    for p in (ZL, MAP):
        if not os.path.exists(p):
            sys.stderr.write('run from the repository root: %s not found\n' % p)
            return 2

    page_section, per_page = parse()

    # ---- أهلية الصفحات من التوزيع المرصود ----
    eligible = []
    excluded_with_label = []
    no_label_pages = 0
    for page in sorted(per_page):
        lab = per_page[page]['label']
        txt = per_page[page]['text']
        lt = n_trans(lab)
        tt = n_trans(txt)
        if not lab:
            no_label_pages += 1
            continue
        if lt >= MIN_TRANS and tt >= MIN_TRANS:
            eligible.append(page)
        else:
            reasons = []
            if lt < MIN_TRANS:
                reasons.append('label_transitions_below_%d' % MIN_TRANS)
            if tt < MIN_TRANS:
                reasons.append('text_transitions_below_%d' % MIN_TRANS)
            excluded_with_label.append({
                'page': page,
                'section': page_section.get(page),
                'label_words': len(lab),
                'label_transitions': lt,
                'text_words': len(txt),
                'text_transitions': tt,
                'reason': '+'.join(reasons),
            })

    # ---- التصميم الأساسي: كل كلمات الصفحة، بلا مطابقة ----
    pages = []
    checks = {'observed_vs_independent': True, 'selection_matches_observed': True,
              'null_vs_independent_first3': True}
    for page in eligible:
        lab = per_page[page]['label']
        txt = per_page[page]['text']
        st = build_state(lab, txt)
        tl_obs = sum(st['observed_counts'])
        js_obs, jsd_obs = js_distance(st['observed_counts'], st['total'], tl_obs)

        # تحقق ١: الاختيار المرصود = عدّ الـlabel الفعلي (أول k كلمة)
        lc = Counter()
        for i in range(st['k']):
            for j in st['word_idx'][i]:
                lc[j] += 1
        if [lc.get(j, 0) for j in range(st['K'])] != st['observed_counts']:
            checks['selection_matches_observed'] = False

        # تحقق ٢: الحساب السريع = حساب مستقل على المرصود
        lc_d = {j: st['observed_counts'][j] for j in range(st['K']) if st['observed_counts'][j]}
        tc_d = {j: st['total'][j] - st['observed_counts'][j] for j in range(st['K'])
                if st['total'][j] - st['observed_counts'][j]}
        ind = js_distance_independent(lc_d, tc_d)
        if ind is None or abs(ind[0] - js_obs) > 1e-12:
            checks['observed_vs_independent'] = False

        null = null_distribution(st, page)
        # تحقق ٣: أول ٣ تباديل مقابل حساب مستقل
        rng = random.Random(page_seed(page))
        for _ in range(3):
            lcounts = [0] * st['K']
            tl = 0
            for i in rng.sample(range(st['n']), st['k']):
                for j in st['word_idx'][i]:
                    lcounts[j] += 1
                    tl += 1
            fast = js_distance(lcounts, st['total'], tl)[0]
            lc_d = {j: lcounts[j] for j in range(st['K']) if lcounts[j]}
            tc_d = {j: st['total'][j] - lcounts[j] for j in range(st['K'])
                    if st['total'][j] - lcounts[j]}
            ind = js_distance_independent(lc_d, tc_d)
            if ind is None or abs(ind[0] - fast) > 1e-12:
                checks['null_vs_independent_first3'] = False

        pages.append({
            'page': page,
            'section': page_section.get(page),
            'label_words': st['k'],
            'label_transitions': tl_obs,
            'text_words': len(txt),
            'text_transitions': st['total_transitions'] - tl_obs,
            'weight': st['total_transitions'],
            'js_distance': js_obs,
            'js_divergence_bits': jsd_obs,
            '_null': null,
        })

    def aggregate(values, weights):
        sw = float(sum(weights))
        if sw == 0.0:
            return None
        return sum(w * v for w, v in zip(weights, values) if v is not None) / sw

    weights = [p['weight'] for p in pages]
    obs_values = [p['js_distance'] for p in pages]
    agg_obs = aggregate(obs_values, weights) if pages else None

    null_agg = []
    if pages:
        for j in range(NPERM):
            vals = [p['_null'][j] for p in pages]
            if any(v is None for v in vals):
                null_agg.append(None)
                continue
            null_agg.append(aggregate(vals, weights))

    primary = None
    if pages and agg_obs is not None:
        vals = [v for v in null_agg if v is not None]
        ge = sum(1 for v in vals if v >= agg_obs)
        p_value = (1.0 + ge) / (NPERM + 1.0)
        srt = sorted(vals)
        q99 = srt[Q99_INDEX] if len(srt) > Q99_INDEX else srt[-1]
        n_eligible = len(pages)
        if n_eligible < MIN_PAGES:
            verdict = 'inconclusive'
        elif p_value <= ALPHA and agg_obs >= q99:
            verdict = 'difference'
        else:
            verdict = 'no_evidence'
        primary = {
            'n_eligible_pages': n_eligible,
            'weight_sum': sum(weights),
            'observed_js_distance_weighted': round(agg_obs, 6),
            'observed_js_distance_equal_weight': round(
                sum(obs_values) / len(obs_values), 6),
            'n_permutations': NPERM,
            'null_usable': len(vals),
            'null_ge_observed': ge,
            'p_value': round(p_value, 6),
            'p_numerator': 1 + ge,
            'p_denominator': NPERM + 1,
            'null_q99': round(q99, 6),
            'null_median': round(srt[len(srt) // 2], 6),
            'null_min': round(srt[0], 6),
            'null_max': round(srt[-1], 6),
            'passes_p': bool(p_value <= ALPHA),
            'passes_q99': bool(agg_obs >= q99),
            'success': bool(p_value <= ALPHA and agg_obs >= q99),
            'decision_rule': 'inconclusive if <5 eligible pages; else success iff p<=0.01 and observed>=q99',
            'verdict': verdict,
        }

    # ---- تفصيل الأقسام (وصفي، غير حاكم) ----
    by_section = {}
    for sec in sorted({p['section'] for p in pages}):
        sub = [p for p in pages if p['section'] == sec]
        w = [p['weight'] for p in sub]
        by_section[sec] = {
            'eligible_pages': len(sub),
            'weight_sum': sum(w),
            'observed_js_distance_weighted': round(
                aggregate([p['js_distance'] for p in sub], w), 6),
        }

    # ---- قراءة ثانوية: المطابقة بالطول جوه الصفحة (غير حاكمة) ----
    sec_pages = []
    sec_excluded = []
    for page in eligible:
        lab, txt, strata, excl_lab, excl_txt = matched_words(
            per_page[page]['label'], per_page[page]['text'])
        if not lab or not txt or n_trans(lab) == 0 or n_trans(txt) == 0:
            sec_excluded.append({
                'page': page,
                'label_words_used': len(lab),
                'label_transitions_used': n_trans(lab),
                'text_words_used': len(txt),
                'text_transitions_used': n_trans(txt),
            })
            continue
        st = build_state(lab, txt)
        tl_obs = sum(st['observed_counts'])
        js_obs, jsd_obs = js_distance(st['observed_counts'], st['total'], tl_obs)
        null = null_distribution(st, page, tag='matched')
        sec_pages.append({
            'page': page,
            'section': page_section.get(page),
            'eligible_strata': strata,
            'label_words_used': st['k'],
            'label_transitions_used': tl_obs,
            'text_words_used': len(txt),
            'text_transitions_used': st['total_transitions'] - tl_obs,
            'label_words_excluded_length': excl_lab,
            'text_words_excluded_length': excl_txt,
            'weight': st['total_transitions'],
            'js_distance': js_obs,
            'js_divergence_bits': jsd_obs,
            '_null': null,
        })

    secondary = None
    if sec_pages:
        w2 = [p['weight'] for p in sec_pages]
        obs2 = [p['js_distance'] for p in sec_pages]
        agg2 = aggregate(obs2, w2)
        vals = []
        for j in range(NPERM):
            v = aggregate([p['_null'][j] for p in sec_pages], w2)
            vals.append(v)
        vals = [v for v in vals if v is not None]
        ge2 = sum(1 for v in vals if v >= agg2)
        p2 = (1.0 + ge2) / (NPERM + 1.0)
        srt2 = sorted(vals)
        q99_2 = srt2[Q99_INDEX] if len(srt2) > Q99_INDEX else srt2[-1]
        if len(sec_pages) < MIN_PAGES:
            v2 = 'inconclusive'
        elif p2 <= ALPHA and agg2 >= q99_2:
            v2 = 'difference'
        else:
            v2 = 'no_evidence'
        secondary = {
            'note': 'non-governing sensitivity reading: length-stratified matching inside each page',
            'n_pages': len(sec_pages),
            'n_pages_excluded': len(sec_excluded),
            'weight_sum': sum(w2),
            'observed_js_distance_weighted': round(agg2, 6),
            'p_value': round(p2, 6),
            'p_numerator': 1 + ge2,
            'p_denominator': NPERM + 1,
            'null_q99': round(q99_2, 6),
            'null_median': round(srt2[len(srt2) // 2], 6),
            'null_max': round(srt2[-1], 6),
            'success': bool(p2 <= ALPHA and agg2 >= q99_2),
            'verdict': v2,
        }

    for p in pages + sec_pages:
        p.pop('_null', None)

    out = {
        'design': 'prereg.md in this folder (committed before the run)',
        'params': {
            'unit': 'glyph unit from scripts/invariants.py::su; word = EVA token after norm_tokens',
            'families': {'label': 'L', 'running_text': 'P', 'excluded': ['C', 'R']},
            'min_transitions_per_side': MIN_TRANS,
            'n_permutations': NPERM,
            'seed': SEED,
            'seed_derivation': 'int(sha256("<seed>|<page>").hexdigest()[:16], 16)',
            'alpha': ALPHA,
            'q99_index': Q99_INDEX,
            'min_eligible_pages': MIN_PAGES,
            'statistic': 'Jensen-Shannon distance in bits (sqrt of JSD), label vs running text inside the same page',
            'aggregate': 'weighted mean of per-page JS distance, weight = label transitions + text transitions (observed)',
        },
        'inputs': {
            'inputs/ZL3b-n.txt': sha256(ZL),
            'inputs/section-map-pages.csv': sha256(MAP),
            'scripts/invariants.py': sha256('scripts/invariants.py'),
            PREREG: sha256(PREREG),
        },
        'pages': [dict(p, js_distance=round(p['js_distance'], 6),
                       js_divergence_bits=round(p['js_divergence_bits'], 6))
                  for p in pages],
        'excluded_pages_with_label': excluded_with_label,
        'counts': {
            'pages_total': len(per_page),
            'pages_with_label_words': len(per_page) - no_label_pages,
            'pages_without_label_words': no_label_pages,
            'pages_eligible': len(eligible),
            'pages_excluded_with_label': len(excluded_with_label),
        },
        'primary': primary,
        'by_section': by_section,
        'secondary_length_matched': {
            'summary': secondary,
            'pages': [dict(p, js_distance=round(p['js_distance'], 6),
                           js_divergence_bits=round(p['js_divergence_bits'], 6))
                      for p in sec_pages],
            'pages_excluded': sec_excluded,
        },
        'checks': checks,
    }

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write('\n')

    print('eligible pages:', len(eligible))
    for p in out['pages']:
        print('  %-8s %-15s label_trans=%-4d text_trans=%-5d w=%-5d js=%s'
              % (p['page'], p['section'], p['label_transitions'], p['text_transitions'],
                 p['weight'], p['js_distance']))
    if primary:
        print('aggregate(weighted)=%s  q99=%s  p=%s  verdict=%s'
              % (primary['observed_js_distance_weighted'], primary['null_q99'],
                 primary['p_value'], primary['verdict']))
    if secondary:
        print('secondary matched: pages=%d agg=%s p=%s verdict=%s'
              % (secondary['n_pages'], secondary['observed_js_distance_weighted'],
                 secondary['p_value'], secondary['verdict']))
    print('checks:', checks)
    print('sha256 result.json:', sha256(OUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
