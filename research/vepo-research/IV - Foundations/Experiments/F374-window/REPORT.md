# The critical window has a directional slope

Saved e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7050ce655d90f464ae4e9f2ba62dbbd3ffb4d5d2f82eed7a77fecbc3ec06e1a6. F373 with n independent uniform lists of size m≥3 and two rounds. Interpolate linearly on integers 0..m−1 the functions

    g(j)=(m−j)(m−1−j)/m,
    v(j)=(m−1−j)² j(m−j)/m².

Fix 0<x<m−1 and real α,β. Capacities are floor(nx+α√n) and floor(ng(x)+β√n). Let d be the directional derivative of g at x in direction α (including the factor α). With Φ the standard normal CDF, optimal joint success is

    Φ((β−d)/√v(x)) + O(n^−1/2).

The derivative changes at integer allocations. First-round balancing achieves the bound. It can fail for finite n.

## Proof

Use the full first budget in distinct informative probes, since extra answers can be ignored. Let j_i be their numbers per list. Conditional on that allocation the second-round cost W for guaranteed recovery is a sum of independent variables paying m−1−j_i on a miss, zero otherwise. Their means and variances are g(j_i),v(j_i). If W exceeds second capacity B by h, any second batch succeeds with conditional probability at most (1−1/m)^h. Indeed leaving h_i missing probes on a surviving list of size l gives at most 1−h_i/l≤(1−1/m)^h_i, and optimal final guesses factor. Thus success lies between Pr(W≤B) and that probability plus (m−1) times the maximum atom.

Let z be the actual average first allocation. Mean residual cost is n(g(z)+δ), δ≥0. Equalizing counts to floor and ceiling gives δ=0 and variance n v(z). Conversely the mean variance of any allocation differs from v(z) by O(δ). Use the supporting line of the segment containing z, choosing either incident segment at a kink. Each integer off its two endpoints has a strictly positive gap on this finite grid. Hence off-segment mass is O(δ), and preserving the mean fixes the two remaining proportions up to O(δ).

Since v(x)>0, small δ gives total variance bounded below by a positive multiple of n. [Berry–Esseen](https://www.math.uci.edu/~rvershyn/papers/berry-esseen.pdf) for bounded independent summands bounds the maximum atom and normal approximation error by O(1/√n). The standardized budget is

    (β−d−δ√n+O(1/√n)) / √(v(x)+O(δ+1/√n)).

For δ=0 this gives the asserted lower bound. Uniformly for small δ it is at most the same limiting argument plus O(1/√n), since the negative shift of order δ√n dominates the O(δ) change to the bounded numerator's scaling. Larger δ gives success O(1/n) by a variance bound at half the linear deficit and exponential guessing loss otherwise. Mixing first allocations cannot improve the upper bound.

## Finite failure

Sol normal374 found m=4,n=2, capacities 2 and 3. Balanced first allocations (1,1) give 13/16. The alternative (0,2) gives 14/16. Their expected residual loads are 3 and 3.5 respectively, correcting the reviewer's mean comparison. Minimizing expected residual work can decrease finite success.

Python3.13.12 -B offline.py reproduces first.txt. Exact conditional counting for that pair and residual distributions via polynomial logarithmic derivatives at m=4,x=5/4 and m=6,x=2, α=−1,0,1 and β=0 through 1024 copies. The printed brackets concern balanced allocations only. Gaussian comparisons rounded for display. 345076 units including replay. Inference unknown. Next treat arbitrary round counts and growing candidate lists.
