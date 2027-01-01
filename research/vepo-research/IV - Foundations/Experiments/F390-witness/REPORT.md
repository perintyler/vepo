# A sharp certificate size for replacing a diagnostic

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2e14984b73f64f2a9337cc5fed055b8977902a6db2915fe3d2bb1a67163557bf. Consider replacing A (n readings) by B (m readings) over finitely many regimes. The largest drop in optimal reward over priors and finite menus with payoffs in [0,1] is witnessed on at most m(n−1)+1 regimes, and this is sharp even for strictly positive entries. The symmetric maximum needs at most max(m(n−1),n(m−1))+1 and this is also sharp.

## Upper bound and relation to prior work

The directional value equals min_K max_i TV(A_i,B_i K) over row-stochastic m by n simulators. This is the finite randomization criterion, see [van Rooyen and Williamson](https://arxiv.org/pdf/1402.4884) with normalization here by half the L1 norm. A simulator bounds decision loss by using its outputs with the optimal A rule. Conversely in the minimum over K let the adversary pick a row and subset of outcomes on which A exceeds the simulation in total. By finite minimax (randomized K mixes deterministic maps), an optimal mixture over those choices sets a prior and a menu of n actions. Conditional on row i the reward of action a is the probability that a belongs to the chosen subset. Acting on the A reading directly earns at least the optimal B reward plus the game value.

For each row the simulators meeting a given tolerance form a convex set in dimension m(n−1). At tolerances below optimum their intersection is empty. By [Helly's theorem](https://ti.inf.ethz.ch/ew/Lehre/CG10/lecture/ln14.pdf) at most dimension plus one already have empty intersection. Take tolerances up to the optimum, extracting a repeated witness set by finiteness. Zero needs just one row. Row rank r of B can replace m in the dimension by working with BK. The lower example shows tightness under stochastic constraints.

## Necessity

Take n≥2. Use m regimes (a,b) per group a<n with b=1..m and one final regime in group n. Let U,V denote uniform on n,m. The A rows are (1−p)U+p e_a, p=1/2. B rows are (1−q)V+q e_b, q=1/8, and V in the final group. Uniform group and uniform within group make B independent of group. Guessing group gives A advantage g=p(1−1/n), also an upper bound via the constant simulator U. The reverse advantage is ≤q<g.

Remove any one regime. Perturb the constant simulator by tH with zero row sums. Assign B_i H_a=1 on every regime of each group a<n for its own column a, except assign 1−mn on the removed regime if in these groups. The m B rows form an invertible basis within each such group. Set the last column to balance row sums. If the final regime remains then V H_n=1 by averaging the assignments. For small positive t all entries stay positive, the residual signs stay fixed and each remaining TV is g−t. Thus every regime is needed even for symmetric distance. Swap channel roles to reach the larger dimension. n=1 has zero directional loss. Sol support390 independently gave the same family with a different perturbation magnitude.

## Consequence for F389

With both channels having ≤2^k−1 merged readings of probabilities ≥η, the F389 powers extend to arbitrary finite catalogs from tests on every k-regime subset, with constants depending only on k and η. Restrict to a worst witness of bounded size. Extend the bound through successive panel sizes, applying F389 at each step, merging proportional outcomes if needed. Only the first step can incur a square root since subsequent signed counts are strictly subcritical. This also works from binary menu tests at the first step. Repeating regimes preserves sharpness. Computing the exact worst loss can thus need quadratically many rows even where testing for its vanishing takes logarithmic panel size.

Python3.13.12 -B offline.py reproduces first.txt. Thirty pairs of dimensions, n=2..6 and m=1..6, verified by exact classification and explicit deletion simulators, with identity controls. 546640 charged terms including replay. Inference unknown. Next implement an exact decision and simulator certificate pair.
