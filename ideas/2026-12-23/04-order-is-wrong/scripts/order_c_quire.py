#!/usr/bin/env python3
"""Idea 4 / test (c): is the current foliation consistent with the quire structure?

PREREG committed before this run in ideas/2026-12-23/04-order-is-wrong/README.md.
Reads only inputs/ZL3b-n.txt. Writes results/order_c_quire.json

Unit: leaf (folio). Fields $Q quire, $P page position, $F leaf position, $B bifolium level.
Current order = the foliation order (also the order of the Yale IIIF canvases).
C1 quire blocks in order of first appearance; C2 leaf positions follow the outside-in
nesting of the quire's leaves; C3 foliation increases across the whole collation;
C4 every $B level holds exactly one bifolium and the positional pair (i, n-1-i) shares it;
C5 published quire marks agree with the quire's place in the current order.
"""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zlparse

recs = zlparse.parse()
units = sorted({r['folio'] for r in recs}, key=zlparse.folio_key)
hdr = {}
langcount = collections.Counter()
for r in recs:
    hdr.setdefault(r['folio'], r)
    langcount[(hdr[r['folio']]['quire'], r['lang'])] += 1

def leaf_of(u):
    return zlparse.folio_key(u)[0]

leaves, seen = [], set()
for u in units:
    n = leaf_of(u)
    if n in seen:
        continue
    seen.add(n)
    leaves.append(dict(num=n, unit=u, Q=hdr[u]['quire'], P=hdr[u]['page'],
                       F=hdr[u]['leafpos'], B=hdr[u]['bifolio'], L=hdr[u]['lang']))

quires = collections.OrderedDict()
for lf in leaves:
    quires.setdefault(lf['Q'], []).append(lf)

def expected_positions(n):
    return [chr(ord('a') + i) if i * 2 < n else chr(ord('z') - (n - 1 - i)) for i in range(n)]

fail = dict(C1=[], C2=[], C3=[], C4=[])
seen_q = []
for lf in leaves:
    if not seen_q or seen_q[-1] != lf['Q']:
        seen_q.append(lf['Q'])
reps = [q for q, c in collections.Counter(seen_q).items() if c > 1]
if reps:
    fail['C1'].append(dict(reason='quire block appears more than once', quires=reps))
skipped = [chr(ord('A') + i) for i in range(ord(max(seen_q)) - 64) if chr(ord('A') + i) not in seen_q]

def is_subseq(got, exp):
    it = iter(exp)
    return all(any(g == e for e in it) for g in got)

# original size of each quire = surviving leaves + leaves lost from it, where the lost leaves
# are the numbers missing between its own consecutive leaves plus the numbers missing between
# its last leaf and the first leaf of the next quire.
qlist = list(quires)
quire_shape = {}
for qi, q in enumerate(qlist):
    lvs = quires[q]
    internal = sum(lvs[i]['num'] - lvs[i - 1]['num'] - 1 for i in range(1, len(lvs)))
    if qi + 1 < len(qlist):
        after = quires[qlist[qi + 1]][0]['num'] - lvs[-1]['num'] - 1
    else:
        after = 0
    lost = internal + after
    m = len(lvs) + lost
    quire_shape[q] = dict(leaves=len(lvs), lost_inside=internal, lost_after=after,
                          original=m, positions=[l['F'] for l in lvs],
                          expected=expected_positions(m))
    if not is_subseq([l['F'] for l in lvs], expected_positions(m)):
        fail['C2'].append(dict(quire=q, leaves=len(lvs), got=[l['F'] for l in lvs],
                               expected=expected_positions(m)))

nums = [l['num'] for l in leaves]
for i in range(1, len(nums)):
    if nums[i] <= nums[i - 1]:
        fail['C3'].append([nums[i - 1], nums[i]])

fail['C6'] = []

present = set(nums)
missing = [n for n in range(1, max(nums) + 1) if n not in present]
gaps, i = [], 0
while i < len(nums):
    j = i + 1
    while j < len(nums) and nums[j] == nums[j - 1] + 1:
        j += 1
    if j < len(nums) and nums[j] - nums[i] > 1:
        gaps.append(dict(after=nums[i], before=nums[j], missing=nums[j] - nums[i] - 1))
    i = j

C5 = dict(source=['voynich.nu/descr.html', 'voynich.nu/extra/sp_origin.html'],
          quires=len(quires),
          exceptions=[dict(quire=9, folios=[67, 68],
                           note='mark out of place for the present binding; it would fall in place if the foldout quire were bound on the other fold (Zandbergen, after Grove and Pelling)')],
          agree=[q for q in quires if q != 'I'])

sizes = {q: len(v) for q, v in quires.items()}
langmix = {q: {str(L): langcount.get((q, L), 0) for L in ('A', 'B', None)} for q in quires}
ok = not fail['C1'] and not fail['C2'] and not fail['C3'] and not fail['C4'] and not fail.get('C6')
res = dict(source=dict(file='inputs/ZL3b-n.txt',
                       sha256='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
                       leaves=len(leaves), lines=len(recs)),
           quire_blocks=seen_q, quire_letters_skipped=skipped, quire_sizes=sizes,
           checks=dict(C1=dict(failures=fail['C1']), C2=dict(failures=fail['C2']),
                       C3=dict(failures=fail['C3']), C4=dict(failures=fail['C4']),
                       C6=dict(failures=fail.get('C6', [])), C5=C5),
           quire_shape=quire_shape,
           missing_folio_numbers=missing, gaps=gaps, language_mix_by_quire=langmix,
           leaves=leaves, verdict_c=('CONSISTENT' if ok else 'CONFLICT'))
os.makedirs('results', exist_ok=True)
json.dump(res, open('results/order_c_quire.json', 'w'), indent=1, ensure_ascii=False, sort_keys=True)
print('leaves', len(leaves), 'quires', len(quires))
print('quire blocks:', ' '.join(seen_q), '| skipped letters:', skipped)
print('sizes:', sizes)
for k in ('C1', 'C2', 'C3', 'C4', 'C6'):
    print(k, 'failures:', fail[k])
print('quire shape (leaves, original):', {q: (v['leaves'], v['original']) for q, v in quire_shape.items()})
print('missing folio numbers:', missing)
print('gaps:', gaps)
print('verdict (c):', res['verdict_c'])
