# IVTFF systems comparison

Generated from the seven requested source files downloaded from `https://voynich.nu/data/` on 2026-12-25. The source files were processed locally; no GitHub upload was made.

## Counts

| File | IVTFF alphabet / header | Pages | Locus lines | Words | Symbols* | SHA-256 |
|---|---|---:|---:|---:|---:|---|
| [ZL3b-n.txt](https://voynich.nu/data/ZL3b-n.txt) | `#=IVTFF Eva- 2.0 M 5` | 227 | 5385 | 39026 | 195781 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| [IT2a-n.txt](https://voynich.nu/data/IT2a-n.txt) | `#=IVTFF EvaT 2.0 M 3` | 225 | 5215 | 37919 | 191802 | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| [VT0e-n.txt](https://voynich.nu/data/VT0e-n.txt) | `#=IVTFF EvaT 2.0 D 4` | 225 | 5207 | 37886 | 191545 | `e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426` |
| [GC2a-n.txt](https://voynich.nu/data/GC2a-n.txt) | `#=IVTFF v101 2.0 M 6` | 226 | 5367 | 40701 | 158958 | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| [CD2a-n.txt](https://voynich.nu/data/CD2a-n.txt) | `#=IVTFF Curr 2.0 M 1` | 131 | 2196 | 16260 | 66747 | `edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5` |
| [FG2a-n.txt](https://voynich.nu/data/FG2a-n.txt) | `#=IVTFF FSG- 2.0 M 2` | 202 | 4060 | 33336 | 142850 | `a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06` |
| [RF1b-e.txt](https://voynich.nu/data/RF1b-e.txt) | `#=IVTFF Eva- 2.0 D 9` | 227 | 5385 | 38525 | 195225 | `e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782` |

*Symbol-count definition: count literal transliteration code characters in each locus payload after removing IVTFF comments/control tags and word-space markers. An `@ddd;` high-ASCII escape counts as one; the literal `?` placeholder counts as one; separators and the `[]{}:` notation itself are excluded. This is a reproducible count of the file encoding, not a claim about the number of distinct physical glyphs. Alternatives inside `[]` and characters inside `{}` are counted as written.

## Word-count and alignment method

- A page is a distinct IVTFF page header such as `<f1r>`; a line is one unique locus item such as `f1r.1`. Locus items include labels and other text items, not only ordinary paragraph lines.
- Word count splits the payload on all IVTFF word-space markers: `.`, `,`, `<->`, and `<~>`. The comma is an uncertain space but is counted as a boundary here, consistently across files. Empty segments are ignored; a segment containing `?`, digits, or a high-ASCII code still counts as a word.
- Free comments and control tags such as `<%>`, `<$>`, and `<@...>` are excluded from word and symbol counts. Drawing interruption tags `<->` and `<~>` are retained for word splitting, then excluded from symbols.
- Loci are aligned by page plus locus number (`page.number`), not by physical line order or by the ordinal position in each file. A missing locus is left blank in the CSV, never treated as zero words.

## Agreement results

- Requested core rows (ZL present and at least one of IT, GC, RF present): **5385** loci. Comparing the available core systems at each such locus, **2977** agree (55.28%) and **2408** differ (44.72%). This aggregate has different coverage by row; see the strict four-way result next.
- Strict four-way core intersection (ZL + IT + GC + RF all present): **5213** loci. Word counts match across all four at **2823** loci (54.15%), and differ at **2390** (45.85%).
- CD/FG shared loci: **2185**. Their word counts match at **1348** (61.69%) and differ at **837** (38.31%).

The CSV includes every requested core locus, plus any CD/FG shared loci not already in that core set, so both comparisons are auditable in the same file. `VT` is included in file-level counts and the CSV as an extra column, but it is not part of the requested ZL/IT/GC/RF agreement denominator. `core_available_counts_equal` compares only the core systems actually present on that row. `all_four_counts_equal` is populated only when all four core files contain the locus. `CD_FG_counts_equal` is populated only for loci found in both CD and FG.

## Sources and format reference

- Requested data files: each linked in the Counts table; source directory is `https://voynich.nu/data/`.
- IVTFF format reference (file/locus structure, special characters, word-space markers, comments and text tags): [IVTFF format 2.0.2 PDF](https://voynich.nu/software/ivtt/IVTFF_format.pdf).
- Background and published transliteration statistics: [Voynich MS transliteration page](https://www.voynich.nu/transcr.html).

## Reproducibility

The source SHA-256 values above identify the exact inputs. The totals in this report were produced by a local parser implementing the stated rules and re-run from the downloaded files. The CSV is UTF-8 with BOM for spreadsheet compatibility.
