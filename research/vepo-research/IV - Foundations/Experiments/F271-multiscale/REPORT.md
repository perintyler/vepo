# A hierarchy of lower bounds for bounded diagnostic span

Use F269 at fixed odd span w≥5, m=w−1. Let R=r+1 batches be available, r≥1. For randomized success ≥2/3 on each fixed instance with deterministic valid tie policy, the worst-case total budget must satisfy

    Q ≥ c_w C_w^(−r) N^α_r,
    α_r = 1 / (1−(1−1/m)^r).

Here c_w>0 and C_w≥1 do not depend on r. At w=5 three batches therefore need Ω(N^(16/7)), compared with F270's O(N^(5/2)). For Q=O(N log^k N) with k fixed, necessarily

    r ≥ (1−o(1)) log log N / log(m/(m−1)).

Indeed if r is a fixed fraction below this threshold then (α_r−1)log N grows at least as a positive power of log N, dominating the logarithm of every polylogarithmic factor and the O_w(r) loss. F270 suffices with logarithmically many batches. The two estimates do not meet.

## Building independent local instances

Use the m chains and return words from F269. Every return begins at the same window and restores it. Choose U,V with UV different from VU, U long enough to cover each chain at both ends over w positions. The m words W_i have independent count vectors. All these constants depend only on w. In any concatenation each chain has alternating labels and successive occurrences an odd distance ≤w apart. A block's labels are the corresponding consecutive chain intervals. They do not depend on its internal choices if its counts are fixed.

Define an r-level block at integer scale L. Its length and vector of chain counts are deterministic; its emitted sequence is random. A leaf is UV or VU by an independent fair bit. For a regular node choose a uniform vector a in {0,…,L}^m and emit

    U^L   ∏ W_i^(a_i)   [children]   ∏ W_i^(L−a_i)   U^L

in index order. For r=1 put a single leaf in the middle. For r>1 use

    d=floor(L^((m−1)/(m+α_{r−1}−1))),   K=floor(L/(2d)),

and K independent (r−1)-level children of scale d. For scales below a sufficiently large constant depending only on m use a single leaf with fixed U padding on both ends instead. Above that constant d≤L/4 and K≥L/(4d), uniformly since the exponent is at most 1−1/m. Length is at most B_w L for a single B_w independent of r, by induction using Kd≤L/2. Every non-leaf child has common first and last w positions. The terminal padded substitute has them too.

## A fixed local response rule

Within a node reject violations of the common chain order first. Fix the node's a. Treat the known left and right portions as two fixed pieces, and each child as an intervening piece. Across a boundary the final w labels of one piece and first w of the next are known and ordered by adjacent edges. They meet every chain. By chain paths, every vertex of the earlier piece precedes all vertices of the next in this shared graph. For fixed exterior pieces we can also include all internal adjacent edges. For the lone unpadded bit leaf at r=1, include it as a separate piece with its own two common padding returns, taken by adding U on either side of UV or VU. Equivalently use this padded leaf throughout, increasing B_w by a constant.

Return a violated shared edge if one exists, resolving ties by fixed label order. Otherwise the set consists of whole pieces followed by at most one partially selected piece. For a partial child use the answer of its own local rule on that subset. Pass when no violation remains. This procedure specifies a static function for every fixed instance. It is valid because a set with no shared violation is a prefix exactly when the only partial piece is a prefix. At a bit leaf use any deterministic valid answer. A query can require information from at most one child. Granting an algorithm the breakpoints after the first batch only strengthens it.

Before seeing a, a fixed query has probability O_w((d/L)^m) of requiring any **specified** child, with d=1 for a single bit. For this to happen its vector of chain counts must be within B_w d per coordinate of the child's start. The start is a fixed vector plus the nonsingular return-count matrix applied to a. There are O_w(d^m) possible integer vectors in that box, each with at most one preimage. This estimate also holds for arbitrary query subsets, since nonideals are handled immediately.

## Eliminating the first local round

This argument adapts [round elimination](https://www.math.ias.edu/~avi/PUBLICATIONS/MYPAPERS/MILTERSEN/JOURNAL/final.pdf) to actual prefix checks. Sol direct271 supplied the random-child reduction and its budget coupling. The local claim is that the probability of recovering the block is at most

    1/2 + C_w^r E[probes] / L^α_r

with r batches even when all chain labels and their local ranks are known. For a one-level block only a query touching the bit can distinguish the variants. The union bound gives exponent m. For the bounded small-scale substitute a query-free run guesses with probability at most half, so enlarging C_w suffices.

Embed an independent child at a uniformly chosen index. Simulate the parent algorithm, sampling the offset, coins and all other children independently. Abort on an initial touch of that index. This event depends only on the first query list and parent offset, and its probability is at most C'_w E[Q₁](d/L)^m. Otherwise all initial responses can be simulated without access to the embedded order. For each later batch send only queries requiring the embedded child, and simulate the rest. On parent success the output substring recovers the child. The expected number of later queries sent to the child is at most E[Q_later]/K, by summing over choices of index on a common parent execution. Aborting only decreases this charge. No conditioning of the child's law on unknown negative answers is needed.

Apply induction to this solver. The two coefficients of expected work are at most C'_w(d/L)^m and C_w^(r−1)/(K d^α_{r−1}). They are both bounded by C_w^r/L^α_r on enlarging C_w once, since

    α_r=mα_{r−1}/(m+α_{r−1}−1).

Rounding costs only constants uniformly over α in [1,m]. Solving this recurrence gives the stated exponents.

## Hiding the chain names

Prepend the F269 initial window, take root L of order N/(2B_w), and fill leftover space with fixed U returns and fewer than |U| extra final labels. This preserves parity and linear common exterior regions. Uniformly relabel within each public parity group. As in F269, nonideals admit common chain violations. Small ideals and co-small ideals admit common replies using the common exterior orders. Give those replies priority ahead of all node-dependent answers. Central chain ideals number N^O_w(1), each with exponentially small relabeling probability for a prescribed query, by the balance between parities along each chain. The first polynomial-size batch therefore receives no root-dependent information except with exponentially small probability. If the budget exceeds N^(m+1) the claimed lower already holds.

For precision, one can abort the simulation on any first-batch central ideal and simulate all other initial answers from the relabeling alone. In later batches the fixed exterior and the root are consecutive pieces with the same boundary rule as above. The extra priority for small and co-small sets is computable without the root. This leaves an r-round solver on the known root with at least the original success minus the abort probability. Applying the local bound proves the result for all sufficiently large even N.

## Controls

Run python3.13 -B control.py here, seed 271. It loads only the definitions from F269-hidden/sharp.py at the recorded digest. Four seeded tree sizes checked odd spans, fixed parity, boundary coverage and identical padding, up to 13024 emitted positions at m=6. The inverse count matrices had maximum absolute row sums 11/4 and 23/6, with exact recovery on 625 and 15625 offset vectors. The finite checks use small prescribed child scales, separate from asymptotic scale rounding. The first script recurse.py stopped after validation because it asserted equality with a conservative reservation. Parent padding is visited at fewer levels. Both copies together cost 200920 structural checks under 331672 reserved. Inference unknown. Saved ac8746131a26c02041c151141d32c2e860443c0d5569ce7a5db33cce5e788293, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 7be9bcab9781f2436178a0c55fdf2d09947ac821ba7b26b5806c4d615cb979dc.

Next seek a matching upper using a multiscale description of the remaining feasible prefix sets. Can one replace the full record count in the F270 net by a smaller count of distinguishable large regions?
