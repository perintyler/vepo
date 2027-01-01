# Early abandonment does not erase the panel cost

Saved c6aaea289e6b30ca1661fea50c8fcfc3d2c4580fcab516c9ac12c6b3615c7bfb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c5bb4fc3668985643218222ad5b8cfdc1a31781ad406208f9151e8d6d3611a50.

Allow a training policy to open, pause, resume or abandon any number of independent environments, paying only for actual binary observations. Within an environment labels are iid conditional on its U. The policy sees no information about unobserved environments. Retain the per-environment cap t. Let B be the smallest worst expected number of individual observations needed for F577 regret ≤0.05. For C√m≤t≤m,

    log(1+B/t) = Θ(m/t).

Even unlimited feedback and arbitrary interleaving cannot change this rate. [Lee and Valiant](https://arxiv.org/pdf/1904.09228) study adaptive estimation for mixtures of separated coins. Here the obstacle is distinguishing two near-endpoint mixtures to choose the size of a parallel deployment. The F577 fixed-panel scheme supplies the upper bound. Multiplying a fixed-panel count lower by t without justification could overcharge abandoned tasks.

## Coupling charged to each actual observation

Use the F577 laws supported on [0,h], h=r/(32t), matching through r=floor(m/(8192t))≥1. For a new environment, before its first head flip an independent Bernoulli(h) coin at each requested observation. Return zero on tails. At first head draw U from the environment law and generate a Bernoulli(U/h) bit and the entire remaining suffix of at most t−1 raw Bernoulli(U) bits, independently conditional on U. Return only the requested values. This gives the right law since first head time is independent of U and before the first head thinning has success probability h·U/h=U conditional on U and on no previous head. None of these internal coins is observable.

For suffix length n let D=δ_1−δ_0. The block kernel is

    (δ_0+(U/h)D) ⊗ (δ_0+U D)^{⊗n}.

After mixing, degrees through r cancel. The variation distance between the two block laws is ≤3 sum_{j≥r} binom(n,j)(2h)^j, counting the first bit separately. By multiplying terms by x^(j−r) for x=r/(2nh)≥1 this is ≤3(2enh/r)^r ≤3·4^(−r). At n=0 the difference vanishes.

Share controller randomness and opportunity coins. At every first head maximally couple the blocks. Count any discrepancy immediately even when the differing observation might never be requested. Before the first discrepancy, an eligible request still has probability h of a head given the joint past. All other requests have no chance of generating the first discrepancy. Sum over the actually purchased requests up to first failure to get transcript variation ≤3Bh·4^(−r). This works with expected budgets by truncation and monotone convergence. Sol checked the expansion and selective stopping argument.

F577 requires constant variation for small regret. Thus B/t is at least a constant times 4^r/r. For bounded m/t including r=0, use point masses zero and 1/m. Every actual observation before divergence has probability 1/m to separate them, so B=Ω(m). This completes the bound. Without any cap, Θ(m) observations suffice and are necessary at fixed tolerance by the same lower and full panels.

Python3.13.12 -B offline.py verifies exact rational thinning laws on all seven-bit tapes, suffix bounds, and a two-task adaptive controller with nine paid observations maximum. 1319200 inclusive units. Inference unknown. Next build a finite allocation procedure with an explicit error certificate and validate its decisions.
