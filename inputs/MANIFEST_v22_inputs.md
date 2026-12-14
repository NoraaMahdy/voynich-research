# v22 — locked corpus inputs

Prepared 14 Dec 2026. Three inputs fixed with final numbers (link, byte size, SHA-256).
No pipeline was run and nothing was sent to any external party or tool.

All files are UTF-8, LF line endings, no BOM.

| file | bytes | SHA-256 |
|---|---:|---|
| `dante_divina_commedia_raw.txt` | 568,253 | `e67b436029e2bff603c258eecb96cb8db184be9fdda1691120c8732f0c3a548f` |
| `dante_divina_commedia_clean_v1.txt` | 504,406 | `45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8` |
| `manzoni_promessi_sposi_1840_raw.txt` | 1,341,926 | `62a20c8531a7ac1a3a6765a4d2afe3fa930c5d9554c4957c890300d3b7defdbe` |
| `manzoni_promessi_sposi_1840_clean_v1.txt` | 1,239,673 | `cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678` |
| `section-map.csv` | 1,491 | `7cd79ad3118b2c458104ba9b0ffa7c21f649137a18399f692818a584112d8963` |
| `section-map-pages.csv` | 5,231 | `937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d` |
| `source-pages.csv` | 17,667 | `34e5c1e7cd58967474fd7ec7047b5efa7e2db8569b2966dceab36d9940e36a74` |

What "raw" means here: the text of each source page exactly as the site delivers it, with only the
site's own interface removed (quality banner, prev/next bar, interproject links, page-number links,
navigation tables). It is the text of the work as published on the page, including the editorial
matter (Dante: the Argomento line; Manzoni: the running head, chapter headings and the printed
footnotes). It is not the raw HTML; `source-pages.csv` carries the revision ID of every page so the
exact revision can be re-fetched and re-extracted.

What "clean" means: the text of the work only (no titles, no Argomenti, no headings, no notes),
then CORPUS_CLEAN_v1 (section 4).

---

## 1. Dante — Divina Commedia, 100 cantos

**Source:** Italian Wikisource, `https://it.wikisource.org/wiki/Divina_Commedia`
(index page, 100 subpages `Divina_Commedia/{Inferno,Purgatorio,Paradiso}/Canto …`).
Downloaded through the MediaWiki parse API, one page at a time; per-page permanent links are in
`source-pages.csv` (138 rows total, both works).

**Structure of the source pages.** All 100 cantos are typed transcriptions (none is a proofread-page
transclusion, so there are no printed page numbers or running heads in the extracted text). Each
page carries: a header (Inferno / Canto primo), one italic rubric line — the Argomento — then the
verse text inside `<div class="poem">`, with a verse-number marker (`3`, `6`, `9` …) at the end of
each tercet.

**Extracted:** the `div.poem` subtree only. Verse-number markers dropped. Header, rubric, prev/next
bar, quality banner and interproject links are outside the extracted subtree.

**Excluded from the clean text:** the 100 Argomento lines (one per canto). Titles were never in the
extracted text. There are no footnotes on any of the 100 pages (no `<sup class="reference">` and no
reference list on any page).

**Result**

- cantos: 100 (Inferno 34, Purgatorio 33, Paradiso 33)
- verse lines in the clean file: 14,233 (the canonical line count of the poem)
- words after CORPUS_CLEAN_v1: **101,602**
- distinct word forms: 12,611
- lines per canto: 115 (shortest: Inferno VI, Inferno XI) to 160 (Paradiso XXXIII)

**Caveat on the edition.** The Wikisource pages do not name a print edition: the page header gives
only "XIV secolo" and the quality banner says 75%. The text is the site's transcription, with the
old-edition rubric lines (which were excluded). If v22 needs an *identified* print edition, the
concrete alternative is Project Gutenberg #1000, "La Divina Commedia di Dante: Complete" (Italian,
eBook #1000, released 1997, updated 2024) — note that its own edition statement would also need
checking before it could be locked.

## 2. Manzoni — I promessi sposi, 1840–42 (quarantana), 38 chapters

**Source:** Italian Wikisource, `https://it.wikisource.org/wiki/I_promessi_sposi_(1840)`
(38 subpages `I promessi sposi (1840)/Capitolo I … XXXVIII`). The index page transcribes the scan
`Indice:I promessi sposi (1840).djvu` — i.e. the printed 1840–42 edition — and is marked 100%
"riletto e controllato".

**Excluded at source:** `I promessi sposi (1840)/Introduzione` (the preface) and the separate work
`I promessi sposi - Storia della colonna infame (1840)`. Neither is part of the 38 chapters.

**Extracted:** the `div.testi` body of each chapter page. Removed as site/page furniture: the header
box, prev/next bar, page-number links (`[p. 9 modifica]`), illustration figures and captions.
The chapter's drop initial is joined to the following text (the "Q" of "Quel ramo del lago di Como"
is an image plus a hidden span; it is captured as "Q" with no space, so the word counts as one).

**Excluded from the clean text**

- 39 heading lines = 76 words: the running head `I PROMESSI SPOSI.` (chapter I only) and the 38
  chapter headings `CAPITOLO PRIMO.` … `CAPITOLO XXXVIII.` (chapter I spells the number, the rest use
  Roman numerals).
