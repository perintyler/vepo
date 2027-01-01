# Deliberate duplicate work can save communication

There are h tasks. A hidden independent uniform r-subset must all be attempted, h≥r→∞. Every worker makes one draw. Within each of two waves the draws are independent from a common distribution. Choose the first length and distribution ahead of time. A B-bit message from a controller observing the first attempts selects the second distribution, without free side channels. Target probability is any fixed p in (0,1). Fix 0<γ<1 and allow floor(hγ ln r) draws overall. The minimum worst-case public message has size

    B ln 2 = h r^(−γ) [ ln ln r + ln ln ln r + ln(1−γ) + 1 + o(1) ].

This holds uniformly in h≥r for fixed γ. The bound allows any first distribution and any decoding into second distributions. The achievability argument uses a potentially enormous prearranged book of supersets. It does not charge storage, message generation, fanout costs or inference. This is a tradeoff between work and logical feedback. It is not a recommendation to add duplicates in an environment with cheap worker identities.

Let L=ln r, l=ln L, a₀=γL, p₀=exp(−a₀), s=hp₀. At uniform first load near a₀, separately specifying the exact missed set would use about s γL nats. The second wave can instead spread across a much larger set containing the misses, like [approximate membership with false positives](https://doi.org/10.1145/800133.804332). The proof must also rule out policies concentrating first draws on one class to reserve others for later. The exponential moment argument is related to [tilted information in lossy compression](https://www.its.caltech.edu/~vkostina/pdfs/2012KostinaVerdu-lossycomp.pdf). Here the controller chooses how the source is generated as well as how to encode it.

## Upper bound

Put u₀=L−a₀−6l. For sufficiently large r take the larger root D>1 of D=ln(Du₀), so D=l+ln l+ln(1−γ)+o(1). Reserve b=1/D workers per original task for wave two, to rounding. Draw uniformly on all tasks first. By the expectation and negative pairwise covariance of empty indicators the number missed is at most k=ceil(s exp(b)(1+1/D²)) with probability tending to one. The rounding and binomial-to-exponential errors are o(1/D²) in relative terms.

Choose subsets of size t=floor(hb/(L−a₀+l)). A random uniform such subset contains any given k-set with probability P=binom(t,k)/binom(h,k). Here k/t tends to zero faster than any inverse power of L. A book of ceil(P^(−1)·(1+ln binom(h,k))) independent subsets covers all k-sets with positive probability by union bound. Use the index of one containing every miss. Smaller sets can be padded, and overflow can use a default message. In wave two draw uniformly inside this superset. Conditional on a covered miss set, the expected number of hidden tasks still missed is at most

    (r k/h) exp(−(L−a₀+l)+o(1)) = O(1/L).

This tends to zero. If a guarantee on every particular r-subset is desired, public uniform relabeling enforces symmetry. The log book size is at most

    k ln(h/t) + O(k²/t + ln h) = s(D+1+o(1)).

Indeed ln(h/t)=D+o(1) and k/s=1+1/D+o(1/D). The sparse list can therefore be much cheaper than an exact report even when its extra false positives cause substantial wasted work.

## Converse

Condition on public randomness if any. Fill the second budget. Increase each wave to an independent Poisson count with mean larger by h^(2/3). Both counts exceed the original sizes with probability tending to one. Use the original first prefix for the message, with arbitrary fallback on shortage, and include all extra draws in the coverage calculation. Write x_i for the enlarged first load of task i, y_i for the second under a fixed message. The total is at most h a₀+2h^(2/3). First misses M_i are independent Bernoulli with probabilities p_i=exp(−x_i). Conditional on these and the chosen message, the second misses have independent probabilities exp(−y_i).

Put T=sum M_i exp(−y_i). Conditional success probability is at most exp(−(1−exp(−r/h))T), by bounding the probability a hidden subset avoids z remaining tasks by exp(−rz/h) and averaging over second misses. Thus success bounded away from zero requires T≤C h/r with probability bounded away from zero for some constant C. This property holds for the chosen message. We will bound that event for each possible message without conditioning on its selection.

Set λ=p₀D and K=exp(L−a₀)/L². For a task with x=x_i and p'=exp(−x), choose nonnegative c,w independently of its second load.

* For p'≤λ take c=p', w=ln(λ u₀/p').
* Otherwise take c=0 and w=ln(1+λ u/p') with u=u₀+a₀−x.

The following two inequalities are uniform in x,y≥0 for sufficiently large r.

    p'w+c ≥ p₀(1+D)−λ(x−a₀)
    p'[exp(w−K exp(−y))−1] ≤ λy−c + o(p₀).

For the first on the rare branch put z=x−a₀≥−ln D. The left side divided by p₀ equals exp(−z)(1+D+z), convex throughout that range. Take its tangent at zero. On the other branch put t'=p'/λ>1. After division by λ the desired bound is

    t' ln(1+u/t') ≥ 1+1/D+ln D+ln t'.

For 1<t'≤√L the left side is at least ln(1+u₀) by monotonicity in t' and u. The right side is at most l/2+O(ln l). For √L<t'≤L² the left side is at least √L ln(1+u₀/√L), dominating O(l). For larger t' it is at least u−u²/(2t')≥u−O(1) since u≤L. This suffices by u=u₀+ln D+ln t'. The adjustment of u when x is small is important.

For the second inequality on the rare branch, the positive term is at most λu₀ when y≥u₀ and at most λu₀ exp(−L⁴)=o(p₀) otherwise. On the other branch y≥u suffices by dropping the penalty. If y<u, K exp(−y)≥L⁴ p₀/p' dominates w≤λu/p'. This proves both statements.

The weighted sum W=sum w_i M_i differs from its expectation by o(s) with probability tending to one. Each variance is bounded by O(p₀ L³), since on the rare branch exp(−z)(D+z)² is O(D³) for z≥−ln D, and on the other p'w²≤λ² u²/p'. Also s≥r^(1−γ). Independently for each fixed second distribution, the second inequality and 1+a≤exp(a) give

    ln E exp(W−KT) ≤ λ sum y_i − sum c_i + o(s).

On the typical event with T≤C h/r the penalty KT is at most Cs/L². The first inequality bounds E W from below. Markov's inequality now bounds the probability of this intersection by

    exp(−s(1+D)+λ sum_i (x_i+y_i−a₀)+o(s))
        ≤ exp(−s(1+D)+o(s)).

A union over 2^B messages proves necessity. This also gives vanishing success below the displayed threshold by any positive constant times s. No assumption about a decoded membership test enters the converse.

## Checks

Fresh Sol lossy gave the same leading and constant terms with an independent conditional-information route. Its proof sketch motivates the load-dependent cutoff. Inference costs unknown. The present argument uses direct moments. For two unattempted tasks among eight, six four-element supersets suffice by taking unions of two of four disjoint pairs. Six are necessary since each point needs at least three occurrences to meet seven others. With ten further draws uniform on the decoded set, the chance of covering the two is 465751/524288, compared to 511/512 with the exact pair and 284628751/536870912 drawing from all eight. A single block containing the first missing member covers both in only four of the 28 pairs. These are conditional examples.

Python 3.13.12, clean 2bb27f6, base d6036f206787580a4b0f6d8548b43e1579589ecf, unchanged Delta 60c0ad3778275fc9bb6d3c1d26f4b557dfcf8cacf7ba3ab150030a6e8757d594. Manifest bc57c61489c8b95abf5681dfee2320a1e8fdc20838417ad7190a3f1038c03a11. Run python3.13 -B tilt.py. The 4348 charged cases include rescaled inequality checks using asymptotic simplifications for extreme exponents. These are illustrations, not interval proofs. No performance or native runner.

The sharp expansion above fixes γ and does not cover the boundary where the encoded superset barely exceeds the number of misses. What is the interpolation between the exact-list and lossy regimes?

