# Branching on disputed optimum paths

Private c2e151b5876710cc7d18f4237f0163c6d8a8b0846a638a73f451137766924131. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From the assigned Slot on this revision, set E here and run bash "$E/replay.sh". Uses local Vepo projection and verified grammar archives. Verified replay. Three isolated Cargo intermediate directories used as in ground620. Assembly is parsed as data only.

## Method

Like [conflict-based search](https://digitalcommons.du.edu/computer_science_faculty/7/), use independently optimized paths to locate disagreements. Here paths are sparse assignments in normalized additive factors after partial bucket elimination. Under the current partial assignment, maximize each factor and return one witnessing pair of on/off masks. Intersect cache keys with the actual suffix support. An unrestricted optimum compatible with the assumptions stays optimal. If the paths agree, their union attains the independent upper bound with any free bits. Otherwise choose a disputed bit and partition the partial assignment. Both subcubes enforce one more value, so the tree terminates.

For every dispute, separately maximize the affected factors with each choice forced. An untested bit or one already matching the optimum path costs zero. Exclude any impossible direction. For either choice, all unavoidable losses are paid by the union of factors incurring positive regret or forbidding a direction. Debit the cheaper feasible total as a lower bound on unavoidable loss and greedily pack disputes on pairwise disjoint such factor sets. This is admissible since every factor's actual loss is nonnegative and no credited factor recurs. Subtracting the packed sum gives an upper bound on a cube. Returning the highest-bound goal is exact even without consistency, since every unexplored completion lies below some queued bound. proof624 also attempts to reuse broader certificates. It requires a compatible witness and satisfaction of the stored upper-bound premises, combining child premises unless the unrestricted child maximum already suffices.

Sol supplied n independent conflicting pairs with scores (n+1,0) and (0,n). Independent maximum at depth n−1 is at least n(n+1)+1, strictly better than any complete solution. Every internal node expands regardless of branching tie breaks, even though all factors have unique maximizers. At n=12, first disagreement expanded 4095 nodes, packed regrets 12, and premerging unary pairs zero. This also demonstrates the importance of how the initial factors are grouped.

## Negative transfer

At the 128-bit cut with scope 14, median expansions fall from queue623's best 829 to 711 using first disagreement, then 478 with regret. The latter uses 133069 restricted entries vs 23397 for first disagreement. Both attain 907775.5214342364. Regret witness independently assembled and reparsed, 131 files, 2532560 bytes, 1820 active file-level requirements checked via backward reach. Fingerprint 2e9304c870425d2c2889ab95602a2df8600cdd8f24c5abccdd09f327b47600d7. Tiny oracle returned 920 correct optima and 40 infeasible results across four methods.

Signed case remains open. First dispute exceeded 200k pushes, and regret exhausted the 400k visit cap on restriction memoization after 192 expansions. Smaller initial packs, forced-first ranking and generalized premises also failed under the same caps. Power on independent costs does not guarantee low conditional computation on overlapping scopes. No timing claim. Next reduce the input theory itself by signed optimality-preserving substitutions before compiling the factors.

Evidence 53f04f5fe305f72b7dadf1a9eda6e3ed88d02c4b3bf8223218cf9790e611d8e4.
