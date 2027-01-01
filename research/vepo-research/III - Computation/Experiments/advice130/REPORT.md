# How many advance bits replace speculative work?

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Dense scouts128 with n≥2 known-active rows. Each path is healthy, requiring n independent private outcomes, or fails with one unknown common diagnostic. Advice may describe the healthy subset H of p paths but no outcomes. First attempts resolve status. Asking every row at once (bulk) wastes n−1 positions on a failure. A singleton scout on a healthy path needs a follow-up call. Other proper subsets are dominated by a singleton for these budgets. Bound needless positions by b(n−1) and extra requests by k, independently. We need a family of deterministic policies covering every H. The advice is its member index and the client still observes every needed result.

Closest precursors include [asymmetric string guessing](https://drops.dagstuhl.de/storage/00lipics/lipics-vol030-stacs2015/LIPIcs.STACS.2015.116/LIPIcs.STACS.2015.116.pdf), [one-direction binary covering codes](https://arxiv.org/abs/math/0309081) and the [method of types](https://iest2.ie.cuhk.edu.hk/~whyeung/post/manuscript/06_SAEP/method%20of%20types.pdf). The one-direction impossibility constraint is recovered by k=0. Here both directions have hard, separately chosen budgets. We allow adaptive path selection and online feedback. No claim of absolute priority.

## Exact coverage on a weight class

Among N_h=binom(p,h) inputs of weight h the largest coverage of one policy is V_h=N_h for h≤k or p−h≤b. Otherwise let t=h+b−k. Then

    V_h = Σ_{i=0}^{min(b,k)} binom(t,b−i) binom(p−t,k−i).

Any fixed bulk set of size t attains this by counting the two mistake types. To see optimality, clamp t into [0,p] even at the boundary. If h≤k then t≤b and any such set covers all. If p−h≤b then p−t≤k and again all are covered. In the interior a bulk first step leaves target size t−1 on both healthy and failed branches, by decrementing h or b. A scout leaves target t on both, by decrementing h and k together or neither. Forbidden branches contribute zero. Inductively the same fixed suffix attains each branch's optimum. The first path can be arbitrary by symmetry. For lower bounds fix nuisance payloads to carry no additional information. Sol independently supplied the induction and limiting rate.

## Exact worst weight and constructive bound

For b+k<p put h*=floor((p−b+k)/2). Then R=max_h N_h/V_h=N_{h*}/V_{h*}. In the interior V_h/N_h is the probability that uniform subsets of sizes h and s=p−h−b+k intersect in at most k. With h+s fixed, replace h,s by h+1,s−1 when h<s. The ratio of the new to old mass at intersection i is

    (h+1)(s−i)(p−s+1) / ((h+1−i)(p−h)s).

It increases weakly in i, with any new support above the old one. Thus lower-tail probability decreases toward balance. Symmetry and trivial boundary types finish the proof. For b+k≥p, R=1 and a single policy works by fixing b bulk paths (clamp at p). Conversely forcing the wrong decision at every step rules out a single policy when b+k<p.

At least R policies are necessary. On each weight class a uniformly permuted optimal bulk set covers each string with probability V_h/N_h. Greedy choice covers at least this fraction of the remaining inputs. Taking ceil(R(1+p ln 2)) centers per type therefore suffices. The minimum advice is log₂ R + O(log p) bits even with feedback. Greedy generation is expensive. For asymptotic encoding one may use repeated blocks of length floor(log₂ p), enumerating those smaller covers once with proportionally rounded-down budgets and specifying the short remainder exactly. This costs polynomial construction work and attains the limiting rate, not necessarily the finite log overhead. It assumes access to H at the encoder, which can itself dominate observation.

## Closed form

Let b/p→β and k/p→κ. Rate zero holds iff √β+√κ≥1. Otherwise set z=(1−β−κ)/2 and use base-two entropy. The exact limiting bits per path are

    2 H₂(z+κ) − H(z,z,β,κ).

At balanced sizes h/p,s/p→z+κ. Typical intersection density is (z+κ)². At or above this threshold the permitted lower tail has zero exponential cost, by taking a nearest allowed type to the mean. Below it the largest allowed term is at the boundary to exponential order, by the unimodal hypergeometric mass. Its four joint proportions are κ,z,z,β. Stirling bounds on binomial coefficients give the displayed mutual information, with polynomial factors irrelevant. For β+κ<1, (z+κ)²>κ exactly when √β+√κ<1. For sum at least one the rate follows by monotonicity and continuity. This is advice on scheduling alone. Independent diagnostics cannot be compressed into these bits.

## Checks

Python 3.13.12. Run nice -n 15 python3.13 -B test.py and small.py. The independent adaptive recursion matched 53,361 type parameter cases through length 20 in 129,171 states and 405,720 branch terms. Worst weight checked at 10,415 budget triples through length 30. Actual small greedy covers through length eight made 210,036 center-input checks. At length eight with one error each the strongest weight ratio is 70/17 and the simple separated construction takes 30 centers. These bounds leave open a small-family feedback advantage at zero rate. Next study the critical symmetric budgets without hiding sublinear advice in the asymptotic rate.
Evidence manifest SHA-256 201d1162990a31532b80bf6f494f8f1a2113adf3e7ce8d382c4946ca126b238d.