- 26 footnotes in 6 chapters (IX, XII, XXVIII, XXXI, XXXII, XXXVII) plus their 6 `Note` headings =
  286 words. They are all bibliographic citations (Ripamonti, Tadino, Rivola, Verri, etc.). This
  edition carries **no linguistic notes** — if "no linguistic notes" was meant literally, these
  historical citations are extra removals, and keeping them would give 222,342 words (+286).

**Result**

- chapters: 38
- lines (paragraphs) in the clean file: 2,949
- words after CORPUS_CLEAN_v1: **222,056**
- distinct word forms: 19,083

## 3. Voynich — section map from voynich.nu

**Source:** René Zandbergen's site, the per-page descriptions on the quire pages
`https://www.voynich.nu/q01/index.html` … `q20/index.html` (q16 and q18 do not exist: those quires
are missing). For every page, the site's own "General description" / "Description" section states
the page type ("This is a herbal page", "This is an astronomical page", "This is a so-called
cosmological page", "This is a zodiac page", "This is a so-called biological (or balneological)
page", "This is a so-called pharmaceutical page", "This is a so-called recipes page, which is
text-only", "This is a text-only page"). The section label is taken from that sentence, not inferred.

voynich.nu does not publish a single folio→section table; this map is built from its page-by-page
descriptions, which are the same data the site's section lists (`illustr.html`) summarise.

**Files**

- `section-map.csv` — 2 columns `folio,section`, 102 rows, one per folio present in the manuscript.
- `section-map-pages.csv` — 4 columns `page,folio,section,quire`, 227 rows, one per page/panel
  (foldout panels such as `f67r1`, `f72v3`, `f89r2` are separate rows). Use this file when a folio's
  pages fall in different sections.

**Counts**

- pages described: 227
- folios: 102 (folios 1–116 minus the 14 missing: 12, 59–64, 74, 91–92, 97–98, 109–110)
- pages per section: herbal 129, recipes 25, biological 19, pharmaceutical 16, cosmological 12,
  zodiac 12, astronomical 7, text-only 6, unclassified 1

Folio-level `section-map.csv`:

| section | folios |
|---|---:|
| herbal | 61 |
| recipes | 12 |
| biological | 9 |
| pharmaceutical | 6 |
| zodiac | 3 |
| cosmological | 1 |
| herbal+text-only | 2 |
| astronomical+cosmological | 2 |
| cosmological+text-only | 2 |
| herbal+cosmological | 1 |
| cosmological+zodiac | 1 |
| biological+text-only | 1 |
| recipes+unclassified | 1 |
| **total** | **102** |

**Mixed folios (10).** Where the pages of one folio belong to different sections, the label lists
both, in the fixed order herbal → astronomical → cosmological → zodiac → biological → pharmaceutical
→ recipes → text-only → unclassified. The ten are: f1 (text-only r + herbal v), f57 (herbal r +
cosmological v), f66 (text-only r + herbal v), f67 (astronomical r1/r2/v1 + cosmological v2),
f68 (astronomical r1/r2/r3/v2 + cosmological v3/v1), f70 (cosmological r1/r2 + zodiac v2/v1),
f76 (text-only r + biological v), f85 (text-only r1 + cosmological r2), f86 (cosmological v3/v4 +
text-only v5/v6), f116 (recipes r + unclassified v).

**Not in `section-map.csv`:** the rosettes foldout. voynich.nu gives it the page id `fRos`
(cosmological); it is a non-foliated sheet, not a folio, so it appears only in
`section-map-pages.csv`.

**No folio is without a section.** The only page Zandbergen does not classify is `f116v` ("follows
none of the standard patterns"), which is why folio f116 reads `recipes+unclassified`.

## 4. CORPUS_CLEAN_v1 — implementation used

Applied line by line, in this order, to the text of the work only:

1. Unicode NFC.
2. Lowercase.
3. Apostrophes (U+0027, U+2019, U+2018, U+02BC, U+00B4, U+0060, U+2032, U+201B) → space
   (word separator).
4. NFD, then remove all combining marks (à è é ì ò ù ë ü ç … → a e e i o u e u c).
5. Every character outside `[a-z]` → space (punctuation, digits, dashes, quotes, Roman numerals,
   any remaining symbols).
6. Delete `j k w x y` (no separator).
7. Collapse runs of spaces to one, strip.

Output: one source line per output line (verse line for Dante, paragraph for Manzoni), tokens
separated by single spaces, empty lines dropped. A word is a whitespace-separated token.

**One ambiguity worth locking.** Step 6 is implemented as *deletion* ("حذف"), as specified. If
`j k w x y` are instead treated as separators, the counts become Dante 101,606 (+4) and Manzoni
222,071 (+15). Everything else is unaffected.

Verification of the clean files: they contain only `a–z`, spaces and newlines (no digits, no
uppercase, no non-ASCII characters).

## 5. Reproduction

`source-pages.csv` lists, for each of the 138 Wikisource pages, the page title, revision ID,
revision timestamp and permanent URL (`https://it.wikisource.org/w/index.php?oldid=<revid>`).
Fetching those revisions and applying the extraction rules in sections 1–2 and the cleaning steps in
section 4 reproduces these exact files. The voynich.nu pages are not versioned; the section map was
read from the site as of 14 Dec 2026.
