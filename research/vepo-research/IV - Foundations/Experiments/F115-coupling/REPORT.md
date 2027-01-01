# Coupling target depths into a binary tree

Place m nonnegative marks r_i on a full binary tree. A fork with child leaf sets A,B has weight

    K(A,B)=Σ_{i∈A,j∈B} exp(min(r_i,r_j)).

Minimize the sum of ln K over forks. This is motivated by the high-price expansion of F114. A separate argument is needed to justify converting it into a reliability law. Here the combinatorial problem stands on its own.

**Results.** Optimal weights increase strictly toward the root. Neither interleaving sorted ranks nor keeping a balanced topology always works. For any sequence of empirical mark distributions converging in first Wasserstein distance to the exponential law of rate two, the minimum cost per leaf tends to a computable constant J. Below we give explicit bounds on J−ln 4, approximately 0.07007 from below and 0.20565 from above.

## A local rotation and a counterexample

At a fork with one internal child the three pending branches have positive pair weights x,y,z. The two affected weights are x and y+z if the x pair is joined first. Their sum is fixed. If x≥y+z then joining the y pair first strictly reduces their product, since y is smaller than both current weights. Other forks are unaffected. Hence a minimizer has strictly increasing weights on every route to the root. This permits actual ordered fork times proportional to a constant minus ln K when the absolute height constraints allow.

For m=8 with two marks zero and six ln 100, recursive alternating assignment of sorted ranks gives product 370092280000. The optimum is 330934721400, with root sizes three and five. In a notation where 0 is low and 1 is high, one witness is

    ((1,(1,0)), ((1,1),(1,(1,0)))).

For clarity the complete balanced tree cannot win. If both low leaves are in one half, the all-high half costs product 100·100·400. The other half has minimum product 103 from two mixed cherries, and the root weight is 808. This gives 332896000000. With one low leaf in each half, each half gives 20200 and the root weight is 907, the alternating result. Even keeping a complete shape, alternating sorted assignment is not generally best. With exp(r) equal to 8,37,38,44,62,82,87,88, an alternative complete tree gives 7323465269120 versus 7325489459200. Exact integer dynamic programming tries each unordered split of the mark histogram, multiplying the two optimal child products by K.

Sol marked_tree gave a positive regime. For a power of two leaves with at most two exceptional marks above a common baseline, recursive alternating assignment is optimal. The baseline product with unit marks exp(r)=1 is at least 4^(m−1)/m² by induction using ab≤m²/4 at child sizes a,b. A complete tree attains it. After factoring out a common baseline, only one pair can have excess weight, and that multiplies the product by one plus the excess divided by its joining fork's size product. A balanced root separating those two leaves maximizes that denominator.

## Approximation by small trees

For marks in [0,R] fix an integer N≥2. Use all trees of N through 2N leaves carrying marks from a finite grid. Form the convex hull of their pairs (empirical mark vector, cost per leaf). Let J_N(μ) be the lowest cost at the required probability vector μ. This is a finite linear program. Its value is continuous in μ, being convex piecewise affine on the full simplex (including all point masses as feasible histograms).

For a large optimal tree cut out a lowest subtree with at least N remaining leaves, suppressing unary vertices afterwards. Repeat until fewer than N leaves are left. Each piece has at most 2N leaves. Every retained fork corresponds to a distinct original fork and weights can only decrease. The vanishing leftover fraction does not affect the limiting mark vector. Thus the liminf for counts tending to μ is at least J_N(μ).

Conversely take a list of pieces given by an optimal mixture, with copy counts proportional to its leaf shares divided by piece sizes. Round down, decreasing the common scale by a vanishing fraction as needed to avoid overdrawing any available mark. The unused o(m) leaves can be attached as singletons. Join the list in successive balanced pairs, promoting an odd singleton piece unchanged to the next round. At round j≥1, child sizes are at most 2^j N and there are at most m/(N 2^j)+o(m)/2^j+1 joins. Each new cost is at most R+2 ln N+2j ln 2. Hence limsup is at most

    J_N(μ)+(R+2 ln N+4 ln 2)/N.

The list has O(log m) rounds, so the extra rounding terms vanish after division by m. Sending N to infinity proves convergence for bounded grid marks. Unconstrained assembly suffices by the rotation argument.

Adjacent mark changes by at most δ per leaf change every log weight by at most δ. To remove the upper cutoff, clipping at R loses at most Σ_i(r_i−R)_+ in total for every fixed tree. In fact a fork's loss is at most the integral over s≥R of the indicator that both children have a mark above s. At each s, with h such leaves, only max(h−1,0) forks qualify, by suppressing unary vertices in their induced tree. This proves the claim. For exponential marks the limiting mean truncation loss is exp(−2R)/2. Grid rounding at non-atoms and first moment convergence now prove the stated existence and effective approximation. The linear program can use rational approximations to all costs and probabilities, with the latter controlled for instance by changing a fraction of copies of the bounded-size trees.

## Two bounds for exponential marks

The baseline sum is exactly

    (m−1)ln 4−2 ln m + Σ_forks ln((a+b)²/(4ab)).

A leaf without a sibling leaf accounts for at least A=ln(9/8) at its parent. At c cherries (sibling leaf pairs) the total excess from marks is at least the sum of the c smallest marks. Passing to the quantile integral, the liminf excess above ln 4 is at least

    min_{0≤u≤1/2} (1−2u) A + [u+(1−u)ln(1−u)]/2,

where the whole expression is minimized. Its minimum is at u=1−(8/9)^4.

For an upper bound take m a power of two and equally spaced quantile midpoints. Recursively alternate ranks. At a node of size k=2^i from the bottom, quantiles are (j+v)/k for j=0,...,k−1 and v distributed on a uniform midpoint grid. Alternating children give floor((k−j)/2) cross pairs for which j is the lower rank. Hence the limiting excess for this construction is

    Σ_{i≥1} 2^−i ∫₀¹ ln[(4/k²) Σ_{j=0}^{k−2} floor((k−j)/2) √(k/(k−j−v))] dv.

Each log is increasing in v and bounded by (ln k)/2 from the second highest mark. This gives monotone Riemann bounds and a tail after 12 levels at most 14 ln(2)/8192.

## Evidence and scope

Python 3.13.12, python3.13 -B verify.py with seed 115, then python3.13 -B bounds.py. The exact search stopped early on counterexamples. Rounded numerical bounds for the interleaving excess were 0.20424587 and 0.20564077. A sampled alternative eight-leaf permutation giving a counterexample for general marks did not improve this particular quantile construction. The formulas are rigorous and the decimal illustrations are not outward rounded. Charged 6750+79868 under 180000. Inference costs unknown. Evidence manifest e5d9906d7d4b39e5a97a0764a52f6963dfb836115869043c0678b67db6785c29. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Dasgupta](https://arxiv.org/abs/1510.05043) scores weighted pairs using the size of their common cluster. [The GFB Tree and Tree Imbalance Indices](https://arxiv.org/pdf/2502.12854) covers concave functions of subtree counts. Here the cost is logarithmic in total cross weight at each split. Does J give the exact first-order cost of interference between mixed-depth targets in F114?
