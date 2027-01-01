# Certify a rare repair penalty without normalizing the entire space

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. Conditional on an old assignment needing any guard repair, the probability that repair638 does more work than necessary is positive and bounded as below. Work here means Hamming edits in V. This statement uses a uniform measure over old satisfying assignments, including hidden switches.

Interval | Original | Grounded
---|---:|---:
16→8 | ≈1.411921 × 10^−19 exact ratio available | <4.244 × 10^−19
16→0 | <8.718 × 10^−79 | <7.560 × 10^−33

The prediction on both grounded cases holds. The conditional denominators were unavailable in three instances. No claim that this distribution describes software changes made by people.

## Direct event proof

Independently of the nearest-answer diagram, inspect both formulas on each interval. The three simple guards use six mutually distinct variables absent from all old clauses, caller conjunctions and other guards. Each has three good assignments and one bad, costing exactly one bit to fix in the latter case. Another guard is already a consequence by propagation. Fix the remaining core. The fallback changes two distinct bits on a violation of its only remaining guard, verified by unit proof. One of the two possible single-bit hits is inconsistent by propagation. Therefore overpayment is exactly one and occurs iff the core guard fails and flipping just its negative literal's variable to false satisfies the old clauses and preserves the caller vector. These are ordinary CNF checks under sign substitution. For any touched conjunction require it false both times. The entailed guard follows from rechecking the old clauses. Product separation prevents the three independent repairs interfering. Sol correctly cautioned against assuming independence after conditioning.

Let g count these core models. Then 64g old states overpay, counting each only once. For any lower bound n on all satisfying core models the denominator is at least 37n from pair faults alone. Hence the conditional probability is at most 64g/(37n), also bounded by 1. Choose a single path in the old formula using the topology pivot of cut641, following the sign with greater estimated remaining log mass from an independent-clause heuristic. No independence assumption enters the bound. Count the entire path exactly after residual width falls to 15. The original 16→8 branch bound alone was vacuous at 1.3984. There the event count matches the full cut641 histogram exactly and uses its denominator. All four integer event counts and paths appear in event.log and lower.log.

The direct event prefix forced 519 and 541 core bits respectively at 16→0. For grounded, signed elimination after pruning needed just 10943 nodes for the event and 15619 for a denominator branch. Earlier unrestricted histogram compilation exceeded the live threshold and topology conditioning separately attempted cumulative node 2000001. These counts exclude propagation, graph construction and secondary checks reported separately. This is a successful partial probability question when full counting refuses.

Following [project-join inference](https://arxiv.org/abs/2008.08748) and [signed counting](https://starai.cs.ucla.edu/papers/MeertStarAI16.pdf), sum signed selectors inside each conditioned residual. Cross-check using functional binary OR gates with unique extension, no negative weights, and an alternative description of the reach-off event via old rows that require positive reach and the associated inactive caller conjunctions. All eight integers agree. Both versions share propagation, variable elimination and the pinned inputs.

## Replay

Byte-identical bash "$E/replay.sh" from pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, repair638 through cut641. Git pairs in the last two rows and their concatenation.

```
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195
```

Next ask how many different maximal caller sets have at least one such implementation, independent of model mass.

Evidence 785e16ea8c695420e9a648efe851fffda6793d84d5d4fcac3709d206c7dbbd06.
