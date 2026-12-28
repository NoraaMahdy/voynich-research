#!/usr/bin/env python3
"""Diagnostic decomposition of reader agreement. Reuses locked match_lines.
Chain/criteria: CHAIN-20261228-0356.md (written before computation)."""
import csv, hashlib, importlib.util, collections, json, pathlib
base = pathlib.Path(__file__).parent
def sha(p): return hashlib.sha256((base/p).read_bytes()).hexdigest()
expected = {
 'letters.csv':'7f34813d315260e268548cc4649de4a96d3db11e85dbcf483fad44addd54ad7e',
 'letters-b.csv':'a8a422d943dbb633cd9479649eb7d064366252a8eb0c189c07cdf4c1fc43158f',
 'inputs/v313-heldout_stats.py':'9433d1e36148676b7e2666eff1ce180d998e6459cd7bf65a29a0ad6255671989',
}
hashes = {p: sha(p) for p in expected}
for p,h in expected.items():
    assert hashes[p]==h, (p,hashes[p])
print('hashes OK', json.dumps(hashes))
spec = importlib.util.spec_from_file_location('hs', base/'inputs/v313-heldout_stats.py')
hs = importlib.util.module_from_spec(spec); spec.loader.exec_module(hs)
A = hs.by_line(hs.load(str(base/'letters.csv')))
B = hs.by_line(hs.load(str(base/'letters-b.csv')))
pairs=[]; per_line=[]; un_a_all=[]; un_b_all=[]
for key in sorted(set(A)&set(B)):
    a=sorted(A[key],key=lambda r:r['idx']); b=sorted(B[key],key=lambda r:r['idx'])
    pr,ua,ub = hs.match_lines(a,b)
    pairs += [(key,x,y) for x,y in pr]; un_a_all += [(key,r) for r in ua]; un_b_all += [(key,r) for r in ub]
    per_line.append(dict(page=key[0],line=key[1],n_a=len(a),n_b=len(b),matched=len(pr),
        unmatched_a=len(ua),unmatched_b=len(ub),
        agree=sum(1 for x,y in pr if x['base']==y['base'])))
agree = sum(1 for _,x,y in pairs if x['base']==y['base'])
print(f'step1 pairs={len(pairs)} agree={agree} unmatched_a={len(un_a_all)} unmatched_b={len(un_b_all)}')
assert (len(pairs),agree,len(un_a_all),len(un_b_all))==(756,151,99,193), 'KILL step1 reproduction mismatch'
# step2 NC decomposition
cats = collections.Counter(); cat_agree=collections.Counter()
for _,x,y in pairs:
    c = 'both_nc' if x['base']=='NC' and y['base']=='NC' else ('one_nc' if 'NC' in (x['base'],y['base']) else 'both_named')
    cats[c]+=1
    if x['base']==y['base']: cat_agree[c]+=1
for c in ['both_nc','one_nc','both_named']:
    print(f'step2 {c} n={cats[c]} agree={cat_agree[c]} share={cat_agree[c]/cats[c]:.4f}' if cats[c] else f'step2 {c} n=0')
cond = cat_agree['both_named']/cats['both_named'] if cats['both_named'] else None
verdict2 = 'NAMING_USABLE' if cond>=0.60 else ('NAMING_UNRELIABLE' if cond<0.40 else 'INCONCLUSIVE')
print(f'step2 conditional_named_agreement={cond:.4f} verdict={verdict2}')
# per-label agreement among both_named (A label denominator)
lab_n=collections.Counter(); lab_agree=collections.Counter()
conf=collections.Counter()
for _,x,y in pairs:
    if x['base']!='NC' and y['base']!='NC':
        lab_n[x['base']]+=1
        if x['base']==y['base']: lab_agree[x['base']]+=1
        else: conf[tuple(sorted((x['base'],y['base'])))]+=1
for lab in sorted(lab_n):
    print(f'step2 label_A={lab} n={lab_n[lab]} agree={lab_agree[lab]} share={lab_agree[lab]/lab_n[lab]:.4f}')
# step3 unmatched by page/line + confusion
un_by_page=collections.Counter()
for (page,line),r in un_a_all+un_b_all: un_by_page[page]+=1
total_un=len(un_a_all)+len(un_b_all)
top_page,top_n=un_by_page.most_common(1)[0]
print(f'step3 unmatched_total={total_un} by_page={dict(sorted(un_by_page.items()))} top={top_page} {top_n}/{total_un}={top_n/total_un:.4f}')
print('step3 verdict_unmatched=' + ('LOCALIZED_PAGE' if top_n/total_un>0.50 else 'SYSTEMIC_BOUNDARY_DIFF'))
dis_named = cats['both_named']-cat_agree['both_named']
print(f'step3 named_disagreements={dis_named}')
for (l1,l2),n in conf.most_common():
    print(f'step3 confusion {l1}-{l2} n={n} share_of_named_disagreements={n/dis_named:.4f}')
top_conf = conf.most_common(1)[0] if conf else (None,0)
print('step3 verdict_confusion=' + ('SINGLE_BOUNDARY' if dis_named and top_conf[1]/dis_named>0.30 else 'DIFFUSE'))
for p in per_line:
    print(f"line {p['page']}_L{p['line']} nA={p['n_a']} nB={p['n_b']} matched={p['matched']} unA={p['unmatched_a']} unB={p['unmatched_b']} agree={p['agree']}")
# raw pairs file
with open(base/'agreement-pairs-20261228-0356.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['page','line','a_idx','a_label','a_x0','a_x1','b_idx','b_label','b_x0','b_x1','agree'])
    for (page,line),x,y in pairs:
        w.writerow([page,line,x['idx'],x['base'],x['x0'],x['x1'],y['idx'],y['base'],y['x0'],y['x1'],int(x['base']==y['base'])])
out=dict(hashes=hashes,pairs=len(pairs),agree=agree,unmatched_a=len(un_a_all),unmatched_b=len(un_b_all),
 cats=dict(cats),cat_agree=dict(cat_agree),conditional_named_agreement=cond,verdict2=verdict2,
 unmatched_by_page=dict(un_by_page),named_disagreements=dis_named,
 confusion={f'{a}-{b}':n for (a,b),n in conf.most_common()},per_line=per_line)
(base/'agreement-diag-20261228-0356.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
print('wrote agreement-pairs-20261228-0356.csv agreement-diag-20261228-0356.json')
