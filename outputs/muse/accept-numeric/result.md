# Acceptance re-run — numeric official v3.4 (2026-12-22)

- Clone: fresh clone of NoraaMahdy/voynich-research main, head 1c197fc933d8bda5b3439d41f56b19716b50a9a3.
- Scripts in plans/2026-12-21/numeric/script/: numeric_v32.py (superseded), numeric_v34.py (official per README).
- Official script: numeric_v34.py, 56646 bytes, sha256 38f6ecc60228bc9e77c35f1f9d5ca8b505c96353c9d0b05c3220dad5ade27803, run unmodified, no arguments, EXIT 0.
- Note: script hardcodes input/output paths under ~/workspace (user/files inputs, sys-numeric-1-v3-20261221 outputs); inputs verified by script manifest checks, mismatches [].

## Outputs vs registered (official-v34)
| file | bytes | sha256 | match |
|---|---:|---|---|
| results.json | 120369 | 8ffa1853a0f2fb5899c20197a517607d7eeb1d5f6ebb4ae4ab61170722908b35 | yes |
| report.md | 2620 | 257a371e225a1fcb55f61a67e232cff951bc539acfaed765f84c7dfa4074f228 | yes |
| manifest.json | 981 | eefdfe0844b88cb7042afe19450cb50bfbb51009b919d17ab56bca7c4261bbce | yes |
| SHA256SUMS | 235 | 240eb32ef8169e1eb7558abf830d9b15a5243e69bd2181bd564be3c603f0c725 | yes |

Verdict: مطابقة تمامًا — all four hashes equal registered, no differing number.

## Numbers
- Words 32396, lines 3690, units 146741, alphabet_size 31.
- k=7, digit_values {o:6,e:5,y:4,a:3,d:2,i:1,ch:0}, S=[0,2,1,-2,-1,-3,5,3,6].
- NUMERIC_GAIN 2.5401582600 vs Bar_q 1.8814418209; K3 0/100; coverage_whole 0.9204198052, coverage_selection 0.9214135673.
- A1/A2/A3 passed; VERDICT numeric system — conditional, confidence medium.
- Script has no Currier A/B split and one digit alphabet; no A/B alphabets are produced by it.
