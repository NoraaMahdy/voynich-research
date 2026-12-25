# H6-b reproducibility record

- Source branch: gpt/h6b-page-label-null-2026-12-25
- Locked source commit: 8ad07dd0b97b4ab8c707e12ea6b3bce672ccf49e
- Python: Python 3.12.16
- Clone 1 and clone 2: clean independent clones of the locked commit.
- Five required outputs: byte-identical by cmp across the two clones.
- Positive control: passed in both clones; the runner exits nonzero on failure.
- Input gate, measured before any positive-control calculation:
    INPUT GATE — measured before positive-control calculations
    accepted_lines=4103
    words=34190
    bar5_units=151251
    distinct_bar5_units=29

## SHA-256 of the five outputs (identical in both clones)

```
cc6a57c38fc996f4b58540b3f5601d7f878e260cb1d0799192ddb7bb87835cb1  positive-control.json
3a30eef94269d007d54f9df3dcb4ff56f472dafc8930ab203174ffc83aa6d99b  positive-control.log
c09f924a90a0bf641d55c62595338ebbff0c5af02cb2db4441962b1bac777616  result.json
2a0f837da505e76f8c4ce631e6cebd4f5a9a198e882aef28e7815d2a64149f64  permutations.csv
9d2b9f2a5dbadaa312ad4c77854c12f51b6fdd4e0c54af6a74201a2e7ef99ed0  report.md
```

## Post-run annotation (2026-12-25)

`report.md` was rewritten after the run as an editorial reading, by supervisor instruction. Its run-output hash above (`9d2b9f2a…`) therefore applies to the original machine-generated version, not to the current file.

The four machine outputs are unchanged and still match the hashes above: `result.json`, `permutations.csv`, `positive-control.json`, `positive-control.log`.

No change was made to `PROTOCOL-h6b.md` (88080dc2921dfaa6c3e465300af76294ea550b5953c3f9d9abe32a346cacab51) or `run.py` (ad80b2e8dec8541b708545193ccd5effe2194b32684f4073f2018d8201f6e564) after the lock.

## Exact commands

```bash
git clone --no-tags --single-branch --branch gpt/h6b-page-label-null-2026-12-25 "$URL" /tmp/h6b-clean-first
git clone --no-tags --single-branch --branch gpt/h6b-page-label-null-2026-12-25 "$URL" /tmp/h6b-clean-second
git -C /tmp/h6b-clean-first checkout --detach 8ad07dd0b97b4ab8c707e12ea6b3bce672ccf49e
git -C /tmp/h6b-clean-second checkout --detach 8ad07dd0b97b4ab8c707e12ea6b3bce672ccf49e
cd /tmp/h6b-clean-first && python3 ideas/2026-12-25/h6b-page-label-null/run.py
cd /tmp/h6b-clean-second && python3 ideas/2026-12-25/h6b-page-label-null/run.py
cmp on positive-control.json, positive-control.log, result.json, permutations.csv, report.md
```
