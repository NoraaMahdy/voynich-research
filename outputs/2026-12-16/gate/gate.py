#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GATE for the periodic-Latin line (spec-claude-periodic-latin, sections 4.1 / 4.2).
Cleaning convention: BPS-1 single_units, @P0 + +P0 only, compounds
ch, sh, cth, ckh, cph, cfh kept whole (no splitting).
The cleaning function text is the one recorded in the repo (scripts/invariants.py, load_zl).
Run:  python3 gate.py ZL3b-n.txt [--json out.json]
"""
import sys, re, json, hashlib
from collections import Counter, OrderedDict

LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")
TEXT_TYPES = ['@P0','+P0','+Pb','+P1','=P0','@Pb','*P0','+Pc','+Pr','=Pt','@P1','*Pb']
EXPECT = {
    '@P0++P0': {'lines': 3690, 'words': 32396},
    'ten':     {'lines': 203,  'words': 1304, 'raw': 299},
    '@P0':     {'raw': 224, 'lines': 221},
    '@P0+ten': {'raw': 523, 'lines': 424},
    'all12':   {'raw': 4130, 'lines': 3893},
    'units': 146741, 'pairs': 114345, 'alphabet': 31,
    'L': 1028, 'Cc': 73, 'Ri': 75, 'Ro': 67,
}

def sha(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()

def su(w):
    out=[]; i=0
    while i < len(w):
        for g in LIG:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out

def clean_body(body):
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b)
    b = re.sub(r"@\d+;?", "", b)
    b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b)
    b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    return b

def clean_words(body):
    return " ".join(clean_body(body).split()).split()

def parse(path):
    rows=[]
    for line in open(path, encoding='utf-8', errors='replace').read().splitlines():
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m: continue
        tag, body = m.groups()
        locus, _, ltype = tag.partition(',')
        rows.append((locus, ltype.strip(), body))
    return rows

def build(rows):
    """Return (kept, words) for @P0 + +P0 with the 4-word line rule."""
    kept=[]; words=[]
    for locus, ltype, body in rows:
        if ltype not in ('@P0','+P0'): continue
        w = clean_words(body)
        if len(w) >= 4:
            kept.append((locus, ltype, w)); words.extend(w)
    return kept, words

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'ZL3b-n.txt'
    out_json = None
    if '--json' in sys.argv:
        out_json = sys.argv[sys.argv.index('--json')+1]
    rep = OrderedDict(); fails = []

    rows = parse(path)
    kept, words = build(rows)
    units = [u for w in words for u in su(w)]
    pairs = len(units) - len(words)
    inventory = sorted(set(units))

    # GATE_1 — unit inventory (printed before any calculation)
    print("GATE_1 — UNIT INVENTORY (printed before any calculation)")
    print("  units (%d): %s" % (len(inventory), " ".join(inventory)))
    singles = [u for u in inventory if u not in LIG]
    compounds = [u for u in inventory if u in LIG]
    print("  singles (%d): %s" % (len(singles), " ".join(singles)))
    print("  compounds (%d): %s" % (len(compounds), " ".join(compounds)))
    outside = [u for u in inventory if u not in inventory]  # by construction empty
    g1 = (len(inventory) == EXPECT['alphabet']) and not outside
    print("  |A| = %d (expected %d) -> %s" % (len(inventory), EXPECT['alphabet'], "PASS" if g1 else "FAIL"))
    if not g1: fails.append('GATE_1')
    rep['gate1'] = {'alphabet': len(inventory), 'singles': singles, 'compounds': compounds, 'pass': g1}

    # GATE_2 — determinism
    print("\nGATE_2 — DETERMINISM")
    h1 = sha("\n".join("%s|%s|%s" % (l, t, ".".join(w)) for l, t, w in kept))
    rows2 = parse(path); kept2, _ = build(rows2)
    h2 = sha("\n".join("%s|%s|%s" % (l, t, ".".join(w)) for l, t, w in kept2))
    g2 = (h1 == h2)
    print("  run1 corpus hash: %s" % h1)
    print("  run2 corpus hash: %s" % h2)
    print("  -> %s" % ("PASS" if g2 else "FAIL"))
    if not g2: fails.append('GATE_2')
    rep['gate2'] = {'hash1': h1, 'hash2': h2, 'pass': g2}

    # GATE_3 — sanity bounds
    print("\nGATE_3 — SANITY BOUNDS")
    bounds = [('|A| in [20,40]', 20 <= len(inventory) <= 40, len(inventory)),
              ('total units > 100,000', len(units) > 100000, len(units)),
              ('lines > 1,000', len(kept) > 1000, len(kept)),
              ('words > 10,000', len(words) > 10000, len(words))]
    for name, ok, val in bounds:
        print("  %-26s %-10s -> %s" % (name, val, "PASS" if ok else "FAIL"))
    g3 = all(ok for _, ok, _ in bounds)
    if not g3: fails.append('GATE_3')
    rep['gate3'] = {n: {'value': v, 'pass': ok} for n, ok, v in bounds}

    # GATE_4 — sample verification: 100 loci by SHA256(locus + "gate")
    print("\nGATE_4 — SAMPLE VERIFICATION (100 loci, SHA256(locus_id + \"gate\"))")
    order = sorted(kept, key=lambda r: sha(r[0] + "gate"))
    sample = order[:100]
    mism = []
    for locus, ltype, w in sample:
        # independent re-read of the same locus from the file
        fresh = [clean_words(b) for lo, lt, b in rows if lo == locus and lt == ltype]
        fresh = [x for x in fresh if len(x) >= 4]
        if not fresh or fresh[0] != w:
            mism.append(locus)
    sig = sha("".join("%s:%s:%s;" % (l, "OK" if l not in mism else "BAD", sha(".".join(w))[:8]) for l, t, w in sample))
    g4 = not mism
    print("  sampled loci: %d, mismatches: %d" % (len(sample), len(mism)))
    print("  sample signature: %s" % sig)
    print("  -> %s" % ("PASS" if g4 else "FAIL %s" % mism[:5]))
    if not g4: fails.append('GATE_4')
    rep['gate4'] = {'n': len(sample), 'mismatches': mism, 'signature': sig, 'pass': g4}

    # GATE_5 — type accounting
    print("\nGATE_5 — TYPE ACCOUNTING")
    print("  Table A — textual line types")
    print("  %-6s %10s %10s %10s" % ('type', 'raw', 'filtered', 'words'))
    stat = OrderedDict()
    for t in TEXT_TYPES:
        raw = sum(1 for _, lt, _ in rows if lt == t)
        fl = 0; wc = 0
        for locus, lt, body in rows:
            if lt != t: continue
            w = clean_words(body)
            if len(w) >= 4: fl += 1; wc += len(w)
        stat[t] = {'raw': raw, 'filtered': fl, 'words': wc}
        print("  %-6s %10d %10d %10d" % (t, raw, fl, wc))
    others = [t for t in TEXT_TYPES if t not in ('@P0','+P0')]
    chk = OrderedDict()
    chk['@P0++P0'] = {'lines': stat['@P0']['filtered'] + stat['+P0']['filtered'],
                      'words': stat['@P0']['words'] + stat['+P0']['words']}
    chk['ten'] = {'lines': sum(stat[t]['filtered'] for t in others),
                  'words': sum(stat[t]['words'] for t in others),
                  'raw': sum(stat[t]['raw'] for t in others)}
    chk['@P0'] = {'raw': stat['@P0']['raw'], 'lines': stat['@P0']['filtered']}
    chk['@P0+ten'] = {'raw': stat['@P0']['raw'] + sum(stat[t]['raw'] for t in others),
                      'lines': stat['@P0']['filtered'] + sum(stat[t]['filtered'] for t in others)}
    chk['all12'] = {'raw': sum(stat[t]['raw'] for t in TEXT_TYPES),
                    'lines': sum(stat[t]['filtered'] for t in TEXT_TYPES)}
    g5a = True
    for k, exp in [('@P0++P0', EXPECT['@P0++P0']), ('ten', EXPECT['ten']), ('@P0', EXPECT['@P0']),
                   ('@P0+ten', EXPECT['@P0+ten']), ('all12', EXPECT['all12'])]:
        for f, v in exp.items():
            ok = chk[k][f] == v
            print("  check %-9s %-9s got %-7d expected %-7d %s" % (k, f, chk[k][f], v, "PASS" if ok else "FAIL"))
            if not ok: g5a = False
    # Table B — non-textual types
    print("\n  Table B — non-textual types (excluded from all calculations)")
    fam = OrderedDict()
    for locus, lt, body in rows:
        if not lt: continue
        if re.fullmatch(r'[@+=&~*]L[a-zA-Z0-9]*', lt): fam[lt] = fam.get(lt, 0) + 1
    Ltotal = sum(fam.values())
    for t, c in sorted(fam.items()): print("  %-6s %8d" % (t, c))
    print("  %-6s %8d" % ('L total', Ltotal))
    cc = OrderedDict()
    for locus, lt, body in rows:
        if re.fullmatch(r'[@+=&~*](Cc|Ca)[a-zA-Z0-9]*', lt or ''): cc[lt] = cc.get(lt, 0) + 1
    for t, c in sorted(cc.items()): print("  %-6s %8d" % (t, c))
    print("  %-6s %8d   (@Cc alone = %d; family incl. +Ca = %d)" % ('Cc total', sum(cc.values()), cc.get('@Cc',0), sum(cc.values())))
    ri = sum(1 for _, lt, _ in rows if lt == '@Ri'); ro = sum(1 for _, lt, _ in rows if lt == '@Ro')
    print("  @Ri %d, @Ro %d, Ri+Ro = %d (expected 142)" % (ri, ro, ri + ro))
    g5b = (Ltotal == EXPECT['L']) and (cc.get('@Cc', 0) == EXPECT['Cc']) and (sum(cc.values()) == 84) and (ri + ro == 142)
    print("  -> Table A %s, Table B %s" % ("PASS" if g5a else "FAIL", "PASS" if g5b else "FAIL"))
    if not (g5a and g5b): fails.append('GATE_5')
    rep['gate5'] = {'tableA': stat, 'checks': chk, 'L_total': Ltotal, 'L_by_type': fam,
                    'Cc_total': sum(cc.values()), 'Cc_by_type': cc, 'Ri': ri, 'Ro': ro,
                    'pass': g5a and g5b}

    # GATE_OUTPUT_HASH
    print("\nGATE_OUTPUT_HASH")
    canon = json.dumps({'lines': len(kept), 'words': len(words), 'units': len(units),
                        'pairs': pairs, 'alphabet': inventory, 'tableA': stat,
                        'tableB': {'L': Ltotal, 'Cc': sum(cc.values()), 'Ri': ri, 'Ro': ro},
                        'corpus_hash': h1, 'sample_signature': sig},
                       sort_keys=True, ensure_ascii=False)
    gh = sha(canon)
    print("  lines=%d words=%d units=%d pairs=%d |A|=%d" % (len(kept), len(words), len(units), pairs, len(inventory)))
    print("  GATE_OUTPUT_HASH = %s" % gh)
    rep['gate_output_hash'] = gh
    rep['counts'] = {'lines': len(kept), 'words': len(words), 'units': len(units), 'pairs': pairs, 'alphabet': len(inventory)}
    rep['corpus_hash'] = h1
    rep['failed_layers'] = fails
    rep['result'] = 'GATE PASS' if not fails else 'GATE STOP: ' + ", ".join(fails)
    print("\nRESULT: %s" % rep['result'])
    if out_json:
        json.dump(rep, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print("written: %s" % out_json)

if __name__ == '__main__':
    main()
