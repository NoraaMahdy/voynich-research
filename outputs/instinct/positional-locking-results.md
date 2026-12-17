# Positional locking: manuscript vs homophonic substitution (final, text corrected)

## How to run it
```
python3 positional_final.py --repo /path/to/voynich-research
```
or
```
python3 positional_final.py --zl3b /path/ZL3b-n.txt --dante /path/dante_clean_v1.txt
```
Standalone: standard library only, no imports from any other script of mine, no absolute paths baked
in. It needs two files: `inputs/ZL3b-n.txt` and `inputs/dante_clean_v1.txt` from the repo.

Verified: run from an empty directory, it exits 0 and prints the numbers below; two different
invocation styles give byte-identical output; a missing input file stops it with
`missing input file: <path>` and exit 1.

Script md5: 4c8aa89b5029940e19abc48764589a1f

Every number below is printed by that run; the [S#] tag is the script block that prints it.

## Statistic
For every symbol type, count occurrences at word-initial / medial / final position. A type is
locked when max(position counts)/total >= threshold. Report the share of locked types over
thresholds 1.00, 0.95, 0.90, 0.80, 0.70, 0.60, 0.50, and over types with a minimum token count.

## Tokenisation, identical on both sides [S1, S4]
Latin script: lowercase, Gutenberg boilerplate and tags stripped, split on non-letters, keep tokens
of >= 2 letters. ZL3b: text lines only, `<...>` `[...]` `{...}` removed, split on `[.,;=]`, keep
tokens of >= 2 units. Single-letter words therefore never enter either side: manuscript 0 tokens of
length 1, Italian 0. The `exclude_single` switch reproduces the main manuscript row exactly, which
is the evidence that the rule is already applied.

## Manuscript [S1, S2]
190,654 letters, 36,736 words, 25 raw types, 31 EVA units.

Share of locked types, raw characters:
| threshold | all types | >=300 tokens | >=1000 tokens | >=3000 tokens |
|---|---|---|---|---|
| 1.00 | 8.0% (2/25) | 0.0% (0/18) | 0.0% (0/17) | 0.0% (0/15) |
| 0.95 | 28.0% (7/25) | 27.8% (5/18) | 29.4% (5/17) | 33.3% (5/15) |
| 0.90 | 40.0% (10/25) | 33.3% (6/18) | 35.3% (6/17) | 33.3% (5/15) |
| 0.80 | 56.0% (14/25) | 55.6% (10/18) | 58.8% (10/17) | 60.0% (9/15) |
| 0.70 | 64.0% (16/25) | 66.7% (12/18) | 64.7% (11/17) | 66.7% (10/15) |

EVA units (31 types): 1.00 9.7% (3/31), 0.95 22.6%, 0.90 32.3% (10/31), 0.80 45.2%, 0.70 54.8%.
EVA units with >=1000 tokens (17 types): 0.95 23.5%, 0.90 29.4%, 0.80 52.9%.

Locked types at 0.90, raw characters [S3]: e 0.985 medial (20,301 tokens); h 0.997 medial, zero
initial (17,505); i 0.997 medial (11,807); n 0.970 final (6,158); q 0.989 initial (5,427); m 0.947
final (1,045). Four more lock only on small counts and are rarity artefacts: g (118), b (13),
u (8), v (3). At threshold 1.00 the two locked types are u and v, so that row is a rarity artefact,
not structure.

## Controls [S5-S9]
Dante, 21 letters to 31 symbols, every letter at least one symbol, at most 4 per letter, uniform
random choice per letter, 100 random assignments per control.

* C1 prefix: Dante cut at 190,655 letters, 43,968 words, natural word-length mix [S5].
* C2 length-approximated: Dante words sampled by length to follow the manuscript's word-length
  histogram, 36,709 words, 190,191 letters, mean length 5.181 vs the manuscript's 5.190 [S5].

C2 coverage [S6]: 36,709 of 36,736 words matched = 99.93%. Six manuscript lengths have no Italian
word of that length: 16, 17, 18, 19, 21, 22, carrying 27 words and 463 letters = 0.07% of words and
0.24% of letters. So C2 is an approximation, not an exact match; the missing mass is six ultra-long
length buckets. It is not load-bearing for the claim: C1, which does no length matching at all,
gives the same verdict over the claim-bearing thresholds, 0.70 through 0.95.

| threshold | C1 all | C1 >=1000 | C1 >=3000 | C2 all | C2 >=1000 | C2 >=3000 |
|---|---|---|---|---|---|---|
| 1.00 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| 0.95 | 3.2-9.7% | 0.0% | 0.0% | 3.2-12.9% | 0.0-3.8% | 0.0% |
| 0.90 | 6.5-12.9% | 0.0-4.0% | 0.0% | 6.5-22.6% | 0.0-13.3% | 0.0% |
| 0.80 | 9.7-22.6% | 0.0-14.3% | 0.0-5.6% | 16.1-35.5% | 11.5-32.3% | 5.6-26.3% |
| 0.70 | 22.6-45.2% | 17.4-43.3% | 13.6-36.8% | 32.3-51.6% | 29.0-50.0% | 21.4-45.0% |
| 0.60 | 35.5-54.8% | 30.4-56.0% | 25.0-52.4% | 51.6-77.4% | 55.2-75.0% | 43.8-73.7% |
| 0.50 | 74.2-90.3% | 71.4-89.7% | 63.2-91.3% | 87.1-96.8% | 87.1-96.8% | 84.2-95.8% |

Floors, 100 assignments each:
* C3: C2 plaintext with letters permuted inside each word, then encoded: 0.0% at thresholds
  1.00-0.80; 0.0-6.5% at 0.70 [S8].
* C4: the manuscript's own symbols permuted inside each word: 0.0-8.0% at 0.90, 0.0-12.0% at 0.70 [S9].

## Where the manuscript sits against the controls (all figures printed)
| threshold | manuscript (all types) | C1 range | C2 range | position |
|---|---|---|---|---|
| 1.00 | 8.0% | 0.0% | 0.0% | above both (but the two locked types are u and v: rarity, not structure) |
| 0.95 | 28.0% | 3.2-9.7% | 3.2-12.9% | above both |
| 0.90 | 40.0% | 6.5-12.9% | 6.5-22.6% | above both |
| 0.80 | 56.0% | 9.7-22.6% | 16.1-35.5% | above both |
| 0.70 | 64.0% | 22.6-45.2% | 32.3-51.6% | above both |
| 0.60 | 76.0% | 35.5-54.8% | 51.6-77.4% | above C1, **inside the C2 range** |
| 0.50 | 92.0% | 74.2-90.3% | 87.1-96.8% | above C1, **inside the C2 range** |

With the minimum-count filters, at 0.90: types >=1000 tokens, manuscript 35.3% vs C1 0.0-4.0% and
C2 0.0-13.3%; types >=3000 tokens, manuscript 33.3% vs C1 0.0% and C2 0.0%.

## Verdict
The claim is supported at thresholds 0.90, 0.95, 0.80 and 0.70, where the manuscript's share is
above the highest of the 100 control values for both plaintexts: at 0.90 the manuscript is 40.0%
against a C2 maximum of 22.6%; at 0.80 it is 56.0% against 35.5%; at 0.70 it is 64.0% against 51.6%.
At 0.60 and 0.50 the manuscript falls inside the C2 range (76.0% inside 51.6-77.4%, and 92.0% inside
87.1-96.8%), so those two thresholds carry no claim and are excluded from the verdict.

Nothing in the corrections changes the verdict itself: the positional locking of the manuscript is
above what the homophonic control produces at the thresholds that carry a claim (0.70 to 0.95).

## About the 30.77% figure
It is not produced by this script, which has no 26-symbol inventory. It comes from the team's
register, not from this run. This run brackets it: 22.6% (EVA units, 0.95), 32.3% (EVA units, 0.90),
40.0% (raw characters, 0.90). Quote it as a band, with the control range beside it.

## Caveats
* Control ranges are min/max over 100 random assignments, not exact bounds; another set of draws
  moves the extremes by a few points.
* The supported claim covers thresholds 0.70 through 0.95. At 1.00, the locked types are rarity
  artefacts, not structural evidence. Below 0.70 the manuscript's figure sits inside the C2 range,
  and the statistic stops separating the two.
* The statistic is sensitive at the thresholds that carry the claim: both floors (C3, C4) sit at
  0.0-8.0% at 0.90 where the manuscript is 40.0%.

## Provenance
The statistic, the control construction and the tokenisers are all inside `positional_final.py`.
Text data: the team's repo (ZL3b-n.txt, dante_clean_v1.txt). No team code or settings were used.
