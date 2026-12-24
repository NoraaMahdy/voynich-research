> **تحذير: نتيجة غير صالحة — لا تُقتبس.** السبب: الضابط الموجب 204/204 = 1.000000 مستحيل يفشل ⇒ البوابة بتقيس نفسها. (المصدر: `reviews/internal-work-audit.md` §٤ — سطر إضافة: Instinct، ٢٤ ديسمبر ٢٠٢٦)


# K1 candidate 2 — the positive control cannot fail

**Date:** 2026-12-22
**Scope:** positive-control record only. No manuscript data read, opened or scored here.
**Status:** verification note. No path verdict is computed or implied.

## Finding

Candidate 2 (`k1-redesign-definition-2026-12-22`) reports `204/204 = 1.0` on its
positive control and is recorded as PASS. The number is arithmetically correct and
reproducible. It is also **guaranteed**: the gate cannot fail on this control, so
the control does not test the gate.

## Why

The positive-control record (`positive-control-record-20261221.csv`, 400 rows, 6 fields):

| position | field       | distinct values | distribution |
|---------:|-------------|----------------:|--------------|
| 1        | entry       | 400             | all unique |
| 2        | account     | 3               | wages 152, stock 134, rent 114 |
| 3        | description | 383             | open |
| 4        | month       | 3               | jan 136, mar 135, feb 129 |
| 5        | amount      | 278             | open |
| 6        | balance     | 399             | open |

The 80% prefix rule is applied to each closed position. For `account`, cumulative
frequency reaches 80% only at the **third** value (38.0% → 71.5% → 100%): the
inventory80 must include all three. Same for `month` (34.0% → 67.8% → 100%).

So `inventory80 = the entire value set` for both closed positions. Every selection
row matches every closed position by construction. `N = D = 204` always.

Reproduced with the ordered split (238/102) and with four independent shuffles:
`204/204 = 1.000000` in every case. The result is split-independent.

## The structural problem

The condition that makes a position *closed* (low cardinality, ≤30 distinct values
in inventory80) is the same condition that makes inventory80 complete. The two
criteria are entangled: the gate measures itself.

A gate of this shape could only fail if a closed position had enough values that the
80% prefix is a **proper subset** of the value set (roughly 10–30 values with a top
value well under 80%). The control record has no such position.

## Second, independent reason

The recorded description of the record path has **no closed positions** at all
(stated in the candidate's own applicability boundary). Under this definition the
manuscript is therefore not eligible: `K1_closed` cannot be computed on it.

## Consequence

A further candidate of the same family does not advance the records path. Either the
gate is rebuilt so its closed positions are proper subsets (and the control is rebuilt
to contain such a position), or the gates line closes and the record is kept as a
structural description without a metric.

Decision belongs to the owner. No execution until she says.

## Reproduce

```
python3 k1_gate_vacuity_check-2026-12-22.py positive-control-record-20261221.csv
```
