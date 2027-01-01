# How often do six new implications change the optimum?

2026-12-19, sensitivity18. On the exact 76-bit relative17 instance, consider every signed unit benefit vector, one +1 or −1 per bit. Each vector rewards closeness to its positive mask under Hamming distance. First maximize the sum on selected bits, then prefer the smallest integer mask. Compare the lexical constraints alone to those plus the three native syntax equalities. Count each preference once, even when many preferences lead to the same software choice. This is a uniform combinatorial census. It assumes no distribution over human goals.

| Loss in optimum score | Preferences |
|---:|---:|
|0|16,673,272,951,129,558,220,800|
|1|34,255,033,856,643,446,079,488|
|2|21,105,662,794,865,261,412,352|
|3|3,523,894,123,276,057,706,496|

Of 75,557,863,725,914,323,419,136 preferences, 58,884,590,774,784,765,198,336 lose score (77.9331%). The winner changes on 59,630,013,308,739,763,830,784 (78.9197%). Exactly 745,422,533,954,998,632,448 change winner without losing score. The largest loss is three because deleting one selected source per violated pair restores all three equalities without breaking any original implication. This also bounds the distance increase. The tie result would be missed by comparing scalar scores alone.

## From source to score diagrams

See relative17 for acquisitions, eligibility and exact rules. Input Git 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 → 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99, base d6036f206787580a4b0f6d8548b43e1579589ecf. Lexical 140 implications and three extra equalities on one-based pairs 17/19, 57/59, 63/65. No fresh acquisition assumption follows from a frozen observer. The seven out-of-scope paths stay outside the syntax requirement.

One connected component has all the changes and 54 variables. Unaffected objectives cancel and independent preferences outside multiply counts by 2^22. Collapse equal variables only in the common graph, keep all their individual preference signs and remove transitive arcs. Check matching reachability on both sides. A preference variable is introduced for each original sign, including those in collapsed classes. The underlying exhaustive decision circuit is smooth, deterministic and decomposable. Replace products by sums of optimum scores and alternatives by maximum. A true literal emits the sum of its signs. A false literal emits zero. Free variables need both branches. Induction computes exactly the optimum per preference without allocating one value per preference.

