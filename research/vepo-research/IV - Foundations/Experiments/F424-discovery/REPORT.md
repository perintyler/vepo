# A short placement forecast can require quadratic discovery

Saved e834a50666ba34435ccfd0cf2e4f54222eb27c30a38e85c01499c6e62a633c46, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence be0f48e00d25eb9c05d705d495ca9aceada5f5dd9db5b49691792b8f68c45d5b. F423 triple model. Besides one of M advice messages, a planner gets at most T questions of the form “Do these two sites belong to the same upcoming transaction?” Questions may be adaptive. For fixed 1≤w<17/9, any fixed positive worst-input probability of achieving mean exclusive waves ≤w requires

    log₂ M ≥ m I(w) − O(T/m + log m).

Conversely an oracle covering a chosen fraction of transactions by pair discovery reduces advice by order T/m up to the logarithmic overhead and saturation. Thus even a constant fractional reduction in the asymptotic advice rate requires Θ(m²) pair questions. Compare [advice complexity via covering](https://arxiv.org/abs/1408.7033). The answer size alone does not predict the acquisition cost.

## Counting positive constraints

Fix random coins and a message. Skip queries implied positive by earlier positive edges and pad shorter paths with artificial negatives. Positive positions specify the transcript. A feasible path with k positives requires a forest on v≤2k incident vertices, with positive components of size two or three. Ignore all negative constraints when bounding the path's success under a uniform random partition.

Assign the v vertices to distinct positions in a random permutation cut into triples. Per component the root has at most 3m choices and each subsequent vertex at most three. Dividing by the falling factorial (3m)_v≥(3m/e)^v bounds the positive probability by (e²/m)^k. Now expose the full ℓ≤k triples that meet this forest. The other triples are uniform. The layout for this transcript is fixed. The exposed triples cost at least ℓ waves. Use F423's exponential bound at the original optimizing t, writing G(t)=(2t+6t²+t³)/9. The conditional chance of meeting the budget is at most

    poly(m) G(t)^(m−ℓ) t^(−mw+ℓ) ≤ poly(m) 2^(−m I(w)) (9/2)^k.

Use the limit at t=0 for w=1. Sum over at most binom(T,k) paths, giving at most the no-advice bound times exp(9e²T/(2m)). Union over messages and average over coins.

For w=1 Sol pair424 supplied the sharper per-message bound 6^m(m!)³/(3m)! times exp(eT/m). Conditional on every triple using all three colors the color classes must have size m. The partition is then two independent bijections from the first class to the others. Each positive three-site component prescribes two matches. Pairs prescribe one, with second-to-third matches interpreted after fixing the first bijection. Contradictions have probability zero. Otherwise r and k−r prescriptions cost at most (e/m)^k by the two falling factorials.

## Construction and checks

Learn j=min(m,floor(T/(3m))) whole triples by selecting the first remaining site and asking all relevant pairs with it. Place each learned triple in separate colors and apply F423's advice cover to the remaining m−j triples at the original threshold. The resulting total sizes are balanced. Advice is at most (m−j)I(w)+O(log m). The estimates do not claim the optimal constant tradeoff at quadratic T.

Python3.13.12 -B offline.py reproduces first.txt. Exact optimum rainbow coverage over adaptive pair decision trees: at m=2 a single plan covers four of ten partitions, one probe covers six and two cover all. At m=3 the values are 36,48,66 out of 280 at zero through two probes. Columns are unordered color classes. 1445668 units with replay. Inference unknown. Next ask how a reusable incidence representation could change discovery from pair search to directly actionable evidence.
