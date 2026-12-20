# Concept path — verdict as reported by the executor (not independently verified)

Verdict word used by the executor: BETWEEN. In its words: A1 and A2 passed, A3 failed on stability, so by the spec's PRECEDENCE the ordering is free with no stable grouping.

Reported numbers (executor's, 2026-12-20):
- ORDER_GAIN: linguistic -0.8820723466522996 · conceptual 0.03724325821087855 · manuscript -1.1391588215185502
- K1: |linguistic - conceptual| = 0.9193156048631782 (> 0.05, not fired)
- K2: A = 0.2570864748662506 · B = -1.1764020797294288 (not fired)
- K3: manuscript TOPIC_SCORE 1.2128154577701973 vs highest of 95 scrambled -0.1414982358529311 (not fired)
- A3 on the reserved 15%: 50 blocks, stability 0.12813200244448972 < 0.6 (failed); block distribution across sections p = 1.0752629992373366e-67

Caveats recorded: the 15% set is SPENT from taxonomy and is a non-blind secondary confirmation; the verdict is bound to the implementation definitions locked in the executor's lock file, and sensitivity to alpha, unit level and the stability measure was not tested under the one-run ceiling.
