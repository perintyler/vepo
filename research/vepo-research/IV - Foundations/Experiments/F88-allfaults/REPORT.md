# A sharp audit for every fault count

There are n paths with arbitrary fixed stable fault bits. Each of b≥1 calls can inspect any subset and returns every requested named label. Report the complete fault set. Require certainty for at most r faults, 0≤r<n, and probability of error at most ε on **each** larger set fixed before the private coins. Count submitted paths including repeats. Sum expected submissions over all r-fault inputs.

**Theorem.** The exact minimum is

    n C(n,r) − min{ ε C(n,r+1), G_b(n,r+1) }.

Here C is binomial, zero out of range. In this report G uses the number of marks k=r+1 as its second index, one larger than the r index in F22. The same optimal cost holds if only size r+1 is protected. The extension depends on how ties between optimal probes are broken.

## Isolation recurrence

G_b(n,k) counts the largest number of k-mark configurations for which a policy can leave exactly one mark by removing queried paths in at most b−1 calls. Feedback reveals the marks removed. Set G_b(n,1)=n, G_b(n,0)=0 and G₁(n,k)=0 for k≥2. For k≥2 and b≥2 use

    G_b(n,k) = max_t Σ_j C(t,k−j) G_(b−1)(n−t,j).

Here t paths are inspected and j marks remain. Use the largest maximizing t, and do this recursively. Inspection order is a uniform random permutation. With k=r+1 stop when r faults are observed, reporting only those. If the count ever exceeds r, scan all remaining paths before reporting. If the final call is reached without stopping, scan everything left. Histories impossible under k marks may also be completed by full coverage.

For the lower bound fix the coins. Below r observed positives, an omitted path can distinguish two mandatory inputs, so early omissions on an r-fault input require all r faults already observed. Each omitted x there gives a distinct failed (r+1)-set by adding x. Distinctness follows since the fixed transcript on that larger input forces the same output and hence the same missing member. At a last call with positive count below r, exactness against arbitrary singleton additions to the currently observed positives requires requesting every uninspected path, because the entire last batch is chosen before seeing its replies. Thus no omission occurs on that branch. This proves the G bound as well as the risk bound. The recurrence is exact by conditioning on the first response and uniformity of the unseen marks. Repeated observations give no advantage. On exactly k marks the stopping policy fails precisely on successful isolation and realizes every associated saving once.

## Why larger fault sets cost nothing extra

Let F_b(n,j)=G_b(n,j)/C(n,j) on feasible j, zero otherwise. We show inductively that for every a≥k the preceding policy, operating as if the count were k, stops early with probability at most F_b(n,k) on a uniform a-set. The cases k=1, b=1 and F_b(n,k)=1 are immediate. Assume an unsaturated optimum. Let s=n−t, write f_j=F_(b−1)(s,j), g(s,j)=G_(b−1)(s,j) and set

    d_j = g(s−1,j−1)+g(s−1,j)−g(s,j).

The optimum has t<n since t=n−1 gives positive probability. Comparing with t+1 and using Pascal's identity yields the strict integer inequality Σ_j C(t,k−j)d_j<0. Here d₁=−1 and d_j≥0 for j≥2. For the latter inequality, expose one member of an optimal first nonempty removal on the s paths for free. Condition on its bit and simulate the original policy on s−1 paths within the same call limit. The known member is removed immediately with that first group. With no removal calls the inequality follows from the base values.

In addition F_(b−1)(s−1,j)≥F_(b−1)(s,j) for feasible j on s−1 paths. Insert one known unmarked dummy at a uniformly random position and simulate. Consequently for 1≤j≤s,

    d_j ≥ C(s−1,j−1)(f_(j−1)−f_j).

Strictness excludes t<k−1. If t=k−1 the sole negative term is −1, so all positively weighted d_j for j≥2 vanish. Hence f₁ through f_min(s,k) equal one. No zero-mark remainder is possible and the optimum is saturated. This contradicts the assumption, so t≥k. The same inequalities give

    Σ_{j≥2} C(t,k−j) C(s,j) j (f_(j−1)−f_j)_+ ≤ C(t,k−1) s.

Write X for the number removed in the first t positions of a uniform a-set. Induction bounds the actual stopping probability by U(a)=E f_(k−X), taking f zero at nonpositive indices. Indeed on X<k the remaining count is at least k−X. At a=k the bound is exact.

From a to a+1 add one uniformly chosen unmarked path. Up to a common positive factor the difference U(a+1)−U(a) sums f_(j−1)−f_j with weights

    C(t,k−j) C(s,j+a−k) (t−k+j).

Relative to the preceding positive-part bound's weights, the ratio is

    ((t−k+j)/j) C(s,j+a−k)/C(s,j).

Both factors are nonincreasing in j≥1, including the zero tail. Thus the negative slope −1 at j=1 absorbs all positive slopes at j≥2. Therefore U(a)≤U(k). This proves the peak bound by induction. It proves monotonicity of the majorant, without needing monotonicity of the actual probability.

Uniform permutation now protects every fixed larger input. Mix this policy with full coverage, running the early policy with probability min(1,ε/F_b(n,k)) for positive F and zero otherwise. This attains the claimed cost.

## Limits and controls

With n=3,r=1,b=2 the first sizes one and two both isolate on two of three pairs. Size one stops on all triples. Size two stops on none. F22's unconstrained objective alone fails to distinguish these choices. For fixed r,b an analogous peak guarantee holds for independent continuous positions and every fixed larger count. Take a convergent subsequence of the finitely many history-indexed inspection fractions as n grows. For a fixed number of marks, replacing distinct positions by independent uniform cells changes probabilities by at most the pair collision bound C(a,2)/n. Binomial transition probabilities are continuous in the fractions. The finite optimum converges to the continuous optimum by the same coupling and the reverse simulation by independent assignment of paths to each chosen fraction.

Sol fault_tail checked the two-call case by hypergeometric ratios. Sol hypergeom_audit independently verified the integer and adjacent-count argument including its endpoint cases. Compare [Shah, Mehta and Yim](https://ece.iisc.ac.in/~nextgenwrl/papers/shah_2010_tcom.pdf) for fixed timer selection. The extension here concerns adaptive named observations under a misspecified count with simultaneous protection at every higher count. No claim about arbitrary restricted probe families or correlated measurement failures.

Python 3.13.12, python3.13 -B verify.py then python3.13 -B upper.py. Through n=16,b=5 smallest maximizing sizes had 27 peak violations, largest had none. The second test checked 765 settings through n=18,b=6 with 4320 majorant comparisons, using exact fractions. Charged 27688+47805 structural units under 180000. Manifest 44e249047ac125f6c23a35be981b302c94f700fa0ed394bee7978f4c6230e4ed. No source change, timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved edfb7221018d737745f1cac1199df645856f157526145e27503819c57d888435, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

What is the first legal restriction that breaks this law, and can a planner expose the cost before the audit begins?
