# Independent paper challenge for margin39

For a uniform population of T=2N indexed occurrences and path multiplicities at most two, let k be the number of singleton pairs' worth of mass, so there are 2k singleton paths and N−k doubleton paths. For T>2, put A=(1−2/T)^b and a=R−1. The marginal is
[
M_b=\sum_j p_j(1-p_j)^b=A(1+a k/N).
]
This is the probability that the next agent's path was absent from all b independent histories. It is an unconditional forecast. Conditioning on a supplied history would change the model.

For 0<ε<1, define L=(1+ε)/(1−ε). The worst-case number of discovery probes for success probability at least 3/4 is exactly zero when a≤L−1. Otherwise, up to absolute constant factors, it is
[
\min\{N,; a\min(1,a)(1-\varepsilon)/\varepsilon^2\}.
]
The factor 1−ε can be absorbed for ε bounded away from one. It matters for a bound uniform over the full accuracy range.

## Upper bound

At the zero-probe boundary, the permissible relative-error intervals for all k overlap, with (1+ε)A a valid common estimate. Above the boundary, independently sample uniform occurrences, and let X indicate a singleton mass. Its mean is p=k/N. The relative variance of the average-based forecast after q probes is
[
\frac{a^2p(1-p)}{q(1+ap)^2}
\le \frac{\min(a^2,a)}{4q}.
]
The bounds follow separately from p(1−p)≤1/4 and 4ap≤(1+ap)^2. Chebyshev gives the claimed rate for L<8, where 1−ε is bounded below.

For L≥8, on an event of probability at least 3/4, the sample mean h satisfies |h−p|≤2√(p/q)≤p/2+2/q. Thus p lies between l=max(0,h/2−2/q) and u=2h+4/q. Since u≤4l+12/q, taking q≥12a/(L−1) makes (1+au)/(1+al)≤L. Return A(1+ε)(1+al). On the stated event this falls in the relative-error interval for every p in the confidence interval. This sample count is of the claimed order for L≥8. Alternatively, exact enumeration can probe every occurrence, costing at most 2N. Enumeration can skip occurrences already covered if the response identifies them, but that ability is immaterial to the bound.

## Lower bound

Use N known addresses with two suffixes each. Read a common full address prefix from every vector. At selected addresses read the suffix as a predicate, giving two singleton leaves. At the other addresses stop, giving one doubleton leaf. Assign stable labels canonically by the local path. The entire response then reveals only the queried address's split bit. A second suffix query for the same address gives no new information. This construction works for arbitrary N by using N distinct addresses and restricting the uniform occurrence population to them. If a different definition requires the uniform population to be the entire Boolean cube, use power-of-two N.

Choose uniformly among k-element split subsets. Even adaptive fresh-address probes then see a sample without replacement. A worst-case q-probe algorithm can be augmented to q fresh-address probes for q≤N, so bounding the total variation of the ordered split bits bounds that of the original transcript, including independent algorithm randomness. If two normalized marginals have ratio strictly above L, their acceptable intervals are disjoint. A uniformly successful estimator must then distinguish the corresponding transcript laws with total variation at least 1/2. This also proves the necessity of the strict zero-probe boundary using k=0 and k=N.

For ε≥1/128, test k=0 against d=floor((L−1)N/a)+1, which lies in [1,N] by the strict boundary. Until it sees a split, an algorithm gets precisely the all-merged response sequence. By a union bound under the d-subset prior, q fresh probes see a split with probability at most qd/N. The resulting lower bound Ω(N/d) is Ω(min(N,a/(L−1))). For ε≥1/128 and a>L−1, this is within absolute constant factors of the stated expression. Keeping the floor plus one is essential to handle both the strict separation and a one-split alternative.

For 0<ε<1/128, bounded N or bounded a/ε can be handled by the one-probe lower bound. For the rest take N≥16 and a/ε≥128, and set
[
k=\max\{1,\lfloor N/(4\max(1,a))\rfloor\},\qquad
d=\lfloor (L-1)(N/a+k)\rfloor+1.
]
The two alternatives k and k+d have disjoint relative-error intervals. Here k+d≤N/2, using L−1≤3ε, εN/a≤N/128, k≤N/4, and N≥16.

For q≤cN, stop the experiment if the observed split count exceeds k/2. Under the k-subset law this has probability at most 2q/N, by Markov applied to the count after q fresh queries. At every non-stopped common history after i probes, with s observed splits, the conditional Bernoulli parameters are (k−s)/(N−i) and (k+d−s)/(N−i). For i<q≤N/4, the second is at least k/(2N) and at most 2/3. The one-step KL in the k-to-(k+d) direction is bounded by the Bernoulli chi-square divergence, at most C d²/(Nk) for an absolute C. The stopped KL is therefore at most Cqd²/(Nk), and Pinsker bounds the stopped total variation by its square root times a constant. To pass to full transcripts, their total variation is at most twice the stopped total variation plus twice the k-law stopping probability. Indeed the stopped transcript determines whether stopping happened, so its variation also bounds the difference of stopping probabilities, and the full transcript agrees with the stopped transcript off the stopping event. Taking sufficiently small absolute c in q≤c min(N,Nk/d²) forces total variation below 1/2.

If a≤1, k is of order N and d=O(1+εN/a), giving Ω(min(N,a²/ε²)). If a≥1, k is of order max(1,N/a) and d=O(1+εN/a), giving Ω(min(N,a/ε²)). These bounds include the integer regime where d=1. For a fixed ε and T growing, R of order T suffices for a linear lower bound, and R=o(T) gives a sublinear upper bound. In particular, writing b=cT log T for fixed c>0 gives R=T^{c+o(1)}. The phrase “at b=Θ(T log T)” alone leaves open c<1, where linear complexity does not hold.

## Edge cases and scope

At a=L−1 the endpoint intervals touch, so equality belongs to the zero-probe regime. For b=0 the marginal is always one. For T=2 and b>0 the marginal is zero if merged and 2^{−b} if split, so one probe is necessary and sufficient for 0<ε<1. For ε≥1 the zero estimate suffices. For ε=0 and a>0, the same stopped argument with d=1 yields Ω(N), and enumeration gives O(N). The bounds charge discovery probes and assume canonical labels carry local path information. Arbitrarily helpful globally encoded labels could make particular oracles easier, but the lower bound uses admissible local labels. Unknown costs include model usage and elapsed time. No computational runs, external searches or novelty checks were performed.
