#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ضوابط الموضع لنتيجة label مقابل النص المتصل — نفس قسم، بضبط الطول والموضع.

التصميم مقفول في PREREG.md في نفس المجلد، ومكتوب ومودَع قبل أي تشغيل.
لا توليد نص من المخطوط، ولا تعديل على inputs/. قراءة وحساب بس.

التشغيل من جذر المستودع:
    python3 ideas/2026-12-24/label-vs-text-position-controls/position_controls.py --census
    python3 ideas/2026-12-24/label-vs-text-position-controls/position_controls.py

المخرجات:
    ideas/2026-12-24/label-vs-text-position-controls/result.json
    (بايتات ثابتة: بلا وقت تشغيل، بلا مسارات مطلقة، مفاتيح مرتّبة، أرقام مقرّبة لستة أرقام عشرية)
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
ORIG = 'ideas/2026-12-24/label-vs-text-transitions/result.json'
PAGE = 'ideas/2026-12-24/page-controlled-transitions/result.json'
OUT = 'ideas/2026-12-24/label-vs-text-position-controls/result.json'

SECTIONS = ['astronomical', 'biological', 'cosmological', 'pharmaceutical']
NPERM = 9999
SEED = 20261224
ALPHA = 0.01
Q99_INDEX = int(0.99 * NPERM)      # 9899 صفريّ الفهرس من 9999 قيمة

# شرط أهلية أي خلية موضعية: ١٠٠ انتقال داخلي على الأقل في كل ناحية
MIN_LABEL_TRANS = 100
MIN_TEXT_TRANS = 100
# شرط أهلية خلية الموضع×الصفحة في جدول الخطوة ٤
MIN_TRANS_PAGE_CELL = 100

# نفس تعبيرات label_vs_text_census.py / load_zl بالحرف
RE_TAG = re.compile(r"^<([^>]+)>\s*(.*)$")
RE_OPT = re.compile(r"\[([^:\]]*):[^\]]*\]")
RE_BRACE = re.compile(r"\{[^}]*\}")
RE_ANGLE = re.compile(r"<[^>]*>")
RE_ATNUM = re.compile(r"@\d+;?")
RE_DIGIT = re.compile(r"\d+")
RE_SEP = re.compile(r"[.,\-]")
RE_PUNCT = re.compile(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]")
RE_CODE = re.compile(r"^([@+*=~&/])([A-Za-z])")

FAMILY = {'P': 'running', 'L': 'label', 'C': 'circular', 'R': 'radial'}
LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")

# موضع الكلمة جوه السطر. الكلمة الوحيدة في سطر تُحسب أول وآخر في آن واحد (معلن في الـprereg).
# التقسيم المستخدم في التجميع: edge = أول أو آخر، middle = ما بينهما.
LPOS_BY_CHAR = {'@': 'first', '*': 'first', '+': 'middle', '=': 'last'}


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

    lines = []
    with open(ZL, encoding='utf-8', errors='replace') as f:
        for raw in f:
            m = RE_TAG.match(raw.rstrip('\n'))
            if not m:
                continue
            tag, body = m.groups()
            if ',' not in tag:
                continue
            locus_id, code = tag.rsplit(',', 1)
            mc = RE_CODE.match(code.strip())
            if not mc:
                continue
            fam = FAMILY.get(mc.group(2).upper())
            if fam is None:
                continue
            page = locus_id.split('.')[0]
            lines.append({
                'page': page,
                'section': page_section.get(page),
                'family': fam,
                'pos_char': mc.group(1),
                'locus': locus_id,
                'words': [su(t) for t in norm_tokens(body)],
            })
    return page_section, lines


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
    """نفس محرك التشغيل الأصلي (تصحيح على حامل الـlabel)، ويتحقق مقابل الحساب المباشر."""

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


