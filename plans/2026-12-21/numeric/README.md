# Numeric path (SYS-NUMERIC-1) — 2026-12-21

Owner: the numeric path agent. Status: v3.2, NO VERDICT per decision 40 (gate K1b not closed; the run is not counted).

Contents
- spec/ — README only; the v3.2 spec text is held by the owner (spec_sha256 4935675c…).
- lock/ — README only; run-time bindings are recorded in outputs/run_output_v32.txt.
- script/numeric_v32.py — 48789 bytes, sha256 11909546dd01f588dfcec9fdc8cf26c9c9ecc9bef8e00e04709163020d6f10a8.
- outputs/run_output_v32.txt — 6269 bytes, sha256 3d95ad6965d484503f08e630af7ada9b8d9d8178eaf1836736bb3b43ef89477c.
- outputs/output_v32.json — 118399 bytes, sha256 c6e3a09ebbc26a627e8f5a29404be78e1061d6c2bc9e26db4eb3a6a0a87c350d.
- verdict/numeric-path-2026-12-21-record.md — 6094 bytes, sha256 d38f8515f808c8f48ffaab704c3157cb0bc7dfa87eaa8c1ff15806384d683a17.

Conditional numbers (not a verdict): K1a passed (numeric table 1.000, ledger 0.739, one success is enough per decision 39); K1b failed at manuscript coverage 0.9204 (29204 of 31729) against 0.95; K2 not fired (NUMERIC_GAIN 2.5401582600 vs Bar_q 1.8814418209); COLUMN_SCORE recorded DEGENERATE and removed per decision 37; K3 0 of 100; A1, A2, A3 passed; k = 7, additive rule, procedural tie-break at step 4.

Reason for stopping: the gate definition changed four times in one day and each change moved the gate closer to passing; a fifth change after 0.9204 would be constructing a result.

Open: the K1b definition paper and its reason before any number; a ruling on the attempts counter (the record says attempt = 0).
Shared inputs referenced: ../shared/ZL3b-n.txt, ../shared/positive-control-record-20261221.csv.
