#!/usr/bin/env python3
"""Build the page order for ZL3b under Greshko's proposed bifolium reordering.

AUTHOR: Instinct

Input A: inputs/ZL3b-n.txt  (ZL3b transliteration, folio blocks)
Input B: greshko-consensus-seriation.json  (export from
         github.com/greshko/vms-seriation @ 59f3352,
         outputs_final/consensus_seriation/voynich-viewer-consensus-seriation.json)

Rule (written in PREREG.md before any run):
  * the reordering moves folios as whole blocks; nothing inside a folio is touched;
  * inside one bifolium "a|b" (a<b) the order is folio a then folio b
    (one sheet, read a_r, a_v, b_r, b_v);
  * bifolia keep the order they have inside each gathering in the export;
  * gatherings keep the order 1..16 of the export;
  * folios that carry no text in ZL3b are skipped (they take no position);
  * the bifolium the export leaves unplaced keeps no position and is reported.

Usage:
  python3 build_order.py --order current --corpus OUT.txt --manifest OUT.json
  python3 build_order.py --order greshko --corpus OUT.txt --manifest OUT.json
"""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
ZL = os.path.join(REPO, 'inputs', 'ZL3b-n.txt')
GR = os.path.join(HERE, 'greshko-consensus-seriation.json')

PAGE = re.compile(r'^<f(\d+)([rv])(\d*)>')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def split_blocks(path):
    """header lines + one block per page tag, blocks in file order."""
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    header, blocks = [], []
    for ln in lines:
        if PAGE.match(ln):
            blocks.append({'tag': PAGE.match(ln).group(0)[1:-1],
                           'folio': int(PAGE.match(ln).group(1)),
                           'lines': [ln]})
        elif blocks:
            blocks[-1]['lines'].append(ln)
        else:
            header.append(ln)
    return header, blocks


def greshko_folio_order():
    d = json.load(open(GR, encoding='utf-8'))
    order = d['orders'][0]
    seq, placed_bifolia, unplaced = [], [], order.get('unplaced', [])
    for g in order['gatherings']:
        for b in g['bifolia']:
            a, c = (int(x) for x in b.split('|'))
            placed_bifolia.append((g['quire'], b, a, c))
            seq.extend([min(a, c), max(a, c)])
    return seq, placed_bifolia, unplaced


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--order', required=True, choices=['current', 'greshko'])
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--manifest', required=True)
    a = ap.parse_args()

    header, blocks = split_blocks(ZL)
    by_folio = {}
    for b in blocks:
        by_folio.setdefault(b['folio'], []).append(b)
    folios_in_file = sorted(by_folio)

    if a.order == 'current':
        seq = folios_in_file
        placed, unplaced = [], []
        note = 'current codex order = order of folios in the ZL3b file'
    else:
        seq, placed, unplaced = greshko_folio_order()
        note = 'Greshko 2026 consensus seriation (bifolium level, all-singulion)'
        # dedupe guard
        assert len(seq) == len(set(seq)), 'a folio appears twice in the export'

    text_folios = [f for f in seq if f in by_folio]
    skipped = [f for f in seq if f not in by_folio]
    not_placed = [f for f in folios_in_file if f not in set(seq)]

    out = list(header)
    page_order = []
    for f in text_folios:
        for b in by_folio[f]:
            out.extend(b['lines'])
            page_order.append(b['tag'])
    body = '\n'.join(out)

    with open(a.corpus, 'w', encoding='utf-8') as fh:
        fh.write(body)

    manifest = {
        'order': a.order,
        'note': note,
        'inputs': {'ZL3b': {'path': 'inputs/ZL3b-n.txt', 'sha256': sha(ZL)},
                   'greshko': {'path': 'greshko-consensus-seriation.json', 'sha256': sha(GR)}},
        'output_corpus_sha256': sha(a.corpus),
        'folios_in_zl3b': len(folios_in_file),
        'pages_in_zl3b': len(blocks),
        'folios_placed': len(text_folios),
        'folios_in_order_but_without_text': skipped,
        'folios_in_zl3b_but_not_in_order': not_placed,
        'bifolia_in_order': len(placed),
        'bifolia_unplaced_in_export': unplaced,
        'page_order': page_order,
    }
    json.dump(manifest, open(a.manifest, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print(json.dumps({k: v for k, v in manifest.items() if k != 'page_order'},
                     ensure_ascii=False, indent=1))
    print('pages ordered:', len(page_order))
    # hard checks
    assert len(page_order) == len(blocks), 'page count changed'
    assert sorted(page_order) == sorted(b['tag'] for b in blocks), 'page identity set changed'
    if a.order == 'current':
        assert manifest['output_corpus_sha256'] == manifest['inputs']['ZL3b']['sha256'], \
            'current order must reproduce the input byte for byte'
        print('OK: current order reproduces inputs/ZL3b-n.txt byte for byte')


if __name__ == '__main__':
    main()
