# Measuring interactions to square-root depth

Saved c6aaea289e6b30ca1661fea50c8fcfc3d2c4580fcab516c9ac12c6b3615c7bfb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ef7341667d847951fe8cc1d70ee9983590ef5120d364ad0fbc3cfaeb1a992e4f.

In F575 suppose joint laws of up to t chains are known exactly. Conditional independence given U identifies this information with the first t moments of U, since all marked events give powers and every pattern probability is a polynomial. Choose k in 0..m to minimize

    L(k) = k/m + 5 E(1−U)^k.

This is the expected surplus per chain. For any fixed positive regret tolerance below 1−e/5, the least t sufficient uniformly over mixing laws has order √m. Randomized decisions do not remove the obstruction. This is a statement about exact marginal laws, leaving sampling costs open.

## Upper

Write 1−2u=cos θ. Then (1−u)^k is the expected cosine of (X−k)θ for X binomial with 2k trials of probability one half. Each cosine is a Chebyshev polynomial of degree |X−k| in 1−2u. Truncate to degree t, as in [Saibaba's monomial approximation](https://arxiv.org/pdf/2101.06818). The discarded mass is ≤2 exp(−t²/k) for k>0, with k=0 exact. Minimize approximate losses obtained from the moments. Regret is at most 20 exp(−t²/m). No demand that raw moments be numerically well conditioned.

## Decision lower by explicit indistinguishable laws

Let z=1/m, t≥1 and t²<m. Interpolate evaluation at z on nodes u_i=i²/t² for i from 0 to t, using weights l_i. For i>0,

    |l_i| ≤ (zt²/i²) product_{j>0,j≠i} j²/|j²−i²|
          = (zt²/i²)·2(t!)²/((t−i)!(t+i)!) ≤ 2zt²/i².

Also l_0≥1−2zt². Split the signed measure δ_z−sum l_i δ_{u_i} into positive and negative parts of equal mass and normalize to Q and P. Their first t moments coincide. The mass outside z for Q and outside zero for P is at most 4zt² each since both normalizers are at least one. Sol derived a related nonconstructive pair via bounded evaluation functionals and Markov's inequality.

For point mass zero, regret of k is k/m. For point mass z, loss decreases each step by at least a/m with a=5/e−1 since (1−1/m)^(m−1)≥1/e. Regret is at least a(1−k/m). For either comparison with a fixed endpoint, the signed difference of the two failure powers stays within an interval of length one as u varies. Thus the perturbation reduces each lower bound by at most 20t²/m. A common randomized rule of mean fraction x suffers worst regret at least

    max(x,a(1−x)) − 20t²/m ≥ 1−e/5 − 20t²/m.

No-information t=0 follows by the two point masses themselves. This lower bound concerns the optimization decision, beyond uniform approximation of a single moment.

## Checks

Python3.13.12 -B offline.py verifies exact rational matching, equal-prior minimum shared-action regret and binomial truncation samples. At t=3,m=1800 the two optima are 18 and 1800 and minimum average regret with the common information exceeds 0.489. 1344000 inclusive units. Inference unknown. Next quantify how many independent replicated tasks are needed with only t observations per task.
