# What a repeated failure buys

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Independent private first-loss replies, fair statuses, every singleton required. Permit at most two successful appearances. Count R replies naming already diagnosed losses separately, and C submitted target-path positions. A known missing path at the end of a request is a sentinel. Success of the fresh prefix then certifies its status without delivering the pending records.

## Asymptotic frontier

For fixed B>0 with E R≤Bp or even R≤floor(Bp) on every input, the limiting minimum E C/p is 1/2+f(B). The continuous function f is 2 above 1/6 and joins consecutive points

    b_w=1/[2(2^w−1)],   a_w=(w+1)/[2(1−2^(−w))],   w≥2.

Thus 5/2 is attainable with a sixth as many repeats as paths. A vanishing repeat rate precludes linear cost. Sol independently derived the frontier, including the hard-cap construction.

For a sentinel request let w be the number of distinct fresh positions before the first known missing path. The [cascade observation](https://proceedings.mlr.press/v37/kveton15) exposes mean e_w=2(1−2^(−w)) statuses and repeats with probability 2^(−w). Pay ≥w+1. Per exposure this gives (b_w,a_w), including the dominated w=1 point. Slopes are −(2^(w+1)−w−3), proving convexity. Width zero reveals nothing. For any supporting line A−D b of f, charge A per exposure less D per repeat. This is paid by every sentinel call in expectation. For ordinary requests count the cost of newly delivered records separately. The expected remaining cost on a call with w fresh is at least w(1−2^(−w)) since a failure delivers nothing. This covers A e_w whenever w≥2A. For smaller w any deficit is bounded by a constant depending only on A times the conditional probability of success, 2^(−w). Summing over the tree costs at most twice that constant. All p statuses must be exposed and E healthy records is p/2. Hence E C ≥ p/2+A p−D E R−O_A(1). This proof also allows overlaps and arbitrary interleaving. Taking supporting lines arbitrarily far left excludes bounded linear cost for sublinear repeats.

Probe ceil(5 log₂ p) fresh positions first, clipped at p. On the rare success, retry all outstanding paths until finished at quadratic worst cost. Otherwise divide the remaining fresh interval into segments in proportions given by the adjacent widths on the hull. Probe each successive width with the sentinel, advancing through the first loss or to the end of the width. Finish with all healthy paths together. Bounded clipping changes expected counts by O(1) per segment. For a hard cap target B−p^(−1/4) and switch to full retry as soon as the cap is reached. Within each segment the repeat indicator minus b_w times actual exposure is a bounded martingale difference except at O(w) clipped steps. [Azuma's inequality](https://doi.org/10.2748/tmj/1178243286) with at most p steps gives exp(−Ω(√p)) cap probability, enough even with quadratic fallback. The ordinary branch needs only one success after discovery.

## Exact planner

Extend hazard139's state (u,h,k) by whether any loss was seen. Each useful call without a known loss has the old actions, except that success leaves this flag unchanged and each fresh failure sets it. With k=1 only full outstanding submission can risk success. After a loss is known add, for every 1≤q≤u, an option to pay q+1 with the same fresh-failure branches and probability 2^(−q) of moving to (u−q,h+q,k,true). Known healthy positions in this option are useless. Pure retrieval before discovery finishes can be deferred by ties142. At u=0 pay h. For ordinary calls choose zero or all pending, by the earlier concavity argument. The extra options preserve concavity since they use translates in h of smaller-u values. This enumerates useful actions up to permutation. Solver costs exclude stream work.

Python 3.13.12. Run nice -n 15 python3.13 -B test.py. All pending counts agreed with endpoints through u+h=18 for both flags and budgets. Combined exact methods used 355222+170641 action evaluations. At p=80 adaptive mean was 196.1774 positions vs 420.7997 when repeated failures are forbidden. These are model costs.

## Two native trials

Installed clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Same fixed-epoch live private Vepo stream protocol as order141, 8 independent guarded commits and 64 distinct edited malformed Go objects. Seed 140 partitions all 256 masks into 32 groups. Four adversarial and restoration controls added. Both fixtures gave identical schedules. Per-run uniform totals follow.

| method | positions | prefix attempts | calls | row appearances | repeats | sent | received |
|---|---:|---:|---:|---:|---:|---:|---:|
| unrestricted singletons |2048|2048|256|2048|0|145920|596705|
| two blocks |4352|2816|788|1504|0|140595|568061|
| no repeat optimum, compiled |3774|2480|697|1503|0|136554|561110|
| full first then sentinel singles |6140|3833|1051|2272|769|202192|779141|
| full first then sentinel pairs |6140|3377|1129|1816|313|180914|671447|
| repeat optimum, waves |3725|2687|1023|1665|159|159460|625529|

Each client produced the complete native report set for all 2880 individual destinations including controls, plus rotating cold checks. Each exposed 1024 distinct losses and parsed 64 files in the uniform portion. Each repeat was checked against that exact earlier row diagnostic. Adaptive used 73 states and 316 actions. It violated the earlier r+2 appearance cap on 81 masks. Wave grouping could improve, but even the distinct-list lower bound was 835. Against the no-repeat policy, fewer positions came with more logical attempts, framing and reply traffic. On distinct single errors adaptive cost 134 positions vs 88 for blocks. Do not infer overall efficiency or speed from submitted positions alone.

Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 helper L. Repeat independently and run python3.13 -B check.py payload1.json payload2.json. Each fixture used 141 launches, 5597 stream requests, 36551 positions and 594 verified withdrawals and restorations. Next determine how hard and expected repeat allowances differ when only a few repeats are affordable.
Evidence manifest SHA-256 8695df7a1118f33946f292baad9a4d95c1882b124239c58d1be81f522ab42973.
