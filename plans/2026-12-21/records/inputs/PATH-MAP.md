# Manifest path map — records/inputs

MANIFEST.json names paths relative to this folder. Six of them are not stored here; four live in ../shared/ (one copy, not duplicated), and the spec PDF is in ../spec/. This file is the map.

| manifest path | actual path in repo |
|---|---|
| reserved15-summary.json | records/inputs/reserved15-summary.json |
| reserved15.csv | records/inputs/reserved15.csv |
| calibration/numeric-table.txt | shared/numeric-table.txt |
| calibration/numeric-ledger.txt | shared/numeric-ledger.txt |
| positive-control/make_positive_control.py | shared/make_positive_control.py |
| positive-control/positive-control-record-20261221.csv | shared/positive-control-record-20261221.csv |
| spec-sys-records-v3-20261220.pdf | records/spec/sys-records-v3.0-source.pdf (transferred copy, sha256 eb695e3e…, not the a43ff268… original) |

Every other manifest path resolves inside records/inputs/ unchanged.
