# A reliability exponent coupling diagnosis and execution

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence efcc669399f84da40fbc3f95395183d8d813dd379562c1f2d46844fc67a10833. F380, L=floor(αn) with α>0 independent diagnostic draws before the n first execution probes. Second capacity floor(ny), .2<y<.9. Regime i gives label probabilities P_i, .8 for i and .1 for each other label, for scouts and execution lists alike.

Let I(x) be the supremum over s≥0 of

    sy − x log(.8+.2 exp(s)) − (1−x) log(.1+.9 exp(s)).

Set C_1=0, C_2=−log(.1+2√.08), C_3=−log(.6). The optimal limit of −log joint failure divided by n is

    E = min_{k=1,2,3} [α C_k + I(1/k)].

## Proof

After a diagnostic histogram q, consider allocating singleton first probes in fractions x_i to label i. As in F379, untouched and double-probed pairs can be replaced by two singleton probes without raising the demand for certain completion. Whenever demand exceeds capacity, even a policy told the regime has conditional chance of error at least .1. Hence optimizing the overflow probability changes the best possible failure by at most a constant factor.

Conditional demand in regime i sums two groups of Bernoulli variables of parameters .2 and .9 with group shares x_i and 1−x_i. Its strict upper-tail exponent is I(x_i), continuous, convex and nondecreasing. Indeed binomial type counting minimizes the weighted sum of binary divergences over weighted success fraction ≥y. Exponential tilting gives the display, using zero price if the mean already reaches y. Rounding counts upward to satisfy strict overflow costs at most O(log n) in log probability, since y<1 and the parameters are bounded away from zero and one. The same [type counting](https://drops.dagstuhl.de/storage/00lipics/lipics-vol151-itcs2020/LIPIcs.ITCS.2020.51/LIPIcs.ITCS.2020.51.pdf) on diagnostic histograms gives the limit

    min_q max_(x in simplex) min_i [a_i + I(x_i)],    a_i=α D(q || P_i).

Polynomially many types and continuity on compact domains justify replacing grids by simplexes. The allocation may depend on q.

For each k take q proportional to the geometric mean of k distinct P_i. Their divergences all equal C_k by symmetry. One of the k allocations is at most 1/k. This proves the upper bound on E. Conversely let t exceed the best score for a fixed q. The indices S with a_i<t need more than one unit of total allocation to meet t. If one index alone cannot reach t, the k=1 bound already applies. Otherwise one can distribute one unit among S without exceeding any of their individual required amounts. All scores on S are then ≤t. Averaging and applying Jensen gives t≥α C_|S|+I(1/|S|), since average divergence is C_|S| plus divergence from the normalized geometric mean. Sol joint381 independently gave this argument. The proof supplies a constructive rule by assigning each deficient regime the minimum share it needs to reach a trial exponent.

## Equal lists are insufficient

Suppose the two-way term wins and .55<y<2/3. Perturb the symmetric pair tilt toward its first regime, reducing its divergence and slightly increasing the second's. Splitting equally over that pair now fails to achieve E because the first score drops. Omitting either regime also fails since both diagnostic prices remain below E by strict positivity of I(1/2). Serving all three equally gives I(1/3)=0 and fails as well. Thus even adaptively choosing how many posterior leaders to serve equally can lose exponentially. This condition includes α=1/8,y=.6.

Python3.13.12 -B offline.py reproduces first.txt. Exact overflow counts for all sorted diagnostic types and all sorted singleton allocations in eight settings. Matching larger allocations with larger likelihoods is optimal by rearrangement. At n=192,L=24,y=.6 the best equal-list overflow is about 2.062 times optimum. This is overflow, not the exact finite guessing error. Limiting rates for display use floating bisection (the printed near-zero I(1/3) equals zero analytically). 1156464 structural units including replay. Inference unknown. Next remove symmetry and seek a dual characterization of joint reliability.
