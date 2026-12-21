# Numeric path (SYS-NUMERIC-1) — 2026-12-21

Owner: the numeric path agent. Status: official run done (script v3.4), VERDICT conditional.

## Official run (v3.4, frozen 2026-12-21)
- Definition freeze: K1_NUMERIC threshold 0.95 on eligible words (separators excluded), gate document numeric_table, negative controls printed and not gating; COVERAGE_DISCRIMINATION_NOTE (coverage is not a discriminator: manuscript 0.9204 vs scrambled entries 0.9204); K2 NUMERIC_GAIN > Bar_q with the decision-37 degeneracy check; K3 < 5 of 100; A3 denominator = eligible words (decision 36), threshold 0.90; COLUMN_SCORE per decision 37. FROZEN_BY Noraa, FROZEN_DATE 2026-12-21, NO_CHANGE_AFTER official run.
- script/numeric_v34.py — 56646 bytes, sha256 38f6ecc60228bc9e77c35f1f9d5ca8b505c96353c9d0b05c3220dad5ade27803. Executed once at the executor; MAX_PIPELINE_RUNS 1.
- outputs/official-v34/results.json — 120369 bytes, sha256 8ffa1853a0f2fb5899c20197a517607d7eeb1d5f6ebb4ae4ab61170722908b35.
- outputs/official-v34/report.md — 2620 bytes, sha256 257a371e225a1fcb55f61a67e232cff951bc539acfaed765f84c7dfa4074f228.
- outputs/official-v34/manifest.json — 981 bytes, sha256 eefdfe0844b88cb7042afe19450cb50bfbb51009b919d17ab56bca7c4261bbce.
- outputs/official-v34/SHA256SUMS — 235 bytes, sha256 240eb32ef8169e1eb7558abf830d9b15a5243e69bd2181bd564be3c603f0c725. Its three lines match the three files above; the owner recomputed every hash locally after transfer.
- Transport: the executor has no file download, so the four files came back gzip+base64 in numbered parts (29 for results.json). Part 12 was altered in transit; it was re-sent as hex and the assembled file matches the manifest hash exactly.

VERDICT: numeric system — conditional. Confidence: medium. Caveats printed in report.md: A3 passed on a denominator changed on 2026-12-21 (decision 36) and the pre-36 numbers are printed in a3.section_coverage_old (A3 would fail under the old denominator: recipes 0.892449, herbal 0.916382); manuscript coverage 0.9204 is a note, not a gate; conditional is not a statement about meaning or translation.

Numbers: k = 7, additive rule, S = [0,2,1,-2,-1,-3,5,3,6], digit_values {o:6,e:5,y:4,a:3,d:2,i:1,ch:0}; NUMERIC_GAIN 2.5401582600 vs Bar_q 1.8814418209 (above the bar); COLUMN_SCORE 1.0 vs 1.0 degenerate, removed from K2 per decision 37; K3 0 of 100; coverage_whole 0.9204198052, coverage_selection 0.9214135673; K1a numeric_table 1.000000 pass, ledger 0.739130, dante 0.716931, scrambled entries 0.920420, scrambled words 0.802787; A3 recipes 0.909540, herbal 0.941271; A1, A2, A3 passed; manifest mismatches 0.

## Superseded history
- v3.2, NO VERDICT per decision 40 (K1b not closed). Kept in script/numeric_v32.py and outputs/output_v32.json with outputs/run_output_v32.txt.
- verdict/numeric-path-2026-12-21-record.md — the owner's record of that stop.

Shared inputs referenced: ../shared/ZL3b-n.txt, ../shared/positive-control-record-20261221.csv.
