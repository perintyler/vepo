# A single feedback bit breaks first-wave symmetry

With four required tasks, eight iid draws split into two waves, and a single bit from first attempts controlling the second distribution, a skew first wave gives success **602/729 ≈ 0.82579**. Every uniform-first policy, even with arbitrary second probabilities, achieves at most **27605/33792 ≈ 0.81691**. This resolves the finite gap left open in feedback33. This result concerns a constrained update channel. The full list policy of Foundations Round 10 has a different information budget.

Draw the first task uniformly from two designated tasks and identify the draw by the feedback bit. Draw the other seven times uniformly over the three still needed. Inclusion-exclusion gives the stated success. No assertion of global optimality among skew policies.

## Certificate for uniform first draws

Fix the split a+b=8 and any shared coins. Each message selects one of two second distributions. Independently generate n≥b latent draws per distribution. Sampling b randomly chosen distinct positions from the selected sequence has exactly the desired iid law before conditioning. Give the encoder the two count vectors for free. Conditional on them the b draws are without replacement. For each first missing set choose the better of the two conditional coverage probabilities. Maximize the resulting expectation over both latent count vectors. This is an upper bound, since it dominates the average even for the enhanced encoder. Simultaneous permutation symmetry allows one vector to be sorted. Sorting both independently would lose relative alignments.

For each vector q and subcounts x summing to b, the numerator of the probability is ∏ binom(q_i,x_i) with denominator binom(n,b). Aggregate by support of x and sum over supersets of each pending mask. Every first word has probability 4^(−a). Compare [Diaconis and Freedman on finite exchangeability](https://doi.org/10.1214/aop/1176994663). Coupling samples of indices with and without replacement bounds the excess of this upper envelope over the true optimum by binom(b,2)/n. Indeed for the maximizing pair use their empirical distributions as the actual codebook. The probability of an index collision bounds the error per message uniformly, hence also the error of the maximum. This bound guarantees convergence but is loose at the grids used.

|First length|Grid n|Upper bound|
|---|---:|---:|
|0|ordinary uniform collector optimum|5103/8192|
|1|argument below|<0.815|
|2|20|163859/206720|
|3|14|26097/32032|
|4|11|2283/2816|
|5|11|27605/33792|
|6|11|4533/5632|
|7|11|3003/4096|
|8|11|5103/8192|

At a=1 the uniform law puts equal mass on four possible first symbols. Some two symbols i,j must use the same second distribution after taking an optimal deterministic choice. If its mass on either is at most 1/10, the other history has success at most 7/10 by a union bound. Otherwise, after i, at least one draw is wasted on i with probability at least 1−(9/10)^7. Conditional on the number of nonwasted draws, their law is iid over the other symbols. The optimal probability of covering three symbols in seven or six useful draws is respectively 602/729 or 540/729, by [uniform coupon collection](https://arxiv.org/pdf/1504.03878). Thus the overall gap below 602/729 is at least (62/729)(1−(9/10)^7)/4. Sol skew_review supplied this quantitative argument and checked the relaxation independently.

More generally, if full information yields a unique optimal continuation for each of more positive-probability histories than there are messages, with pairwise distinct optimizers, no such message budget can attain the full-information expectation. For a finite set of histories with continuous payoffs on compact probability simplices there is a strict gap by attainment. This fixed-split observation alone would not exclude a different split from erasing the gap.

## Evidence

The earlier n=14 bound for a=2 was 6659/8008, still inconclusive. Direct hypergeometric subcounts here match the earlier inclusion-exclusion computations on all common latent bounds. All subsets of three small multisets, every first word and 343,640 latent pairs checked with 3,701,832 pending-mask comparisons and 88,005 word or subset enumerations. Run python3.13 -B bound.py | diff - results with pipe failure propagation. Python 3.13.12, no random seed needed. Unchanged private Delta 64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. Inference cost unknown. Evidence manifest ff523c4be55dde3660ee7cf37078178c93fda719b98f8ab5e302dcb6c58434a4. No native or runtime claim.

Next return the conditional-distribution pruning from spectrum32 to real cyclic edit families. The finite scheduler example cautions against assuming a symmetry of an objective necessarily survives interface restrictions.
