# Cyclic retries lose over a tenth in the evidence exponent

Let L be the sum of weighted negative log marginal success probabilities divided by negative log joint success probability, with positive nontrivial joint probability. Trials are deterministic decision trees on finite independent inputs with positive mass and realized weight per input at most one. Even with every weight 1/2, L can exceed 1.105. This is a lower bound, with no assertion about the supremum.

## From tilted inputs to Boolean events

For fixed trees take the supremum over nontrivial tilted laws Q of

    Σ w_i D(Q_Ti || μ_Ti) / D(Q || μ).

This equals the supremum of L allowing each trial to run its tree on any number of iid copies and use any event on the resulting transcript vector, assuming some transcript varies. The upper bound follows by chain rule, conditioning each copy on all preceding inputs and using convexity to forget everything except preceding transcripts of that trial. Now condition the product law on joint success. Each marginal divergence is at least negative log marginal success probability. Conversely approximate Q by a rational type and have trials accept exactly its marginal transcript types. A full input of that type implies joint success. By multinomial counts and Stirling the normalized negative log joint probability is at most D(Q || μ)+o(1), and its marginal counterparts tend to the corresponding divergences along multiples of the denominator. Then approximate by continuity. Congestion is unchanged across copies. This specializes the entropy/product perspective of [Carlen and Cordero-Erausquin](https://arxiv.org/abs/0710.0870) to congestion-preserving parallel repetition.

## Construction

Place n independent Bernoulli(λ/n) marks on a circle, n>λ. Trial i reads its own bit, stopping unless marked. A marked trial scans forward to the next other mark or exhausts the circle. Besides its owner only the preceding mark can read a position, even when there is a single mark. Let Q be uniform on singletons with total mass s and put remaining mass on the empty word.

Write b=s ln(s/λ), c=(1−s)ln(1−s), z=ln(1−λ/n). Direct enumeration gives

    D(Q || μ) = b+c−(n−s)z
    Σ D(Q_Ti || μ_Ti) = b+(n−s)(ln(1−s/n)−z)−s(n−1)z.

Under Q an unmarked root sees just itself and a marked root sees exhaustion. Consequently L can approach at least

    (b+λ−s+sλ) / (2(b+c+λ)).

At s=.91, λ=3.66 the limit and the n=1000 divergence ratio exceed 1.105 by rational bounds. These tilt parameters came from a grid. No grid optimality claim is required. Accepting unmarked or exhausted directly gives the weaker limiting λ(1−exp(−λ))/(2(λ−ln(1+λ))), about 1.041 at .59.

## Local perturbation

Let g indicate at most one mark. Perturb μ by density 1+ε(g−Eg). Taylor expansion at zero gives limiting divergence ratio Σ Var(E[g|T_i])/(2 Var g). At a marked root the transcript determines g. At an unmarked root the conditional mean changes by O(1/n) for fixed λ, contributing o(1) after summation. With v=exp(−λ) and t=v(1+λ) the subsequent n→∞ limit is

    λ((1−v)t² + v(1−t)²) / (2t(1−t)).

It exceeds 1.018 at λ=.25. Hence even infinitesimal dependence breaks the quadratic bound.

## Review, limits and replay

Sol amplify_trees derived the congestion of recursive three-bit trials, but individual failure decays doubly exponentially, so this does not establish amplification. Congestion one forces static disjointness by the prefix argument in F143. The universal loss remains open here. Next seek a bound from depth or simultaneous reveal probabilities. No runtime or empirical independence inference.

Run python3.13 -B separately on scan.py, local.py and fixed.py. Exact comparisons use convergent series with rational tails. The earlier certify.py failed its interval assertion from reversed truncation parity and is retained. Charge ≤226100 structural operations including this failure. Inference costs unknown. No Slot change. Saved 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 8cfffde019122763b7532ce374c92ad3e9ace7c57f2ea165faed04c7490d68c2.
