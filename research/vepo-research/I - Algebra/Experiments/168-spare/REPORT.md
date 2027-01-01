# One extra region exposes every future price distinction

Keep the price-only observer and public local transfers of DISCLOSE.md. Let n≥2 names be visible and q=floor((D−4)/3). Authors can add independent transfers on existing names. Compare this with allowing an arbitrary number of new names. As in the [valued structure framework](https://www.cs.ox.ac.uk/Stanislav.Zivny/publications/crz18focs-preprint.pdf), the observation is an optimum. Here we fix the edge cost, preserve vertex identities and restrict admissible additions.

**One-spare theorem.** If any extension distinguishes two bundles, an extension using at most one additional region suffices. A polynomial algorithm finds an explicit witness using O(n) directed links with multiplicity at most 2B+1 each for bundles of mass at most B. One additional region is sometimes necessary. In particular, bundles with different total work obligations can remain indistinguishable under *every* fixed-name addition.

## Fixed-name equivalence

Use k=min(q,n−1). A full ordered partition uses every level 0 through k. Such partitions suffice to minimize work. Splitting a tied level into two consecutive levels introduces possible strict descents while preserving old strict comparisons. The extra penalty for going from the first level to the last can only disappear. Equivalently compress unused levels and refine until all available levels are occupied.

Each full partition can be forced. Choose one representative per level and require a strictly descending path through them. For every remaining vertex prescribe strict inequalities to the representative above and below it, using only the available neighbor at an extreme. As in DISCLOSE.md, weight each added edge by 2B+1. The minimum possible cost of the added links forces every strict inequality. This pins the assignment on the effective levels. Consequently two bundles are indistinguishable precisely when their signed price difference vanishes at every full partition.

Let X be the signed difference matrix, m its total, and b its incoming minus outgoing sums. Write S_uv=X_uv+X_vu off the diagonal.

* **k=1.** Complementary singleton cuts give m and b, so both must vanish. This includes n=2 at every deadline.
* **k=2 with n≥4.** Vary vertex i through all three levels. Hold j as the only other vertex at level 1 with both extremes occupied by others. Raising i from 0 to 1 changes price by S_ij minus i's nonloop outgoing total. Raising it again changes price by i's nonloop incoming total minus S_ij. Thus both totals equal every S_ij. Summing over neighbors gives (n−1) times this common number equal to twice it, forcing zero. Then m=0. These are exactly the unrestricted conditions for q=2.
* **3≤k<n−1.** Vary i from 1 to 2 with j the only other name at 1 and l the only other name at 2. Both extremes and all other levels remain occupied. The difference is X_li−X_ij. For each i these equalities force all its incident off-diagonals equal. It suffices to fix a neighbor a and use (j,l) equal to (a,u) and (u,a) for every other neighbor u, plus one pair avoiding a. Thus all off-diagonal entries equal a common c. Vary i from 0 to 1 in the same arrangement with one name per other level and extras at zero. The change is c minus at least 2c in the sense of coefficients, forcing c=0. Then m=0.
* **k=n−1, n≥4.** Only permutations are needed. Swapping adjacent interior vertices exposes X_ij−X_ji. Once symmetric, the price is constant apart from the entry from first to last. Hence every off-diagonal must equal c, and the remaining equation is 2m = (n(n−1)/2−1)c. These conditions are also sufficient.
* **n=3, k=2.** Permutations and their reversals force b=0. For each middle vertex j one needs 4m equal to the sum of incident S_ij, since twice the price is 4m plus the imbalance term minus the parity cut. This permits both a uniform symmetric shift and a circulation around the triangle.

This gives closed() and a family of O(n²) exposed tests sufficient to find any fixed-name distinction. Only the last two regimes and the two-name reduction at q≥2 can hide distinctions visible with fresh names.

## Why a single extra name suffices

Pad both bundles with one zero row and column. When fixed-name equivalence is already unrestricted there is nothing to prove. In a padded permutation case of size at least four, a uniform difference must vanish because it includes arcs incident to the fresh vertex. Thus all off-diagonal differences and m vanish. For padded size three the zero row and column force both old incident sums and m to vanish, and b=0 then forces the two old directed entries to vanish separately. In all cases agreement with one extra name implies the unrestricted summary agreement of DISCLOSE.md.

## Verification

Run python3.13 -B -m unittest test_spare. Exact integer elimination checked ranks for 56 size and deadline pairs through eight original names, both with and without padding. All 2,112 binary two- and three-region cases matched full partition tables, and all 154 forced assignments were minimizing. An import error in the draft and another in the historical panel were corrected before the recorded runs.

For a four-name illustration at deadline thirteen, compare two copies per directed off-diagonal against 19 loops at one name. The difference has c=2 and m=5. Both cost 54 including the ambient local tokens. With the separating fifth-name addition the two compiled optima were 258 and 254. Adding the same 1,324 historical links derived from successive edits of each path over 249 first-parent commits at d6036f206787580a4b0f6d8548b43e1579589ecf, grouped by commit index modulo four, retained equal adjusted prices of 2,155. With appropriately weighted fifth-name links the adjusted prices became 13,183 and 13,179. These are synthetic price contexts over measured histories. Equal price never licenses substitution of one tree function for another.

Sat Dec 19 21:29:38 UTC 2026 parent 177a2f65db0bbe502ec1e6c16cdc4b388931f731b57b3c1d28b6d87fd03fda2a new 521794c17740b4865b743dd889822a4b46ac2d157f8b3fe70c4f3dc3ea504107 op 3392. Clean CLI MCP 2bb27f6. Verified 427 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 444 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol spare_review confirmed fixed-name conditions, including two-name correction. Next guarded prefix and suffix divisibility.

Evidence manifest SHA-256 0b7ef650625a452612e076639f486ff602ccf32e2fb401a3f0d16d2e0f652451.
