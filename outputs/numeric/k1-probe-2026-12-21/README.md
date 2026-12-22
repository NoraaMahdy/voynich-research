# K1 probe — numeric path, 2026-12-21 (corrected 2026-12-22)

Two probes were run on the two numeric calibration sources. The first applied the wrong
cleaning and is kept here only as a record of that error. The second is the probe whose
result stands.

## Files

| file | bytes | status |
|---|---:|---|
| `k1_probe.py` | 2590 | **current** — the corrected probe (v2) |
| `k1_probe_out.txt` | 666 | output of the corrected probe |
| `k1_probe_v1_INVALID.py` | 1100 | superseded — applied the manuscript cleaning function to numeric files |
| `k1_probe_out_v1_INVALID.txt` | 437 | output of the superseded probe |
| `numeric-k1-independent-check-2026-12-21.md` | 3861 | independent check; agrees with the corrected result |

sha256:

```
5d40d1b03c4d3de8e6c81a76bb35deabc4ede1870307d43b58ba4c670182ca9e  k1_probe.py
6df2a1b08ab5dabe0fc1a7a4117a92e90de869233f4bb31ef913027af004d41e  k1_probe_out.txt
8665d6fcab44b76e7e0d51c0585273623fbbc6d172e09036574df24a28399b70  k1_probe_v1_INVALID.py
d925dfcd3a35fb81b914622cadee19aaa5a0b5caf36f69ddf82c8babc71cadc4  k1_probe_out_v1_INVALID.txt
```

The two superseded files were renamed, not edited: their bytes and hashes are unchanged
from the versions first uploaded here.

## Result (corrected probe)

| source | parsed / denominator | coverage | expected | verdict |
|---|---|---:|---|---|
| `numeric-table.txt` | 575 / 575 | 1.000000 | 575 / 575 | MATCH |
| `numeric-ledger.txt` | 170 / 230 | 0.739130 | 170 / 230 | MATCH |

The 60 failures on the ledger are all `more than 8 digits` (first example `1494-02-01`).
Full output is in `k1_probe_out.txt`, verbatim. The independent check in
`numeric-k1-independent-check-2026-12-21.md` reaches the same numbers.

## Why v1 is marked INVALID

v1 applied the frozen BPS-1 **manuscript** cleaning function and the 4-word line rule to
the numeric calibration files. Numeric lines are not manuscript text: after that cleaning,
`numeric-table.txt` yields one word per line (144 lines, 0 eligible) and
`numeric-ledger.txt` yields one eligible line out of 61.

The earlier version of this README concluded from that artefact that the K1 gate cannot be
run on the numeric path. **That conclusion was wrong and is withdrawn.** The corrected
probe runs the gate on the numeric sources and matches its expected values on both.
