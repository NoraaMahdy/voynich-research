#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_cypriot.py — 3.1: build a Cypriot syllabic corpus from the published IG XV digital edition.

Source (PREREG.md): Inscriptiones Graecae XV (Cyprus), BBAW digital edition,
https://telota.bbaw.de/ig/api/xml/<IG-Nummer>, licence CC BY 4.0, 1,509 inscriptions
harvested 2026-12-22 18:34-18:36 EET into a local directory of EpiDoc XML files.

Extraction rules, fixed in PREREG.md before the run:
  * text from div[@type="edition"], lines split at <lb>, words at whitespace
  * a syllabic word has at least one hyphen, all syllables are Latin letters (a-z plus
    dotted letters such as o-dot and e-dot), and no Greek character
  * a syllable is a hyphen-separated piece; pieces containing "..", "." or brackets are
    dropped as unreadable lacunae
  * a word left with fewer than two syllables after that is dropped
Encoding: one line per fragment; words separated by one space; syllables inside a word
joined by "-", one symbol per syllable.

Outputs: data/cypriot-syllabic.txt, data/MANIFEST.json, results/cypriot-counts.json
Run: python3 build_cypriot.py --xml-dir DIR
"""
import argparse
import collections
import unicodedata
import hashlib
import json
import os
import re
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
OUTDIR = os.path.join(ROOT, 'results')
DATADIR = os.path.join(ROOT, 'data')
NS = '{http://www.tei-c.org/ns/1.0}'
LATIN_OK = re.compile(r'^[a-zA-Z\u1ecd-\u1ecf\u0323\u0307\u0304\u0306]+$')
GREEK = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff]')


def _div_text(div):
    """concatenate a textpart div's text, inserting a newline at every <lb>"""
    parts = []

    def walk(el):
        if el.tag == NS + 'lb':
            parts.append('\n')
        if el.text:
            parts.append(el.text)
        for ch in el:
            walk(ch)
        if el.tail:
            parts.append(el.tail)

    walk(div)
    return ''.join(parts)


def edition_fragments(path):
    """-> list of fragments; each fragment is a list of non-empty lines of text"""
    try:
        tree = ET.parse(path)
    except ET.ParseError:
        # fallback for the few files whose XML is malformed: take the raw edition block
        raw = open(path, encoding='utf-8', errors='replace').read()
        i = raw.find('type="edition"')
        if i < 0:
            return None
        j = raw.find('type="translation"', i)
        block = raw[i:j if j > 0 else len(raw)]
        block = re.sub(r'<[^>]*>', ' ', block)
        block = block.replace('type="edition"', ' ').replace('xml:space="preserve"', ' ')
        lines = [ln.strip() for ln in block.split('\n')]
        lines = [ln for ln in lines if ln]
        return [lines] if lines else None
    root = tree.getroot()
    frags = []
    for div in root.iter(NS + 'div'):
        if div.get('type') != 'edition':
            continue
        parts = [d for d in div.iter(NS + 'div') if d.get('type') == 'textpart']
        if not parts:
            parts = [div]
        for d in parts:
            txt = _div_text(d)
            lines = [ln.strip() for ln in txt.split('\n')]
            lines = [ln for ln in lines if ln]
            if lines:
                frags.append(lines)
    return frags


def syllabic_words(frag):
    out = []
    for line in frag:
        for w in line.split():
            if '-' not in w or GREEK.search(w):
                continue
            pieces = [p.strip() for p in w.split('-')]
            pieces = [p for p in pieces if p and '..' not in p and '.' not in p
                      and '[' not in p and ']' not in p and LATIN_OK.match(p)]
            if len(pieces) < 2:
                continue
            out.append('-'.join(pieces))
    return out


DOTS = '\u0323\u0307\u0304\u0306\u0308\u0331'


