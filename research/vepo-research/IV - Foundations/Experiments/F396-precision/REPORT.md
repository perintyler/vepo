# Task count trades against reward precision and visible margin

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence abd58009f40043da4c771cb6794d285dcbd87f2d1e17732f035008cda9f840d3. Fix F395 dimensions and sufficiently small positive probability floor. A library of L arbitrary finite menus detects every replacement with loss ≥ε somewhere over priors. If rewards lie on the b-bit dyadic grid, then

    L (1+b)^(n−1) = Ω_n(ε^(−n(n−2))).

The same holds for arbitrary real rewards if the guaranteed observable loss is at least ε 2^(−b). Either condition suffices. This bounds a benchmark resource omitted by counting only tasks or actions. It concerns fixed libraries, unlike adaptive [deficiency witnesses](https://arxiv.org/pdf/1402.4884).

## A local restriction on reuse

Use the fixed compact F394 target box and t=ε. Denote selected actions D_j, detecting prior q and weighted sum of row ranges S as in F395. For each row s,

    q_s range(D_s) = S (p_s + O_n(ε)) ≥ c_n S.

All priors are thus positive. Each selected row normalized to range [0,1] is O_n(ε) from the target U row. The simulator regret bound implies for every other action a in the same menu

    W_j(U) diag(q) (D_j−a) ≥ −n ε S 1,

where the rows of W_j are the B columns supporting action j transposed, specifically the center and every noncentral column except j. The matrices differ with j. Each has a uniformly bounded inverse by F394 and depends smoothly on U.

Take another target V detected by the same menu at prior q', with actions E_j and scale S'. Assume both priors are in a common small cell in the n−1 log ratios to the last coordinate. Then H=diag(q'/q) is uniformly close to identity by normalization. For z=diag(q)(D_j−E_j), cross-comparison gives W_j(U)z ≥ −n ε S 1 and W_j(V)Hz ≤ n ε S' 1. Shrink the target box and cell widths by fixed amounts to ensure

    ‖W_j(U)^−1‖∞ ‖W_j(V)H−W_j(U)‖∞ ≤ 1/2

using induced norms. This bounds ‖z‖∞ by O_n(ε max(S,S')). Importantly the bound uses actual action levels, so separate choices of reward offsets cannot defeat it. The sum of row ranges of E weighted by q differs from S by at most 2n times the largest such bound, and is comparable to S' by the prior ratios. Hence S and S' are comparable. Normalizing rows of D and E now gives O_n(ε) differences, and thus U and V must be O_n(ε) apart. Sol bits396 confirmed the scale comparison after clarifying that each action uses its own set of columns.

## Counting cells

Dyadic reward ranges are either zero or ≥2^(−b). The row lower bounds exclude zero, so S≥2^(−b). Under the alternative margin requirement the observed loss is ≤ε S by the simulator, giving the same bound. Therefore q_s≥c_n 2^(−b). The accessible log ratios lie in a box of side O_n(1+b), covered by O_n((1+b)^(n−1)) cells. Each cell for each menu covers at most one point of a sufficiently separated ε-grid. This proves the result.

For the subclass with a witness at loss ≥ε and all its prior weights ≥α>0 fixed, the lower bound still applies for small fixed α. The F394 witnesses themselves have that property. Conversely the F395 construction on groups of H^(n−1) mesh tasks uses O_(n,η,α)(H+log(1/ε)) dyadic bits, since the prior need not be mixed. For b above a sufficiently large constant times log(1/ε), taking H proportional to b gives a matching upper bound up to rounding the task count to one. Without the witness prior promise the general F395 upper bound has an extra logarithmic factor in bit precision. No claim of tightness for that factor.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact rational perturbation guards through n=6 for representative nearby targets pass, and deliberately using a different action's tie matrix fails the smallness criterion. The n=3 envelope calculations at M=64, ε=1/1024 give sufficient dyadic precisions 60,117,454,1800 for 4,16,256,4096 blocks. These are construction bounds. 82024 units with replay. Inference unknown. Next price every prior evaluation separately.
