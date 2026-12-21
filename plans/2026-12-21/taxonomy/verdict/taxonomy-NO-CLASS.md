# Taxonomy path — run of 2026-12-20 17:52 on SYS-TAX-1 v2.0: no class

Executor: Instinct. Re-runner: Claude (the executor does not verify). Rule: SYS-TAX-1 v2.0, status draft, closed_by Noraa. Spec: spec-sys-taxonomy-v1.pdf (one page, nine classes, decision table).

Gate reproduced before any measurement: 3,690 lines · 32,396 words · 146,741 units · 114,345 pairs · |A| = 31 · corpus hash 349a69e3… (v22 section 4.1).

Verdict: **no class**.
- K1 fires: 0 of the 8 classes with a generator reproduce the manuscript's five properties within ±5 %; the rule needs ≥ 7 survivors.
- Placement: the manuscript lies inside no class's measured envelope on all five properties. Same on the closed 15 %.
- Calibration: 20 repeats of 80 % of the manuscript → "no class" 20/20.
- BAR_VALUE passes: nine classes with a measured signature, no pair sharing a range on all five properties.
- K2 and K3 are not reached: K1 stops the run before the 80 synthetic and the 20 scrambled texts are classified.
- Section 6: one path returns a valid result in this run, so the cross-path decision is deferred.

The seven exclusions are mechanism-level, not tuning:
- substitution and transposition carry the plaintext H1w (2.81–3.35) against the manuscript's 2.201;
- periodic and homophonic raise H0 above 4.7 against 3.864;
- the concept generator has H1w = H0;
- the record generator raises 3-gram repetition by 389 %;
- the numeric inventory is 10.

Nearest class: 9 (formal generator): H0 −0.19 %, H1w −0.43 %, endings −2.39 %; it misses inventory (−25.8 %: 23 against 31) and repetition (−39.1 %: 0.59 against 0.97).

The manuscript's five measured properties: H0 3.864175258392072 · H1w 2.201407754134252 · endings 81.43727861633214 · inventory 31 · repetition 0.9693153053034512.

## Replication, 20:22
Re-run with the 59.5/25.5/15 split applied per section instead of globally — the only change, and the section-level form is the one v22 §8 states. Same placement: no class. out_hash 46a25bd7fd78e36d7c5f1c84e50e86392a1b1a8573edff2525fd56d364c449a1 against the registered run's 5b59a2969c1f0236c7499b44b9f64fec1e6da2ffb5a8d599ccd4a23f02eb2520. The verdict does not turn on the split.

## Status of this record
Registered 2026-12-21 02:20 from the workspace artifacts. Every file's hash is in ../TREE.md after the push.
