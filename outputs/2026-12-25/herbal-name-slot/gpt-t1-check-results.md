# gpt_t1_check — T1 concentration of the herbal opening line (independent implementation)

Script: `gpt_t1_check.py` (deliver to `outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py`).
Run from the repo root:

```
python3 outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py
```

Deterministic: two runs are byte-identical; no timings, no absolute paths.
Script md5: `103b698e7be7e89ca9756ff4ff62c891`

## Inputs (hashes verified against the protocol)
| file | sha256 | protocol |
|---|---|---|
| inputs/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | same |
| inputs/section-map-pages.csv | 937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d | same |

## Definitions implemented (from the protocol and its addenda, unchanged)
* token: the normalisation recorded in `outputs/instinct/label_vs_text_census.py` — `[a:b]` -> `a`,
  `{..}` and `<..>` removed, `@digits` removed, digits removed, `.` `,` `-` become spaces, other
  punctuation removed, split on whitespace.
* opening line: first line of the page whose locus code is `@P..` or `*P..`.
* text tokens: tokens on the page's running-text lines (family P).
* eligible page: opening line has >= 4 tokens and the page has >= 4 text tokens.
* concentration(x): share of eligible pages whose token at position x equals the modal type at x.

## Counts
| section | pages | with opening | eligible |
|---|---|---|---|
| herbal | 129 | 126 | 124 |
| recipes | 25 | 25 | 25 |

The 126 of 129 matches the number recorded in the protocol (its own inventory run). Herbal pages
dropped: 3 with no opening line, 2 with an opening line shorter than 4 tokens.

## T1 per section
| section | T1 | modal first token | eligible |
|---|---|---|---|
| herbal | **0.0242** | `pchor` (3 pages) | 124 |
| recipes | **0.0800** | `pchedal` (2 pages) | 25 |
| cosmological | 0.2857 | `tchedy` (2) | 7 |
| astronomical | 0.2000 | `teeodaiin` (1) | 5 |
| text-only | 0.1667 | `fachys` (1) | 6 |
| pharmaceutical | 0.1250 | `pcheol` (2) | 16 |
| biological | 0.0526 | `kchedykaryokeey` (1) | 19 |
| zodiac, unclassified | n/a | no opening line | 0 |

Herbal T2 = 0.0323 (`shey`, 4), T3 = 0.0242 (`shol`, 3), T4 = 0.0323 (`dy`, 4).

## Stage A against the protocol's closed criteria
* T1 = 0.0242 < 0.20 -> **failure**.
* T1 < 1.5 x T3 (0.0242 < 0.0363) -> **failure**.
* (recipes control, if executable: T1_herbal 0.0242 < 1.5 x 0.0800 = 0.1200 -> also failure.)

Stage A fails on both legs. Per the protocol's stop rule 1, that closes the line.

## Why a different implementation could report something else
`name_slot.py` is not in the repository at HEAD `75d7665`, so there is no number to compare with
yet. If it reports something much higher, the fork is the token definition. Same pages, same
eligibility, changing only what counts as the "type" of the first token:

| first-token type | herbal | recipes |
|---|---|---|
| whole word (the protocol's definition) | 0.0242 (3/124) | 0.0800 (2/25) |
| first 3 characters | 0.1452 (18/124) | 0.2800 (7/25) |
| first 2 characters | 0.1613 (20/124) | 0.2800 (7/25) |
| first character only | 0.4435 (55/124) | 0.4000 (10/25) |

At the whole-word level there is no opening template at all: 119 distinct first words in 124 pages.
The only regularity is the first glyph (`p` in 55 of 124 herbal pages), and the same `p` opens 10 of
25 recipes pages, so that regularity is not herbal-specific and fails the recipes leg of Stage A.
