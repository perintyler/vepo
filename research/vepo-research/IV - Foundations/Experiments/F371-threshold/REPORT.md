# The same transition window for every informative leader-first order

Saved e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence fe430d93c9716c48911f2100e427c8503ac0f70c091e948a3c1348e75bdfd3f0. In F368 take n independent copies of one fixed positive descending probability list p of length m≥3, breaking ties in the same order. Ask informative leading-value questions until budget Q or full identification, then guess the surviving leaders. Allow arbitrary interleaving and feedback.

**Theorem.** Put X=min(J+1,m−1) for zero-based true rank J, T the sum of n independent X, and ρ the minimum successive weight ratio. For every order, including an optimal one,

    0 ≤ success(Q) − Pr(T≤Q) ≤ (2/ρ + 1/ρ²) max_t Pr(T=t).

Thus success is the standard normal CDF at (Q−n EX)/sqrt(n Var X) plus O(n^−1/2) uniformly in Q and order. The threshold is the mean work to identify everything, although guessing is allowed. Absolute agreement at this resolution allows exponentially large ratios when success probabilities are small.

## Proof

Each informative leading-value test consumes one unit of the realized full work T, regardless of order. The lower bound follows. Condition on any transcript and random seed with k≥1 unfinished coordinates. The posterior factors over suffixes. Compare a successful completion using every surviving leader with all completions using either of the leading two values per suffix. These have total conditional mass at least (1+ρ)^k times the former, and their full work lies between Q+k and Q+2k. This sharper comparison is due to Sol clt371. Summing over transcripts at fixed k gives an upper bound (1+ρ)^−k times the probability of that interval. Use the maximal atom bound for each of the k+1 integers and sum the geometric series.

X has positive variance, finite third moment and integer values. The [Berry–Esseen inequality](https://www.math.uci.edu/~rvershyn/papers/berry-esseen.pdf) applies, bounding both the CDF error and, by differencing, the largest atom by O(n^−1/2). F368 gives an optimal policy of the required form. The order of error cannot generally improve. For a uniform ternary list F367 gives excess Σ_{j>0} 2^−j Pr(T=Q+j). At Q one below a mode this is at least half the maximum atom, itself Ω(n^−1/2) by variance concentration on an interval of length O(√n). With binary lists full cost is deterministic and the normal approximation does not apply. Constants can deteriorate with changing priors.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Exact integer masses for depth first and breadth first versus the completion CDF at every budget through 64 copies of three ternary distributions. Bounds held, equal curves in the uniform case, measurable differences for both skewed cases. Decimal ratios only for display. 1148928 units including replay. Inference unknown. Next seek the exact exponential rate under a subcritical budget, including the value of feedback and independent mixtures.
