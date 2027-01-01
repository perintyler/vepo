# Statistical cost of incomplete team records

In each independent episode observe up to d binary productivity coordinates of one random vector. Indices may depend on earlier answers, including those from this episode. There is a common unknown distribution, no response errors, and no change in the world due to observation. The payoff of a team is the probability it contains at least one productive member.

For fixed error 1/10 and confidence 2/3, in the regime C√k≤d≤k for a sufficiently large absolute C, the minimax **log number of episodes** is

* Θ(k/d) to estimate one fixed k-team on k candidates.
* Θ(k/d + log k) to choose a k-team among 2k candidates within additive regret 1/10.

For bounded k/d interpret the first bound as log(1+episodes). Estimators and searches here are information-theoretic. A separate bounded estimator makes half coverage practical. Partial sampling never establishes whether named sources were simultaneously readable. The Director's positive retained-value experiment and negative acquisition controls concern different contracts.

## General upper bound

Let N=k or 2k. Draw d independent uniform indices with replacement each episode, reusing a repeated coordinate's outcome. For any given team the hit count J conditional on the full vector is Binomial(d,x), where x is the number of productive members of that team divided by N. There is no assumption of independent productivity. Set n=ceil(√(40N)). Use

    F(x) = [sin(nθ/2)/(n sin(θ/2))]²,   cos θ = 1−2x.

F(0)=1 and 0≤F(x)≤1/(n²x) for x>0. Its degree is n−1. Squaring the normalized sum of n complex exponentials shows it is a convex combination of T_i(1−2x) for 0≤i<n. Expand 1−F in the degree-d Bernstein basis and output coefficient J. Its expectation has downward bias ≤1/40. sampling.py uses the exact identity F=(1−T_n(1−2x))/(2n²x) and degree elevation.

For i≤d/2, coefficients of T_i(1−2x) in this basis are bounded by O(exp(2i²/d)). Here is the argument supplied by an independent Sol reviewer. Multiply T_i((1−z)/(1+z)) by (1+z)^d. Divide its jth power coefficient by binom(d,j). For 0<j<d use Cauchy's integral at radius r=j/(d−j), z=r exp(it), a=2√r/(1+r), u=a|sin(t/2)|. Use the two terms (1±i_unit √z)^(2i) in the numerator of the Chebyshev identity, where i_unit is imaginary. After dividing by (1+r)^d the modulus is bounded by

    (1−u²)^((d−i)/2) (1+u)^i ≤ exp(2i²/d−du²/8).