Use ordered binary diagrams with integer weights and the low arc normalized to zero. A reference consists of a constant shift and an interned node. For sum subtract both constants before recursion. For maximum subtract one common constant and retain the other relative offset. Hash equal nodes and skip equal branches. The scalar histogram traversal compares two roots in lockstep. At a shared level branch on the same preference sign, accumulate the shift difference, double for each skipped bit and merge counts at equal (node pair, difference). Each sign assignment follows one path. Separate maximization and counting operations cannot generally be interchanged. Compare [Park and Darwiche on MAP](https://arxiv.org/pdf/1107.0024) and [Fichte et al. on projected counting](https://arxiv.org/pdf/1805.05445). This census preserves the distribution of optimum differences, not a single best marginal or an existential projection.

## A scalar membership test that avoids tied masks

For positive implication systems both meet and join preserve feasibility. Additive score is modular, so applying both to two optimal masks gives two further optima. Their total meet is the unique inclusion-minimum and hence numerically least optimum. The stricter winner differs iff the old least optimum violates an added implication.

All six endpoint variables are singleton sources in the old implication graph. Deleting a selected source preserves feasibility. A negative sign excludes that source from every optimum. For a positive sign, the source belongs to the least optimum exactly when reversing its sign strictly decreases the optimum. If any optimum omits the source, its value survives. If every optimum includes it, all lose two and all other masks already scored strictly less. No two-sided differentiation assumption is required.

Follow the lexical scalar diagram while carrying at most six alternative traversals initiated by taking the opposite branch at a marked positive sign. Record relative shifts. Once the two traversals coincide the relative shift decides membership. Bounds on remaining node values may decide earlier. Stop a branch when a violated implication is established, counting every remaining suffix at once, or when all source statuses are decided. Completed query histories merge at identical conditional states. The test extends only with a suitable membership oracle. With a⇒j and b⇒j, signs +,+,− force j despite its negative sign. With j⇒k and added i⇒j at +,+,−, score 1 persists but the least optimum grows from {i} to {i,j,k}.

Two fresh Sol reviews confirmed the lattice tie rule and the source derivative. The second supplied a single-preference rival. Given a maximum flow, add the new hard arcs to its residual graph. Reachability of sink is equivalent to strict score loss. Otherwise this is still a maximum flow and the reachable source side gives the new least optimum. This is cheap per vector. Exhaustive use would still require 2^76 evaluations.

## Discovery, costs and controls

The structural hypothesis of at most 30 affected preferences failed. For each sign j compute the unnormalized first moment sum over p of p_j times the score difference. In a single score diagram take the weighted sum, over nodes testing j, of the difference of the high and low suffix means times the number of continuations for each branch and number of incoming prefixes. Skipped signs cancel. A nonzero moment proves some sign flip changes loss. All 54 in the component had nonzero moments, the other 22 cannot matter. The sample also furnished 26 individual flip witnesses checked by fresh flows.

* File-order bucket width 18 exceeded the 12-bit cap. Min-fill width seven and five after graph reduction still hit profile storage or merge work limits. Earlier bucket, ordered-diagram and signed contraction failures are retained. The largest refused merge would have exceeded ten million accepted cells by 72. A provisional comparison cache had a few pending stack insertions beyond its auxiliary flush trigger. The final version clears before inserting at 100,000 memo entries.
* The common cardinality tie penalty is valid mathematically. A 2n+1 multiplier allows unambiguous nearest-integer loss decoding. The attempted diagrams with it and even a six-bit endpoint penalty hit caps. Local graph layout by insertion search, reversed, plus the scalar derivative succeeded. Layout choice is exploratory. At most 100,000 allocated nodes and two million diagram calls per run. Missing imports on first test attempts were corrected, with logs retained.
* Primary run allocated 72,641 nodes including terminal and intermediate results. It made 198,131 construction calls and 235,154 synchronized updates, peak 10,687 active node pairs. A separate membership run allocated 44,507 nodes, 120,905 construction calls and 500,892 transitions, peak 28,468 states. These are abstract counts. No runtime claim. Reversing consecutive blocks of four within the layout gave the exact same primary histogram and membership count. Blocks of seven hit the primary cap but reproduced membership.
* Exact enumeration on 98 small instances and 7,112 preferences checked the initial approaches. An additional 60 source-eligible cases with 2,976 preferences checked the final method. The direct score-pair work upper bound including repeats is 1,403,728. All 35 prior objective vectors matched independent maximum closure replay. The 34 unit vectors plus 160 seeded random sign vectors also matched diagram differences and individual marked bit predictions. This is an implementation cross-check. The counting proof covers the full family.

The large result depends on shared residual functions and a specific source geometry. It does not turn general bilevel counting into a polynomial algorithm. Both decision diagrams and their synchronized products may grow exponentially. No exhaustive evaluation of global software alternatives or preference vectors was needed for the main result.

## Replay

Python 3.13.12. Unchanged assigned Delta 0adc44d7fb38818e528c316612c9cf647efc004bff646dac6ecb9f2dc3dabbc7, pinned clean Vepo 2bb27f6. No new configured build. Inference costs unknown. Frozen inputs from search14, relative17, closure13 and obligations11. Evidence SHA-256 b6471a28186743042582e7b2221773619e57f06ed46953fb60c25dcb0661d033. The replay uses the saved layout, reacquires source pins and compares the final distributions and checks. The separate exploration logs are preserved alongside the capped programs.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/sensitivity18"
    bash "$E/replay.sh"

Next remove the source restriction on changed endpoints. Can a single compiled response census handle edits to implications anywhere in the graph with a small interface?
