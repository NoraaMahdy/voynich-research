#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قراءة إضافية اتضافت بعد التشغيل المعتمد — غير حاكمة.

الفرق عن التصميم المقفول: الضابط هنا يبدّل التسمية **داخل طبقات الطول جوه الصفحة**
(كل طبقة طول على حدة، بعدد كلمات label المرصود في الطبقة)، بدل البركة الواحدة للصفحة.
السبب: البركة الواحدة ما بتثبّتش طول الكلمات المختارة، وطول الكلمة بيحدد عدد الانتقالات
الداخلية، فالضابط الجديد بيقفل الممر ده.

الإحصائية والمجمّعة والأوزان والبذرة ونفس مجموعة الصفحات المؤهلة زي التصميم المقفول بالحرف
(بيستورد نفس دوال الملف الأساسي، مش نسخة تانية منها).

التشغيل من جذر المستودع:
    python3 ideas/2026-12-24/page-controlled-transitions/sensitivity_length_stratified_null.py

المخرجات: ideas/2026-12-24/page-controlled-transitions/sensitivity.json
"""
import importlib.util
import json
import os
import random
import sys
from collections import defaultdict

HERE = 'ideas/2026-12-24/page-controlled-transitions'
MAIN = os.path.join(HERE, 'page_controlled_transitions.py')
OUT = os.path.join(HERE, 'sensitivity.json')


def load_main():
    spec = importlib.util.spec_from_file_location('pct_main', MAIN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def page_strata(state, lengths):
    """طبقات الطول: لكل طول، كل كلمات الصفحة (label + نص) وعدد كلمات الـlabel المرصود."""
    layers = defaultdict(lambda: {'idx': [], 'k': 0})
    for i, ln in enumerate(lengths):
        layers[ln]['idx'].append(i)
        if i < state['k']:
            layers[ln]['k'] += 1
    return [(ln, layers[ln]['idx'], layers[ln]['k']) for ln in sorted(layers)]


def main():
    m = load_main()
    for p in (m.ZL, m.MAP):
        if not os.path.exists(p):
            sys.stderr.write('run from the repository root: %s not found\n' % p)
            return 2

    page_section, per_page = m.parse()
    eligible = [p for p in sorted(per_page)
                if per_page[p]['label']
                and m.n_trans(per_page[p]['label']) >= m.MIN_TRANS
                and m.n_trans(per_page[p]['text']) >= m.MIN_TRANS]

    pages = []
    for page in eligible:
        lab = per_page[page]['label']
        txt = per_page[page]['text']
        st = m.build_state(lab, txt)
        lengths = [len(w) for w in list(lab) + list(txt)]
        strata = page_strata(st, lengths)
        tl_obs = sum(st['observed_counts'])
        js_obs, jsd_obs = m.js_distance(st['observed_counts'], st['total'], tl_obs)

        rng = random.Random(m.page_seed(page, 'stratnull'))
        null = []
        for _ in range(m.NPERM):
            lcounts = [0] * st['K']
            tl = 0
            for _ln, idxs, k in strata:
                if k == 0:
                    continue
                if k == len(idxs):
                    chosen = idxs
                else:
                    chosen = rng.sample(idxs, k)
                for i in chosen:
                    for j in st['word_idx'][i]:
                        lcounts[j] += 1
                        tl += 1
            if tl == 0 or tl == st['total_transitions']:
                null.append(None)
                continue
            null.append(m.js_distance(lcounts, st['total'], tl)[0])
        usable = [v for v in null if v is not None]
        srt = sorted(usable)
        pages.append({
            'page': page,
            'section': page_section.get(page),
            'label_words': st['k'],
            'label_transitions': tl_obs,
            'text_transitions': st['total_transitions'] - tl_obs,
            'weight': st['total_transitions'],
            'js_distance': js_obs,
            'js_divergence_bits': jsd_obs,
            'null_median': srt[len(srt) // 2],
            'null_max': srt[-1],
        })

    weights = [p['weight'] for p in pages]
    sw = float(sum(weights))
    agg_obs = sum(w * p['js_distance'] for w, p in zip(weights, pages)) / sw

    # نفس المجمّعة على الضابط: نعيد بناء التبديلات مرة تانية بنفس البذور
    null_agg = []
    states = {}
    for p in pages:
        page = p['page']
        lab = per_page[page]['label']
        txt = per_page[page]['text']
        st = m.build_state(lab, txt)
        states[page] = (st, page_strata(st, [len(w) for w in list(lab) + list(txt)]))

    rngs = {p['page']: random.Random(m.page_seed(p['page'], 'stratnull')) for p in pages}
    for _ in range(m.NPERM):
        vals = []
        for p in pages:
            st, strata = states[p['page']]
            rng = rngs[p['page']]
            lcounts = [0] * st['K']
            tl = 0
            for _ln, idxs, k in strata:
                if k == 0:
                    continue
                chosen = idxs if k == len(idxs) else rng.sample(idxs, k)
                for i in chosen:
                    for j in st['word_idx'][i]:
                        lcounts[j] += 1
                        tl += 1
            if tl == 0 or tl == st['total_transitions']:
                vals.append(None)
                continue
            vals.append(m.js_distance(lcounts, st['total'], tl)[0])
        if any(v is None for v in vals):
            null_agg.append(None)
            continue
        null_agg.append(sum(w * v for w, v in zip(weights, vals)) / sw)

    usable = [v for v in null_agg if v is not None]
    ge = sum(1 for v in usable if v >= agg_obs)
    p_value = (1.0 + ge) / (m.NPERM + 1.0)
    srt = sorted(usable)
    q99 = srt[m.Q99_INDEX] if len(srt) > m.Q99_INDEX else srt[-1]

    out = {
        'note': 'post-hoc sensitivity reading added after the approved run; non-governing',
        'difference_from_locked_design': 'null permutes label/text inside page x word-length layers (observed label count per layer kept)',
        'n_pages': len(pages),
        'weight_sum': sw,
        'observed_js_distance_weighted': round(agg_obs, 6),
        'n_permutations': m.NPERM,
        'seed': m.SEED,
        'seed_derivation': 'int(sha256("<seed>|<page>|stratnull").hexdigest()[:16], 16)',
        'null_ge_observed': ge,
        'p_value': round(p_value, 6),
        'p_numerator': 1 + ge,
        'p_denominator': m.NPERM + 1,
        'null_q99': round(q99, 6),
        'null_median': round(srt[len(srt) // 2], 6),
        'null_min': round(srt[0], 6),
        'null_max': round(srt[-1], 6),
        'passes_p': bool(p_value <= m.ALPHA),
        'passes_q99': bool(agg_obs >= q99),
        'pages': [dict(p, js_distance=round(p['js_distance'], 6),
                       js_divergence_bits=round(p['js_divergence_bits'], 6),
                       null_median=round(p['null_median'], 6),
                       null_max=round(p['null_max'], 6)) for p in pages],
    }

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write('\n')

    print('pages:', len(pages), 'observed=%s' % round(agg_obs, 6),
          'q99=%s' % round(q99, 6), 'p=%s' % round(p_value, 6),
          'null[min,med,max]=%s %s %s' % (round(srt[0], 6), round(srt[len(srt) // 2], 6),
                                          round(srt[-1], 6)))
    print('pages above null max:',
          sum(1 for p in pages if p['js_distance'] > p['null_max']), 'of', len(pages))
    print('sha256 sensitivity.json:', m.sha256(OUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
