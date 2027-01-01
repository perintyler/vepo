# The feedback advantage across all finite menu sizes

Let n≥k, with deterministic binary jobs, a known arbitrary finite distribution of states, exact stable outcomes, unit query costs and no planning cost. Let A be maximum transcript entropy in bits at adaptive depth k and B the largest joint entropy of k fixed jobs. The menu contains at most n distinct jobs. Define

    L=log₂ k,    D=log₂ L,    λ=k²/n,    Z=λL,
    g = max over 0≤u≤1 of h₂(u)/(D+Zu).

Equivalently g is the unique positive solution of Dg=log₂(1+2^(−Zg)), by maximizing h₂(u)−Zg u. For every sequence n≥k as k→∞,

    sup_(B>0) A/(kB) = (1+o(1)) max{1/(L+λ), g}.

The same leading curve holds with only three adaptive waves. This is relative error. F81 and F85 give sharper lower-order terms in their regimes. Menu sizes may require many tests whose outputs are correlated. The allowed size counts tests, not the number of possible inputs.

For n≪k²/L the ratio A/B is asymptotic in the worst case to n/k. For k²/L≪n≪k²/D it stays near k/L. When λ/D→c in (0,∞), Lg→1/c by the defining equation. At n=k², F85's larger order kD/L is already possible. At n≫k²L/D the advantage approaches k/D. Thus the inventory that suffices to attain the leading unlimited-menu value need not reach the full size of the F81 example.

## Constructions

For λ≥1 and n/k≥√k, use m=floor(n/k) contexts, d=ceil(log m) binary address jobs and k−d fair payload bits gated separately to each context. This fits the menu. A≥k−1 and B≤log m+k/m≤L+(1+o(1))λ. For n/k<√k take d=ceil(log n) and n−d payload jobs on a circle. Use a uniform starting position encoded in d bits, with k−d consecutive jobs returning independent fair bits and all others zero. Adaptive search gets at least k−d bits. A fixed batch gets at most d+k(k−d)/(n−d) by conditioning on position. This attains the first term also for noninteger n/k near one.

For λ=O(D) use F85's construction with floor(LD) contexts, d=ceil(log(LD)) identifiers and floor(k/D) exits per context. The M∼kL exit gates are assigned evenly to

    J = min(M, floor((n−d−M)/k))

payload panels with k−d−floor(k/D) biased bits each. Take success probability u maximizing g. We may assume u≥L^(−2), since smaller probabilities give o(1/L) in the objective while g is at least a constant times 1/L for λ=O(D) (try u=1/L). Adaptive entropy is at least (1−o(1)) k h₂(u). The probability of a positive test outside the identifiers is at most

    max(1/M, u(1/J+1/M)) ≤ (1+o(1)) u λ/k + O(1/(kL)).

The right side can include 1/(kL) even when the probabilities are far smaller. Its log inverse is at most L+O(D). Entropy subadditivity gives B≤(1+o(1))(D+Zu). This proves the g term where needed. If λ/D→∞ and λ=O(L), g=o(1/L) by substituting any fixed positive multiple of 1/L in the defining equation. If λ/L→∞ then g≤1/λ since λ≤k. The first construction suffices in those cases. For λ<1 the g term dominates the first (already at λ=1 by F85 or the scalar equation).

## Capturing the information in a wrong prediction

Uniform sampling and the entropy chain rule give B≥(k/n)A since the full output vector determines the adaptive transcript. This proves the upper bound when λ/L→∞. It suffices now to consider λ=O(L) and B≤C L, with C large enough for that sequence since A≤k. Pad menus with constants and remove repeats on each adaptive path.

Start a fixed batch with m=floor(k/D) jobs at the highest node entropy contributions in an optimal tree, deduplicating and filling to m. As in F81, the total selected weight is at most B by mutual information with the transcript. Add m greedy jobs by largest conditional entropy. Call the joint outcomes X. Every remaining job i satisfies H(Y_i | X)≤B/m. Hence the probability of any particular atom X=x together with a minority reply at that atom is at most B/m. This predicts every job by its modal bit given X, using a fixed tie rule.

Stop the adaptive tree at the first node of mass ≤τ=D⁵/L, or at termination. Let E be reaching that threshold and F the prefix transcript. There are at most k/τ expanded nodes. Nonselected node weights are at most B/m, so H(F)≤B+O(BD/τ). At an expanded nonselected node of mass p with minority child mass q, we have q≤B/m and q log₂(p/q)≤B/m. Thus q=O(BD/(kL)). Simulate the prefix by using X for selected nodes and the more likely branch at other nodes according to their reach distribution. The probability δ of any disagreement is O(B/D⁴) by summation.

