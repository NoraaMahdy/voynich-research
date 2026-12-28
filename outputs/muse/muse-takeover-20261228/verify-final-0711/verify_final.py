#!/usr/bin/env python3
"""Independent verification of seq1642 final-file claims.
Chain/criteria: CHAIN-20261228-0711.md (written before computation)."""
import csv, hashlib, importlib.util, collections, json, pathlib, io
base = pathlib.Path(__file__).parent
parent = base.parent
claimed = {
 'letters.csv':'617c223e35d6208ddd2225b5dfe46d13663d98283c6d5b5445d0aa7bd69fc164',
 'letters-b.csv':'a8a422d943dbb633cd9479649eb7d064366252a8eb0c189c07cdf4c1fc43158f',
 'boxes.csv':'62ddaffa3c7a2a0b0effd423cc0bfedae85974aebe7646ec049a902c494b583a',
 'manual.csv':'6afb4ef1e83886fe6467ee7a5a09ba3a6818b5fa317cc51ec24157e362f0088b',
 'RESULT-heldout-2026-12-28.md':'188258531bc67f5e78c679b1719c1f406dada0fb0dd453e8b41a46ef71d7be46',
}
# step1: extract exact text from GitHub connector JSON, hash bytes
texts = {}; hashes = {}
for name in claimed:
    doc = json.loads((base/'inputs'/f'{name}.gh.json').read_text())
    res = [c for c in doc['result']['content'] if 'resource' in c]
    assert len(res) == 1, (name, len(res))
    text = res[0]['resource']['text']
    texts[name] = text
    raw = text.encode('utf-8')
    (base/'inputs'/name).write_bytes(raw)
    hashes[name] = hashlib.sha256(raw).hexdigest()
    print(f'step1 {name} bytes={len(raw)} sha256={hashes[name]} claimed={claimed[name]} match={hashes[name]==claimed[name]}')
verdict1 = 'HASHES_MATCH' if hashes == claimed else 'HASH_MISMATCH'
print(f'step1 verdict={verdict1}')
assert verdict1 == 'HASHES_MATCH', 'KILL step1 hash mismatch'

# step2: independent recount, no heldout_stats
def recount(name):
    rows = list(csv.DictReader(io.StringIO(texts[name])))
    labels = collections.Counter(r['label'] for r in rows)
    lines = {(r['page'], r['line']) for r in rows}
    pages = {r['page'] for r in rows}
    per_page = {}
    for p in sorted(pages):
        pr = [r for r in rows if r['page'] == p]
        per_page[p] = dict(rows=len(pr), named=sum(1 for r in pr if r['label'] != 'NC'),
                           nc=sum(1 for r in pr if r['label'] == 'NC'))
    out = dict(rows=len(rows), named=len(rows)-labels.get('NC',0), nc=labels.get('NC',0),
               lines=len(lines), pages=len(pages), labels=dict(sorted(labels.items())), per_page=per_page)
    print(f"step2 {name} rows={out['rows']} named={out['named']} nc={out['nc']} lines={out['lines']} pages={out['pages']}")
    for p, d in per_page.items():
        print(f"step2 {name} page={p} rows={d['rows']} named={d['named']} nc={d['nc']}")
    print(f"step2 {name} labels={out['labels']}")
    return out
ra = recount('letters.csv'); rb = recount('letters-b.csv')
verdict2 = 'RECOUNT_MATCH' if (ra['rows'],ra['named'],ra['nc'],ra['lines'],ra['pages'])==(1018,462,556,20,4) else 'RECOUNT_MISMATCH'
print(f'step2 verdict={verdict2} named_share={ra["named"]/ra["rows"]:.4f} nc_share={ra["nc"]/ra["rows"]:.4f}')

# step3: locked match_lines from v313 heldout_stats (local copy, hash-pinned in 0356 chain)
hs_path = parent/'inputs/v313-heldout_stats.py'
hs_hash = hashlib.sha256(hs_path.read_bytes()).hexdigest()
print(f'step3 heldout_stats.py sha256={hs_hash}')
assert hs_hash == '9433d1e36148676b7e2666eff1ce180d998e6459cd7bf65a29a0ad6255671989'
spec = importlib.util.spec_from_file_location('hs', hs_path)
hs = importlib.util.module_from_spec(spec); spec.loader.exec_module(hs)
A = hs.by_line(hs.load(str(base/'inputs/letters.csv')))
B = hs.by_line(hs.load(str(base/'inputs/letters-b.csv')))
pairs=[]; un_a=[]; un_b=[]
for key in sorted(set(A)&set(B)):
    a=sorted(A[key],key=lambda r:r['idx']); b=sorted(B[key],key=lambda r:r['idx'])
    pr,ua,ub = hs.match_lines(a,b)
    pairs += [(key,x,y) for x,y in pr]; un_a += [(key,r) for r in ua]; un_b += [(key,r) for r in ub]
agree = sum(1 for _,x,y in pairs if x['base']==y['base'])
cats = collections.Counter(); cat_agree = collections.Counter()
for _,x,y in pairs:
    c = 'both_nc' if x['base']=='NC' and y['base']=='NC' else ('one_nc' if 'NC' in (x['base'],y['base']) else 'both_named')
    cats[c]+=1
    if x['base']==y['base']: cat_agree[c]+=1
cond = cat_agree['both_named']/cats['both_named'] if cats['both_named'] else None
verdict3 = 'NAMING_REOPENED' if cond is not None and cond>=0.40 else 'NAMING_UNRELIABLE_STANDS'
print(f'step3 pairs={len(pairs)} agree={agree} raw={agree/len(pairs):.4f} unmatched_a={len(un_a)} unmatched_b={len(un_b)}')
for c in ['both_nc','one_nc','both_named']:
    print(f'step3 {c} n={cats[c]} agree={cat_agree[c]}')
print(f'step3 conditional_named={cat_agree["both_named"]}/{cats["both_named"]}={cond:.4f} verdict={verdict3}')
with open(base/'pairs-final-0711.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['page','line','a_idx','a_label','a_x0','a_x1','b_idx','b_label','b_x0','b_x1','agree'])
    for (page,line),x,y in pairs:
        w.writerow([page,line,x['idx'],x['base'],x['x0'],x['x1'],y['idx'],y['base'],y['x0'],y['x1'],int(x['base']==y['base'])])
out = dict(commit='fa61791b702f195d3e05a43ef1f53e36d41eedbf', hashes=hashes, verdict1=verdict1,
           recount_a=ra, recount_b=rb, verdict2=verdict2, pairs=len(pairs), agree=agree,
           unmatched_a=len(un_a), unmatched_b=len(un_b), cats=dict(cats), cat_agree=dict(cat_agree),
           conditional_named_agreement=cond, verdict3=verdict3)
(base/'verify-final-0711.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
print('wrote pairs-final-0711.csv verify-final-0711.json')
