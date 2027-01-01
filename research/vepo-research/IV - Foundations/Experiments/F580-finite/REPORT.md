# Finite teams with arbitrary dependence

Saved b05a0940e9084628d15791cc205f093d52811671a7fa16f472ab958f69a7096e, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1d0dd14c33780696a7f9e3bb0bd67c875c60771869b2f818f4659af948f0d045.

Keep the F575 predicate and on-support B0 and possible A4 marks. Each independent task supplies an arbitrary m-vector of A4 marks. For a fresh task choose k early positions by uniform subset without replacement, independent of the vector. Training sees only the count among t uniform distinct positions per task. The normalized expected surplus is k/m plus five times the probability of no marks on the k-subset. Compare to the best uniform k. At fixed small error the F576–578 depth and replication orders hold even with arbitrary dependence within a task.

## A range-contracting transfer

For k≤t use exact hit-free subsampling. For k>t, imagine a latent uniform k-subset K of the vector. Draw t times with replacement inside K. Conditional on K and the vector the count is binomial with mean parameter U_K, the fraction of marks on K. Unconditionally given the vector, the ordered distinct positions encountered are uniform without replacement conditional on the equality pattern of the anonymous draws. Thus the same experiment is simulated from the acquired count. Permute its t bits uniformly. Sample t anonymous indices from k with replacement. For every first visit take the next permuted bit, and reuse it on repeats. Sol independently verified this argument. This uses exact sampling with and without replacement, related to [finite exchangeability](https://doi.org/10.1214/aop/1176994663).

Average any of the F577 bounded count scores over this simulation. The range cannot increase. Its conditional expectation approximates (1−U_K)^(Ck) for positive integer C with uniform bias δ via the same Chebyshev and [Bernstein method](https://arxiv.org/pdf/1902.04553). On an empty K this power is one. Otherwise it is at most exp(−C). Thus δ+exp(−C) suffices for estimating the true miss probability. At fixed tolerance C is constant. The resulting degree O(√m), coefficient range exp(O(m/t)) and constant action grid by rounding up give the same upper rates. Lower bounds follow because F575 mixtures are a subclass, including under adaptive distinct-position observations. With exact t-count laws the same transfer gives the interaction-order result.

To evaluate without simulation, let H(j,i) be the chance of i hits among t distinct draws from k positions with j hits total. For any original score b, the transformed score f solves H f = E_{Bin(t,j/k)} b for j=0..k. The first t+1 rows form a lower triangular matrix with positive diagonal, so solve exactly by substitution. The coupling guarantees consistency of the remaining equations and range contraction despite possible numerical ill-conditioning.

## Limits and controls

A single uniform hit causes a with-replacement price error but both optima choose m. Mix with no hits, giving the single-hit case probability 1/3. True loss is 5−2k/(3m). Plugging the population fraction into the conditional iid model gives k/m+5(2+(1−1/m)^k)/3. At m=100 this picks 51 rather than 100, losing 0.3267 per chain. No claim that conditioning on a count identifies useful named investigators. Moving a fixed hit from inside to outside any proper nonempty named subset preserves the count law but reverses its miss result.

Python3.13.12 -B -P offline.py and decision.py, saved research/foundations on PYTHONPATH. Exact rational kernel checks through k=9 and selected t. 780000 inclusive units. Inference unknown. Next optimize the transfer polynomial directly for the finite empty-subset indicator.
