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
