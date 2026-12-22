
# Records split: Currier A vs B — diagnostic comparison

Status: **DIAGNOSTIC ONLY**. No SYS-RECORDS path verdict is produced. The source is separated by the page-header `$L` tag: A and B are processed independently; pages with no `$L` remain UNKNOWN and are not merged into either group.

## Definitions used

- K1a uses the accepted corrected cell-coverage formula from the 2026-12-21 K1 correction proposal: build a per-position inventory80 from learn entries of length L*; numerator N is the number of selection cells whose normalized value occurs in the inventory for that position; denominator D is the sum of max(L*, row length) across all selection entries. The metric is N/D, with strict comparison >0.80.
- A and B use separate learn/selection/heldout splits. Within each $I section, order rows by SHA256(locus_id + "42"); heldout=floor((3n+10)/20), except sections below 200 words get zero heldout; learn=floor((7*remaining+5)/10); remaining rows are selection.
- CORRECT / ACCEPTABLE / INVALID are descriptive row labels for this comparison, not a rule found in the locked SYS-RECORDS specification: CORRECT = exact L* length and all expected cells match; ACCEPTABLE = non-CORRECT and row coverage >0.80; INVALID = row coverage <=0.80. They apply to selection rows only.

## Input and classification

Source: `inputs/ZL3b-n.txt`, 411,671 bytes, SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

BPS reference totals matched: 3,690 lines, 32,396 words, 146,741 units, 114,345 within-word pairs, alphabet size 31.

Page headers: 114 A, 83 B, 30 UNKNOWN. Included IVTFF @P0/+P0 lines after cleaning with at least four words: A 1,380; B 2,277; UNKNOWN 33. No non-A/B $L labels were found. Unknown pages are listed in the raw JSON.

## K1a results

| Group | Input rows | Learn | Selection | Heldout | L* | N | D | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 1,380 | 823 | 353 | 204 | 5 | 442 | 2,683 | 0.1647409616101379 |
| B | 2,277 | 1,356 | 581 | 340 | 11 | 2,042 | 6,571 | 0.3107593973520012 |

Difference B − A: +0.1460184357418633. Both groups have only open positions under the size≤30 definition: A has 5 open positions; B has 11 open positions.

## CORRECT / ACCEPTABLE / INVALID among selection rows

| Group | CORRECT | ACCEPTABLE | INVALID | Total |
|---|---:|---:|---:|---:|
| A | 0 | 0 | 353 | 353 |
| B | 0 | 2 | 579 | 581 |

The two B ACCEPTABLE rows are `f79r.18` and `f104r.45`. No A selection row meets the descriptive >0.80 row threshold.

No K1 pass/fail judgement is issued for the overall path. The strict K1a comparison threshold is shown as a metric reference only; this is a split comparison requested by Nora, not a new path verdict.
