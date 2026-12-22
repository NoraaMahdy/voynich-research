#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
step3-2026-12-22.py — مقارنة الـ52 وحدة (مخزون البار الخامس) بعناصر M2.
مخرجات: 52units.csv · m2_140.csv · intersection.csv · step3-numbers.json
لا يعيد حساب 0.2266 ولا يغيّر الـ52 ولا الـ140.
"""
import argparse, collections, csv, importlib.util, json, math, os, sys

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


HERE = os.path.dirname(os.path.abspath(__file__))

def load_bar5(path=None):
    path = path or find_module('bar5-reimpl-2026-12-22.py')
    spec = importlib.util.spec_from_file_location('bar5_reimpl', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def load_cls(path=None):
    path = path or find_module('step2-classify-2026-12-22.py')
    spec = importlib.util.spec_from_file_location('cls', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

# ---------------- M2 element sets (ZL alphabet) ----------------
CORES = ['d','ch','k','t','sh','s','p','cth','ckh','f','oe','cph','cfh']   # 13
GALLOWS = ['k','t','p','f']; CIRCLES = ['o','a','y']
TAILS = ['e','ee','eee','eeee']

def c_values():
    out = list(CORES)
    for g in GALLOWS:
        for c in CIRCLES:
            out.append(c+g)
    return out                     # 25

def ct_values():
    return [c+t for c in c_values() for t in TAILS]   # 100

def finals():
    out = []
    for circ in ['', 'o', 'a', 'y']:
        for k in range(0, 5):
            for liq in ['', 'n', 'r', 'l', 'm']:
                f = circ + 'i'*k + liq
                if f:
                    out.append(f)
    return out                     # 99

# ---------------- decomposition of a block into elements ----------------
def block_elements(s, finalset, coreset, ctset):
    """يعيد (elements, ok) لبلوك واحد: q? (core tail?)* final"""
    els = []
    i = 0
    if s.startswith('q'):
        els.append(('q', '{q}')); i = 1
    # final: أطول لاحقة صالحة مع بقاء جذر سليم
    best = None
    for cut in range(len(s), i-1, -1):
        f = s[cut:]
        if f in finalset and roots_ok(s[i:cut], coreset, ctset):
            best = cut; break
    if best is None:
        if roots_ok(s[i:], coreset, ctset):
            return els + roots_elements(s[i:], coreset, ctset), True   # مقبول بلا نهائي
        return els, False
    els += roots_elements(s[i:best], coreset, ctset)
    els.append((s[best:], '{f}'))
    return els, True

def roots_ok(s, coreset, ctset):
    i = 0
    while i < len(s):
        hit = False
        for L in (3, 2, 1):
            core = s[i:i+L]
            if len(core) == L and core in coreset:
                j = i + L
                for t in range(4, -1, -1):
                    if s[j:j+t] == 'e'*t and (s[j:j+t] == '' or s[j:j+t] in TAILS):
                        i = j + t; hit = True; break
                if hit: break
        if not hit:
            return False
    return True

def roots_elements(s, coreset, ctset):
    out = []; i = 0
    while i < len(s):
        for L in (3, 2, 1):
            core = s[i:i+L]
            if len(core) == L and core in coreset:
                j = i + L; t = 0
                for tt in range(4, -1, -1):
                    if s[j:j+tt] == 'e'*tt:
                        t = tt; break
                out.append((s[i:j+t], '{ct}' if t else '{c}'))
                i = j + t; break
        else:
            break
    return out

def main(manuscript=None, outdir=None):
    b5 = load_bar5(); cl = load_cls()
    manuscript = find_manuscript(manuscript)
    outdir = outdir or HERE
    words = b5.load_manuscript(manuscript)

    # ١) الـ29 رمزًا من مخزون الكود نفسه
    shapes = collections.Counter(u for w in words for u in b5.tokenize(w))
    assert len(shapes) == 29, len(shapes)

    # ٢) الـ52 وحدة + أثر الدمج
    wl = [[u for u in b5.tokenize(w)] for w in words]
    SIG = len(shapes); lg = math.log2(SIG)
    def cost(units):
        c = collections.Counter(units); n = sum(c.values()); H = b5.entropy(c)
        return n*H + sum(len(u)*lg for u in c), H, n, c
    cur = wl; L,H,n,c = cost([u for w in cur for u in w])
    merges = []
    while len(merges) < 400:
        pairs = collections.Counter()
        for w in cur:
            for i in range(len(w)-1): pairs[(w[i], w[i+1])] += 1
        if not pairs: break
        best, bc = pairs.most_common(1)[0]
        if len(best[0])+len(best[1]) > 6: break
        new = []
        for w in cur:
            out=[];i=0
            while i < len(w):
                if i < len(w)-1 and w[i]==best[0] and w[i+1]==best[1]:
                    out.append(best[0]+best[1]); i+=2
                else:
                    out.append(w[i]); i+=1
            new.append(out)
        units = [u for w in new for u in w]
        L2,H2,n2,c2 = cost(units)
        if L2 < L-1e-12:
            merges.append({'step':len(merges)+1,'left':best[0],'right':best[1],'unit':best[0]+best[1],
                           'pair_count':bc,'dL':L2-L})
            cur, L,H,n,c = new, L2,H2,n2,c2
        else:
            merges.append({'step':None,'candidate':best[0]+best[1],'pair_count':bc,'dL':L2-L,'stopped':True})
            break
    units_final = collections.Counter(u for w in cur for u in w)
    assert len(units_final) == 52, len(units_final)

    # ٣) عناصر M2 الموجودة فعلًا في النص (بالتفكيك)
    finalset = set(finals()); coreset = set(c_values()); ctset = set(ct_values())
    root_count = collections.Counter(); final_count = collections.Counter(); pref_count = collections.Counter()
    for w in words:
        if cl.classify(w) == 'invalid':
            continue
        # أفضل تقطيع (أقل بلوكات)
        n = len(w); best = None
        def rec(i, acc):
            nonlocal best
            if best is not None and len(acc) >= len(best): return
            if i == n:
                if acc: best = list(acc)
                return
            for j in range(i+1, n+1):
                if cl.block_status(w[i:j]) in ('valid','acceptable'):
                    acc.append(w[i:j]); rec(j, acc); acc.pop()
        rec(0, [])
        if not best: continue
        for b in best:
            els, ok = block_elements(b, finalset, coreset, ctset)
            if not ok: continue
            for e, kind in els:
                if kind == '{q}': pref_count[e] += 1
                elif kind == '{f}': final_count[e] += 1
                else: root_count[e] += 1

    rows140 = [('q','{q}',pref_count.get('q',0))]
    rows140 += [(e,'{c}' if e not in ctset else '{ct}', n) for e,n in root_count.most_common()]
    rows140 += [(e,'{f}', n) for e,n in final_count.most_common()]

    with open(os.path.join(outdir, 'm2_140.csv'),'w',newline='',encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['element','pattern','count_in_zl3b','set'])
        for e,p,n in rows140:
            w.writerow([e,p,n,'root' if p in ('{c}','{ct}') else ('prefix' if p=='{q}' else 'final')])

    m2_set = set(e for e,_,_ in rows140)

    # ٤) تصنيف الـ52 وحدة
    def classify_unit(u):
        # المفرد يُختبر على المجموعة النظرية (99 نهائيًا، 25 {c}، 100 {ct}، q)
        # لا على العناصر التي وُجدت في النص فقط، لأن عنصرًا سليمًا قد لا يظهر مفردًا في تقطيعي.
        if u == 'q': return 'single', 'prefix {q}', ''
        if u in finalset: return 'single', 'final {f}', ''
        if u in ctset: return 'single', 'root {ct}', ''
        if u in coreset: return 'single', 'root {c}', ''
        if u in m2_set: return 'single', 'element', ''
        els, ok = block_elements(u, finalset, coreset, ctset)
        if ok and els:
            return 'composition', '+'.join('%s%s' % (e, k) for e, k in els), 'تركيب سليم داخل بلوك'
        # ١) ذيل أو أعواد i فقط
        if u and set(u) <= {'e'}:
            return 'invalid', '', 'ذيل بلا core (إحدى حالات البطلان الثلاث في M2)'
        if u and set(u) <= {'i'}:
            return 'invalid', '', 'أعواد i بلا دائرة ولا سائل (جزء نهائي، ليس نهائيًا كاملًا)'
        # ٢) يبدأ بذيل ثم عناصر سليمة
        for lead in range(1, 5):
            head = u[:lead]
            if head and set(head) <= {'e'}:
                els2, ok2 = block_elements(u[lead:], finalset, coreset, ctset)
                if ok2 and els2:
                    return 'invalid', '', 'يبدأ بذيل (%s) ثم %s: سليم داخل بلوك، غير صالح كوحدة مستقلة' % (
                        head, '+'.join('%s%s' % (e, k) for e, k in els2))
        # ٣) نهائي ثم بقية (يمر على حد بلوك)
        for cut in range(len(u) - 1, 0, -1):
            if u[:cut] in finalset:
                els3, ok3 = block_elements(u[cut:], finalset, coreset, ctset)
                if ok3 and els3:
                    return 'invalid', '', 'نهائي (%s) ثم بلوك جديد: يمر على حد بلوك' % u[:cut]
        # ٤) حروف c/h المتبقية من المشنقة غير المنتظمة
        if set(u) & set('hc'):
            return 'invalid', '', 'حروف c/h خارج عناصر M2 (بقايا المشنقة غير المنتظمة؛ M2a يحوّلها c→o و h→e)'
        # ٥) حروف خارج أبجدية M2
        if set(u) & set('gxjbuvz'):
            return 'invalid', '', 'حرف خارج أبجدية M2 (g/x/j/b/u/v/z)'
        return 'invalid', '', 'غير سليم'

    unit_rows = []
    for u, cnt in units_final.most_common():
        origin = 'original' if u in shapes else 'merged'
        src = ''
        for m in merges:
            if m.get('unit') == u:
                src = '%s+%s' % (m['left'], m['right'])
        cls, detail, reason = classify_unit(u)
        unit_rows.append({'unit':u,'count':cnt,'origin':origin,'from':src,'m2_class':cls,'m2_detail':detail,
                          'reason':reason,'in_140':u in m2_set})

    with open(os.path.join(outdir, '52units.csv'),'w',newline='',encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['unit','count','origin','merged_from','m2_class','m2_detail','reason','in_140'])
        for r in unit_rows:
            w.writerow([r['unit'],r['count'],r['origin'],r['from'],r['m2_class'],r['m2_detail'],r['reason'],r['in_140']])

    with open(os.path.join(outdir, 'intersection.csv'),'w',newline='',encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['unit','count','in_140','m2_class','m2_detail','reason'])
        for r in unit_rows:
            w.writerow([r['unit'],r['count'],r['in_140'],r['m2_class'],r['m2_detail'],r['reason']])

    inter = [r for r in unit_rows if r['in_140']]
    only52 = [r for r in unit_rows if not r['in_140']]
    only140 = sorted(m2_set - set(u for u in units_final))

    n_single = sum(1 for r in unit_rows if r['m2_class']=='single')
    n_comp = sum(1 for r in unit_rows if r['m2_class']=='composition')
    n_inv = sum(1 for r in unit_rows if r['m2_class']=='invalid')
    cnt_single = sum(r['count'] for r in unit_rows if r['m2_class']=='single')
    cnt_comp = sum(r['count'] for r in unit_rows if r['m2_class']=='composition')
    cnt_inv = sum(r['count'] for r in unit_rows if r['m2_class']=='invalid')
    total_cnt = sum(r['count'] for r in unit_rows)

    out = {
        'symbols_29': [{'symbol':u,'count':n} for u,n in shapes.most_common()],
        'merges': merges,
        'units_52': unit_rows,
        'm2_counts': {'prefix':1,'c_values':len(c_values()),'ct_values':len(ct_values()),
                      'finals_theoretical':len(finals()),
                      'roots_occurring_in_zl':len(root_count),'finals_occurring_in_zl':len(final_count),
                      'm2_140_derived':len(rows140),'theoretical_total':1+len(c_values())+len(ct_values())+len(finals())},
        'C': {'units_in_140':len(inter),'units_not_in_140':len(only52),
              'only52':[r['unit'] for r in only52],'only140_count':len(only140)},
        'C2': {'single':n_single,'composition':n_comp,'invalid':n_inv,
               'single_tokens':cnt_single,'composition_tokens':cnt_comp,'invalid_tokens':cnt_inv,
               'total_tokens':total_cnt},
    }
    json.dump(out, open(os.path.join(outdir, 'step3-numbers.json'),'w',encoding='utf-8'), indent=1, ensure_ascii=False)

    print('29 symbols:', ', '.join('%s=%d' % (u,n) for u,n in shapes.most_common()))
    print('merges:', len([m for m in merges if m.get('unit')]))
    print('roots occurring', len(root_count), 'finals occurring', len(final_count), 'derived 140 =', len(rows140))
    print('C: in140', len(inter), 'not in140', len(only52), [r['unit'] for r in only52], 'only140', len(only140))
    print('C2: single', n_single, 'composition', n_comp, 'invalid', n_inv, '| tokens', cnt_single, cnt_comp, cnt_inv, 'of', total_cnt)
    for r in unit_rows: print('   ', r['unit'], r['count'], r['origin'], r['from'], r['m2_class'], r['m2_detail'], r['reason'])

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--manuscript')
    ap.add_argument('--outdir', default=HERE)
    a = ap.parse_args()
    main(a.manuscript, a.outdir)