def normalise(text):
    """strip combining marks and fold dotted vowels to their plain letter"""
    t = unicodedata.normalize('NFD', text)
    t = ''.join(c for c in t if c not in DOTS)
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u1ecd', 'o').replace('\u1ebd', 'e')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--xml-dir', required=True)
    args = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(DATADIR, exist_ok=True)
    files = sorted(f for f in os.listdir(args.xml_dir) if f.endswith('.xml'))
    lines_out = []
    inscriptions_with_text = 0
    words_total = 0
    syl_counter = collections.Counter()
    per_inscription = {}
    skipped = []
    for f in files:
        frags = edition_fragments(os.path.join(args.xml_dir, f))
        if frags is None:
            skipped.append(f)
            continue
        ins_words = 0
        for frag in frags:
            ws = syllabic_words(frag)
            if not ws:
                continue
            lines_out.append(' '.join(ws))
            ins_words += len(ws)
            for w in ws:
                for s in w.split('-'):
                    syl_counter[s] += 1
        if ins_words:
            inscriptions_with_text += 1
            per_inscription[f] = ins_words
            words_total += ins_words
    text = '\n'.join(lines_out) + '\n'
    corpus_path = os.path.join(DATADIR, 'cypriot-syllabic.txt')
    with open(corpus_path, 'w', encoding='utf-8') as fh:
        fh.write(text)
    norm = normalise(text)
    with open(os.path.join(DATADIR, 'cypriot-syllabic-normalized.txt'), 'w', encoding='utf-8') as fh:
        fh.write(norm)
    sha_norm = hashlib.sha256(norm.encode('utf-8')).hexdigest()
    syl_norm = collections.Counter(s2 for w in norm.split() for s2 in w.split('-'))
    sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
    counts = {'xml_files': len(files), 'parse_errors': skipped,
              'inscriptions_with_syllabic_text': inscriptions_with_text,
              'fragments_lines': len(lines_out), 'words': words_total,
              'syllables': sum(syl_counter.values()),
              'distinct_syllables': len(syl_counter),
              'top_syllables': syl_counter.most_common(15),
              'words_min': min(per_inscription.values()) if per_inscription else 0,
              'words_max': max(per_inscription.values()) if per_inscription else 0,
              'distinct_syllables_normalized': len(syl_norm),
              'top_syllables_normalized': syl_norm.most_common(12),
              'sha256_normalized': sha_norm,
              'sample_lines': lines_out[:6],
              'sample_lines_normalized': norm.split('\n')[:6]}
    verdict = ('valid as a control (>= 1000 words)' if words_total >= 1000
               else 'invalid (%d words, below the 1000 threshold)' % words_total)
    counts['verdict'] = verdict
    manifest = {
        'name': 'Cypriot syllabic corpus, IG XV (Cyprus) digital edition',
        'source': 'Inscriptiones Graecae XV, digital edition, Berlin-Brandenburgische Akademie der Wissenschaften',
        'source_url': 'https://telota.bbaw.de/ig/',
        'endpoint': 'https://telota.bbaw.de/ig/api/xml/<IG-Nummer>',
        'retrieved': '2026-12-22T18:34-18:36 EET',
        'license': 'CC BY 4.0 (stated in every EpiDoc file; reuse must link back to the edition page)',
        'inscriptions_listed': len(files),
        'inscriptions_with_syllabic_text': inscriptions_with_text,
        'words': words_total,
        'syllables': sum(syl_counter.values()),
        'distinct_syllables': len(syl_counter),
        'sha256': sha,
        'sha256_normalized': sha_norm,
        'files': ['cypriot-syllabic.txt', 'cypriot-syllabic-normalized.txt'],
        'encoding': 'UTF-8; one line per fragment; words separated by one space; syllables joined by "-" (one symbol per syllable)',
        'extraction_rules': 'see PREREG.md'}
    with open(os.path.join(DATADIR, 'MANIFEST.json'), 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False)
        fh.write('\n')
    with open(os.path.join(OUTDIR, 'cypriot-counts.json'), 'w', encoding='utf-8') as fh:
        json.dump({'counts': counts, 'manifest': manifest,
                   'inscriptions_by_words': dict(sorted(per_inscription.items(),
                                                        key=lambda kv: -kv[1])[:20])},
                  fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write('\n')
    print(json.dumps(counts, ensure_ascii=False, indent=1))
    print('sha256', sha)


if __name__ == '__main__':
    main()
