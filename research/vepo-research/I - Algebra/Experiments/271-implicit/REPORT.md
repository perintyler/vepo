# Two-term recognition without a path table

Two finite DAGs with nonempty source-to-sink path sets carry additive edge labels in Z^d, including binary-encoded signed weights. For their path sums x,y the interaction is C(x,y)=x·y. The matrix can have exponentially many distinct normalized rows and columns.

**Claim.** We can decide in deterministic polynomial time whether C is the minimum of two integer outer sums, even when the proposed local factors could be arbitrary functions on paths. If yes, two terms with additive local costs and constants suffice, and the algorithm returns them.

## Recovering the corners

Use the clipped form from STAGGER, C = r(x)+s(y)+min(u(x),v(y)), with both weight ranges attaining 0 and D. For duplicated vectors pick one representative. A decomposition on representatives extends to duplicates. With D=0 any corner suffices.

Take actual path vectors forming affine bases A and B. Fix b in B and form coordinates f_c(x)=x·(c−b) for c in B. Each is monotone in u, since up to a constant it is min(u,v(c))−min(u,v(b)). Directions can differ. Choose two rows in A at maximum L1 distance in these coordinates. The smallest and largest u in A simultaneously realize every coordinate's full range on A. Thus the chosen pair does too. A coordinate constant on A is constant on every path. Orient all nonconstant coordinates according to the chosen pair. Their signed sum is a linear form monotone in a single direction on all paths. Optimize both extremes by DAG shortest paths. Tying an extreme forces equality in every oriented coordinate, hence identical normalized rows on B and by affinity on every column. This recovers the two extreme row types. Apply the symmetric procedure for columns.

For corner (a,b) form T(x,y)=x·b+a·y−a·b. Additive shifts in its anchor row or column cancel. Pair the low row with high column and vice versa. The two terms then equal r+s+u and r+s+v. Try both pairings to remove orientation ambiguity. Conversely any successful pair certifies a decomposition. This also shows why allowing nonlinear local factor functions cannot help here.

## Certifying the cheaper branch

For proposed terms S,T let R=S−C and Q=T−C. At every vertex greedily retain a basis of actual prefix vectors lifted to all monomials of degrees zero through two, in increasing order of the local part of S−T. Extend only retained prefixes along each edge. Translation acts linearly on lifted vectors and increases all costs by the same amount on a fixed edge. By induction every prefix lies in the lifted span of retained prefixes of no greater cost. The initial affine bases use degree one without weights.

Test min(S,T)=C on the product of the terminal bases. Repeat with reversed cost order. The first test implies RQ vanishes everywhere because it is bilinear in the two quadratic lifts. This alone allows the wrong branch. If S<C somewhere then Q=0 there, R is nonzero and S−T is negative. Expand both lifted vectors in their respective no-more-expensive spans. At least one basis pair has nonzero R by bilinearity, and S−T stays negative there. This contradicts the first test. The reversed test excludes T<C.

There are at most (d+1)(d+2)/2 vectors per vertex per quadratic pass. All labels used for lifts are actual sums of polynomial bit length. Rational elimination can use polynomial-size minors. The code uses primitive integer elimination, canceling the common divisor at each reduction. The graph interface expects strictly increasing vertex numbers, no parallel edges and a nonempty path. Split parallel edges through fresh vertices as needed.

## Evidence and attribution

Run python3.13 -B -m unittest test_implicit. Agreed with the explicit STAGGER algorithm on all 512 binary 3×3 matrices, 200 seeded signed DAG pairs and 200 constructed examples. Of 912 cases, 531 were accepted and every returned formula was checked on the explicit table. On the Git 264 windows restricted to seven shared files, 264 prefix vectors were retained cumulatively and 17 terminal pair checks sufficed, followed by a separate oracle on all 150 route pairs. This is a count of checks within the verifier, excluding basis work and corner search.

In a synthetic pair each side has 2^50+1 distinct normalized choices. Write N=2^50. Row weights are 0..N−1 and 2N−1. Column weights are zero and N..2N−1. The matrix is their pointwise minimum realized by three features. The algorithm accepted with 2,402 cumulative retained vectors and 32 terminal checks. The pilot predicted rejection after raising the high-row zero-column entry by one. This was wrong. Subtract one from the high row and lower the high column weights and high row weight by one, retaining a minimum representation. Raising that corner by N+1 instead was rejected. Relative to column zero, rows zero, one and high on the two extreme high columns become (0,0), (1,1), (−1,N−2). No consistent monotone order exists. Explicit small versions agreed.

[Develin, Santos and Sturmfels](https://arxiv.org/abs/math/0312114) study Barvinok rank. The method draws on [weighted automaton bases](https://arxiv.org/abs/2009.01217) and [minimum-weight representative families](https://arxiv.org/pdf/1304.4626#page=13). Here the target is recognition and recovery on two implicit path sets, using monotone orientation and two ordered quadratic tests. Sol implicit271 independently proposed covariance orientation, a fourth moment identity check and ordered linear bases for signs. No priority claim.

Next compile the factors into actual route optimizations and check their witness paths against the full admitted workflow.

Sun Dec 20 03:35:31 UTC 2026 parent 43a18b2360f84ed81ab97c666a3304eafbaccb027adbb1c9f00ea34b6495c0f7 new 28a8e74d238e728986d53d2ef233b7cdf96473e8a4c120a341c5a7012b744091 op 3564. Clean CLI MCP 2bb27f6. Verified 736 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 758 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol implicit271 independently derived the theorem. panel.py reads 264. Preserved unexpected pilot acceptance and exact explanation. Next compile a route-wide machine.

Evidence manifest SHA-256 d95dc9420cc55b2dfdb729c32103a873eba28e5586cedcef2cd0f7ab48d9bce7.
