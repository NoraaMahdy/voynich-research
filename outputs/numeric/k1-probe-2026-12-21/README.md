# K1 probe — numeric path, 2026-12-21

Applies the BPS-1 cleaning function and the 4-word line rule to two numeric calibration sources.

## Files

| file | bytes | sha256 |
|---|---:|---|
| k1_probe.py | 1100 | 8665d6fcab44b76e7e0d51c0585273623fbbc6d172e09036574df24a28399b70 |
| k1_probe_out.txt | 437 | d925dfcd3a35fb81b914622cadee19aaa5a0b5caf36f69ddf82c8babc71cadc4 |

Both hashes were recomputed on the copies uploaded here and matched the values reported by the numeric path agent exactly; no trailing-newline difference.

## Output, verbatim

```
numeric-table.txt: raw lines 144 | words per line after cleaning: {1: 144} | lines with >=4 words (kept): 0 | words in kept lines: 0
  distinct cleaned words over all lines: ['x']
numeric-ledger.txt: raw lines 61 | words per line after cleaning: {4: 1, 0: 60} | lines with >=4 words (kept): 1 | words in kept lines: 4
  distinct cleaned words over all lines: ['date', 'quantity', 'total', 'unitprice']
rules_json numbers rule: deleted
```

## Reading

The K1 gate on the numeric path cannot be run on these two files in their current form: after cleaning, numeric-table.txt yields one word per line (144 lines, 0 eligible) and numeric-ledger.txt yields one eligible line out of 61.
