# Shared failure domains reduce to a graph search game

Keep F209's discrepancy verification task. Witnesses attest upper bounds of one on named lines, each line being a row or column. Some witnesses may fail jointly, with an arbitrary known downward-closed family of possible fault sets. Every honest attestation is correct. A witness may cover many lines. No independence or probabilistic assumptions are needed.

Let F consist of cells whose row and column witnesses could all fail together. It suffices that this be possible separately for each cell. Write G for the bipartite graph of all other cells.

## Exact reduction

On every valid input all F cells must be observed. An unseen zero there can be flipped to one under some allowed failure set, and flipping any unseen one to zero never violates an upper bound. Every positive anywhere must be observed. Conversely once F is observed and n positives in permutation position are confirmed, no further positive is possible. At every other cell at least one incident line has an honest witness, and its cap is already attained. Consequently only F matters, even if the actual admissible sets of invalid inputs differ.

For a bipartite graph H admitting a perfect matching let t(H) be the minimum worst number of negative answers needed to identify the matching by adaptive edge queries with hits free. The exact work for the original verification problem is

    |F| + max_M ( n − |M| + t(G minus endpoints of M) ).

Here M ranges over possible intersections of a perfect matching with F. For necessity give M for free while charging |F| anyway on valid runs. The remaining positives and identification misses are unavoidable, since every residual matching is possible. This also covers strategies that interleave tests outside F with those inside. To attain the bound read F first, reject if no completion exists and otherwise use an optimal search in the residual graph and read every unobserved inferred positive. Reject on any inconsistent history. The work bound extends to invalid inputs since just before the first impossible observation some valid completion was still possible.

Every mask is realizable with one separate witness per line and the downward closure of the paired failures for edges in F, with the empty failure always possible. There is a uniform cardinality realization too. Put one shared witness on the incident lines of each cell in F, pad each line to D witnesses with private ones, and allow 2D−1 failures for D≥max(1, maximum degree of F). The union sizes across a cell are 2D−1 on F and 2D elsewhere.

## Equal counts, different costs

When G is 2-regular, with c cycle components, the exact answer is n²−n+c. Indeed M empty is possible, and each independent cycle needs one possible negative answer to distinguish its two choices. Deleting vertices breaks cycles and leaves paths with forced perfect matchings, whenever feasible. This gives the upper bound too.

At n=4 the two masks given by row neighbor sets 01,01,23,23 and 01,02,13,23 in zero-based column numbering both have two cells per row and column. Their costs are 14 and 13. With two attestations per line, one shared witness per mask cell, three possible failures, even the total number of agents and their workloads agree. Among all such 2-regular support layouts use a single long cycle to minimize work. The gap over many disjoint four-cycles is linear.

## Static exclusion fails even after arbitrary conditioning

The [anti-forcing number](https://arxiv.org/abs/1406.3796) of a graph is the smallest number of edges whose deletion leaves a unique perfect matching. This is precisely |E| minus the maximum edge count in a uniquely matchable spanning subgraph. Answering zero when feasible proves it is at most t, generalizing the [complete matching adversary](https://arxiv.org/abs/2507.03151). Equality can fail badly. Sol residual_work's seven-index example, in review.md, chains two binary choices behind one common edge. With k successive diamonds, the common closing edge alone kills every alternative to the diagonal when deleted. If that edge is present, the k independent choices each require at least one possible miss. All queries concern at most one choice on this branch. Even minimum anti-forcing one permits linearly many misses.

Could one fix the bound by taking the greatest anti-forcing number across all restrictions by observed hits and misses? No. Take five rows with respective allowed columns

    0124, 013, 1234, 034, 234.

The twenty perfect matchings have t=4, but the largest minimum anti-forcing number over every restriction is three. With F the complement, the exact total work is 17 and the strongest such conditional estimate gives 16 even after maximizing over M. This obstruction is smallest in side length by exhaustive search. No novelty priority claim.

## Reproducible decision procedure

For each nonempty remaining family S try all questions splitting it into Y and Z for hits and misses. A singleton has value zero. Otherwise take the minimum of max(t(Y),1+t(Z)). To get the anti-forcing number take the minimum of 1+af(Z) instead. Every shortest deletion sequence avoids questions that do not split. For the stronger estimate take the maximum of the present anti-forcing number and both child estimates over every split. Each restriction is again all perfect matchings avoiding the negative cells and containing the positives, so the computed anti-forcing number is also that of the residual problem after forced endpoints are removed. These recursions give exact integer certificates by induction in the surviving family size.

Run Python 3.13 -B on check.py for every support through side four and upper triangles with a closing edge through side six. Run sample.py with embedded seed 211 for the first larger counterexamples. Run full.py for exhaustive masks at three and four and direct confirmation on the displayed witness and others. Each graph is encoded using bit n*i+j, low column first. The output includes both child values for each split at the witness. Run exact.py to compare against unrestricted decision trees on all valid and credible invalid inputs of every mask through side three for the paired failure construction. All matched. Counts 81685+7972+103909+126885 guarded states, masks and samples. Inference unknown.

Saved 83130c1b2ce38f1e545caccbaa0408715c72f8a213b2b232a7a4b7a8735146b8, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest bd7d611db1045a59e4c2efedb8f82ac5a5a9b8a8797be86b6844cb14270b3195.

Next investigate how the geometry of larger regular supports separates designs with the same credible coverage. Can one predict useful independent verification before allocating witnesses?
