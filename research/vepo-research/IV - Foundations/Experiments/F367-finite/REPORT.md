# Every informative probe ties, but parallel probes can waste work

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ea118f61fa8b9617f9f73923a6b3755132cdb2837377e23b1658850857db70b6. Remove F366's Q<m restriction. Unresolved coordinates have independent uniform alphabets of sizes c_i+1 with c_i≥1. The objective is exact recovery of all coordinates by equality probes and a final guess. At most Q probes may be spent.

**Theorem.** Any sequential strategy making an informative split whenever possible is optimal. A proposed first batch of b≤Q probes with q_i distinct tests on coordinate i, 0≤q_i≤c_i, followed by an optimal sequential suffix, loses nothing exactly when

    c_i − q_i ≥ Σ_j c_j − Q     for every i with q_i≥2.

This gives the maximum lossless first batch by summing the largest allowed allocations, capped by Q. In particular batches of two always suffice to preserve sequential capacity if chosen appropriately. Use distinct coordinates when two remain, otherwise use the only remaining coordinate up to its capacity.

## Proof

The prediction favoring the largest alphabet was too weak. Sol finite367 observed that all informative probes tie. Induct on budget. With one query all nontrivial splits give two guesses. With more, any two first probes on distinct coordinates can be made in either order. Each remains informative in both branches of the other and is an optimal second probe by induction. Both orders therefore have identical optimal continuation values. Within one coordinate every remaining symbol is symmetric. A useless probe cannot help.

Serialize a proposed batch, skipping probes made redundant by an earlier positive in the same coordinate. This produces exactly its transcript partition. Spend the common suffix budget Q−b. Any spared tests could increase success strictly precisely on a branch with both at least one skipped probe and residual capacity greater than Q−b. Indeed each split increases the leaf count, and all-negative answers can keep a pool unresolved until its capacity has been spent. On a branch with wasted work at i, that coordinate is resolved. Others have capacities at most c_j−q_j. This upper bound is attained simultaneously by hitting i first there and missing everywhere else. Thus no strict gain is possible exactly under the displayed condition.

## Counting by depth

Resolve coordinates in sequence. For each coordinate form a polynomial x+...+x^(c_i−1)+2x^c_i, interpreting the sum before the last term as empty at c_i=1. Its coefficients count terminal leaves by depth. The product counts full-resolution leaves with coefficients a_h. The optimal number solved is

    Σ_h a_h 2^(−max(0,h−Q)).

Truncating each complete binary subtree at depth Q to one leaf proves the formula by [Kraft's tree identity](https://ocw.mit.edu/courses/18-200-principles-of-discrete-applied-mathematics-spring-2024/1xvlkiEsNPaELdIe8sfQR3CCSt0kfi455_transcript.pdf). Divide by the product alphabet size for uniform success. The new part here is the interaction with finite residual capacity and batch size. No assertion for correlated or skewed priors.

## Validation

Python3.13.12 -B offline.py reproduces first.txt. All sorted capacity vectors of lengths one through four with entries one through four, all positive budgets through total capacity. 560 settings and 46599 candidate first batches including 14389 preserving success. Bellman enumeration, depth formula and loss test agreed. 822878 units including replay. Inference unknown. Next break uniform symmetry and price rare alternatives explicitly.