On E, outside probability at most 3δ, X has surprisal at least log₂(1/(2τ))=D−O(log D). Indeed an atom of X larger than 2τ that simulates stopping at a small node can have mass at most τ agreeing there. Charge the entire atom to at most twice its disagreement mass. Actual stops where simulation does not stop that way require disagreement. The lost contribution is O(Dδ)=o(B), even for arbitrarily small B.
Let U be the number of wrong predictions on the suffix divided by k, taking zero when there is no suffix. Given X,F the positions of the wrong answers determine the suffix, padding to length k. Counting binary strings by weight gives

    A/k ≤ E[1_E h₂(U)] + o(B/L).

The additive cost before division by k is at most H(X)+H(F)+Pr(E)log₂(k+1). Here Pr(E)=O(B/D) by the preceding surprisal estimate.

Add a uniform subset of s jobs of the original menu independent of outcomes, reusing any duplicates of already selected jobs. Set ρ=s/k with s+2m≤k. Given the state it hits at least one of the kU distinct mistakes with probability at least 1−exp(−ρλU). On a hit the joint atom of X and sampled replies, conditional on the chosen list, has probability at most B/m. The actual job that witnesses this statement can depend on the state. The atom itself specifies its minority answer. Let J be the expected joint entropy of the resulting list. Combining the two surprisal bounds by taking their maximum on hits gives

    J ≥ (1−o(1)) E[1_E {D+L(1−exp(−ρλU))}] − o(B).

The loss of D bits on a hit is negligible relative to L. This estimate uses additive o(B) separately. A uniform count of exceptional atoms alone would be inadequate for arbitrarily rare inputs.

The remaining k−s−2m slots give

    B ≥ J + ((k−s−2m)/n)(A−J).

Indeed another independent subset of that size captures at least its fraction of residual full-menu entropy by averaging over subsets and the chain rule conditional on the first list. Duplicates cost no extra positions. Since λ=O(L), the coefficient multiplying J lost to this adjustment is o(1).

## Optimizing the hit estimate

If λ=O(D), take s=k−2m. Uniformly over u,

    h₂(u)/(D+L(1−exp(−ρλu))) ≤ (1+o(1)) max{g,1/L}.

To see this, take subsequences according as ρλu tends to zero, a strictly positive finite limit, or infinity. In the first case linearize the exponential and use ρ→1. In the last use h₂≤1. In the middle, if λ grows then u→0 and the ratio is o(1/L). If λ remains bounded the ratio is O(1/L) while Lg→∞, for instance by taking u=D/L. Apply the two expectation bounds. Since λ=o(L), the claimed upper bound follows.

If λ/D→∞ with λ=O(L), take s=floor(k sqrt(D/λ)). Now ρ→0 but ρλ/D→∞. The same split gives an upper bound (1+o(1))/L on the last display, using g with λ replaced by ρλ in the linear regime. Thus J≥(1−o(1)) L A/k−o(B). Adding the unused-slot estimate gives B≥(1−o(1))(L+λ) A/k. Subsequence selection covers all choices n≥k. This proves the theorem.

## Evidence and limits

Sol menu_plateau explored an additive context term for entropy proportional to k. Sol hit_bound checked the uniform hit estimate and identified the need to distinguish errors relative to B from errors relative to the probability of stopping. The large-atom disagreement argument resolves that issue. The comparison extends the fixed-inventory and entropy calculations of F81 and F85. See [Yang, Dang and Fischer](https://eecs.wsu.edu/~zdang/papers/entropygain.pdf) on information in test selection and [Kirsch et al.](https://arxiv.org/pdf/1906.08158) on joint information. No priority claim.

Python 3.13.12, seed 86, python3.13 -B verify.py. Checked scalar stationarity on 45 parameter points. A dyadic grid of candidate error fractions illustrates the transition formula, without optimizing over all tests. On 60 synthetic nine-job trees with three prior scales, exhausted two-job samples and verified exact hit counts, the exponential probability bound, the minority atom inequality and the large-atom mismatch charge. These small tests use a fixed threshold of 0.12. Charged 88140 structural units under 120000 plus unused 60000 reserve. Manifest 3fb340518fcf21c32ded97817af9ff0f979f9d3268cc20366b3b1ff74b192a86. No source change, timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next build an executable planner to compare feedback levels directly on finite hypotheses, with returns grounded in actual observations.
