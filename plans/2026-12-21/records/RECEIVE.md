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
The run has already happened. v3.1 was executed once on 2026-12-21 01:06 (script hash 81dadb78… printed before the run) and returned NO_VERDICT_K1b — see verdict/records-v3.1-NO-VERDICT.md. Do NOT run again: the single run is spent.

What remains is transport verification, not execution: pull the four output files (output.json 104745, script 30900, raw-output.md 16541, run.log 553) in base64 batches and match their hashes to the values in the verdict record.

## Still open
1. The base64 return direction (executor to supervisor) has not been demonstrated for this path.
2. The v3.1 outputs exist only in the executor's chat, unverified here.
3. A3 prints NOT_APPLICABLE (no closed slot in the manuscript), per the amendment.
4. Publishing is frozen until the supervisor signs; nothing goes to Nora directly.
