# The value of feedback under uncertain delivery

Consider n rows, each with a specified set of r≥2 providers, or no offer. Each purchase reveals whether the provider delivers all promised attestations. A row is protected if all its providers deliver, appropriate when at most r−1 delivering providers can be wrong. Delivery risk and truthfulness are distinct. With at most k purchases let A and F be the best adaptive and fixed expected gross savings, respectively, measured by F209's C(t)=B(n)−B(n−t) for t protected rows, B(j)=binom(j,2). Assume F>0.

With independent common delivery probability p>0 and distinct offered sets, the sharp supremum of A/F is

    p^(1−r).

Two purchase waves already approach it. With only pairwise independence for r=2,p=1/2 the sharp supremum is four, versus two with full independence. With only these marginals it is unbounded. This is a complementarity model. The [stochastic monotone submodular adaptivity theorem](https://arxiv.org/abs/0908.2788) has different hypotheses. Acquiring the first provider of a set may have zero immediate benefit while acquiring the last one has strictly positive value.

## Upper bound for independent delivery

Let M be the largest number of offered rows induced by a size-at-most-k team ignoring delivery. When a provider is bought, consider the h rows whose other providers have already delivered and for which this provider is the last one needed. Their contribution is h times a fresh Bernoulli bit. These sets are disjoint over time and their sizes sum to at most M on every trajectory, since every counted row is fully purchased.

With m unused opportunities and t protected rows the expected terminal utility is at most the expectation of C(t+Bin(m,p)). Prove by backward induction in remaining purchases, allowing unused opportunities. Stopping satisfies it by monotonicity. For a purchase apply the induction hypothesis using m−h opportunities after the outcome. Conditional on any value of an independent Bin(m−h,p), replacing h times the fresh bit by Bin(h,p) preserves the mean and reduces the variance. C is quadratic concave, so this can only increase its expectation. Thus

    A ≤ p(n−1)M − p² B(M).

For a fixed team inducing M distinct offered sets, each completes with probability p^r, and any two complete jointly with probability at most p^(r+1). Expand C(t)=(n−1)t−B(t). The fixed value is at least p^r(n−1)M−p^(r+1)B(M). The claimed ratio follows.

Identical repeated offers of the same uniform multiplicity obey the same proof by taking one opportunity per bundle and utility C(weight times successes). For arbitrary multiplicities the adaptive bound above still holds. The fixed lower bound loses at most (p^r−p^(r+1)) times the number of pairs of identical induced rows. This yields the same asymptotic ratio bound for maximum multiplicity o(n) at fixed p<1. The exact arbitrary-multiplicity case is unresolved here. Sol parallel_offers showed why replaying the adaptive terminal team independently need not give a termwise proof, see review.md.

## Matching lower bound

Use h disjoint groups. Each has r−1 common providers and k=h² private providers, with one row per private provider together with its group's common set. Set n=hk. Buy all h(r−1) common providers first. If any group succeeds, spend the remaining k−h(r−1) purchases on private providers of one such group. The event has probability 1−(1−p^(r−1))^h. On this event expected hits equal p times remaining purchases, and C(t)≥(n−k)t for t≤k. A fixed team induces at most k rows, hence expects at most (n−1)p^r k. Taking h large gives the stated supremum.

## Dependence

If every required set completes with probability p^r, a fixed team inducing M has expected utility at least p^r C(M) by the chord from zero to M, even for repetitions. Adaptive utility is at most C(M). This gives four at pairwise independence for pairs of fair bits.

For sharpness use N=2^h−1 providers indexed by nonempty subsets of h independent fair bits. Each reports their parity on its subset. Distinct providers have independent pairs of outputs. Give every pair of providers a row, n=B(N), and let k=2^floor(h/2). Buy the h singleton providers to determine all outcomes. Except on the all-zero seed there are (N+1)/2 successes, so fill the remaining budget entirely with successes. Adaptive utility is at least N/(N+1) times C(B(k−h)). A fixed team earns at most (n−1)B(k)/4 in expectation. The ratio tends to four.

With only marginal probabilities fixed, use m=2^h disjoint pairs indexed cyclically and h extra providers without offers whose observed delivery bits give the binary digits of a uniform index s. For pair j let d=(j−s) mod m. Its first provider delivers when d is even and its second when d=0 or d is odd and greater than one. Both have marginal one half. Only pair s completes. With h+2 purchases adaptive search protects one row for sure and fixed search succeeds with probability at most floor((h+2)/2)/m. The signals require genuinely observable outcomes, including for providers with no row offers.

## Checks and limits

Run python3.13 -B search.py for exact adaptive dynamic programming versus all fixed teams on 750 seeded small graphs and hypergraphs at p=1/2, with and without repetitions. The bound passed on simple inputs. No tested repeated case exceeded the simple ratio. Run examples.py for the explicit lower-bound sequences and pairwise checks. At h=1024 the star construction gives certified ratios above 1.996, 3.988 and 7.968 for r=2,3,4. These are formulas, without materializing the large panels. Counts 237750+3926 guarded states or instances, excluding local set operations. Inference unknown. No empirical assumption about real provider delivery rates.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 26a769b20e2338d62a81994eb223dd24593b9d004ba705c373ebd1ffd7e6a3a9.

Next ask how little dependence can amplify feedback. Can distributions indistinguishable by every affordable calibration experiment still induce opposite purchasing decisions?
