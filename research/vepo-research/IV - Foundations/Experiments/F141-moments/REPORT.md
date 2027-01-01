# Why an integer number of independent trials can be the wrong comparison

In F140 each trial flags with probability at least p, the flags are arbitrary functions of prescribed independent inputs, and B private inspections seek one flag. Write u=1−p and M for the maximum total weight under unit input capacities. U(M,B,p) is the supremum of optimal miss probability over finite incidence structures with that M. The F140 conjectured binomial moment formula fails. Even at integer M there is a regime where the worst probability is exponentially larger in B than the formula.

## Exact reduction

For rational M≥1, U equals the supremum of

    E (W/M)^B,     W=Σ_i w_i Y_i,

over finite input models, binary Y_i with P(Y_i=1)=u, and rational feasible weights of total M. The Y are indicators of no flag. Include private inputs in feasibility. Optimality of the chosen weights for their original model is unnecessary.

The upper bound follows by choosing rational optimal LP weights and sampling B times independently in proportion. Thin excess flags independently to equality for the bound. For the converse take d making d w_i integers. Create N=Md labels, with independent inputs available for every subset of up to d labels. The new capacity is exactly M by equal weights 1/d and averaging all size-d constraints. Assign d w_i labels to copy Y_i. Each old input is read by at most d labels, so the model is feasible. If several inputs serve the same set, bundle their independent randomness. Allow d to be multiplied by arbitrary integers.

Average over a uniform random permutation of this assignment of maps, not over a shared latent input. Conditional on W, the dW unflagged labels are uniformly placed. Any adaptive verifier with frozen coins has one fixed list on the all-unflagged transcript. Its miss probability over this prior is at least E binom(dW,B)/binom(dM,B) when N≥B. Some fixed assignment is at least this bad. Send d to infinity to obtain equality of suprema.

## A triangle beats the binomial comparison

Take three independent Bernoulli inputs with success probability √u. At each of the three pairs let a trial be unflagged exactly when both its inputs succeed. Give each weight 1/2. With probability u^(3/2) their total unflagged weight is 3/2. Add one independent trial of weight 1/2 and unflagged probability u. For M=2 this gives

    U ≥ u^(3/2) (3/4)^B.

The binomial comparison is A=u²+2u(1−u)2^−B. At u=2^−B the ratio U/A is at least (3√2/4)^B / 3, growing exponentially. The reduction is crucial. For the four original trials alone the verifier can simply inspect all four at B≥4. The example refutes the moment inequality directly and the universal probing claim after replication and concealment. Two disjoint triangles give another moment counterexample at M=3 without an extra singleton.

[The fractional matching exponential bound](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) remains valid. It does not imply domination of each power. Sol moment_test identified a separate flaw in a conditional concavity proof attempt. At p₁=1/4, p₂=3/4, equal weights 1/2, the cubic derivative at t=0 of Π_i(1−p_i+p_i exp(t))^w_i has positive directional curvature along (1,2). This reveals why an argument using the potential after each input need not work. The cubic inequality itself remains open here.

## Correct rate at high powers

Fix any rational M≥1. Suppose −ln u / B→λ>0 as B→∞. Then

    lim (ln U)/B = max_{1≤s≤M} [ ln(s/M) − λ s ].

In particular the optimizer is 1/λ clipped to [1,M]. The ordinary binomial model at integer M maximizes over integers in this interval. If the continuous maximizer is nonintegral, strict concavity gives a positive exponential separation.

For the upper bound, on W≤1 use W^B≤W and E W=M u. On W≥1 use the exponential bound with t=−ln u,

    E exp(tW) ≤ (1−u+u exp(t))^M ≤ 2^M.

Pull out the maximum of (s/M)^B exp(−ts) over the interval. Both bounds give at most the claimed rate. The constants depend only on fixed M.

For the reverse direction choose any rational s=a/b in the interval. Provide exactly a independent inputs with success probability u^(1/b), one trial per cyclic interval of b inputs requiring all of them for nonflagging. Give each trial weight 1/b. Every input is saturated. The total weight s is unflagged with probability u^s. Add independent unflagged trials of probability u and weights at most one totaling M−s. The exact reduction proves the desired lower rate, then use rational approximation. This is a different asymptotic from F140 with large M and fixed p or with rare flags. Here flags are nearly certain and a rare collective miss is the object of study.

## Evidence

Python 3.13.12, python3.13 -B rare.py. For B=20,u=2^−20,M=2 the exact moment ratio is approximately 1.082768. Even d=4096 (2048 copies per half-unit trial) gives a finite prior lower bound about 1.074416 times A, using 8192 labels. At B=48 the finite ratio exceeds 5.37. The calculations use rational powers and hypergeometric counts, with no materialization of the large incidence structures. The initial check.py filtered out every nontrivial symmetric decreasing table due to row order. fixed.py reverses it and checks orders 3,4,6,10,24 through alphabet size six with no counterexample. Those finite examples did not reach the small u needed for the final construction.

Structural charges 104528+20444 for both filters, 46716 table checks and 30000 for rare.py, total 201688 of 360000. Inference costs unknown. Manifest 8231a49d4764afa1f2a231dc0b5f25108a93bc8b4024e8c39603c7a8b51abf34. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

For a noninteger worst weight s, is the optimal prefactor governed by the number of disjoint copies of that weight, or can many overlapping sets share the leading term?

