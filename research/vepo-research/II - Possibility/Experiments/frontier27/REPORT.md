# Score floors expose invisible edit families

At a required minimum gain of **8,583**, the relative17 source family admits exactly 44 independent switches at optimum dimension. No linear switch credit selects this nondominated answer. With the best-point anchor the maximum dimension is only 42. Freezing the seven syntax-ineligible paths at the old endpoint gives a different problem, with maximum 36 and no unsupported nondominated points in the tested family. The guarantee measures net nonblank growth under the previous lexical and eligible parser constraints. It asserts no compiler behavior.

## A Round 8 comparison limit

Verified Round 8 manifest 6759da6ccdb5345f266b923f8425a3c42ddb3d075379be277aa8e36b19272927 before reading. Use Algebra's integer-weight comparison observer on two nonnegative costs, minus the guarantee where nonpositive, and n minus the number of independent edits. IDs are fixed packed endpoint masks. Scaling by two covers single-coordinate queries.

For s≥1 use 4s sources of gain zero, each implying all s sinks. Sink gains are −a_i for integers s≤a_i≤2s. Fix their total cost T. An edit menu is a box of masks all satisfying the implications. Allowing even one source on forces all sinks on, at cost T, and at most 4s switches. A sink-only menu of positive dimension d costs at least sd, strictly more than dT/(4s). Thus only two boxes can ever win, all bits off or all sinks fixed on with every source optional. They are unique at the two pure-coordinate objectives. IDs resolve their common-weight tie. **All winning IDs and all optimum weighted values agree for every allocation of this same T.**

Now require guarantee at least −B. For 0≤B<T the maximum dimension is the largest number of cheapest sinks whose total cost fits. At B≥T it is 4s. These breakpoints and T reconstruct the entire sorted cost multiset. At s=2, costs (2,4) versus (3,3) answer one versus zero at budget two. Both tables have exactly the same comparison winners and values. This is a change in observation contract. It preserves the released theorem.

At sum T the exact number of distinct floor profiles is the coefficient of q^(T−s²) in the Gaussian binomial [2s choose s] with parameter q. Subtract s from each sorted cost and count [partitions in a square](https://arxiv.org/abs/1805.08375). The ordinary multiset count C(2s,s) spreads across at most s²+1 totals, so one common winner table conceals profiles requiring at least 2s−O(log s) additional bits in the worst case. For s=32 a coefficient DP found a maximum 9,747,120,868,919,060 distinct profiles sharing a table. The s=2 pair was also checked against all ternary assignments. Sol comparison_gap verified the degenerate weights and exact coefficient.

## Threshold hardness

Determining whether a menu has at least K switches and guarantee at least S is NP-complete even for an implication DAG in two layers and gains 0 or −1. Reduce from CLIQUE for k≥4 (add four universal vertices and raise the target by four). For every edge create a zero-gain source implying the two endpoints, which are sink bits of gain −1. Ask for K=C(k,2), S=−k. If t sinks are fixed on, at most k−t sinks can be optional and at most C(t,2) sources can be optional. For t<k this is strictly less than K since (k−t)(k+t−3)>0. At t=k all pairs must exist. Conversely choose the clique sinks and leave their edge sources free, all else fixed off. The box and worst gain are polynomially checkable. Sol frontier_theory sharpened the original replication proof to use one source per edge. Its three sources each requiring two sinks give nondominated (dimension,guarantee) pairs (0,0),(1,−1),(3,−2). No credit can simultaneously be at least one and at most one half to reveal the middle.

## Computing the whole frontier

Each residual problem consists of undecided bits in the original reachability order. Choosing a pivot fixed on fixes its successors on. Fixed off forces all predecessors off. Making it optional is possible only for a singleton mutual-reachability class and fixes strict successors on and strict predecessors off. No residual edge crosses a fixed boundary in a way that can be violated. These disjoint cases cover every menu. An anchor requires each forced bit to agree and automatically lies within every free coordinate. Frozen-off pins first remove their entire predecessor closure.

At each exact dimension store the maximum guarantee, number of attaining boxes and smallest packed witness. Add fixed contributions and min(0,g) for an optional pivot. On equal maxima sum counts and take minimum witness. Independent comparability components combine by max-plus convolution on dimension, multiplying counts and uniting disjoint masks. Components are combined shortest first. The witness convention agrees with menus26. Residual masks are memoized. This transfers [network models for multiobjective optimization](https://arxiv.org/abs/1802.08637) and [supported versus unsupported points](https://data.math.au.dk/publications/wp/2001/imf-wp-2001-1.pdf) to robust menu synthesis. With R residuals on n edits there are at most R(n+1) retained labels plus temporary product storage. A straightforward binary product of width n uses O(n²) arithmetic. R may be exponential. Products and reachability work are recorded separately. The steps counter measures residual scans, excluding closure preprocessing.

The best guarantee cannot increase with dimension because fixing one optional bit retains a subset. Keep the rightmost point of each equal guarantee. A nondominated point is supported iff on the upper concave hull, including collinear points. Its nonnegative supporting slope magnitude is a credit. All relevant breakpoints are rational. A floor query chooses the rightmost dimension at or above the required guarantee.

## Real results

| System | Maximum switches | Nondominated | Unsupported dimensions | Residuals | Products |
|---|---:|---:|---|---:|---:|
|Broad files|59|59|41,42|92|2,176|
|Broad hunks|1,133|800|1,113 and 1,114|1,350|656,584|
|Relative lexical and eligible parser|45|44|44|149|1,842|
|Relative with seven paths frozen|36|35|none|45|857|

The respective broad hunk guarantees for dimensions 1,112 through 1,115 are 30,422, 30,235, 30,051, 29,879. Each has a unique attaining menu. Relative dimensions 43,44,45 give 10,054, 8,583, 7,719. An exact floor selects 44 even though its point lies below the chord between 43 and 45. The result concerns switch count. Independent byte distinctness must be checked for each new witness. The earlier menus26 proof covers its own selected boxes.

Broad Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. Additional starts 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 to that base and base to 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. Relative Git 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 to 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99. Same models as menus26. All 3,201 stored output witnesses passed direct interval checks against 2,783,142 source clauses in total. Seven point anchors used 40,675 residual visits. All 56 prior primary scalarized solutions, including tie-broken masks, matched. Seed 234, 93 tiny systems, 171,804 box checks including anchor and fixed-bit controls, exact counts and all supporting slope tests. No timing or Rust claim.

Unchanged private Delta 7566b4219f4c7cba33d2f057d39e0fb6cc0dc4bf0d5324f360d5df98e4e6a7e3, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Python 3.13.12. Evidence manifest 09aa0a0943df020273b542bf3fc593bb57cab5bd0a12fe82d82b36c64603ec78. From the assigned Slot run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/frontier27/replay.sh" with adjacent frozen studies and optional verified search14 cache argument. No new configured build. Unknown inference costs.

Next make score floors usable directly from the source engine, test whether frontier compression survives independent new source pairs, and quantify how much pairwise work is genuinely necessary when so few points are unsupported.
