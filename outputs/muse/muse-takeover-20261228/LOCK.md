# LOCK — Muse takeover run, 2026-12-28 (written before any calculation in this run)

Order: Nora, WhatsApp 2026-12-28 03:12 EET: Muse holds the work and the code himself; code actually running on the book itself by 09:00 EET, no justifications.

## Verified inputs before lock (source: GitHub NoraaMahdy/voynich-research, read this run)
- Protocol v3.11 branch `protocol-v3-11-locked-20261228`, head commit `596ad3ae2ccfad569353cc723f78514bb5f6cf27`; file `PROTOCOL-heldout-20-lines-2026-12-27-v3.11.md` sha256 `dd6735067bdcace1ab8b55fb62ac96be275835545c2aedc67141cd4cce04c1b0`.
- Boxes branch `protocol-boxes-20261228`, head commit `86d620e2471341a15e28e8b32841bd5d6b268277`; checker commit `31919c7901ae97943d4242ec877c028bbde5ef08` in its history.
- `ideas/2026-12-28/heldout-20-lines-boxes/boxes.csv` sha256 `62ddaffa3c7a2a0b0effd423cc0bfedae85974aebe7646ec049a902c494b583a`, 20 rows, 4 pages f21r/f39r/f55v/f5v, 5 lines each. Old hash 26ae6de7… is cancelled and not used.
- `check_boxes.py` (boxes branch) sha256 `18725de1fad74a7ea9d64c948e1070624a021f6ce591b777714a178a8b8c91a3`; published output sha256 `6e3aeaddffb86cd982b35610e13708dabc0b99b88b0a80f775330fbf470fc5c6` claiming BOXES PASS with image hashes f21r 0d28a9ed…, f39r c86b9bc0…, f55v 0e9b1dac…, f5v c294a757….
- `heldout_strips.py` (v3.11 branch) sha256 `ca5e1d62e5ea801ac2e77b17654e0e103dbc99626f09b9ac3eec4e35f4698305` (matches protocol §5).
- `heldout_stats.py` (v3.11 branch) sha256 `8d2e453bd6466dae8a8ef17d4b5a4a4d463beabdad5022463c88e5491f69981f`. NOTE before calculation: protocol §5 table lists heldout_stats.py as 17,255 bytes / a5f8ea80…; the branch file is 15,926 bytes / 8d2e453b…. This mismatch is declared now, before any number; the branch file is what will be run, and the mismatch is reported, not silently fixed.
- QUEUE.json (main): no queued item owned by muse; H5 (muse) done; H6 open owned by gpt. This run proceeds under Nora's direct WhatsApp order, which overrides waiting for the previous step owner in this chain.
- Declared protocol inconsistency before calculation: protocol §1.2 fixes x1=2350 and heldout_stats.py G4 rejects letter x1 > 2390, while boxes.csv sets f55v x1=2610 and the boxes-branch checker accepts 2350 <= x1 <= width-20. If f55v marks fall beyond x=2390, G4 will fail by construction. That outcome, if it occurs, is a gate failure to report, not a criterion to change mid-run.

## Chain (3+ steps, same run) and locked criteria

### Step A — rerun check_boxes.py on Yale Beinecke IIIF full/full originals
Images fetched from `https://collections.library.yale.edu/iiif/2/<iiif_id>/full/full/0/default.jpg` with iiif_id from eligible-pages.csv (f21r 1006114, f39r 1006150, f55v 1006183, f5v 1006085). URLs and sha256 recorded.
- PASS criterion: exit 0 and output line `BOXES PASS  20 rows  4 pages x 5 lines`; fetched image hashes equal the published checker-output hashes above. Any hash difference or exit != 0 = STEP_A_FAIL, reported with raw output; chain continues to Step B only if boxes still mechanically valid on the fetched images, else stops at reporting.

### Step B — cut 20 strips with heldout_strips.py exactly as protocol §3 step 5
- PASS criterion: exit 0, 20 strip PNGs + strips-manifest.csv with 20 rows; every strip visually inspected by Muse: one main text line whose body is inside the strip; neighbour-line tips, if any, declared per strip; f21r L0 (height 199px, near 200 cap) and f55v x1=2610 constraints explicitly judged on this version (clipped long top? right-side text included/excluded?).

### Step C — segmentation measurement on the 20 strips (seg-proj method, locked parameters)
Method fixed before calculation: Sauvola win=51, k=0.2 on each full page (same as seg-proj LOCK), vertical ink projection inside each boxes.csv band, cut columns with ink ratio <= tau, tau=0.22 (the value locked/measured on manual.csv reference; NOT retuned here), no connected components, no post-merge, no filtering.
- Output: pieces per line (20 numbers), piece x-intervals per line (raw CSV), total pieces, width distribution. Sensitivity at tau=0.10 and tau=0.25 reported as sensitivity only, not as alternative verdicts.
- Kill/interpretation criterion written now: piece count is a segmentation-unit count, NOT a letter count and NOT a reading (seg-proj exact match on reference was 557/1893 = 29.42%, tuned+measured on same reference). No language claim, no word claim. If any line yields 0 pieces or pieces covering <50% of band width in ink columns, that line is declared SEG_LINE_FAIL and investigated before any reading step.

### Step D — visual shape reading of the segmented pieces, two independent readers, then heldout_stats.py
Each piece from Step C (tau=0.22) is one mark row. Reader A = Muse, Reader B = an independent subagent that does not see A's labels. Labels only from the seven visually-cued names (c, 9, o, 8, 4, H, 2), NC (conf=u) when no cue clearly applies, N<k> only for a describable shape outside the eleven, recorded in new-shapes.csv. a/w/u/d are never written.
- Pre-statistics check (explicit, before heldout_stats.py): count of a/w/u/d in letters.csv and in letters-b.csv must be exactly 0/0; otherwise stop before statistics and report.
- heldout_stats.py run exactly as protocol §3 step 7 against manual.csv (fetched from repo, hash checked against protocol §5: 6afb4ef1…).
- Verdict = whatever the script's gates/V1/V2 produce, reported verbatim with coverage. If a gate fails (incl. the pre-declared G4/x1 inconsistency), verdict is GATE_FAIL with the failing gate named; no V1/V2 claim; the alternative legitimate next step is written in NEXT-CHAIN (fix gate definition in a new locked version before any rerun), and Steps A–C numbers still stand as this run's result on the book.
- Deviation declared now: protocol §2.1 defines marks by the reader's eye; here mark boundaries come from Step C segmentation and readers label those pieces. This is because Nora's order is code running on the book now, and seg-proj is the existing locked segmentation. Consequence: V1/V2, if produced, are conditional on segmentation units, not pure reader marks; this is stated in the result, not hidden.

## Boundaries
No closed line opened. EVA not used. Zero words read to date; no word reading claimed. No GitHub upload in this run (approval card must not disturb Nora); upload package prepared locally with manifest+hashes, not claimed uploaded. No criterion changes after seeing results.
