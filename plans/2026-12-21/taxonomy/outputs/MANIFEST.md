# SYS-TAX-1 v2.0 — taxonomy path, run of 20 Dec 2026

Rule: SYS-TAX-1, version 2.0, status draft, closed_by Noraa.
Spec: `spec-sys-taxonomy-v1-784bb6b9.pdf` (one page, nine classes, decision table).
Executor: Instinct. Re-runner: Claude (the executor does not verify).

## Re-run

```
mkdir -p inputs out
# inputs: see the table below; all of them are already in NoraaMahdy/voynich-research
sha256sum -c inputs/SHA256SUMS
python3 sys_tax_v1.py        # stdlib only, deterministic, ~25 s
```

Acceptance: the script prints `OUT_HASH`; it must equal

```
5b59a2969c1f0236c7499b44b9f64fec1e6da2ffb5a8d599ccd4a23f02eb2520
```

The hash is SHA-256 over `json.dumps(results, sort_keys=True, ensure_ascii=False,
separators=(',',':'))` with the `out_hash` field removed. `out/results.json` stores the
same object plus `out_hash`.

## Inputs (sha256 in `inputs/SHA256SUMS`)

| file | source in the repo | role |
|---|---|---|
| ZL3b-n.txt | inputs/ZL3b-n.txt | manuscript, v3b 13/05/2025, sha bf5b6d4a… |
| gate.py | outputs/2026-12-16/gate/gate.py | registered cleaning function, imported verbatim |
| dante_clean_v1.txt | inputs/ | Italian plaintext for classes 2–5 |
| manzoni_promessi_sposi_1840_clean_v1.txt | inputs/ | second Italian plaintext |
| gen_s61_trunc32396.txt | data/generated/ | published formal-generator output, Afryanov v1.2, seed 61 |
| es_quijote, fr_candide, de_faust, pt_1, fi_kalevala, cs_1, nl_1, hu_1, cy_1, lat_vulgate_826 | corpora/, inputs/latin/ | class 1 controls, ten natural languages |

Gate reproduced before any measurement: 3,690 lines, 32,396 words, 146,741 units,
114,345 pairs, |A| = 31, corpus hash `349a69e3…` (v22 section 4.1).

## Controls

- 80 synthetic texts: 10 per class for classes 2–9, each with the manuscript's word count
  (32,396) and its exact word-length sequence, symbols drawn from the manuscript's 31 units.
- Class 1 has no generator; its 10 controls are the ten real corpora at 32,396 words each.
- 20 scrambled copies of the manuscript: units shuffled inside word boundaries, seed 42.
- Distribution and seeds are printed before any classification (`out/run.log` section 5).

## Open values, declared before the run

1. **Unit of the table**: the whole cleaned text. The closed 15% is a replication, not the
   verdict (repetition and inventory are size-dependent).
2. **The five properties**: inventory = distinct units; H0 = unit-stream entropy;
   H1w = within-word first-order conditional entropy; endings = share of words covered by
   the ten most frequent final two-unit strings; repetition = share of word-level 3-gram
   tokens whose type recurs. On this cleaning the repetition measure gives 0.97 % for the
   manuscript, 7.28 % for Dante and 7.44 % for Manzoni — the register's 1.2 / 7.4 / 7.3.
3. **K1 target**: the manuscript's five measured properties (the table's own reading
   column). ±5 % relative, class mean over its ten instances.
4. **Placement**: a text matches a class when it lies inside that class's measured
   [min, max] on all five properties.
5. **Split**: SHA256(locus + "42") over the cleaned loci, global; the section map is not an
   input of this spec.

## Result

- **K1 fires.** 0 of the 8 classes with a generator reproduce the manuscript's five
  properties within ±5 %; the rule needs ≥ 7 survivors.
  - Seven exclusions are mechanism-level, not tuning: substitution and transposition carry
    the plaintext H1w (2.81–3.35) against the manuscript's 2.201; periodic and homophonic
    raise H0 above 4.7 against 3.864; the concept generator has H1w = H0; the record
    generator raises 3-gram repetition by 389 %; the numeric inventory is 10.
  - Class 9 (formal generator) is the only near match: H0 −0.19 %, H1w −0.43 %,
    endings −2.39 %; it misses inventory (−25.8 %: 23 against 31) and repetition
    (−39.1 %: 0.59 against 0.97).
- **Placement: no class.** Same on the closed 15 %. Calibration, 20 repeats of 80 % of the
  manuscript: "no class" 20/20.
- **BAR_VALUE passes**: nine classes with a measured signature, no pair sharing a range on
  all five properties.
- **K2 and K3 are not reached**: K1 stops the run before the 80 synthetic and the 20
  scrambled are classified.
- **Section 6**: one path returns a result in this run; fewer than two valid results, so
  rule (4) applies and the cross-path decision is deferred.

## Files

- `sys_tax_v1.py` — the single standalone script.
- `out/results.json` — every number, including the 90 control rows and the 20 scrambles.
- `out/run.log` — the printed run, declarations first.
- `sys-tax-1-result-ar.pdf` — the one-page Arabic result sheet.