Since u≥a|t|/π on this circle, the integral is O(exp(2i²/d)/(1+a√d)). The normalized denominator binom(d,j) r^j/(1+r)^d is Ω(1/(1+a√d)) by Stirling. Endpoints have modulus one. This proves the bound. Compare [degree elevation in binomial mixture estimation](https://ramyakv.github.io/MLE_for_Learning_Population_of_Parameters.pdf).

Thus the score range is exp(O(k/d)). Hoeffding's inequality gives constant accuracy from exp(O(k/d)) episodes. Averaging to error 1/40 simultaneously over at most 4^k teams costs a further factor O(k) by union bound. Every team then has absolute error ≤1/20. The same records score all teams. Exhaustive maximization suffices.

## A lower bound allowing adaptive observation

For large k/d take l=floor(c k/d) with sufficiently small absolute c, A=128. Use one or two blocks of size k. As in F14 take nodes p_j=A j²/k for j=1,…,l and

    c_j = −product_{i≠j} [p_i/(p_i−p_j)] / (k p_j).

They satisfy sum c_j p_j^s=−1/k for s=1 and zero for 2≤s≤l by Lagrange differentiation at zero. Nodes are ≤1 in this regime. Event j has mass 2|c_j| with total R≤(2π²/3)/A<.052 from the factorial formula in F14. Activate each block by independent fair coin, except the designated block activates iff c_j>0. Members of active blocks independently succeed with probability p_j. Ordinary mass one has exactly one success uniformly in the designated block. Normalize by 1+R. In the reference distribution use no ordinary success and fair activation throughout.

All inclusion probabilities through order l agree. A monomial involving the designated block and u others changes before normalization by 2^(−u) sum c_j p_j^s on the events, canceled for a singleton by ordinary mass. For higher order s the difference is at most p_l^s since the ordinary contribution vanishes. For a deterministic query tree remove repeated queries and pad with distinct ones. Expand each leaf probability into a product of factors of the form δ_zero(answer)+X_i(δ_one(answer)−δ_zero(answer)), then average. Terms of order ≤l cancel. For fixed s selected times only 2^s leaves can contribute as all other responses must be zero. Thus even with path-dependent indices the transcript total variation is at most

    sum_{s>l} binom(d,s)(2p_l)^s ≤ sum_{s>l}(2e A d l²/(k s))^s = exp(−Ω(l)).

This holds after fixing randomness or conditioning on previous episodes. A coupling pays at most the sum over episodes. In one block the probability of nonempty differs by at least (1−R)/(1+R) from reference. In two blocks the two choices of designated block are each close to the same reference. A team with at most half its members in the correct block earns at most (.5+R)/(1+R), while that block earns at least 1/(1+R). A successful policy therefore distinguishes the alternatives. Constant confidence needs exp(Ω(k/d)) episodes.

Separately, take an unknown uniform k-subset of 2k and let one member chosen uniformly from it be productive per episode. Even full data after m episodes reveal at most m distinct members. Given t revealed, the remaining support is uniform outside those t. Expected coverage by any chosen team is at most t/k+(k−t)²/(k(2k−t))≤1/2+m/k. Regret ≤.1 with probability 2/3 requires expected coverage ≥.6, proving Ω(k). This completes both log bounds. The small-d population obstruction is in F14. The transition at particular constants near √k is unresolved.

## A practical half-coverage rule

General asymptotics hide large constants. At N=64,d=50 the general estimator has score range above 10^12. Instead take a uniform d-subset without replacement of N=2d positions. Let t be the full productive count and Y observed hits. For d≥52 the minimum worst absolute bias over count scores in [0,2] with score zero on zero hits is **e=1/(4d−1)**. Indeed t=1 forces score(1)≥2(1−bias). At t=2 exactly one is observed with probability d/(2d−1). Nonnegative scores give the lower bound.

Use score 1−(−1)^Y h(Y), with h(j)=1−3(j/d)²+2(j/d)³ except h(1)=1−2e and h(2)=1. Then biases at one and two are −e,+e. The following proves the remaining bound for d≥513. Direct integer checks cover 52…512 and expose failures through 51. Pair uniformly and observe an independent random member of every pair. Given s mixed pairs, Y=(t−s)/2+Binomial(s,1/2). Before corrections the signed residual is up to sign the sth forward difference of h at (t−s)/2 divided by 2^s.

* At s≥2 the conditional magnitude is ≤1.5/d² by the second derivative bound and averaging additional differences. At s≥4 it vanishes.
* At s=0 and 4≤t≤2d−4 the probability is ≤3/((2d−1)(2d−3)). The ratio for t to t+2 is (t+1)/(2d−t−1) by counting pairings, so the maximum is at an endpoint. At t=2d−2 use h(d−1)≤3/d², and at 2d use zero.
* At s=1 for 3≤t≤2d−3 the probability is ≤3/(2d−1), with successive ratio (t+2)/(2d−t). Multiply by the derivative bound .75/d. At 2d−1 use the flat endpoint.

These contributions total at most 6/d². For t≥3 the chance of Y=1 is at most 3d/(4(2d−1))≤.4 by the hypergeometric formula. Corrections cost at most .8e+12/d². Hence total ≤e. The smaller-d fallback uses h(j)=1−j/d. Two or more mixed pairs cancel, one gives magnitude 1/(2d), zero gives at most (1−1/d)/(2d−1) for interior even positive t, and the full count cancels.

## Evidence and limits

Compare [Polyanskiy, Suresh and Wu on population recovery](https://proceedings.mlr.press/v65/polyanskiy17a.html). Their random erasure model differs from the hard observation cap with adaptive coordinate choices. Our synthesis uses a bounded probing experiment, the selection obstruction and the separate half-coverage score. No priority claim. Sol stat_audit supplied the Fejér argument and an independent lower route, Sol pair_bound checked constants and endpoint cases. Exact trees checked four policies at each of five orders with eight probes. They test the algebra outside the main asymptotic regime. pair.py exhausts t=1…2d for 2≤d≤512 by integer convolution. first.txt preserves the unfavorable score ranges. Unknown inference costs.

Python 3.13.12, clean 2bb27f6 CLI/MCP, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Saved f5c6823f5dba68d1d22b85989b3b2e829b2c0ff28d5138c71dd2da8f92cd7a94 from ffbba5146f58f31b0f2323ba20d7db3f3f5413430689f0626462570f07e35e71. Scoped cargo fmt, native syntax and eighteen Python tests passed, no Rust tests selected. Under Experiments/F15-samples verify manifest 9ebd347a9f6b60d490109ed15756cf08ce6c4aecb32259db5552e0977c897df3. Use pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B test_sampling.py -v
    python3.13 -B replay.py | diff - first.txt
    python3.13 -B pair.py | diff - pair.txt

Next move from latent episodes to an explicit representation of retained and freshly acquired software observations.
