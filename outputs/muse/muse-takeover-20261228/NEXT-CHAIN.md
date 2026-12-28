# NEXT-CHAIN — after Muse takeover run 2026-12-28

## One next step
Publish the visual-key v4 cue definitions and fix the G4/x1 conflict in a new locked protocol version, then run the original protocol reading: two independent readers marking glyphs by eye on the same 20 strips.

## Locked criterion for that step (written now, before it runs)
- Input strips are exactly the 20 strips in strips/strips-manifest.csv (sha256 ceba95a83d1b8c0b7ce884debc2b62328aa5a1fa3641bbb1bdc31a4aac5ddb70), boxes.csv sha256 62ddaffa3c7a2a0b0effd423cc0bfedae85974aebe7646ec049a902c494b583a, Yale image hashes as in RESULT-muse-takeover-20261228.md.
- New protocol version must, before any reading: (1) contain the seven cue definitions verbatim with a file hash; (2) set the G4 x-range from boxes.csv per page (f55v x1=2610) instead of fixed 2350±40, or explicitly exclude x>2390 marks with the exclusion counted; (3) pin heldout_stats.py hash matching the branch file actually run.
- Readers A and B label independently, never a/w/u/d; explicit zero a/w/u/d count in letters.csv and letters-b.csv printed before heldout_stats.py runs; any nonzero = stop before statistics.
- Verdict = script gates/V1/V2 verbatim with coverage; gate failure = GATE_FAIL named, no V1/V2 claim. No criterion change after seeing labels.
- Segmentation pieces from seg_run.py (pieces-tau022.csv sha256 27764b69ec56b2bf4aeff2d03f0b03ade778882aed9e64f564ad98342565a3f5) are NOT glyph units (median width 4px, tau sensitivity 937–1675) and must not be used as mark boundaries.

## Upload package
Prepared locally in upload-package/ with MANIFEST.sha256; not uploaded in the 2026-12-28 takeover run. Upload target when Nora approves the card moment: branch in Muse's name, path outputs/muse/muse-takeover-20261228/.
