# The exact two-batch exponent on three known chains

Three named chains of equal length are interleaved. Every w consecutive labels include all three chains. Query a vector of prefix counts. A failure may return any earlier omitted and later included label at distance ≤w. **No parity promise** is required or imposed in this example. For fixed w≥100 and total length N the two-batch query complexity is Θ_w(N^(13/7)), even allowing randomized recovery with success ≥2/3 on each fixed instance. F272 supplies the deterministic upper bound. The oracle differs from [parallel comparison merging](https://epubs.siam.org/doi/abs/10.1137/0221004), where comparisons themselves can be selected.

## A word with two sources of uncertainty

Let s be a large integer, a=s², b=s⁴. Give each chain 48s⁷ labels. First choose a prefix offset independently in [4s⁷,5s⁷] on each chain. Emit these prefixes in a dense fixed interleaving. Then emit s³ consecutive blocks each consuming 16b,16b,32b of chains A,B,C. Complete all chains with a dense fixed ending. At either exterior use as many rounds as the shortest required count, visiting every chain in each round and distributing each chain's total as evenly as possible. The count ratios are bounded by four. Arbitrary sufficiently large equal chain lengths are handled by rounding s down and adding the remainder to the ending.

Inside each block the A,B projection is 4a consecutive cells. In a cell with parameter u between 0 and a emit

    (AAB)^u (ABB)^(a−u) (AB)^a (AAB)^(a−u) (ABB)^u.

This uses 4a labels of each chain. Insert C after every projected label. With parameter v between 0 and b insert another C after each of the first v projected labels and omit the insertion after the last label in each of the final v disjoint pairs of projected labels. This preserves the counts.

The baseline has u=v=0 everywhere. Choose independently and uniformly one block, one cell in its middle 2a cells, u for that cell, v for that block and a position t among the a displayed AB pairs in the chosen cell. Only the chosen parameters vary from the baseline. The chosen A is followed immediately by a C because the ends with exceptional insertions are far away. A fair bit exchanges this A and C or leaves them alone. The A,B projection is unchanged by the exchange.

All chains are dense. Each A,B triple has both types, the central pairs do too, and every projected label expands to at most three positions. The omission pattern never skips two consecutive C insertions. Each exterior round has length at most 12 for large s, and a single swap changes distances by at most one. These bounds also cover junctions and give much more than the required one visit per 100 positions.

## A static priority for failures

The issue is to hide the chosen block and cell before the first batch, even if probes span boundaries. Sol macro273 supplied the boundary rule. Across each block boundary, if a chain has an earlier omission and another a later inclusion, the last left label of the first and first right label of the second witness it, within the distance bound by density. Their identities use fixed totals only. Pick any such violation in a fixed public order. Otherwise all uncertainty is confined to a single partially selected block or fixed exterior. Complete cuts between blocks pass.

Inside a block apply the same priority to boundaries of A,B cells, ignoring C for this test. Both labels are within a bounded distance in the physical word because each projected step expands at most threefold, with at most a one-position change from the swap. Next use an adjacent violation within the A,B projection of the sole partial cell, if one exists. These rules are independent of the C insertions. If the A,B projection passes, use a fixed choice of any valid violation in a baseline block. In the chosen block prefer any violation common to the two bit variants, with a fixed order for ties. Use an individual valid answer only if no common one works.

Thus the oracle agrees with the baseline unless the query is inside the chosen block and either

* its A,B counts form an exact prefix of the baseline projection, giving O(b²) possible triples after allowing any C count, or
* both A,B counts are in the selected cell's count square, giving O(a²b) triples.

These are sufficient exceptional sets, even when the actual projected response can be shared. The static policy uses only the instance and the proposed vector.

## Two different costs of a hit

Before the first batch, conditional on any chosen block and cell, each fixed vector hits the exceptional sets with probability at most O((b²+a²b)/s²¹)=O(s^(−13)) over the random exterior offsets. Every exceptional local triple specifies at most one offset vector. Couple to the baseline, charging a union bound for a first hit.

Compute the second batch from the baseline transcript, with the same algorithm coins. Given the exterior offsets, this list is independent of the hidden block, cell, parameters, t and bit. A vector can distinguish the bits only if it is a prefix at the intermediate rank of the exchanged pair in one variant. Indeed the common comparisons include all ordinary adjacent edges except those touching the pair, and the two alternatives at either boundary via distances one and two. They enforce the whole order except the relative order of these two labels. Every other cut can get identical replies.

For each possible orientation, a distinguishing vector determines the block and cell by the A,B counts. Within the cell the pre-swap count vector on A,B immediately before the chosen A is (a+u+t,2a−u+t) for zero-based t. Subtract one A if appropriate. This determines u and t. The cumulative C count at that point is the number of projected labels so far in the block plus v, determining v after the possible one C adjustment. Thus the query can address only O(1) choices among Θ(s³·a·a·a·b)=Θ(s¹³). No conditioning on a real first-batch miss is used.

The success bound is 1/2+O(Q/s¹³) by the two union bounds. Since N=Θ(s⁷), this proves the exponent. In particular a general guarantee shrinking the remaining union to O(N(N³/q)^(2/3)) after q queries, even up to polylogarithmic factors, would contradict this result by testing the remaining pool at q of order N^(9/5). The F272 rate has the correct balance.

## Controls

Run python3.13 -B quick.py, seed 273. It checks 3568 pairs of words across a=1…4, the count totals, internal chain gaps, unchanged adjacent constraints and the multiplicity of distinguishing queries (one at these sizes). At a=4 it tested 2720 pairs giving 5440 distinct separating cuts. It also samples the projected reply rule. These are local tests. No exhaustive global tie-policy claim. The initial paired.py ran all local cuts at a=1 and through the smaller sampled cases, then was interrupted during a=4 after finding repeated list construction inside a generator. Its partial output is preserved. The revised script computes the exchanged pair once. Combined reservations 330232+42816=373048 within 410000. Inference unknown. Saved ac8746131a26c02041c151141d32c2e860443c0d5569ce7a5db33cce5e788293, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 38058dfdcb51e84fdb7ff1224dcb2d0bbe63368ebb6f4be273c950d4ba62dde4.

Next ask whether successively hiding the last chain behind all earlier ones gives the correct general exponent, or whether a branching arrangement of hidden projections is harder.
