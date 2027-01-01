# Sharp locality law for approximate tree decisions

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c8f22a12706b536328b332e26ab39bec4523a30f8018a88c55c8eb849b648c98.

For a known tree on m sites, let R be any random connected vertex set or empty. Choose S minimizing |S|/m + 5 Pr(R∩S empty). Suppose exact labeled marginal laws through order t are available. Uniformly over all sizes, trees and supported distributions, the least order allowing expected regret ≤ε satisfies, as ε tends to zero,

    t = Θ(√(log(1/ε)/ε)).

Randomization cannot improve this order. This is an exact-information result. The constants account neither for sampling nor the number of marginals. It connects the [small-error search polynomial](https://homepages.cwi.nl/~rdewolf/publ/qc/focs99.pdf) phenomenon to a separator upper bound and a single costly decision embedded in a star. Here is a rational construction of both sides using discrete orthogonal polynomials of the [Hahn family](https://arxiv.org/pdf/2007.09082).

## Projection calculation

On integers 0..n with counting inner product, let g_d(x)=binom(x,d) binom(n+d−x,d), p_d=Δ^d g_d with forward differences. For 0≤d≤n,

    p_d(0)=binom(n,d),    ||p_d||²=binom(2d,d) binom(n+d+1,2d+1).

Indeed the endpoints of the extended grid 0..n+d have d consecutive zeros on either side in g_d. Shift summation in each difference to obtain the inner product with any polynomial f as (−1)^d times sum of g_d times the backward dth difference of f. This vanishes below degree d. For f=p_d the latter difference is (−1)^d binom(2d,d) by its leading coefficient. Sum g_d by binomial convolution.

Let Q be the degree-t projection of the indicator at zero, z its residual vector. Subtract the squared endpoint projections and telescope to get

    z(0)=||z||²=E²=product_{i=0}^t (n−i)/(n+1+i).

Thus E upper bounds every pointwise error. For t≤n it is at most exp(−(t+1)²/(2(2n+1))) by log(1−x)≤−x. For t≤n/2 it is at least exp(−(t+1)²/n) by log(1+x)≤x on the reciprocal factors.

## Upper

Take F591 with b=ceil(4/ε). For each residual cell C and local selection S_C, score the event that R misses the boundary and hits S_C. Replace the hit indicator on j=|R∩S_C| by Q(0)−Q(j) on the grid through b. This is exactly zero when j=0 and otherwise accurate to 2E. Multiply by the boundary avoidance indicator of degree ≤2. Its expectation uses only labeled marginals through order t+2. Different positive local events cannot co-occur by connectivity. Thus despite arbitrarily many cells the total probability error is at most 2E. Profit maximization decomposes into independent local problems and loses at most 20E in objective plus 2/(b+1) for the separator. Take E≤ε/40, requiring only O(√(b log(1/ε))) degrees. At t=b use exact interpolation.

## Lower

Set m=floor(1/(4ε)), n=m−1. Normalize positive and negative parts of z separately to probability laws on 0..n. They have equal moments through t and exactly one has mass at zero. That mass is 2E²/||z||₁ ≥ 2E/√(n+1). For t≤c√(n log n) with a sufficiently small constant and n large this exceeds 4/(5m).

Use a star with n leaves. Half of the distribution is a uniform singleton leaf. Otherwise take the center and a uniform K-subset of leaves, with K from one of those two laws. Both distributions agree on every labeled marginal through order t since joint inclusion of r leaves is a polynomial of degree r in K after averaging over their identities. Every omitted leaf is worth adding solely from its singleton probability. Given all leaves the center costs 1/m and saves (5/2) Pr(K=0). Thus opposite center decisions are optimal with a gap at least 1/m in both directions even allowing other leaf choices. The same randomized decision on identical data costs at least 1/(2m) worst regret. Sol independently verified this embedding with a different polynomial argument.

Python3.13.12 -B offline.py verifies the exact identities, star separation and matched moments on selected grids. At n=128 leaves the explicit pair agrees through order 30 and forces opposite center decisions. Degree 35 already has projection error ≤1/128 on that grid. 1088156 inclusive units. Inference unknown. Next implement resource-bounded selection on empirical trees, measuring the gap from exact small instances and the effect of broken connectivity.
