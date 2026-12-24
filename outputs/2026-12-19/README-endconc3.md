AUTHOR: Instinct

> **تحذير: نتيجة غير صالحة — لا تُقتبس.** السبب: جدول endconc2 (31,886) باطل: خريطة الفوليو المركبة + شرط «≥٣٠٠ كلمة» ضيّعوا ٣٣٤ كلمة. متجاوَز بـendconc3.json في نفس الفولدر (الشرح تحت). (المصدر: `reviews/internal-work-audit.md` §٤ — سطر إضافة: Instinct، ٢٤ ديسمبر ٢٠٢٦)


# Which section map counts, and why this folder had two tables

As of 2026-12-19 this folder held two different section tables:

| file | recipes | herbal | biological | section total |
|---|---:|---:|---:|---:|
| `tests.json` (test_4) | 11478 | 10197 | 5805 | 32220 |
| `endconc2.json` | 10935 | 9926 | 5416 | 31886 |

`endconc3.json` is now the single section table. It sums to the 32220-word gate and it matches
`tests.json` on every section.

## Which word gate (added 2026-12-24)

32,220 is the section-table token count under `endconc3.py`'s rule (split on `.` `,` `;` only, keep
tokens that are entirely `a-z`). **The repository's word gate is 32,396 over 3,690 lines** —
`outputs/2026-12-16/gate/gate.py` (`EXPECT` line) and `README.md` line 33. Both are reproducible on
the same input file; they are two different token definitions, not two answers to one question.
The phrase "the 32220-word gate" above therefore means this folder's gate, not the body word gate.
Resolution recorded in `reviews/conflicts-resolved.md` §3.

## The authoritative map for section buckets

Both maps are locked inputs (`decisions/v24-with-corrections.md` [تصحيح ٤], `inputs/MANIFEST_v22_inputs.md` §3):

- `inputs/section-map.csv` — 102 rows, one per folio. A folio whose pages belong to different
  sections gets a **composite label** (`herbal+text-only`, `astronomical+cosmological`, …). Ten
  folios are mixed. A composite label is not a section: it merges the words of two sections into a
  bucket that exists nowhere else.
- `inputs/section-map-pages.csv` — 227 rows, one per page/panel, one section per page. MANIFEST §3:
  "Use this file when a folio's pages fall in different sections."

So **`section-map-pages.csv` is the map for a per-section word count**, and it is the map the other
2026-12-19 path (`tests.json`) and Muse's periodic runs already use. The folio map stays a locked
input; `endconc3.json` records both hashes under `sources` and says which one it bucketed by.

## Why `endconc2.json` differed (both causes, exactly)

1. **Composite labels moved whole sections out of their section.** text-only has 2117 words and 0 in
   the folio map: its pages sit inside f1, f66, f76, f85, f86. Herbal lost 271 (194 to
   `herbal+text-only`, 77 to `herbal+cosmological`), biological 389 (`biological+text-only`),
   recipes 543 (`recipes+unclassified`), astronomical 181 and cosmological 138
   (`astronomical+cosmological`, `cosmological+text-only`).
2. **The `if len(ww) < 300: continue` floor then deleted three of those buckets**: 
   `astronomical+cosmological` 221, `herbal+cosmological` 77, `cosmological` 36 = 334 words.
   31886 + 334 = 32220.

`endconc3.py` uses the page map and drops the floor (a size threshold belongs to a test, not to a
census; the table now carries all 9 sections, zodiac and unclassified at 0).

## Gates are unchanged

3686 lines / 32220 words / y at word end 13105 = 40.67%; Currier A 10120 words over 113 pages,
B 21804 over 81, ? 296 over 8. `EXTERNAL_VERIFICATION_endconc3` recomputes all of it from the raw
IVTFF with its own parser.

## Files

- `endconc3.py` — script (clean(), units_of(), word counting identical to endconc2.py)
- `endconc3.json` — run output
- `verify_endconc3_independent.py` + `EXTERNAL_VERIFICATION_endconc3` — independent check
- `verify_endconc2.py` — description corrected: it re-runs endconc2's own functions, so it is a
  reproduction check, not independent verification
- `SHA256SUMS_endconc3`
