# K1 redesign — positive-control gate only

**Record scope:** DIAGNOSTIC ONLY. Not an official attempt. No path verdict is computed or implied.

## Candidate 2: closed-position-only coverage

1. Determine \(L^*\) from learn entries by modal row length; ties select the shorter length.
2. On learn entries of length \(L^*\), build an inventory for each position. Sort values by descending frequency, then lexical order for ties; include the shortest prefix whose cumulative frequency reaches at least 80%.
3. A position is **closed** when its inventory80 has at most 30 distinct values. Otherwise it is **open**.
4. Require **at least 2 closed positions**. Fewer than 2 means this K1 definition is not eligible for that document; no coverage pass can be issued.
5. Evaluate every predeclared selection entry. For every closed position, count one expected cell. A cell matches only when the entry contains that position and its normalized value is in that position's inventory80. A missing cell is a mismatch.
6. Open positions do not enter either numerator or denominator. Values after \(L^*\) are not scored by this K1 definition.
7. \(N\) is the number of matching closed-position cells. \(D = |EVAL| \times C\), where \(C\) is the number of closed positions. \(K1_{closed}=N/D\).
8. Pass iff \(K1_{closed} > 0.80\). Equality at 0.80 does not pass. A zero denominator is not a pass.

## Why the minimum is 2

The criterion requires at least two distinct closed positions so that a single repeated field cannot by itself satisfy K1. This is a design constraint, not a result about the manuscript.

## Positive-control-only test

Input: `positive-control-record-20261221.csv`, 400 rows and 6 fields. Deterministic split: 238 learn, 102 selection, 60 held out. The learn template has 2 closed positions (account and month), each with 3 inventory values; the other 4 positions are open.

On the 102 selection rows:
- Closed position 2: 102/102 matches.
- Closed position 4: 102/102 matches.
- Total: \(N=204\), \(D=204\), coverage = **1.0**.
- Required threshold: \(>0.80\). The definition passes this positive control.

## Applicability boundary

The manuscript is **not included** in this candidate's eligibility condition: the previously recorded path description has no closed positions. It was not opened, read, or processed in this task, and no manuscript values or counts are reported here.

## Stop rule

The previous all-position definition was rejected on the positive control. Candidate 2 is the first candidate in this redesign sequence to pass. Stop here; do not test another definition and do not run on the manuscript.
