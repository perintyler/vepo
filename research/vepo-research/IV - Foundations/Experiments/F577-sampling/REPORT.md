# Observation depth versus population size

Saved c6aaea289e6b30ca1661fea50c8fcfc3d2c4580fcab516c9ac12c6b3615c7bfb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence aaaa2310b9fa9d9cae083766949af7f485563d29e3e9c181740a5959ef5675bb.

Each training environment independently draws U from an unknown law. Its t observations are conditionally independent Bernoulli(U). Choose k after N environments to minimize the normalized deployment loss of F576, k/m+5 E(1−U)^k. At fixed expected regret tolerance 0.05, the minimax sample size satisfies

    log(N+1) = Θ(m/t),   C√m ≤ t ≤ m

for an absolute C sufficiently large. Constants can depend on fixed tolerance. Below a sufficiently small multiple of √m even exact marginals fail by F576. [Vinayak et al.](https://arxiv.org/pdf/1902.04553) use Chebyshev to Bernstein conversion in learning binomial mixtures. Here the target is an allocation decision and the bound must have no polynomial prefactor in t even at t proportional to m.

## Upper bound

Round the oracle k up to a grid of constant size with steps of at most εm/4 (use every index for small m). This adds at most ε/4 in loss since the miss term decreases. Truncate F576 at degree d=ceil(C'√m)≤t/2 for uniform loss bias ≤ε/8. A degree-j shifted Chebyshev polynomial T_j(1−2u) has a t-trial Bernstein representation with coefficients bounded by C0 exp(2j²/t) for j≤t/2. Thus the positive binomial combination of such polynomials has the same bound at d. Evaluating the coefficient at the observed count has that polynomial as conditional mean. Average by grid action. The expected maximum absolute error is at most the sum of standard deviations, hence at most C_ε exp(2d²/t)/√N. Choose N to make this ≤ε/8 and minimize. This includes expected regret over the sampling, with no confidence parameter needed.

For the coefficient bound, coefficient i times binom(t,i) is the degree-i coefficient of

    (1+z)^(t−j) ((1+i_unit√z)^(2j)+(1−i_unit√z)^(2j))/2.

Here i_unit is the imaginary unit. End coefficients have magnitude one. For 0<i<t use radius r=i/(t−i), z=r exp(i_unit φ), v=i(t−i)/t², h=2√v |sin(φ/2)|. Divide the modulus by (1+r)^t. It is at most

    (1−h²)^((t−j)/2) (1+h)^j ≤ exp(−t h²/8 + 2j²/t).

Integrating over φ costs O(1/√(1+tv)) by the chord bound on sine. The remaining coefficient factor (1+r)^t r^(−i)/binom(t,i) is O(√(1+tv)) by Stirling, canceling this term.

## Decision lower bound

Take r=floor(m/(8192t)), initially r≥1. Restrict the F576 square nodes to [0,h] for h=r/(32t) and still interpolate at 1/m. This is inside the first interval. The two laws match through r and have mass away from their respective anchors 0 and 1/m at most 4r²/(mh)=1/64. Comparing to the two anchor actions as in F576, choosing k≥m/2 under the first or k<m/2 under the second incurs regret at least (5/e−1)/2−5/64>0.33. Thus regret ≤0.05 on both would distinguish them with sum of errors below 1/3.

Expand the count probability binom(t,i)u^i(1−u)^(t−i). The sum over counts of absolute coefficients at degree j is binom(t,j)2^j. Cancel through r. One-panel variation is bounded by sum_{j>r} binom(t,j)(2h)^j < 4^(−r) since 2eth/(r+1)<1/4. Count and vector have equal variation by exchangeability. Product variation ≤N times this, proving the lower. If r=0 the ratio is bounded and even one example is necessary. Sol independently proved the separation using an evaluation functional.

Python3.13.12 -B offline.py checks exact binomial identities and scaled interpolation pairs at t=32,r=1..6. Small-panel cases illustrate cancellation only, outside the upper regime. 642560 inclusive units. Inference unknown. Next ask whether adaptive selection and early abandonment of training tasks changes the total observation cost.