def build_pools(groups):
    """groups = [(label_words, text_words), ...] — كل مجموعة (طبقة موضع) تُضبط في طبقات طول لوحدها."""
    pools = []
    strata_rows = []
    excl = {'label_no_counterpart_words': 0, 'label_no_counterpart_transitions': 0,
            'label_L1_words': 0, 'label_L1_transitions': 0,
            'text_no_counterpart_words': 0, 'text_no_counterpart_transitions': 0,
            'text_L1_words': 0, 'text_L1_transitions': 0}
    for (lw, tw) in groups:
        strata = defaultdict(lambda: {'label': [], 'text': []})
        for w in lw:
            strata[len(w)]['label'].append(w)
        for w in tw:
            strata[len(w)]['text'].append(w)
        for ln in sorted(strata):
            s = strata[ln]
            if ln >= 2 and s['label'] and s['text']:
                words = list(s['label']) + list(s['text'])
                bigrams = [[(w[i], w[i + 1]) for i in range(len(w) - 1)] for w in words]
                pools.append({'n': len(words), 'k': len(s['label']),
                              'words': words, 'bigrams': bigrams})
                strata_rows.append({'units': ln,
                                    'label_words': len(s['label']),
                                    'text_words': len(s['text']),
                                    'label_transitions': n_trans(s['label']),
                                    'text_transitions': n_trans(s['text'])})
                continue
            for side, words in (('label', s['label']), ('text', s['text'])):
                if not words:
                    continue
                if ln == 1:
                    excl[side + '_L1_words'] += len(words)
                    excl[side + '_L1_transitions'] += n_trans(words)
                else:
                    excl[side + '_no_counterpart_words'] += len(words)
                    excl[side + '_no_counterpart_transitions'] += n_trans(words)
    return pools, strata_rows, excl


def analyse(cell_id, groups, label_scope, text_scope):
    """خلية واحدة. label_scope/text_scope = كل كلمات الناحية داخل نطاق الضابط قبل ضبط الطول."""
    lab_trans_all = n_trans(label_scope)
    txt_trans_all = n_trans(text_scope)
    cell = {
        'cell': cell_id,
        'label_words': len(label_scope),
        'label_transitions_total': lab_trans_all,
        'text_words': len(text_scope),
        'text_transitions_total': txt_trans_all,
        'eligible': (lab_trans_all >= MIN_LABEL_TRANS and txt_trans_all >= MIN_TEXT_TRANS),
        'min_label_transitions': MIN_LABEL_TRANS,
        'min_text_transitions': MIN_TEXT_TRANS,
    }
    pools, strata_rows, excl = build_pools(groups)
    lc = Counter()
    tc = Counter()
    for p in pools:
        for w in p['words'][:p['k']]:
            for i in range(len(w) - 1):
                lc[(w[i], w[i + 1])] += 1
        for w in p['words'][p['k']:]:
            for i in range(len(w) - 1):
                tc[(w[i], w[i + 1])] += 1
    tl = sum(lc.values())
    tq = sum(tc.values())

    cell.update({
        'strata': strata_rows,
        'label_words_used': sum(p['k'] for p in pools),
        'text_words_used': sum(p['n'] - p['k'] for p in pools),
        'label_transitions_used': tl,
        'text_transitions_used': tq,
        'label_words_excluded': len(label_scope) - sum(p['k'] for p in pools),
        'text_words_excluded': len(text_scope) - sum(p['n'] - p['k'] for p in pools),
        'exclusions': excl,
        'label_transition_types': len(lc),
        'text_transition_types': len(tc),
    })
    if not cell['eligible']:
        cell['status'] = 'not_testable'
        cell['reason'] = 'transitions_below_minimum'
        return cell
    if tl == 0 or tq == 0:
        cell['status'] = 'not_testable'
        cell['reason'] = 'empty_transition_distribution'
        return cell
    cell['status'] = 'testable'

    total = Counter(lc)
    total.update(tc)
    engine = JSEngine(total, tq)

    obs_dist, obs_jsd = engine.distance(lc, tl)
    nv_dist, _nv_jsd = js_distance_naive(lc, tc)
    cell['js_distance'] = round(obs_dist, 6)
    cell['js_divergence_bits'] = round(obs_jsd, 6)
    cell['check_observed_vs_naive'] = bool(abs(obs_dist - nv_dist) <= 1e-12)

    check = Counter()
    for p in pools:
        for i in range(p['k']):
            for pr in p['bigrams'][i]:
                check[pr] += 1
    cell['check_selection_matches_observed'] = bool(check == lc)

    rng = random.Random(cell_seed(cell_id))
    null = []
    for _ in range(NPERM):
        lcp = {}
        for p in pools:
            for i in rng.sample(range(p['n']), p['k']):
                for pr in p['bigrams'][i]:
                    lcp[pr] = lcp.get(pr, 0) + 1
        null.append(engine.distance(lcp, tl)[0])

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
    cell['check_null_vs_naive'] = bool(ok3)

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
        'passes_p': bool(p_value <= ALPHA),
        'passes_q99': bool(obs_dist >= q99),
    })
    cell['success'] = bool(cell['passes_p'] and cell['passes_q99'])
    return cell


