# Lock — word position in line (2026-12-22, before calculation)
Question: does a word's position in its line predict its class? Measurement only, no interpretation. Not 5.4 (line-initial/final letters), not 5.1/5.2 (letter position in word).
GitHub check 2026-12-22: head ea126f5b16fce86c34aa1f300733660b0a2fc934; README division lists Muse on Italian periodic, this track by Nora's direct assignment, separate from Instinct; register/ contains no 5.4 file (search_code "5.4" total_count 0), so tokenization is taken as Nora stated it in the assignment.
Tokenization (as stated for 5.4): text lines only (@P0/+P0 loci), remove <...>, [...], {...} spans, split on [.,;=], keep tokens with >=2 units (ligatures cth/ckh/cph/cfh/ch/sh first, then single letters).
Currier from page header $L (A/B separate; pages without $L excluded and counted). Section from $I.
Position: first/middle/last, and relative quartile q = min(3, 4*index//line_length).
Class definition (written in report): digit alphabet v3.4 o=6,y=5,e=4,ch=3,i=2,a=1,d=0 (same alphabet applied to A and B; no separate B alphabet found in v3.4 files), additive word_value as in v3.4 (non-alphabet unit = separator; two consecutive separators, zero digit units, or >8 digit units => no value). Class = number of digit-valued units in the word, capped at 6 (classes 0..6); word with no value = X.
Statistic, one number per section x Currier: chi-square statistic of the quartile(4) x class(0..6,X) contingency table.
Control: 200 shuffles of word order within each line, preserving line lengths and word multiset (seed 20261222).
Verdict rule (pre-registered): observed statistic above the 95th percentile of the 200 shuffles => position predicts class in that section x Currier; inside => no signal.

## Controls lock (2026-12-22, before controls calculation; Nora 17:45 EET)
No branch upload until both controls finish.
Control 1 length: same tokens/groups/statistic family, stratified by word length in units (exact lengths 2,3,4,5,6,7,8, and 9+ as one stratum). Statistic per section x Currier = sum over length strata of chi-square of quartile(4) x class(0..6,X) within that stratum. Same 200 within-line shuffles, same seed 20261222, p95 as before (sorted[189]).
Tolerance/verdict length: signal remains after fixing length iff stratified observed > stratified shuffle p95; disappears iff observed <= p95 (then raw signal is read as length effect, not position). No other threshold.
Control 2 Dante: inputs/dante_clean_v1.txt (local copy workspace/user/files/dante_clean_v1.txt, sha256 45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8, identical to sys-records inputs copy). Lines as in file, whitespace tokens, keep tokens >=2 letters (a-z only after lowercasing), class = vowel count (a,e,i,o,u) capped at 6, classes 0..6 (X unused). Same quartile chi-square, same 200 within-line shuffles, same seed.
Tolerance/verdict Dante: compare magnitude by ratio observed/p95 and chi2 per 1000 words. Book ALL (each Currier) is clearly higher than Dante iff both its ratio and its chi2/1000 exceed Dante's by factor >2; same magnitude (generic text property) iff both are within factor 2 of Dante's; otherwise mixed. Dante signal itself: observed > p95 or not, reported as is.
Final table: raw / length-fixed / Dante, per section x Currier for book, Dante one row.

## Unified vowel class lock (2026-12-22, before calculation; Nora 18:28 EET option a)
Internal result accepted as book-only verdict: length-fixed signal remains ALL/A, ALL/B, B/B, H/A, H/B, S/B, T/B, disappears P/A.
Unified class on both texts: count of vowel letters a,e,i,o,u capped at 6, classes 0..6, no X (zero vowels = class 0). Book: same ZL3b tokenization/groups as before, vowel letters counted in token as written (u does not occur in EVA tokens; y is not a vowel letter in this definition and is not counted). Dante: same file/tokens as controls, aeiou counted.
Same statistic quartile(4) x class(0..6), same 200 within-line shuffles, same seed 20261222, p95 = sorted[189].
Tolerance/verdict: compare book ALL/A and ALL/B vs Dante by ratio observed/p95 and chi2 per 1000 words. Book clearly higher iff both metrics exceed Dante's by factor >2; same magnitude iff both within factor 2; otherwise mixed (including book lower by >2 on both, reported as lower, not same). The sentence "not distinctive to the book" may be written only as this unified comparison supports it, and only about this Dante control.
Dante caveat recorded: dante_clean_v1.txt is Italian verse/prose (منظوم/نثري إيطالي), not ordinary text, so even after unification the control measures "Italian", not "language in general".
No branch upload.
