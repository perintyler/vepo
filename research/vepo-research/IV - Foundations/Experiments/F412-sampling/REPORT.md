# A worker's measurement model can dominate the capacity law

Saved 0000cc309fc0b4066a59bdc600cb4dbef0c5507a765eb16ff2ee6dee57d84bae, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence cd179a7bb11b599a26b51657eb4233d25c6227328ee8431ca50a50b80d3f6561. F400's split construction, now t_i=1/4+(2i+1)/(16N), i=0..N−1 and h=1/(32N). Identify the unknown candidate with probability at least 2/3 for each input. Compare three hypothetical telemetry interfaces, with fresh independent samples.

* A replacement reading with its reference state takes Θ(N²) observations.
* A signed optimal score with independent additive standard Gaussian noise takes Θ(N³ log N) nonadaptive observations.
* With arbitrary feedback those same noisy scores take Θ(N³) observations.

These are model separations, not empirical assumptions about Vepo noise. The score problem is a constrained instance of [one-sparse adaptive sensing](https://arxiv.org/pdf/1111.4646). The new connection here is deriving the sensing budget and attainable coordinate probes from decision menus, then comparing the raw observations that define the same diagnostics. Gaussian noise is a stipulated service model for score estimates. No simulation between the interfaces is asserted.

## Raw observations

Under the uniform reference state distribution, let a match mean state one and reading one or state zero and reading two. The match probability is exactly t_i. Hoeffding concentration and nearest rounding give the upper bound for N equally spaced possibilities. Adjacent candidates have one-sample KL divergence O(1/N²) by the Bernoulli bound (the additional label conditional on match has a fixed law). Testing them with constant advantage needs Ω(N²) by Pinsker. Discarding the state and observing just the reference reading gives a fair coin independent of i.

## Noisy scores

By F399 any legal mean vector y across candidates is nonnegative and sums to at most h/2, hence has squared norm O(1/N²). The menu max(t_i,x) under uniform prior gives exactly μ=h/4 on candidate i and zero elsewhere. With fixed tests, average KL to a common zero-mean Gaussian transcript is O(T/N³) over the N hypotheses in T observations, also conditional on test-design randomness. Mutual information is bounded by this average. Fano requires order log N for constant success. Conversely sampling each singleton O(log N/μ²) times makes the sample mean cross the midpoint in the wrong direction with probability below 1/(3N). Take the largest mean.

For feedback let M be worst expected queries. Stop after floor(12M) queries and declare failure if unfinished, losing at most 1/12 success by Markov. Only now introduce a zero-mean reference law P₀, including the policy tape and padding stopped runs. The KL chain rule gives

    Σ_i KL(P₀ || P_i) = E₀ Σ_t ‖y_t‖² / 2 = O(M/N²).

Averaging Pinsker for the disjoint decisions gives 7/12−1/N≤O(√(M/N³)). This proves necessity, including for policies with no stopping guarantee on the fictitious null. Sol samples412 independently supplied the truncation step. The same truncation works for a random nonadaptive test count independent of observations.

For sufficiency run a knockout tournament. In round j starting at one, sample each survivor 4(j+2)/μ² times, pairing candidates and advancing larger means, with one possible bye. A comparison involving the true candidate errs with probability ≤exp(−j−2) by Gaussian tails. Summing gives <1/3. Since there are ceil(N/2^(j−1)) survivors, total cost is O(N/μ²). This strategy spends more effort on later comparisons while the number of candidates falls.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact hinge isolation, adjacent divergence bounds and deterministic upper tail budgets for the two strategies. No stochastic timing or estimated error rates. At N=1024 sufficient sample counts in units of N/μ² are 31.890625 for the tournament and 104 for fixed sampling. 216752 units with replay. Inference unknown. Next derive the sharp price of a limited number of opportunities to reassign workers.
