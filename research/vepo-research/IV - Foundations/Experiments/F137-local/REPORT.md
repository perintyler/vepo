# A trial may share each input arbitrarily often

Use the F135 model. Trial i returns an adverse flag X_i depending on prescribed independent random sources in S_i, including private noise. The observer knows the incidence structure and sees every flag. Under the null every flag has marginal q, under the alternative all have marginal at least p>q. Otherwise the maps are arbitrary on either side. Let M be the maximum sum of nonnegative trial weights subject to total weight at most one at each source. Merge inputs with identical sets of users into one vector-valued input. Let d=max |S_i| after merging.

**Theorem.** Suppose p→0,

    ln(d+1)=o(√ln(1/p)),   q/p→r,    M(p−q)²/p→c∈(0,∞).

Then the randomized minimax maximum error tends to

* the minimax error for Poisson(rt) versus Poisson(t) for r<1, t=c/(1−r)²,
* Φ(−√c/2) for r=1.

No bound on the number of users of a source is needed. This includes graphs of bounded intersection degree D, since then d≤2^D. Arbitrarily large connected components are allowed. F136 shows that removing every restriction can change the answer.

## The lower bound

F135's fractional-cover construction supplies the two simple laws. On a source interval whose length is the optimal cover weight, use a Poisson process at rate −ln(1−x) for x=q or p. Let each trial look for a point in predetermined portions of total length one among its available sources. Even observing all points yields just the total count for rate inference, with means M times these rates. This implies the stated lower limit by the Poisson and normal comparisons in F133. In the local case the mean difference is M(p−q)(1+o(1)) by the mean value theorem, even when p−q is arbitrarily small.

## Sparsify the observation plan

Set L=ln(1/p), K=ceil(√L). There exists a multiset of N=(1−o(1))KM trial copies with at most K copies incident to each source, hence closed neighborhood size ≤D'=Kd in the trial intersection graph including copies. Each copy uses the same flag as the original. No assumption of independent copies is made.

To see this, choose α→0 with α²K≫ln(d+1) and α²K→∞. Round (1−α)K times each optimal weight independently to an adjacent integer preserving its mean. Delete copies touching any source whose load exceeds K. Conditional on any positive rounding at a given trial, the expected load at a given incident source changes by at most one and the other rounding coins remain independent. Their sum has mean at most K. The exponential moment bound for Bernoulli sums gives overload probability exp(−Ω(α²K)) uniformly, by Markov at tilt α/4 and exp(u)−1−u≤u² for small u. Thus the expected fraction of the initial expected weight lost is o(1) by a union bound at each trial. Some realization has the desired size. Fix it before seeing flags.

Use only the selected copies. Denote by G their intersection graph. It is a dependency graph even for distinct collections of vertices, since nonadjacent collections have disjoint latent inputs. The product moment bound from [Wang et al.](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) used in F135 applies with weight 1/K per copy, including repeated flags. For increasing tests it suffices to work at common probability x=q or p. Any excess alternative rates can be thinned using one independent private coin per original trial and copying the result.

## Rare clusters

First suppose M p≤exp(√L). Take η→0 so slowly that

    η L ≫ √L (1+ln(Kd+1)),

possible under the assumption. Let H=ceil((1+η)K). Call a configuration invalid if any connected component of flagged vertices fails to be a clique or has more than H vertices. Reject immediately on invalidity. For valid configurations, independently retain each flagged component A with probability |A|/H. Use an increasing randomized threshold on the count retained, specified below.

The rejection probability is increasing in the observed flags. An invalid configuration contains a flagged induced three-vertex path or a flagged clique of size H+1, so stays invalid. Adding a vertex between valid configurations cannot merge two existing components since the resulting component would not be complete. Thus a coin probability can only increase, or one component is born. The assertion is stochastic and does not require a fixed coupling of all the coin identities.

Uniformly at either exact marginal x, the probability of invalidity is bounded by

    N (D')² p² + N (D')^H p^((H+1)/K).

The endpoints of an induced path are independent. For each candidate clique, Hölder gives the second bound using weight 1/K on every vertex. The first term is exp(−L+O(√L)), and the second at most exp(−Ω(η L)). In particular either error is negligible even multiplied by exp(O(√L)).

For analysis count retained valid components even in globally invalid configurations. Use independent uniforms attached to their least-indexed vertices. These leader indicators are determined within distance two. A flagged leader candidate and its flagged neighbors must form a clique of allowed size with no other flagged neighbor of that set. Consequently the indicators have a dependency graph joining centers within distance five. Adjacent leaders are mutually exclusive, and for any other distinct pair the probability both lead is at most p² since their own flags are independent.

The [Arratia–Goldstein–Gordon Poisson bound](https://dornsife.usc.edu/larry-goldstein/wp-content/uploads/sites/221/2023/06/AGG.pdf) thus gives total variation error O(N(D')^5 p²)=o(1) against a Poisson law of matching mean. Indeed the sums of products of neighbor probabilities and the sums of joint probabilities for distinct neighboring indicators have these bounds, with zero exterior dependence. The mean differs by o(1) from N x/H: the lost number of flags is at most the total count times the invalidity indicator, and the count has second moment at most (Np)²+ND'p by the dependency graph. Apply Cauchy. Therefore including the immediate rejection rule costs o(1) in either error relative to a test on Poisson(Nq/H) versus Poisson(Np/H). Take the monotone equalizing threshold for that pair. Since N/H~M, F133's Poisson comparison gives the desired limits, also for diverging means with bounded standardized separation. It is essential to use N/H in the threshold. Relative o(1) error in centering alone need not be negligible.

## High expected counts

If M p>exp(√L), necessarily r=1 along such subsequences. Put W=Σ X_i/K over the selected copies, M'=N/K. Compare W to M'(q+p)/2. Under exact marginal x its variance is at most M'x by the product moment inequality at zero tilt. If the ratio to M'p tends to zero the corresponding error vanishes by Chebyshev. Otherwise pass to subsequences where it tends to a positive constant.

For each fixed j≥3 the cumulant of order j of W has absolute value at most

    C_j N (D')^(j−1) p / K^j.

Indeed a joint cumulant vanishes for a tuple disconnected in the dependency graph by factorization of its moment generating function. A connected ordered tuple with repetitions can be listed from a starting vertex by adjoining neighbors in some order, giving O_j(N(D')^(j−1)) possibilities. In the partition expansion of each joint cumulant every nonempty product moment is at most p. This proves the bound. Since ln D'=o(√L), standardized cumulants of order ≥3 vanish. Moment convergence to the determinate normal law gives the central limit theorem. Thus both errors are bounded asymptotically by Φ(−√c/2). This proves the theorem in both ranges.

## Checks

Sol overlap_limit independently derived component thinning and the leader approximation in bounded degree, suggesting a separate screen for larger alternative marginals. Rejecting invalid configurations lets monotonicity handle all larger marginals directly. The growth condition and sparsification are additional steps beyond F135 and the standard weighted moment and Poisson bounds above.

Python 3.13.12, python3.13 -B check.py. Used the eight-cycle with half weights and H=2, checking stochastic monotonicity at every single-bit extension of all 256 flag sets, exact conditional means on valid sets and invalidity probabilities for four independent-edge shock laws. This finite example checks the local decision rule only. Charged 51200 of 230000. Inference costs unknown. Manifest 0c7911e465cb86d7c3d659e9581ff4c0c802ff5063c2eba02a732372b907f40f. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

This sufficient condition is far from the incidence growth in F136. How few trial inputs suffice to realize the ambiguity from concealed groups?

