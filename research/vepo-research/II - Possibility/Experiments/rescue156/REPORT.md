# Moving a batch across a forced peak

All five missing totals from workload155 now have certificates. Six of the resulting 32 optima beat best-of-five insertion. Only 216 log adds a win here, from 64 / 544 to 64 / 541. These count weighted spelling cache misses on the finest legal lexical batch boundaries. Repeated graphs, static weights, no operational or semantic claim.

|Pair and policy|Peak|Total|Candidate predecessor sets before → after|Forward states|Block table states|
|---|---:|---:|---:|---:|---:|
|402 client|426|6162|2048 → 2|17|48|
|021 client|678|28188|524288 → 1|1411|338|
|021 log|5199|216829|64 → 2|2167|674|
|216 client|12|108|ideal DP|575488 arcs|–|
|216 log|64|541|ideal DP|575488 arcs|–|

The first attempt hit block width or edge cap, or gave too weak a bound on 021 log. Initial counts are powers of two before filtering. The first 021 client search actually stopped at 100001 edges. Revised costs include 38000 reduction probes there and 152438 on 021 log. Absolute counts exclude some bookkeeping. The two 216 optima follow by minimizing maximum over paths in the ideal lattice then minimizing sum on the optimal sublevel. The first witness extractor read its backwards path in the wrong direction, caught by legality. Retained third.err. forward156.py corrected traversal. Replay checks the full lexical clauses recompiled from source and original weighted file curves on all five.

Relative to [submodular search and scheduling](https://arxiv.org/pdf/1607.07598), this is a sufficient exchange for nonmonotone submodular prefix cost with both peak and sum, specialized to endpoint misses. Fix pivot j last in a peak core. For each peak-feasible extension its predecessor set X lies between L and H by tight costs and precedence as in ideal146. Every other core digit is mandatory. Use lifted f equal to actual cost on legal prefixes.

For optional i with no successor in H or j, suppose f(H) ≥ f(H minus i). Move i from before j to immediately after j. Between these steps, prefixes ending on intervening digits lose i, weakly decreasing by diminishing returns. The original j prefix reappears on i. Match the original prefix ending on i with the new j prefix. The first costs at least the weight of roots touching i on old support with new support escaping H. The second costs at most the weight touching (H minus i) plus j on old support with new support escaping L plus j. If this upper bound fits the first lower bound and peak, every schedule with i before j has a legal replacement with weakly smaller peak and total. Thus remove i from H. Sequential exchanges preserve existence of an optimum. A prerequisite-free digit with zero cost on its singleton and complement has zero marginal everywhere by submodularity and zero endpoint costs. Moving it to the start eliminates a nonnegative cost and adds zero. Force these into L. Sol postpone156 confirmed the proof and emphasized checking H independently of the core.

The rule preserves optimal value only. Even two fully neutral unrelated digits with zero cost admit two optimal orders and forcing one to start loses one. On residual boundaries apply triggers147 with the two largest opening masks and a verified incumbent. On all three, no relaxed challenger beats the incumbent. Sol rescue156 gave two intersecting-support terms with distinct singleton openings, both closing on the whole pair. Exchanging weights one and two reverses the unique optimal order. Next seek shared optimal peaks on the three real policies and quantify regret where necessary.

Private f69e747d4b71175e4f781082aefdd6ee54b651e73c3f05229e784a266b0d6baf, Git controls in research/possibility/order_pairs.json. CPython 3.13.12 from Slot bash "$E/replay.sh" for rescue156 with four caches as combined143. Replayed successfully. Evidence 2e1063c42db908356925d163b25418d62888b4b262157ed3a4cfd5baa0339556.
