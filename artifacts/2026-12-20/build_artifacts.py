#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the 2026-12-20 artifact package for the records and numeric paths.

Everything here is deterministic and reproducible from the repository at
commit 30b3940 (github.com/NoraaMahdy/voynich-research).
Run:  python3 build_artifacts.py /tmp/repo /tmp/artifacts
"""
import sys, os, re, json, hashlib, csv
from pathlib import Path

REPO = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/repo')
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else '/tmp/artifacts')
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'calibration').mkdir(exist_ok=True)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_text(t):
    return hashlib.sha256(t.encode('utf-8')).hexdigest()


def sha_file(p):
    return sha_bytes(Path(p).read_bytes())


# ---------------------------------------------------------------- cleaning
# Verbatim from the repository's recorded implementation (outputs/2026-12-16/gate/gate.py,
# cleaning convention BPS-1 single_units, @P0 + +P0 only, compounds kept whole).
LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")

def su(w):
    out, i = [], 0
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


def _cleaning_text():
    import inspect
    parts = [inspect.getsource(f).rstrip("\n") for f in (su, clean_body, clean_words)]
    return "\n\n".join(parts)


CLEANING_FUNCTION_TEXT = _cleaning_text()


def parse_zl(path):
    rows = []
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m:
            continue
        tag, body = m.groups()
        locus, _, ltype = tag.partition(',')
        rows.append((locus.strip(), ltype.strip(), body))
    return rows


def build(rows):
    kept, words = [], []
    for locus, ltype, body in rows:
        if ltype not in ('@P0', '+P0'):
            continue
        w = clean_words(body)
        if len(w) >= 4:
            kept.append((locus, ltype, w))
            words.extend(w)
    return kept, words


# ---------------------------------------------------------------- sections
def load_sections():
    """page -> section, from inputs/section-map-pages.csv (page-level map)."""
    sec = {}
    with open(REPO / 'inputs/section-map-pages.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            sec[r['page'].strip()] = r['section'].strip()
    folio = {}
    with open(REPO / 'inputs/section-map.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            folio[r['folio'].strip()] = r['section'].strip()
    return sec, folio


def section_of(locus, page_sec, folio_sec):
    page = locus.split('.')[0]
    if page in page_sec:
        return page_sec[page]
    fol = re.match(r'^(f\d+)', page)
    if fol and fol.group(1) in folio_sec:
        return folio_sec[fol.group(1)]
    return 'unmapped'


# ---------------------------------------------------------------- 15% split
def reserved_count(n):
    return (3 * n + 10) // 20


def learn_count(r):
    return (7 * r + 5) // 10


def membership_hash(loci):
    return sha_text("\n".join(sorted(loci)) + "\n")


def split_rows(kept, page_sec, folio_sec, small_section_words=200):
    by_section = {}
    for r in kept:
        by_section.setdefault(section_of(r[0], page_sec, folio_sec), []).append(r)
    parts = {"learn": [], "selection": [], "heldout": []}
    per_section = []
    for section in sorted(by_section):
        rows = sorted(by_section[section], key=lambda r: (sha_text(r[0] + "42"), r[0]))
        words = sum(len(r[2]) for r in rows)
        n_res = 0 if words < small_section_words else reserved_count(len(rows))
        held, rest = rows[:n_res], rows[n_res:]
        n_learn = learn_count(len(rest))
        parts["heldout"] += held
        parts["learn"] += rest[:n_learn]
        parts["selection"] += rest[n_learn:]
        per_section.append({"section": section, "lines": len(rows), "words": words,
                            "reserved_lines": n_res})
    return parts, per_section


def split_global(kept):
    rows = sorted(kept, key=lambda r: (sha_text(r[0] + "42"), r[0]))
    n_res = reserved_count(len(rows))
    held, rest = rows[:n_res], rows[n_res:]
    n_learn = learn_count(len(rest))
    return {"learn": rest[:n_learn], "selection": rest[n_learn:], "heldout": held}


# ---------------------------------------------------------------- controls
def u64(h):
    return int.from_bytes(h[:8], 'big')


def scramble(words, c):
    """v24 SCRAMBLE_ALGO: Fisher-Yates descending, r = u64(SHA256("42|control|c|word|i|k")) mod (k+1);
    identity permutation is rotated left by one. Returns (words, rotations)."""
    out, rot = [], 0
    for i, w in enumerate(words):
        units = su(w)
        L = len(units)
        if L < 2:
            out.append(w)
            continue
        a = list(units)
        for k in range(L - 1, 0, -1):
            r = u64(hashlib.sha256(("42|control|%d|word|%d|%d" % (c, i, k)).encode()).digest()) % (k + 1)
            a[r], a[k] = a[k], a[r]
        if a == units:
            a = a[1:] + a[:1]
            rot += 1
        out.append(''.join(a))
    return out, rot


def main():
    manifest = []
    rows = parse_zl(REPO / 'inputs/ZL3b-n.txt')
    kept, words = build(rows)
    units = [u for w in words for u in su(w)]
    pairs = len(units) - len(words)
    inv = sorted(set(units))
    ref = {
        "lines": len(kept), "words": len(words), "units": len(units),
        "pairs": pairs, "alphabet": len(inv), "inventory": inv,
        "expected": {"lines": 3690, "words": 32396, "units": 146741,
                     "pairs": 114345, "alphabet": 31},
    }
    ref["matches_v22"] = all(ref[k] == ref["expected"][k] for k in ref["expected"])
    (OUT / 'reference-counts.json').write_text(json.dumps(ref, ensure_ascii=False, indent=1), encoding='utf-8')

    # ---- BPS-1 package
    schema_path = REPO / 'specs/bps1-schema-v5.json'
    schema_bytes = schema_path.read_bytes()
    schema_hash = sha_bytes(schema_bytes)
    rules = {
        "ligature_units": "single_units",
        "ivtff_alternatives": "read_first_only",
        "ivtff_braces": "deleted_whole",
        "tags_comments": "deleted",
        "at_nnn": "deleted",
        "comma": "word_break",
        "hyphen": "word_break",
        "line_break": "not_rejoined",
        "multiple_spaces": "single_separator",
        "numbers": "deleted",
        "punctuation_marks": "deleted",
        "apostrophe": "deleted",
    }
    rules_json = json.dumps(rules, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    bps1_hash = sha_text(schema_hash + "\n" + CLEANING_FUNCTION_TEXT + "\n" + rules_json)
    pkg = {
        "spec": "BPS-1", "spec_version": 5,
        "schema_file": "specs/bps1-schema-v5.json",
        "schema_hash": schema_hash,
        "cleaning_function_source": "outputs/2026-12-16/gate/gate.py (functions su, clean_body, clean_words)",
        "cleaning_function_text": CLEANING_FUNCTION_TEXT,
        "cleaning_function_sha256": sha_text(CLEANING_FUNCTION_TEXT),
        "rules_json": rules_json,
        "rules_json_sha256": sha_text(rules_json),
        "bps1_hash_formula": "SHA-256 over UTF-8 of schema_hash + LF + cleaning_function_text + LF + rules_json",
        "bps1_hash": bps1_hash,
        "known_defect": "BPS-1 v5 declares ligature_units single_units = 30 types; the applied cleaning keeps ch, sh, cth, ckh, cph, cfh = 6 compounds + 25 singles = 31. The extra line (cph, cfh) is the declared extension recorded in v22 section 4 and section 11.",
        "applied_counts": {"n_tokens": len(units), "n_types": len(inv),
                           "n_hapax": sum(1 for u in inv if units.count(u) == 1),
                           "mean_token_length": round(sum(len(u) for u in units) / len(units), 6)},
    }
    (OUT / 'bps1-package.json').write_text(json.dumps(pkg, ensure_ascii=False, indent=1), encoding='utf-8')

    # ---- 15% reserved set
    page_sec, folio_sec = load_sections()
    parts, per_section = split_rows(kept, page_sec, folio_sec)
    glob = split_global(kept)
    summary = {
        "rule": "v22 section 8: within each section, loci sorted by SHA256(locus_id + '42') ascending; "
                "reserved_count(n) = (3n+10)//20 lines (~15%); of the remainder learn_count(r) = (7r+5)//10 (~70% of "
                "the remainder = 59.5% of the section); sections under 200 words reserve 0.",
        "recorded_implementation": "outputs/muse/voynich-italian-periodic-future-pipeline-smoothing-20261217.py, split_rows()",
        "per_section": per_section,
        "counts": {k: len(v) for k, v in parts.items()},
        "words": {k: sum(len(r[2]) for r in v) for k, v in parts.items()},
        "membership_hash": {k: membership_hash([r[0] for r in v]) for k, v in parts.items()},
        "global_variant": {
            "note": "same rule applied over the cleaned loci with the section map ignored",
            "counts": {k: len(v) for k, v in glob.items()},
            "words": {k: sum(len(r[2]) for r in v) for k, v in glob.items()},
            "membership_hash": {k: membership_hash([r[0] for r in v]) for k, v in glob.items()},
        },
    }
    (OUT / 'reserved15-summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    with open(OUT / 'reserved15.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['locus', 'type', 'section', 'words', 'set'])
        which = {}
        for k, v in parts.items():
            for r in v:
                which[r[0]] = k
        for locus, ltype, ws in kept:
            w.writerow([locus, ltype, section_of(locus, page_sec, folio_sec), len(ws), which.get(locus, '')])

    # ---- controls manifest (v22 section 6 / v24 SCRAMBLE_ALGO)
    allwords = [w for r in kept for w in r[2]]
    controls, rotations = [], 0
    for c in range(1, 101):
        scr, rot = scramble(allwords, c)
        rotations += rot
        controls.append({"c": c, "sha256": sha_text("\n".join(scr) + "\n"), "words": len(scr)})
    cm = {
        "source": "cleaned @P0/+P0 loci, 4-word rule, BPS-1 single_units",
        "scramble_algorithm": "v24 [n5] SCRAMBLE_ALGO: per word, Fisher-Yates descending, "
                              "r = u64(SHA256('42|control|c|word|i|k')) mod (k+1); identity permutation rotated left by one",
        "generator_seed": 42, "n_controls": 100, "calibration_controls": "1-5", "bar_controls": "6-100",
        "total_rotations": rotations,
        "controls": controls,
        "invariants_preserved": ["word count", "word lengths", "line lengths", "unit inventory |A|"],
    }
    (OUT / 'controls-manifest.json').write_text(json.dumps(cm, ensure_ascii=False, indent=1), encoding='utf-8')

    # ---- calibration documents
    def write_cal(name, text):
        p = OUT / 'calibration' / name
        p.write_text(text, encoding='utf-8')
        return {"file": "calibration/" + name, "sha256": sha_text(text), "bytes": len(text.encode())}

    cal = {}
    # index fixture: entry number, term, page - constructed with a declared template
    idx = ["entry,term,page"]
    terms = ["abacus", "abbey", "abbot", "abdomen", "abyss", "acorn", "acrostic", "adage", "adder",
             "aeon", "aether", "affix", "agate", "agora", "alder", "alembic", "algebra", "alkali",
             "almanac", "altar", "amber", "amethyst", "anchor", "anvil", "apex", "apse", "arbour",
             "arcade", "ardour", "argosy", "ark", "armoury", "arrow", "ashlar", "astrolabe", "atlas"]
    page = 1
    for i, t in enumerate(terms, 1):
        idx.append("%d,%s,%d" % (i, t, page))
        page += 3
    cal['index_fixture'] = write_cal('index-fixture.csv', "\n".join(idx) + "\n")

    # ledger fixture: date, account, description, amount, balance
    led = ["date,account,description,amount,balance"]
    accounts = ["cash", "stock", "wages", "rent", "freight", "sundries"]
    bal = 1000
    for d in range(1, 61):
        acc = accounts[d % len(accounts)]
        amt = (d * 7) % 53 - 20
        bal += amt
        led.append("1494-01-%02d,%s,entry %d,%d,%d" % (((d - 1) % 28) + 1, acc, d, amt, bal))
    cal['ledger_fixture'] = write_cal('ledger-fixture.csv', "\n".join(led) + "\n")

    # numeric table fixture: multiplication table
    tbl = []
    for a in range(1, 13):
        for b in range(1, 13):
            tbl.append("%d x %d = %d" % (a, b, a * b))
    cal['numeric_table'] = write_cal('numeric-table.txt', "\n".join(tbl) + "\n")

    # numeric ledger fixture: date, quantity, unit price, total
    nled = ["date,quantity,unit_price,total"]
    for d in range(1, 61):
        q = (d % 9) + 1
        u = ((d * 3) % 17) + 2
        nled.append("1494-02-%02d,%d,%d,%d" % (((d - 1) % 28) + 1, q, u, q * u))
    cal['numeric_ledger'] = write_cal('numeric-ledger.txt', "\n".join(nled) + "\n")

    # Dante (already in the repo)
    dante = REPO / 'inputs/dante_clean_v1.txt'
    cal['dante'] = {"file": "inputs/dante_clean_v1.txt", "sha256": sha_file(dante),
                    "bytes": dante.stat().st_size, "in_repo": True}

    # two manuscript variants: A = entries reordered, B = words shuffled inside the line
    order = sorted(range(len(kept)), key=lambda i: (sha_text("42|entries|%d" % i), i))
    A = "\n".join(" ".join(kept[i][2]) for i in order) + "\n"
    cal['manuscript_entries_shuffled'] = write_cal('manuscript-entries-shuffled.txt', A)
    B = []
    for i, (locus, ltype, ws) in enumerate(kept):
        idxs = list(range(len(ws)))
        for k in range(len(idxs) - 1, 0, -1):
            r = u64(hashlib.sha256(("42|words|%d|%d" % (i, k)).encode()).digest()) % (k + 1)
            idxs[r], idxs[k] = idxs[k], idxs[r]
        B.append(" ".join(ws[j] for j in idxs))
    cal['manuscript_words_shuffled'] = write_cal('manuscript-words-shuffled.txt', "\n".join(B) + "\n")

    (OUT / 'calibration-manifest.json').write_text(json.dumps(cal, ensure_ascii=False, indent=1), encoding='utf-8')

    # ---- v22 section 6 extract
    v22 = (REPO / 'specs/v22-approved.txt').read_text(encoding='utf-8')
    start = v22.index('## 6) الضوابط المبعترة')
    end = v22.index('## 7) البار')
    (OUT / 'v22-section6.md').write_text(v22[start:end].strip() + "\n", encoding='utf-8')

    # ---- manifest
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.name != 'MANIFEST.json':
            manifest.append({"path": str(p.relative_to(OUT)), "bytes": p.stat().st_size, "sha256": sha_file(p)})
    (OUT / 'MANIFEST.json').write_text(json.dumps({
        "built": "2026-12-20",
        "repo": "https://github.com/NoraaMahdy/voynich-research",
        "repo_commit": "30b3940",
        "files": manifest,
    }, ensure_ascii=False, indent=1), encoding='utf-8')

    print(json.dumps({"ref": {k: ref[k] for k in ('lines', 'words', 'units', 'pairs', 'alphabet', 'matches_v22')},
                      "bps1_hash": bps1_hash, "schema_hash": schema_hash,
                      "split_counts": summary["counts"], "split_words": summary["words"],
                      "membership": summary["membership_hash"],
                      "global_counts": summary["global_variant"]["counts"],
                      "global_membership": summary["global_variant"]["membership_hash"],
                      "rotations": rotations,
                      "files": len(manifest)}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
