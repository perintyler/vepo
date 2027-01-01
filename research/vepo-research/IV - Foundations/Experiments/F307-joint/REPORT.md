# Histories for k simultaneous omissions

Saved 226a25bdc50cd3d3324efbb737c0a55dc8075d9d0307abd355b1df0e48065e96, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b63dcc1de468d1ce88a4f57fc334d6089d538da48b61d8dcef72de986fe66b86.

For 1≤k≤n/2 omissions, the read-once AND/OR problem of F306 admits an O(k log(2k)/ε²) full-history bound, independent of n, at confidence .9. The lower bound remains Ω(k/ε²). Require a known tree and iid full historical rows with independent full support bits. No computational efficiency claim. Estimate the risk of leaving U unobserved by the mean of D_U(x)=f(x with U set to one)−f(x with U set to zero). This is ambiguity, including interactions between missing observations.

## Cost of limiting candidates

Flatten and suppress unary gates as in F306. Pick any L≤N bottom gates. If L=N use every leaf. Otherwise admit their leaves and for each selected gate one fixed leaf anywhere in a sibling subtree. If L≥4k these candidates include some k omissions of risk ≤k(4/L)^(1/3).

To see this add one omission at a time. For j<k already chosen consider the two restricted formulas fixing them to zero and one. Let r be the minimum sum of the two pivotal probabilities over unused candidates. Adding a minimizer increases risk by at most r since the two extrema move in opposite directions by amounts bounded by these respective pivotal probabilities.

Discard ≤j touched bottom gates. For each untouched selected gate v write p for its probability of being neutral to its parent and q=1−p. These are unchanged in the two formulas. Let I₀,I₁ denote the respective external pivotal probabilities of v. As in F306 multiplying the inequalities from two of its leaves gives (I₀+I₁)² q≥r². If p≥r/2, then (I₀²+I₁²)pq≥r³/4. The sum over untouched gates of these projection variances is ≤1/2 by orthogonality in each formula.

If p<r/2, every unused leaf in any sibling subtree has summed pivotal probability ≤2p<r. In particular the designated representative must have been omitted. Two exceptional gates cannot share a parent or have nested parents since one of the untouched gates would lie in the sibling subtree of the other. Hence the representatives are distinct and at most j such gates occur. Sol two307 supplied this counting observation and the necessity of using sibling subtrees and contracting unary gates. Thus (L−2j)r³≤2, proving the assertion. This construction deals with joint changes without assuming subadditivity of risk.

## Trace growth

For the chosen candidate pool the number of different ambiguity label vectors on any m≥1 rows is at most (C L k m)^k. For L<N use a list for each selected bottom gate and singletons for other representatives. For L=N partition the internal tree into singleton branching gates, singleton bottom gates and maximal chains of gates with one internal child. There are O(L) pieces by contracting the chains. List the directly attached leaves for each piece from top to bottom, breaking ties by fixed order.

A leaf is absorbing if zero at AND or one at OR. In each row mark the first k+1 absorbing leaves of each list, or all if fewer. For each omission record the list, parent type and position relative to all the marks from the m rows, including equality. Order the k records by list and position. This gives the claimed count. To evaluate either restriction, find the first surviving absorbing leaf in each list, including newly absorbing omitted leaves. The marks suffice since at most k original blockers can be deleted. The first blocker sets the piece output regardless of deeper gates. If none survives, a chain transmits its child, a singleton combines its internal children with neutral leaves. In the truncated case all other gates and leaves are fixed per row. These records therefore determine both extrema.

## From traces to regret

For completeness here is a localized bound in the style of [local Rademacher complexities](https://arxiv.org/abs/math/0508275). For any distribution, including empirical ones, any t-separated family in disagreement probability has log cardinality ≤C k log(C L k²/t), 0<t≤1. Indeed for M≥2 members a sample of ceil(3 log M/t) separates them with positive probability by a union bound. Substitute in the trace inequality and absorb log((log M)/k) with log z≤z/2 for positive z. A maximal packing is a cover.

Write P for population, P_h for empirical, and Z_a=sup |(P_h−P)D| over our events PD≤a. Then

    E Z_a ≤ C [sqrt(a d_a/h) + d_a/h],    d_a=k log(C L k²/a).

To verify, replace P by a ghost sample via Jensen and randomly swap corresponding rows. Triangle inequality bounds the result by twice the expected supremum of absolute signed empirical sums divided by h, with independent fair signs. Given the sample put R=sup P_h D for the same subclass. Start with zero and chain through disagreement covers inside that subclass of radii R·4^(−j), j≥1. Successive approximants differ on at most C h R·4^(−j) entries. A finite maximum of M signed sums of squared norm at most v has expected absolute maximum ≤sqrt(2v log(2M)) by the exponential moment bound. Count pairs by the product of cover sizes and sum the geometric series with sqrt(1+j) factor. This gives C sqrt(R k log(C L k²/R)/h), zero when R=0. Chaining terminates once covers separate all sample vectors. Concavity, E R≤a+E Z_a and monotonicity on [0,2] of x log(C L k²/x) for large C give E Z_a≤C sqrt((a+E Z_a)d_a/h). Solve the quadratic.

Set L=min(N,ceil(256(k/ε)³)) for 0<ε<1 and a=min(1, k(4/L)^(1/3)). The best candidate risk is ≤a (trivial if a=1), and truncation adds at most ε/4. Put A=max(a,ε). Then L≤C(k/A)³, so d_A≤C k log(C k/A). For h≥B k log(2k)/ε² the bound on E Z_min(4A,1) is ≤C ε/√B for B≥1, using bounded A log(1/A) and ε≤A. Require this deviation ≤ε/4. To exclude higher risks use shells (2^j A,2^(j+1) A] for j≥2 with 2^j A<1, clipping upper endpoints to one. Require deviations ≤2^(j−1) A there. By Markov and the displayed bound their combined failure probability is at most

    C [sqrt(d_A/(h A)) + d_A/(h A)] ≤ C'/√B

by summing geometric series and ε≤A. Thus for large universal B total failure probability ≤.1. Higher shells cannot win empirical minimization. The remaining regret is at most twice ε/4 plus truncation. This proves the claim.

## Tests and remaining gap

Run python3.13 -B offline.py to reproduce first.txt. Enumerated all ordered flattened trees through five inputs and every fifth at six. On all assignments and omission sets up to half the leaves, equal single-row records always produced equal extremal outputs (254176 panels). Also checked the two-restriction cubic inequality for the indicated j=0,1 cases on exact skew priors, including 60 applicable extension panels. The larger-scale truncation and sample bound are analytic. First pass 524920 structural units, reserve two more under 1700000. Inference unknown. It remains to close the log(2k) gap or exhibit a family requiring it.
