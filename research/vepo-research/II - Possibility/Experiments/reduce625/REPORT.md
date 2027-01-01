# Signed optimization closes after preserving one optimum through elimination

Private c2e151b5876710cc7d18f4237f0163c6d8a8b0846a638a73f451137766924131. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From the assigned Slot on this revision, set E here and run bash "$E/replay.sh". Uses local Vepo projection and verified grammar archives. Verified replay. Isolated parser intermediates for each Cargo reader. Uses original physical prices, 617 reward labels and ground620 grounded hard laws. No mixed execution.

## Result

Exact optimum −6985220.511841732 in mean units for the signed Random(614) rewards, 329 caller labels selected, mean byte loss 1184779.488158268. Exact rational score and recovered mask are in arc.log. Reconstructed 128 files, 2882803 bytes, fingerprint 055146ad935afc639c5582fe9e5a838c04e09efb407f74bfb8c9e7fc9b0a5135. The selected full files pass the three inert readers and all 1993 active grounded file requirements via backwards reachability. No compilation claim. Relative to mixed616, the stronger contract costs about 775923 net mean units. Comparisons are adaptive on the same two revisions. No timings.

## Method

Like [MaxSAT preprocessing](https://www.cs.helsinki.fi/u/jezberg/papers/CP2016_Berg_Jarvisalo.pdf), preserve the optimal value and one reconstructible witness. Unit propagation tests the impossible quadrants of each binary conjunction. When ¬a and ¬b are jointly impossible, ab = a+b−1 on the feasible set. Normalize all signed literals and combine coefficients as a multilinear quadratic score. The minimum gain of raising x over all choices of other bits is its linear coefficient plus the sum of negative incident coefficients. For lowering x use its negated linear coefficient minus the sum of positive incident coefficients. These bounds ignore hard constraints and hence suffice.

If turning literal s on is nondecreasing, every hard clause containing s tolerates that change. If none contains ¬s, simply set s. If the only such clause is (¬s ∨ t), replace s by t. Whenever t is false the old clause requires s false, and otherwise turning s on is safe. Thus every feasible solution maps to one of no worse score. Conversely substitution and reverse reconstruction preserve feasibility and objective exactly. Batched candidates never share a clause or score term, and each variable has only one orientation in a batch. Repeat after substitution, including unit clauses. This is a fixed-objective elimination and can discard tied optima. In fact the equal median price now has a 264-caller solution vs 268 previously.

## Tests

Signed reductions in eight passes include 2 unit fixings, 478 pure choices and 343 equalities. 1701 switches become 878. The measured min-fill width drops from 71 to 47. With 24 additional suffix positions (72 total), 14-variable packs and closure from queue623, signed reaches optimum in 14267 expansions, 80801 conditional entries, 85721 nodes constructed cumulatively and 227524 charged queued cells. This excludes preprocessing, including 5873456 charged propagation lanes over both simplifications. Earlier stopping at 104 or 128 hits the push cap. With an extra 16 positions and 64 total, plain search succeeds in 74564 expansions and propagated search in 10368. Four configurations agree exactly. Disabling the extra linearization at 72 still succeeds, disabling substitutions with either linearization choice exhausts live nodes. Plain search at 72 hits the queue limit. No general superiority claim.

Sol controls reject simultaneous opposite orientations and a singleton gain test that ignores a negative interaction. Exhaustion of 323 small theories in four modes gives 768 correct optima and 524 confirmed infeasible outcomes. Next compare a separate native solver and verify by conditioning on a physical coordinate before presolving.

Evidence d654d994b400d1e1fe9b5c4fd3666f8c1009c5d988159f92e7812117d5e4486c.