def control_verdict(pooled):
    passed = [c['cell'] for c in pooled if c.get('success')]
    return {'sections_passing': passed,
            'n_sections_passing': len(passed),
            'n_sections_testable': sum(1 for c in pooled if c.get('status') == 'testable'),
            'verdict': ('survived' if len(passed) >= 2 else 'failed')}


def main():
    census_only = '--census' in sys.argv[1:]
    for p in (ZL, MAP):
        if not os.path.exists(p):
            sys.stderr.write('run from the repository root: %s not found\n' % p)
            return 2

    page_section, lines = parse()

    words = {sec: {'label': [], 'text': []} for sec in SECTIONS}
    cr = defaultdict(lambda: {'circular_lines': 0, 'circular_words': 0,
                              'radial_lines': 0, 'radial_words': 0})
    lpos_other = defaultdict(lambda: {'lines': 0, 'label_words': 0, 'text_words': 0,
                                      'label_transitions': 0, 'text_transitions': 0})
    for rec in lines:
        sec = rec['section']
        if sec not in words:
            continue
        fam = rec['family']
        if fam in ('circular', 'radial'):
            key = 'circular' if fam == 'circular' else 'radial'
            cr[sec][key + '_lines'] += 1
            cr[sec][key + '_words'] += len(rec['words'])
            continue
        side = 'label' if fam == 'label' else 'text'
        lpos = LPOS_BY_CHAR.get(rec['pos_char'], 'other')
        if lpos == 'other':
            lpos_other[sec]['lines'] += 1
            lpos_other[sec][side + '_words'] += len(rec['words'])
            lpos_other[sec][side + '_transitions'] += n_trans(rec['words'])
        n = len(rec['words'])
        for i, u in enumerate(rec['words']):
            if n == 1:
                wpos = ['first', 'last']
                edge = True
            elif i == 0:
                wpos = ['first']
                edge = True
            elif i == n - 1:
                wpos = ['last']
                edge = True
            else:
                wpos = ['middle']
                edge = False
            words[sec][side].append({'units': u, 'page': rec['page'],
                                     'wpos': wpos, 'edge': edge, 'lpos': lpos})

    # ---- تحقق: العدّ الكلي لازم يطابق التشغيل الأصلي بالحرف ----
    checks = {}
    if os.path.exists(ORIG):
        with open(ORIG, encoding='utf-8') as f:
            orig = json.load(f)
        orig_by = {c['cell']: c for c in orig['cells']}
        ok = True
        detail = []
        for sec in SECTIONS:
            o = orig_by.get(sec)
            if o is None:
                ok = False
                detail.append({'section': sec, 'missing_in_original': True})
                continue
            mine = {'label_words': len(words[sec]['label']),
                    'label_transitions_total': n_trans([w['units'] for w in words[sec]['label']]),
                    'text_words': len(words[sec]['text']),
                    'text_transitions_total': n_trans([w['units'] for w in words[sec]['text']])}
            match = all(mine[k] == o[k] for k in mine)
            ok = ok and match
            detail.append({'section': sec, 'mine': mine,
                           'original': {k: o[k] for k in mine}, 'match': match})
        checks['counts_match_original_run'] = ok
        checks['counts_detail'] = detail
        checks['original_result_sha256'] = sha256(ORIG)
    else:
        checks['counts_match_original_run'] = None

    def pick(sec, side, key, val):
        if key == 'wpos':
            return [w['units'] for w in words[sec][side] if val in w['wpos']]
        return [w['units'] for w in words[sec][side] if w[key] == val]

    def cell_counts(sec, side, key, val):
        ws = pick(sec, side, key, val)
        return len(ws), n_trans(ws)

    # ---- جداول العدّ (بلا أي إحصائية) ----
    census = {'wpos': [], 'lpos': [], 'wpos_by_page': [], 'lpos_by_page': [], 'only_lines': []}
    for sec in SECTIONS:
        for cls in ['first', 'middle', 'last']:
            lw, lt = cell_counts(sec, 'label', 'wpos', cls)
            tw, tt = cell_counts(sec, 'text', 'wpos', cls)
            census['wpos'].append({'cell': '%s|WPOS=%s' % (sec, cls), 'section': sec,
                                   'class': cls, 'label_words': lw, 'label_transitions': lt,
                                   'text_words': tw, 'text_transitions': tt,
                                   'eligible': (lt >= MIN_LABEL_TRANS and tt >= MIN_TEXT_TRANS)})
        lw, lt = cell_counts(sec, 'label', 'edge', True)
        tw, tt = cell_counts(sec, 'text', 'edge', True)
        census['wpos'].append({'cell': '%s|WPOS=edge' % sec, 'section': sec, 'class': 'edge',
                               'label_words': lw, 'label_transitions': lt,
                               'text_words': tw, 'text_transitions': tt,
                               'eligible': (lt >= MIN_LABEL_TRANS and tt >= MIN_TEXT_TRANS)})
        lw, lt = cell_counts(sec, 'label', 'edge', False)
        tw, tt = cell_counts(sec, 'text', 'edge', False)
        census['wpos'].append({'cell': '%s|WPOS=middle_only' % sec, 'section': sec,
                               'class': 'interior', 'label_words': lw, 'label_transitions': lt,
                               'text_words': tw, 'text_transitions': tt,
                               'eligible': (lt >= MIN_LABEL_TRANS and tt >= MIN_TEXT_TRANS)})
        for cls in ['first', 'middle', 'last']:
            lw, lt = cell_counts(sec, 'label', 'lpos', cls)
            tw, tt = cell_counts(sec, 'text', 'lpos', cls)
            census['lpos'].append({'cell': '%s|LPOS=%s' % (sec, cls), 'section': sec,
                                   'class': cls, 'label_words': lw, 'label_transitions': lt,
                                   'text_words': tw, 'text_transitions': tt,
                                   'eligible': (lt >= MIN_LABEL_TRANS and tt >= MIN_TEXT_TRANS)})
        # أسطر بكلمة واحدة (وصف)
        single = [w for w in words[sec]['label'] if len(w['wpos']) == 2]
        census['only_lines'].append({'section': sec,
                                     'label_words': len(single),
                                     'label_transitions': n_trans([w['units'] for w in single])})

        # موضع × صفحة
        for tag, classes in (('wpos', ['first', 'middle', 'last']), ('lpos', ['first', 'middle', 'last'])):
            pages = sorted({w['page'] for w in words[sec]['label']} | {w['page'] for w in words[sec]['text']})
            for cls in classes:
                for pg in pages:
                    lw = [w['units'] for w in words[sec]['label'] if cls in w[tag] and w['page'] == pg] \
                        if tag == 'wpos' else \
                        [w['units'] for w in words[sec]['label'] if w[tag] == cls and w['page'] == pg]
                    tw = [w['units'] for w in words[sec]['text'] if cls in w[tag] and w['page'] == pg] \
                        if tag == 'wpos' else \
                        [w['units'] for w in words[sec]['text'] if w[tag] == cls and w['page'] == pg]
                    if not lw:
                        continue
                    row = {'cell': '%s|%s=%s|%s' % (sec, tag.upper(), cls, pg), 'section': sec,
                           'class': cls, 'page': pg, 'label_words': len(lw),
                           'label_transitions': n_trans(lw), 'text_words': len(tw),
                           'text_transitions': n_trans(tw),
                           'eligible': (n_trans(lw) >= MIN_TRANS_PAGE_CELL
                                        and n_trans(tw) >= MIN_TRANS_PAGE_CELL)}
                    census['%s_by_page' % tag].append(row)

    inputs = {'inputs/ZL3b-n.txt': sha256(ZL), 'inputs/section-map-pages.csv': sha256(MAP)}
    for extra in ('scripts/invariants.py', 'outputs/instinct/label_vs_text_census.py'):
        if os.path.exists(extra):
            inputs[extra] = sha256(extra)

    if census_only:
        print(json.dumps({'census': census, 'lpos_other': {s: lpos_other[s] for s in SECTIONS},
                          'checks': checks, 'inputs': inputs},
                         ensure_ascii=False, indent=1, sort_keys=True))
        return 0

    # ================= التشغيل الكامل =================
    step1_cells, step1_pooled = [], []
    step2_cells, step2_pooled = [], []
    for sec in SECTIONS:
        lab_all = [w['units'] for w in words[sec]['label']]
        txt_all = [w['units'] for w in words[sec]['text']]

        # الخطوة ١ — موضع الكلمة جوه السطر
        for cls in ['first', 'middle', 'last']:
            g = (pick(sec, 'label', 'wpos', cls), pick(sec, 'text', 'wpos', cls))
            c = analyse('%s|WPOS=%s' % (sec, cls), [g], g[0], g[1])
            c['section'] = sec
            c['class'] = cls
            step1_cells.append(c)
        g_edge = (pick(sec, 'label', 'edge', True), pick(sec, 'text', 'edge', True))
        g_mid = (pick(sec, 'label', 'edge', False), pick(sec, 'text', 'edge', False))
        p = analyse('%s|WPOS=edge+middle' % sec, [g_edge, g_mid],
                    g_edge[0] + g_mid[0], g_edge[1] + g_mid[1])
        p['section'] = sec
        p['pooled_over'] = 'edge / interior partition (each word once)'
        step1_pooled.append(p)

        # الخطوة ٢ — موضع السطر جوه الفقرة
        for cls in ['first', 'middle', 'last']:
            g = (pick(sec, 'label', 'lpos', cls), pick(sec, 'text', 'lpos', cls))
            c = analyse('%s|LPOS=%s' % (sec, cls), [g], g[0], g[1])
            c['section'] = sec
            c['class'] = cls
            step2_cells.append(c)
        g2 = [(pick(sec, 'label', 'lpos', cls), pick(sec, 'text', 'lpos', cls))
              for cls in ['first', 'middle', 'last']]
        p = analyse('%s|LPOS=first+middle+last' % sec, g2,
                    sum([g[0] for g in g2], []), sum([g[1] for g in g2], []))
        p['section'] = sec
        p['pooled_over'] = 'first / middle / last partition (each word once)'
        step2_pooled.append(p)

    # ---- الخطوة ٤ — ضابط مشترك: موضع × صفحة ----
    step4 = {}
    for tag, classes in (('wpos', ['first', 'middle', 'last']), ('lpos', ['first', 'middle', 'last'])):
        per_cell, pooled = [], []
        for sec in SECTIONS:
            rows = [r for r in census['%s_by_page' % tag] if r['section'] == sec]
            per_cell.append({
                'section': sec,
                'n_cells_with_label': len(rows),
                'n_cells_eligible': sum(1 for r in rows if r['eligible']),
                'min_label_transitions_required': MIN_TRANS_PAGE_CELL,
                'min_text_transitions_required': MIN_TRANS_PAGE_CELL,
                'max_label_transitions_in_cell': max([r['label_transitions'] for r in rows] or [0]),
                'max_text_transitions_in_cell': max([r['text_transitions'] for r in rows] or [0]),
                'cells': rows,
            })
            pages = sorted({w['page'] for w in words[sec]['label']} | {w['page'] for w in words[sec]['text']})
            groups = []
            for cls in classes:
                for pg in pages:
                    if tag == 'wpos':
                        lw = [w['units'] for w in words[sec]['label'] if cls in w['wpos'] and w['page'] == pg]
                        tw = [w['units'] for w in words[sec]['text'] if cls in w['wpos'] and w['page'] == pg]
                    else:
                        lw = [w['units'] for w in words[sec]['label'] if w['lpos'] == cls and w['page'] == pg]
                        tw = [w['units'] for w in words[sec]['text'] if w['lpos'] == cls and w['page'] == pg]
                    if lw or tw:
                        groups.append((lw, tw))
            # نفس الإحصائية المرصودة المجمّعة على طبقات الموضع، والتبديل محصور داخل (موضع × صفحة × طول)
            obs_lab = [w['units'] for w in words[sec]['label'] if w['lpos'] in ('first', 'middle', 'last')] \
                if tag == 'lpos' else [w['units'] for w in words[sec]['label']]
            obs_txt = [w['units'] for w in words[sec]['text'] if w['lpos'] in ('first', 'middle', 'last')] \
                if tag == 'lpos' else [w['units'] for w in words[sec]['text']]
            p = analyse('%s|%s|PAGE' % (sec, tag.upper()), groups, obs_lab, obs_txt)
            p['section'] = sec
            p['null_strata'] = '%s class x page x length' % tag.upper()
            p['note'] = 'observed statistic pools over position classes; null permutes within class x page x length'
            pooled.append(p)
        step4[tag] = {'per_cell': per_cell, 'pooled': pooled}

    # ---- الخطوة ٣ — ضابط الصفحة المنشور (نُقل آليًا) ----
    page_ref = None
    if os.path.exists(PAGE):
        with open(PAGE, encoding='utf-8') as f:
            pgj = json.load(f)
        pr = pgj.get('primary', {})
        page_ref = {'source_file': PAGE, 'source_sha256': sha256(PAGE),
                    'source_commit': '05527e7',
                    'n_eligible_pages': pr.get('n_eligible_pages'),
                    'observed_js_distance_weighted': pr.get('observed_js_distance_weighted'),
                    'null_q99': pr.get('null_q99'), 'null_max': pr.get('null_max'),
                    'p_value': pr.get('p_value'), 'success': pr.get('success'),
                    'verdict': pr.get('verdict'),
                    'statistic': 'weighted mean of per-page JS distance, weight = label+text transitions in the page'}
    checks['page_control_reference_found'] = page_ref is not None

    v1 = control_verdict(step1_pooled)
    v2 = control_verdict(step2_pooled)
    v3 = {'verdict': (page_ref or {}).get('verdict'),
          'note': 'ضابط الصفحة المنشور اختبار واحد مجمّع على الصفحات المؤهلة، مش لكل قسم'}
    v4 = {'wpos': control_verdict(step4['wpos']['pooled']),
          'lpos': control_verdict(step4['lpos']['pooled'])}

    controls = {'step1_wpos': v1['verdict'], 'step2_lpos': v2['verdict'],
                'step3_page': v3['verdict'],
                'step4_wpos_page': v4['wpos']['verdict'],
                'step4_lpos_page': v4['lpos']['verdict']}
    n_ok = sum(1 for v in controls.values() if v in ('survived', 'difference'))
    if n_ok == len(controls):
        final = 'survived_all_controls'
    elif n_ok == 0:
        final = 'failed_all_controls'
    else:
        final = 'partial'

    out = {
        'design': 'PREREG.md in this folder (committed before the run)',
        'inputs': inputs,
        'params': {'sections': SECTIONS,
                   'families': {'label': 'L', 'running_text': 'P', 'excluded': ['C', 'R']},
                   'n_permutations': NPERM, 'seed': SEED,
                   'seed_derivation': 'int(sha256("<seed>|<cell_id>").hexdigest()[:16], 16)',
                   'alpha': ALPHA, 'q99_index': Q99_INDEX,
                   'min_label_transitions_cell': MIN_LABEL_TRANS,
                   'min_text_transitions_cell': MIN_TEXT_TRANS,
                   'min_transitions_page_cell': MIN_TRANS_PAGE_CELL,
                   'statistic': 'Jensen-Shannon distance (sqrt of JSD, bits), label vs running text',
                   'unit': 'glyph unit from scripts/invariants.py::su; word = EVA token after norm_tokens',
                   'wpos_classes': ['first', 'middle', 'last'],
                   'wpos_single_word_line': 'counts as first and last',
                   'wpos_pooling_partition': 'edge (first or last) / interior (middle)',
                   'lpos_classes': ['first', 'middle', 'last'],
                   'lpos_other_chars_excluded': ['~', '&']},
        'checks': checks,
        'counts': {'wpos_census': census['wpos'], 'lpos_census': census['lpos'],
                   'single_word_label_lines': census['only_lines'],
                   'lpos_other': {s: lpos_other[s] for s in SECTIONS},
                   'circular_radial': {sec: cr[sec] for sec in SECTIONS}},
        'step1_wpos': {'cells': step1_cells, 'pooled': step1_pooled, 'verdict': v1},
        'step2_lpos': {'cells': step2_cells, 'pooled': step2_pooled, 'verdict': v2},
        'step3_page': {'reference': page_ref, 'verdict': v3},
        'step4_joint': {'wpos_page': step4['wpos'], 'lpos_page': step4['lpos'], 'verdict': v4},
        'controls': controls,
        'final_verdict': final,
    }

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    print('wrote %s' % OUT)
    print(json.dumps({'controls': controls, 'final': final}, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
