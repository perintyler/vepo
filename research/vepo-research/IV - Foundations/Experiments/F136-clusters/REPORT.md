# Fractional matching does not determine the limiting test

Use the shared-source model of F135. Each trial reads a prescribed subset of independent random inputs plus private noise. It returns a binary adverse flag. Under the null every flag has probability q and under the alternative at least p. Dependence can vary arbitrarily under either hypothesis within these scopes. Observe all labeled flags and allow randomized tests. The loss is the larger of worst false alarm and worst miss.

**Theorem.** There are two families with the same number of trials, same maximum number of trials sharing an input, same fractional matching number M, same q,p, and an arbitrarily large M, where one permits risk strictly below 1/4 and the other forces risk strictly above 1/4. Both separations persist in the limit while p→0 and M p stays fixed. Thus the fixed-risk conclusion of F135 needs an additional hypothesis. Its exponent result concerns a different regime.

## Construction

Take M a multiple of 8192. Let g=4M and N=M g. Put

    a=1/4,     b=843/625,      q=a/M,      p=b/M.

In the separated design, partition the N labeled trials into M groups of g trials with one common input per group. In the connected design provide one independent source for every g-subset of trials, visible to those g trials. Both allow private inputs. The connected design is finite but links an enormous number of inputs. No physical implementation is asserted. Every subset of size at most g can use one source as a common input by ignoring it on other incident trials. Every disjoint group partition used below can employ distinct sources, for example by fixing each full group and collecting four smaller groups at a time into one unused g-set whose random variable has independent subcoordinates. Both fractional matchings equal M. All trial weights 1/g are feasible, and covering by a fixed partition witnesses the reverse inequality.

In the separated design test one trial per group. The null count is Bin(M,q) and the alternative count stochastically dominates Bin(M,p). Put u=(1−q)^M and v=(1−p)^M. Accept only at count zero, then with probability 1/(u+v), valid when u+v≥1. Both errors are ≤v/(u+v). This tends to 1/(1+exp(b−a))<1/4 and the validity condition is strict eventually. In fact copying one flag per group shows optimality by the count likelihood ratio.

## Three experiments on the same connected design

A test meeting a uniform error bound must meet it after averaging any finite set of allowed nuisance models. For each experiment use a prior uniformly permuting the trial labels in a fixed partition. No extra global source is introduced into any individual model. Under the prior, conditional on total count the flags are uniformly positioned. Thus even for tests using labels there is one common acceptance function f(x) on count divided by g, obtained by averaging over placements.

* Null A. Each of M independent full groups of size g flags together with probability q. Then x has law Bin(M,q).
* Null B. Each of the same sized groups chooses exactly one uniform flag. Each marginal is 1/g=q, and x=M/g=a deterministically.
* Alternative. Use L=(8116/8192)M full groups and S=4(M−L) quarter groups of size g/4. Each group flags together with probability p independently. Now x=J+K/4, with independent J~Bin(L,p) and K~Bin(S,p).

If the maximum error is e, we have E_A f≥1−e, f(a)≥1−e. Retain the alternative terms with K=0 and those with K=1,J=0. For integers j through a fixed cutoff d, the ratio of Pr(J=j,K=0) to Pr_A(x=j) is bounded below by its value at zero,

    A=(1−p)^(L+S)/u.

Indeed the ratio from j to j+1 is multiplied by (L−j)p(1−q)/[(M−j)q(1−p)], larger than one throughout the range for sufficiently large M. Also B=Pr(K=1,J=0)=S p(1−p)^(L+S−1). With τ≥Pr_A(x>d) we obtain

    e ≥ A(1−e−τ) + B(1−e),    hence e ≥ [A(1−τ)+B]/(1+A+B).

First take M→∞, then d→∞. The tail vanishes by its uniform mean. With δ=304 b/8192, A+B tends to

    exp(−b−3δ/4) (exp(a)+δ) > 1/3.

For example the value lies in (0.3335,0.3336), by expanding exp(a−b−3δ/4) and δ exp(−b−3δ/4) separately to order 16 with absolute errors bounded by 2^17/17! each. This proves strict separation. The integer and quarter branches are both necessary ingredients of this lower bound. An observer seeing the identity of the active source would have more information.

## Evidence and connection

Sol burst identified the obstruction in the scalar compound Poisson model by a right derivative at unit jumps. See review.md. Here the shift is a deterministic admissible null, and the alternative uses a fixed positive perturbation. The reduction via priors realizes overlapping count experiments even for a labeled observer. The mechanism concerns sharp testing constants. A tail comparison up to a universal factor as in [Bentkus on Hoeffding inequalities](https://arxiv.org/abs/math/0410159) or a weighted exponential bound as in [Wang et al.](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) would not yield equality of the two testing problems.

Python 3.13.12, python3.13 -B check.py. Exact fractions at M=8192, N=268435456 use only counts. With d=8 use τ=binom(M,9)q^9 by the ninth factorial moment. Checked the ratio condition, separated error below 0.24999 (approximately 0.24994470), and connected lower bound above 0.25005 (approximately 0.25007669). This is a mathematical construction of input incidences. No large graph or trial array was materialized. Charged 118120 under 230000. Inference costs unknown. Manifest c06009b0147f9a5bd5c169e88e124c49ea772660aa327eef3cf413155075c9a2. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

How many possible groups must a single trial be linked to before this obstruction can occur? Can one prove a positive theorem for sparse but connected systems, closer to actual shared work?

