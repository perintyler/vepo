# The degree threshold when each source serves at most two trials

Use F135's arbitrary functions of independent private and shared inputs. Each input has at most two users. Trials are vertices of the graph joining users of shared inputs, with maximum degree D. Let M be the maximum total trial weight with weights in [0,1] and neighboring sums at most one. Test after seeing every labeled flag, with null marginal q and alternative marginal at least p at every trial. Take p→0, M p→c∈(0,∞), q/p→r<1.

**Theorem.** If D p→0, the limiting minimax maximum error is that of Poisson(rc) versus Poisson(c). There are counterexamples with D of order 1/p even with every input used by at most two trials. This growth order is sharp as a uniform sufficient condition. Some much denser graphs can still have the Poisson limit.

## A sparse graph test

There are n≤2M trials by assigning every vertex weight 1/2. Use any optimal weights w. Declare a configuration invalid if the induced graph on active flags has a vertex of degree at least two. Immediately reject on invalidity. Otherwise every active component C is either a singleton or an edge. Retain it with probability Σ_{i in C} w_i independently across components. Use the increasing randomized minimax threshold for the limiting Poisson pair on their retained count. This rule is increasing in the flags: invalidity persists, and a valid addition can create a component or increase a weight but cannot merge two components. For a worst miss it suffices to consider alternative marginals exactly p by independent thinning of excess flags.

### Why only singles and pairs remain

Use common marginal x=q or p. The case x=0 is immediate. Combine all sources shared by i,j into a variable Z_ij. Distinct edges have independent variables. Set u_ij=P(X_i=1 | Z_ij). Then

    Σ_j E(u_ij−x)² ≤ x,
    Σ_j E[u_ij ln(u_ij/x)−u_ij+x] ≤ x ln(1/x).

The first inequality uses orthogonal projection on centered functions of independent coordinates. For the second, the conditional input law given a flag has density X_i/x relative to the product input law. Its relative entropy is ln(1/x) and dominates the sum of coordinate relative entropies by the chain rule. The coordinate densities are u_ij/x. Compare the entropy method in [Gavinsky et al.](https://arxiv.org/pdf/1205.1478).

For fixed η∈(0,1) the same sum of variances restricted to u_ij≤η is at most (O(η)+o(1))x. Indeed at u≤√x the ratio of squared deviation to the entropy integrand is ≤2√x by the second derivative 1/u. At √x<u≤η it is ≤η/(ln(1/x)/2−1). Multiply by the entropy budget.

Call an edge strong if both directional projections exceed η. These events are independent across edges. The sum of their probabilities incident to one vertex is O(x/η²) by the variance bound. Hence the probability of any two meeting is O(n x²/η⁴)=o(1) at fixed η. The expected number of active edges that are not strong is

    Σ_{ij} E[u_ij u_ji 1{not strong}] ≤ O(n D x²) + (O(√η)+o(1)) n x.

Conditional on the shared source the two flags are independent. Expand around x. Constant and linear terms cost O(x²) per edge since E|u−x|≤2x. On a nonstrong edge at least one factor has small projection. Apply Cauchy to the sum of centered products using the restricted and unrestricted variance bounds. Now n D x²=o(1). Sending η down to zero proves invalidity probability o(1). Sol fanout_two independently derived this projection argument.

### Counting retained components

For a configuration X let f_X(z) be the product of 1+(z−1)Σ_{i in C}w_i over active singleton and pair components. Ignore larger components in this auxiliary definition, so 0≤f_X≤1 on [0,1]. Write F=E f_X. On a valid configuration, differentiation yields

    f'_X(z) = Σ_i w_i X_i f_{X outside N[i]}(z),

where N[i] is the closed neighborhood. Indeed, for active i the deletion removes exactly its own active component. On invalid configurations both expressions are bounded in absolute value by the active count. This has bounded second moment by the product moment bound with weights 1/2 from F135, since nx is bounded. Thus the error in expectation is uniformly o(1). Each X_i is independent of the exterior. Deletion changes the expected product by at most (D+1)x=o(1), by the probability of seeing any flag in the deleted neighborhood. Consequently

    F'(z)=Mx F(z)+o(1),    F(1)=1.

Integration gives the Poisson generating function up to o(1). Bounded means give tightness and the limiting generating function determines the count law, hence convergence in total variation. Invalid rejection adds o(1). The lower bound is the F135 fractional-cover Poisson experiment. This avoids requiring a bounded degree in a graph on component leaders.

## Dense counterexample

Take n=2M, M a multiple of 54, q=1/(4M), p=1.35/M. Compare a disjoint perfect matching and the complete graph with one independent input on every pair. Both have fractional value M (sum along a perfect matching). In the first graph use one vertex per pair. With u=(1−q)^M and v=(1−p)^M, accept only when no selected flag appears and then with probability 1/(u+v), valid for large M. Its maximum error v/(u+v) tends to 1/(1+exp(1.10))<1/4. This is the limiting simple Poisson risk by likelihood ordering at zero.

On the complete graph average each of three legal models over a uniform permutation of vertices. These are nuisance priors, so they need no extra shared random source. Conditional on the count all placements are uniform. The observer thus has one common average acceptance function of the count. Under null A use M independent pairs, both endpoints copying a single Bernoulli(q). Under null B use 2M private Bernoulli(q) flags. Under the alternative use L=49M/54 independent pairs and S=2(M−L) singles, each group active with probability p. In the limit the two null counts are 2 Pois(a) and Pois(2a) with a=1/4. The alternative is

    2 Pois(b−δ/2) + Pois(δ),       b=1.35,  δ=1/4,

with independent summands. All convergences are in total variation by [Poisson approximation](https://msp.org/pjm/1960/10-4/pjm-v10-n4-p11-p.pdf).

The alternative count measure dominates A times the first null measure plus B times the second, where

    B=exp(2a−b−δ/2) δ/(2a),   A=exp(a−b−δ/2)−B exp(−a).

Both positive. At even count 2j keep only zero singleton flags. The inequalities (2a)^(2j)/(2j)! ≤ a^j/j! and b−δ/2≥a give the claim, with equality of the retained terms at zero. At 2j+1 keep exactly one singleton and use (2a)^(2j+1)/(2j+1)! ≤ 2a a^j/j!. Thus any maximum error e satisfies e≥(A+B)(1−e) in the limit. Here A+B=exp(−1.225)(1+exp(0.25))/2>1/3 (e.g. by Taylor expansion through order 12). This proves strict separation using only pair inputs.

Python 3.13.12, python3.13 -B check.py. With M=5400, ratio domination through count 17 and factorial moment tail bounds at count 18 yield a finite dense lower bound 0.25117455 approximately versus separate upper 0.24970936. The script uses exact rational masses and coefficients matched at counts zero and one. The lower bound accounts for both tails. Charged 109800 of 220000. Inference costs unknown. Manifest 88a251e806bdab79124886ac35ecf3f1cc3a1c3fffeca59bcc24948a557677ca. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

F136 used a large shared group to obtain deterministic drift. Here independent singles suffice. Can we replace degree by the total cost of confusing the causes of rare coincidences, or extend the sparse threshold to bounded input fanout above two?

