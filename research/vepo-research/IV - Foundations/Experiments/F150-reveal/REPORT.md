# The fraction of mutually exclusive last queries one adaptive order can cover

On n bits a request (P,j) means that on every input extending partial assignment P, all coordinates in P must be revealed before j. The reveal strategy chooses the next bit from observed answers only, without repetition, until all bits are known. For last queries P fixes everything except j. Mutually exclusive requests of this kind form a matching of cube edges. Covering an edge means leaving its direction until last on either endpoint, which implies the same on both.

**Theorem.** Over nonempty matchings, the minimum fraction of edges that a best strategy covers is (1+o(1)) log₂(n)/n. The same result holds with arbitrary nonnegative edge weights of positive total. Equivalently the largest minimum fractional number of strategies to cover every edge is asymptotic to n/log₂(n). Every complete input has at most one active request. This is an obstruction to covering selected query vertices by reveal orders. It does not count the costs of obtaining the guard values and does not by itself imply a statistical loss.

## Constructive lower bound

Reserve a uniformly random k-subset K, revealing everything else first. Each resulting face retains edges internal to it. If they all have the same direction, leave that direction until last. Otherwise use any order.

Fix a target edge along i. With probability k/n it survives. Condition on that. A competing edge of different direction j in its face has one endpoint with j-bit matching the target. Count these endpoints by the d differences from target values outside i. There are at most 2 binom(n−1,d) choices and, since this is a matching, each determines at most one competing edge. The d positions and j are distinct and must all be in K. The expected number of competitors is at most

    2 Σ_{d=0}^{k−1} binom(k−1,d) (k−1−d)/(n−1−d)
    ≤ 2^k (k−1)/(n−1)          for k<n.

Thus every edge has coverage probability at least (k/n)(1−2^k(k−1)/(n−1)). Take k=floor(log₂ n−3 log₂ log₂ n). This also constructs the fractional cover by scaling the distribution by the inverse probability guarantee.

## Obstruction via random requests

Sol last_matching supplied an O(log n/n) construction by sampling edges and bounding all truncated strategies. The following tuning gives the leading constant. Put N=2^n, L=log₂ n. Sample each edge independently with probability 1/(nL), retaining only isolated sampled edges. The mean sample size is N/(2L) and its relative deviation tends to zero in probability. The expected fraction lost relative to that mean is ≤2/L by a union bound over neighboring edges. Markov therefore gives (1−o(1))N/(2L) retained edges with high probability.

Take k=ceil(L+5 log₂ L). Truncating any strategy with k bits left gives fewer than N/2^k binary decision nodes, so at most n^(N/2^k) different prefixes. Each prefix partitions the cube into k-faces of total internal edge count kN/2. A covered edge must be internal to one of these. For each prefix the sampled internal edge count has mean m=kN/(2nL). The probability that some prefix has more than (1+1/L)m samples is at most

    exp(N ln(n)/2^k − m/(3L²)) = o(1)

by the binomial Chernoff bound. This proves the upper bound even at equal weights, and summing edge requirements gives the lower bound on fractional cover cost.

## Explicit perfect matching with vanishing coverage

[Filmus et al., Irreducible Subcube Partitions, Theorem 2.50](https://epub.uni-bayreuth.de/id/eprint/6837/1/Irreducible%20Subcube%20Partitions.pdf#page=23) give the four-dimensional perfect matching used here. That work studies irreducibility. Here the aim is partial agreement with a decision tree's final split. The printed four-bit fixture is from that source. It has two edges in each direction. On 4^d bits divide into four equal blocks and apply this matching to the four block parities. Recurse inside the selected block to choose the final direction. This defines a perfect matching since flipping the selected bit preserves the inner direction and flips only the chosen macro-coordinate, preserving its choice.

Let ρ_d be optimal success probability under a uniform word. Then

    ρ_{d+1} ≤ ρ_d − ρ_d^4/4.

Condition during any strategy on all answers up to just before the first block is completed. Every block still has at least one free bit, so its parity is uniform independently. Let V_j be the best conditional probability of correctly leaving the inner direction last within block j, given its current local history. The block i about to finish cannot win. For any other j, the event that j is selected depends only on the other parities, with probability 1/4. Even fixing all other blocks on that event cannot yield inner success above V_j. The conditional chance is thus at most Σ_{j≠i} V_j/4 ≤ (Σ V_j−Π V_j)/4.

That last potential is separately affine and increasing in each coordinate. Each V_j is a supermartingale under further queries by optimality and independence of unqueried bits. At each step only one coordinate changes. Taking expectations at the bounded stopping time gives the recurrence. Hence coverage tends to zero, albeit with a weaker rate than the sparse random obstruction.

## Feasibility and replay

More generally at any partial history call j eligible if every still-compatible request for j already has all its predecessors revealed. Revealing any eligible bit preserves feasibility if a valid strategy exists, by simulating that strategy with the revealed bit supplied early. Infeasibility is equivalent to a partial assignment with nonempty unread set and no eligible unread coordinate. Such an assignment obstructs even a strategy that might use a different order, by considering its first query from the unread set. Acyclicity tested separately on every complete input misses this obstruction.

Run python3.13 -B check.py and recursive.py. Exact recursion maximizing covered edges splits on each next bit and discards edges in its direction before the last step. Over all 107 nonempty matchings on three bits, minimum coverage was 2/3. On the cited four-bit example it was 4/8. Feasibility matched the eligibility test. Selected seeded examples through dimension eight also satisfied the per-edge bound. The second script checks the matching involution on 2048 inputs at dimension sixteen and illustrates the recurrence. Charge ≤232997 structural units. Inference costs unknown. No Slot edit. Saved f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 5c542113ea590a553ba790e412d8f4878a97588573e82a4e35f45892201aa110.

Next characterize the complexity of synthesizing one strategy and of finding a small obstruction when guard lengths are bounded.
