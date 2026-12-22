# SYS-RECORDS-1 v3.1 — single run of 2026-12-21

Executor: Muse. One run, EXIT 0, MAX_PIPELINE_RUNS not exceeded.
Version line from the run log: «v3.1 تحل محل v3.0 في §4 و§8 و§9 حيث تتعارض»

## Files

| file | bytes | sha256 |
|---|---:|---|
| run.py | 30900 | 81dadb7847c508c1b258b0aa729be60c91d3bf49ac83d58d952262d0559ad8ef |
| output.json | 104745 | 1f13b1beab79a80121e83a204c08de1596732fcd55d9abe8e687abdb736903b0 |
| raw-output.md | 16541 | 9a24052b7e6846f550517356a78d9e0fd035ebe420ed182b6056d7634d833a93 |
| run.log | 553 | 2b73b6fef2f368de535494b07d1e30d565180cad586639dffe00d8764aa324f6 |

Script hash printed before the run: 81dadb78… (recorded in run.log as script_sha256_before_run).

## Verdict (from output.json)

overall = NO_VERDICT_K1b

- A1: فشل
- A2: فشل
- A3: NOT_APPLICABLE (DEGENERATE)
- K1a: did not fire — positive_control_coverage 1.0 (criterion: > 0.8)
- K1b: fired — manuscript_coverage 0.3987274655355249 against 0.8 (failure meaning: the track gives no verdict)
- K2: fired — effective_coverage 0.3987274655355249 against bar_q_coverage 0.4019396551724138; effective_gain 3.92809988598733 against bar_q_gain 1.4035180730168102
- K3: fired — control (manuscript_entries_shuffled) coverage 0.4027630180658874 against manuscript 0.3987274655355249 (|difference| 0.00404 ≤ 0.05); control gain 4.213354069060926 against manuscript 3.92809988598733
- DELTA: 0.0 (delta=0.1 changed nothing)
- BPS-1 SCHEMA HASH 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076

## Mismatch

mismatch_count = 1. The line, verbatim from run.log:

«spec PDF received hash eb695e3e ≠ a43ff268، الحجم 96512 مطابق، يُعامل كأثر نقل؛ الحاكم هو نص v3.1 في الشات والـlock»

## Provenance

Hashes above were recomputed on this copy and matched the values the supervisor verified before upload. The run itself was executed by Muse; the files reached the supervisor as attachments (the base64 transport direction was never demonstrated for this path).
