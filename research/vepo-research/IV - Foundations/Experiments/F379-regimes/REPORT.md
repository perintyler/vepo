# Shared causes turn a single capacity threshold into a staircase

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 48e10ca10d76abbe4648f679479fe9339830a5c283bc9a3c43762ca2dae1e342. A latent regime θ is drawn once from a finite prior. Conditional on θ, n candidate lists are independent with the same full-support distribution pθ on m labels. Two rounds of equality tests have capacities floor(nx),floor(ny). All labels must be recovered.

## Interior formula

A first allocation is a probability distribution u over subsets S of at most m−1 distinct labels tested per list, with E_u |S|≤x. Define gθ(u)=E_u [(m−1−|S|)(1−pθ(S))]. For each nonempty regime set J form h(J)=min_u max_(θ in J) gθ(u). Off these finitely many threshold values, optimal limiting success equals the greatest prior mass of a J with h(J)<y, or zero if none.

Indeed condition on first actions. For every regime the work needed in round two for certain success is a sum of independent bounded demands with that mean per list. The first actions can be approximated to O(1/n) by integer allocations by rounding nonempty subset counts down. Strict slack covers all regimes in J simultaneously by completing every missed list. Conversely allow revelation of θ after the first round. If the demand exceeds capacity by d, at least d/(m−1) coordinates cannot be fully resolved. Conditional on θ, every such coordinate retains at least one candidate mass of error bounded below uniformly by a positive constant in its optimal final decision, using full support and the finite menu of subset probes. Joint success then decays exponentially in d. Concentration and a subsequence of empirical allocations in the compact simplex give the upper bound. First-round randomization cannot beat the best deterministic allocation for this prior.

This is related to [mixed-source information spectra](https://arxiv.org/pdf/1106.1879) but uses a common allocation chosen before the hidden regime can be inferred. Even complete revelation at the first feedback point cannot undo that constraint.

## Critical values in a symmetric example

Three equiprobable regimes and three labels. Under θ the matching label has probability .8, the others .1 each. The one-list marginal is uniform. Take x=1. The limiting success is zero below y=.2, 1/6 at .2, 1/3 on (.2,.55], 2/3 on (.55,2/3] and one above 2/3.

Use all n first probes. Replacing a double and an untouched coordinate by two singletons cannot increase realized remaining demand, since the original pair always needs two. For all-singleton plans with t_i probes of label i, regime i gives mean .9n−.7t_i and variance .09n+.07t_i. Balancing over k selected labels minimizes their maximum mean and makes their threshold .9−.7/k. The demand tail lower bound is achievable without knowing the regime, simply by resolving all misses when possible. For an upper bound on any allocation, deficit d permits success at most .9^ceil(d/2) even with regime revelation. This nonincreasing bound also benefits from replacing doubles as above. By bounded-variable normal approximation the difference between this upper bound in expectation and the demand CDF for the singleton replacement is O(1/√n).

At a threshold, pass to a subsequence on which all conditional CDFs converge. At most k survive with positive limit by the mean formula. If k survive then each t_i=n/k+O(√n) among them, and the standardized budget margins sum to at most o(1) because the limiting variances agree. At k=1 the CDF is at most one half, achieved by targeting that regime. At k=2 the sum is ≤1 by normal symmetry. At k=3 it is ≤2, since some pair of arguments sums to at most zero up to o(1). Serving k−1 with slack attains the latter two bounds. Sol latent379 independently confirmed these edge values.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Exact demand polynomials and upper envelopes over all singleton allocations up to symmetry at n=30,60,120,240 and seven capacities, rounded only for display. 563236 units including replay. Inference unknown. The iid uniform model with identical marginals instead has exponentially small success below y=2/3 by F373. Next price diagnostic evidence arriving before the first allocation.
