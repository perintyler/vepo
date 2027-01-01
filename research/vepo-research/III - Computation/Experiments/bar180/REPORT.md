# A merge curve for extra returned files

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same one-visit graph as root179. For one mask write L for the number of live edges and c for the number of connected components on their incident vertices. Allow at most L+c+s returned files. Compare against the cheapest order on that particular mask obeying the one-visit evidence rule. Every such optimum can be embedded in an all-input admissible controller. Process the target forest one original component at a time. Start all designated seeds for that component before extending trees, and exhaust the frontier before starting the next component. On divergence stop the planned seeding and always exhaust the frontier before taking a seed. Every seed taken after exhausting the frontier belongs to a new actual component. There were at most s other successful seeds on the matching prefix, including the possible first divergent live answer at a planned extra seed. A changed dead-to-live answer on a nonproductive row touching no seen endpoint must also be treated as a new seed. To avoid that risk, postpone intended dead rows with no reached endpoint until the end, and there also exhaust the frontier before each such row. This handles arbitrary target masks.

## All budgets with one sort

Put a mark D_v equal to the maximum d_e on live edges incident to v. Visit ordinary live edges in descending m_e using union-find. On merging two parts keep the larger of their maximum marks, and record the smaller maximum minus m_e if positive. Let R be these positive numbers sorted decreasingly. Write F for the accepted ordinary maximum spanning forest. Define

    B = sum_edges m + sum_vertices w − sum_F m − sum_components max D.

The pointwise minimum live cost is B minus the sum of the first s entries of R, stopping at its end. This is a marked version of the elder rule in [topological persistence](https://www.cs.jhu.edu/~misha/ReadingSeminar/Papers/Edelsbrunner02.pdf). The proof below is by graph rank. Marks can lie below incident edge heights, so negative differences are discarded. The question here is the operational meaning of positive differences for optional diagnostic records.

For a file surcharge t≥0 give both endpoints root links of weight d_e. The proof of root179 still applies since both are bounded by the ordinary weight. Equivalently give v one link of weight D_v. The maximum augmented tree weight equals the integral over nonnegative height of the rank of edges at least that high, by descending Kruskal. Start with the star contributing sum D_v. At a height where an ordinary edge of F joins two ordinary components, it adds one rank unless both components already have root links above that height. Hence its integrated contribution is the positive part of m_e+t minus the lesser component mark. Summing and telescoping the discarded marks gives the optimal charged live cost

    B + t(L+c) − sum over r in R of max(0,r−t).

This gives a lower bound for every cap by choosing the appropriate t. To see attainment even inside ties at t>0, the two extreme counts of ordinary edges in optimal trees equal the one-sided counts from the formula (perturb t). All intermediate counts occur, since optimal spanning trees are connected by single equal-weight exchanges. For example insert a desired edge and exchange an equal edge on its cycle outside the desired tree, using its cut in the desired tree and optimality of both.

In any optimal tree at t>0 each selected root link has its realizing row inside the same ordinary component. If the other endpoint were outside, replacing the link by that row would strictly improve the tree because m_e+t>d_e. If the row is absent from that component's tree, insert it and remove the edge of its cycle incident on its cheaper endpoint. This edge is no heavier. Do this separately in each ordinary component, which has just one selected root link. The resulting tree is realized by designating each such row a packed seed. Thus tied optima realize every intermediate budget. At t=0 choose the fewest-file optimum of root179, attaining all larger caps. Empty graphs are immediate. These rank and exchange steps are Lean candidates.

## No single hidden-gate optimum for a hard cap

For s=1 take vertices 0 through 5 of price 10 and vertices 6,7,8 of prices 8,1,4. Number the rows from zero as (0,1),(2,3),(4,5),(0,6),(2,6),(0,7),(2,7),(0,8),(4,8). The first three discounts are 10,9,8 and all others zero. All three test masks have one nonempty component. Ignoring invariant dead costs, the complete optimal seed sets from exhaustive order DP are

| dead | minimum | unique seeds |
|---|---:|---|
| none |60|0 and 2|
| row 4 |55|0 and 1|
| row 2 |53|0 and 1|

Consider the first query of row 2 or row 4 on the all-live run. If row 2 is first, whether it is a seed is the same with row 4 dead, impossible for the two optima. If row 4 is first, the run with row 2 dead agrees through that query. Row 1 must already be a seed there since row 4 reveals vertex 2. This contradicts the all-live optimum. Simultaneous batches can be serialized. Randomization with almost-sure universal optimality would give a common good tape on the finite mask set. Sol independently found a related nine-edge example with a different intermediate price and adversary. No claim of smallest size.

Python 3.13.12. Run python3.13 -B on bar.py all then seed.py all. Two serial passes. All 91136 cap comparisons against order DP agreed across all masks of the witness and 192 seeded six-edge graphs. The two preselected seed policies were checked for safety across all 512 masks. seed.py enumerates exact best values by seed set on the three critical masks. No native execution. Next quantify minimax regret under a shared cap across many groups.
Evidence manifest SHA-256 408a01c2f3d773464633a688fbe630ba95e16baff01ea6c9dedf603565013ff5.
