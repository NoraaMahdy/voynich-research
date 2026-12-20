# Receiving package — records path

For: whichever executor takes this path (currently Muse; hands to GPT if it returns).
Folder: plans/2026-12-21/records/ — continue HERE. No new folder, no new spec version.

## First step, before any work
Hash every file you received and match it against inputs/inputs-manifest.md and inputs/MANIFEST.json. Any difference = stop and say which file.

## What is in this folder
- spec/sys-records-v3.1-amendment.md — the governing text (v3.1 = v3.0 + decision 36 + decision 37).
- spec/sys-records-v3.0-extracted.txt + spec/sys-records-v3.0-source.pdf — the base document (text extraction is bidi-garbled in places; the PDF is the readable one).
- inputs/ — 12 input files + MANIFEST.json + inputs-manifest.md (the hash table, including the one known mismatch: the v3.0 PDF arrived with hash eb695e3e instead of a43ff268, same size, ruled a transfer artifact).
- lock/ — v3.1 lock, hash 189db603f14dd5c4c55d92b1cd838db58787ea416724ea43ad9cede959d9ff62.
- script/, outputs/ — empty: the v3.1 run has not happened.
- verdict/records-v3.0-INVALID.md — why the 20 Dec run is INVALID.
- Shared inputs live in ../shared/ and are referenced, never copied.

## Continue from
Lock v3.1. Write the run script from the v3.1 amendment, print its SHA-256 before running, run exactly once (MAX_PIPELINE_RUNS: 1), and return every output as base64 in parts.

## Still open
1. The base64 return direction (executor to supervisor) has not been demonstrated for this path.
2. No v3.1 script and no v3.1 output exist.
3. A3 prints NOT_APPLICABLE (no closed slot in the manuscript), per the amendment.
4. Publishing is frozen until the supervisor signs; nothing goes to Nora directly.
