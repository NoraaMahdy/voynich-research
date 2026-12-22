# SYS-NUMERIC-1 — report (official run, frozen 2026-12-21)

## DEFINITION_FREEZE
- K1_NUMERIC: {"threshold": 0.95, "unit": "eligible words (separators excluded)", "gate_document": "numeric_table", "gate_passed": true, "negative_controls": "printed, not gating", "manuscript_coverage": 0.9492687846696923, "manuscript_coverage_is_a_gate": false}
- COVERAGE_DISCRIMINATION_NOTE: {"manuscript": 0.9492687846696923, "scrambled_entries": 0.9204198052255035, "scrambled_words": 0.8027870820956835, "coverage_is_a_discriminator": false, "K1a": "procedural only", "K2": "NUMERIC_GAIN is the discriminator", "A3": "validation (column + 15% + sections), not coverage"}
- K2: {"rule": "NUMERIC_GAIN > Bar_q", "bar_q_rule": "5th highest of 95 controls", "column_score": "decision 37 degeneracy check before K2"}
- K3: {"rule": "< 5 of 100 random assignments reach the manuscript NUMERIC_GAIN", "threshold_count": 5}
- A3: {"denominator": "eligible words (decision 36)", "A3_THRESHOLD": 0.9}
- COLUMN_SCORE: "decision 37: removed from K2 if degenerate"
- FROZEN_BY: "Noraa"
- FROZEN_DATE: "2026-12-21"
- NO_CHANGE_AFTER: "official run"

## K1a_RULE
- numeric_table = gate (must be >= 0.95 on eligible words).
- ledger, dante, both shuffled manuscripts = negative controls: printed, do not gate.
- The gate passes if any numeric control passes: True

## K1_NEGATIVE_CONTROLS_CONFLICT
- At threshold 0.95 the negative controls pass, they do not fail.
  - numeric_table: 1.000000 (passes)
  - numeric_ledger: 0.739130 (below)
  - dante: 0.716931 (below)
  - manuscript_entries_shuffled: 0.920420 (below)
  - manuscript_words_shuffled: 0.802787 (below)
  - manuscript: 0.949269

## A3_OLD_DENOMINATOR
- denominator = all tokens (pre-36), reference run for the "before" state
  - herbal: new 0.946102 | old 0.918171 | threshold 0.90
  - pharmaceutical: new 0.959677 | old 0.933740 | threshold 0.90
- A3 under the old denominator: pass

## verdict
- VERDICT: numeric system — conditional
- confidence: medium
  - caveat: A3 passed on a denominator changed on 2026-12-21 (decision 36); the pre-36 numbers are printed in a3.section_coverage_old
  - caveat: manuscript coverage 0.9204 is a note, not a gate: coverage does not discriminate manuscript from scrambled (0.920 vs 0.920)
  - caveat: conditional: not a statement about meaning or translation

## numbers
- k=7 rule=additive
- NUMERIC_GAIN 2.0445186751 vs Bar_q 1.4415450452
- COLUMN_SCORE 1.0000000000 vs Bar_q 1.0000000000 (degenerate=True)
- K3 within 0.05: 0 of 100
- coverage_selection 0.9426229508
- script_sha256: 38f6ecc60228bc9e77c35f1f9d5ca8b505c96353c9d0b05c3220dad5ade27803
