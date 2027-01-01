# The synchronization cost of opaque reuse

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Parallelize blind199. All work mandatory. Probe any row for B≥1 and learn and serve its entire hidden class or get unsupported for this row alone. Native completion costs one per row, with no sharing information. Up to R≥1 synchronous probe rounds. All probes submitted together pay, including duplicates in one class. Between rounds arbitrary feedback permitted. An oblivious adversary chooses a partition of N≥B labels including possible unsupported rows. OPT pays min(B,s) per size-s serviceable class and one per unsupported row.

## Theorem

Let f=(N/B)^(1/(R+1)). The optimal worst-case expected cost divided by OPT is, with absolute constants uniform also in R,

    Θ( f / min{ R, 1 + ln f } ).

The lower bound holds even when told the histogram. The upper uses no histogram. At fixed R the exponent is 1/(R+1). A uniform constant requires and suffices with order log(N/B) rounds as N/B grows. At N≤B pure native is optimal. [Agarwal, Assadi and Khanna](https://arxiv.org/pdf/1810.13351) obtain power-law tradeoffs for stochastic submodular cover with independent item realizations and within-round ordered threshold stopping. Here outcomes are correlated by hidden membership, completion has a deterministic native option, simultaneous duplicates pay and the comparator knows the realization. The proof below identifies the extra logarithmic or round divisor for this model.

## Upper

For f>1 choose h=min(R,ln f) and g=f exp(h/R). Draw one common phase U uniformly in [0,h]. Assign iid uniform priorities to labels independently of U. In round j=1..R probe all still unknown labels with priority in (p_{j−1},p_j], where p_0=0 and p_j=g^j exp(−U)/N. The endpoint p_R is at most 1/B and at least 1/(Bf). Rejections are never attempted again. Finish natively. Unsupported and small classes s≤B pay ratio ≤1+B p_R≤2 in conditional expectation.

A heavy class of size s>B contributes conditional ratio

    sum_j s(p_j−p_{j−1})(1−p_{j−1})^(s−1) + (s/B)(1−p_R)^s.

This finite identity is one Lean candidate. Any row probed needs its own priority in the interval and all others above the previous cutoff. First term j=1 averages at most g(1−exp(−h))/h. For j≥2 change variables z=p_{j−1}. Each average integrates s(g−1)(1−z)^(s−1)/h over its phase interval. Those intervals are disjoint up to endpoints since h≤ln g. The sum is at most (g−1)/h. The final miss term averages at most f/h by using 1/p_R≤Bf in the integral of (s/B)(1−p_R)^s dp_R/(h p_R). It is also at most f since s p_R exp(−s p_R)≤1. For h≥1 these bounds give O(f/h). For h<1, h=ln f and g≤exp(2h), so the sum is bounded. Average by informed-cost shares.

## Lower with sparse sizes

Both lower constructions have only serviceable classes of size at least B. Uniformly permute membership. Native yields no information, so postpone it. Ignore probes to covered rows and repeated labels, and condition on all previous observations and the chosen batch size q. Remaining labels have a uniform assignment. No policy can bias its sample toward an unknown particular class.

For f≥8 take R+1 classes. Sizes floor(B f^i) for i=1..R, plus all remaining labels in the largest class of size ≥N(1−1/(f−1)). Among any subset the mass outside its largest is at most 4/f times its largest by geometric summation and rounding. In any round the probability to hit anything other than the largest remaining class is at most 4q/f. Sum conditionally. If the expected total probe count is ≥f/8 the cost is already Ω(Bf). Otherwise with probability ≥1/2 at least one class remains because only one was hit per round at most. Remaining native cost is then ≥Bf/2. Divide by (R+1)B. Sol independently gave this sparse argument via a first exceptional hit.

## Lower with dense sizes

Take K=floor(log₂(1+N/ceil B)) classes with sizes ceil(B) times powers of two starting at one, adding leftovers to the largest. Any remaining subset, ranked from largest at rank zero, has relative frequencies at most 2^(−i) at rank i. A size-q batch therefore hits in expectation at most

    sum_{i≥0} min(1,q 2^(−i)) ≤ log₂(1+q)+3

distinct classes. This bound is insensitive to gaps left by unusually fortunate previous probes. It is a second Lean candidate. If k remain at the end their native cost in probe units q_final is at least 2^k−1. Sum the conditional bounds and use concavity across randomness and R+1 stages. With T expected total cost in probe units,

    K ≤ 3R + (R+1) log₂(1+T/(R+1)).

As K≥log₂(N/B)−2, T≥(R+1)(f/16−1). For f≥32 divide by K≤1+(R+1)log₂ f to obtain Ω(f/(1+ln f)). For bounded f use the floor of one. Taking both constructions gives the stated order. Randomization of the instance only lower bounds worst-case fixed assignments. Sol also suggested random phase over a full geometric interval at growth (N/B)^(1/R). Shortening the phase to min(R,ln f) keeps the endpoint and first-round penalties bounded in both difficult regimes.

## Finite results

Replay nice -n 15 python3.13 -B test.py all with Python 3.13.12. 204242 vector transitions and 369513 scalar policy evaluations. Exact rational DP with known histogram chooses q by enumerating multivariate hypergeometric outcomes of uncovered labels, paying all q, removing hit classes, and charging native for sampled unsupported labels. Uniform label sampling attains this value against every permutation. Controls include singleton-only and one giant class. With B=1, sizes (4,16,64), one through three rounds yield optimal ratios 4.41037, 1.83433, 1. The phase policy by 256 midpoint quadrature gives 6.14144, 3.56667, 2.39069. With one class of 64 even a single probe suffices when given the histogram while one-round phase averaging gives 13.74747. The uniform asymptotic policy can be wasteful on finite friendly inputs. Grid estimates are numerical and no timing is claimed. Next seek a schedule approaching the fully sequential minimax constant at logarithmic depth.
Evidence manifest SHA-256 2f50ab1ed29acebc9cd692d71436c926c6bd0a62a325d64b53f877d4b18e9864.
