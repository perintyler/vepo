# Recovering unsupported tradeoffs by pricing distance

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. trim826 52b7a17dc3f3dd5bd83b5800eea38e84586c703c858196de66242c34d7ff1b9c. Direct serial runs. Replay bash "$E/replay.sh" from Slot. Compiler Direct builds factored proofs from input clauses. Target d provided. No spectrum arithmetic, marginals or objective endpoints required.

For variable minimum physical distance t, search integer λ maximizing min[b−λ(t−d)]. A scalar traversal propagates minimum and smallest minimizing t, breaking ties consistently. Increasing λ weakly increases minimizing t by the two optimality inequalities. Binary search follows a supergradient d−t, retaining best value. Restrict λ to ±(1+sum of absolute charges), sufficient to force degree extrema. A second search first lexicographically minimizes k−t, then finds this dual on that face. Its objective at d suggests a first cap C. A dual value is only a lower bound for the restricted problem when d is present there. We need no assumption about tightness.

The unrestricted search gives lower bound L. At the root allow scalar excess C−L. Give each product child this same allowance since both excesses are nonnegative. An alternative consumes its own scalar gap before passing on the remainder. Take maximum at shared nodes. On power prefixes use their independent scalar minima. Thus every realization at d and b≤C survives the scalar tests. For each local degree merge equal pairs by count and discard dominated alternatives as in trim826. At a fixed degree dominance never increases the scalar. Verify a surviving root row attains the certified minimum k=d−max(t−k). It dominates all excluded b>C rows at d. Sol emphasized root cap enforcement and possible face misses. Raise cap on failure, stopping with unknown on exhaustion, or accept a complete search at total positive charges. This combines [Pareto sums](https://arxiv.org/abs/2409.10232) with two projected degree relaxations and a posteriori certification.

402 tiny grids with byte and signed prices and both sharp controls pass. All three controls from trim826 agree on every objective pair and tie count on the first attempt. Both bounds land exactly on the relevant endpoints. For double 472133 precharged candidate pairs versus 5244359 clipped (11.1×), greedy 1049392 versus 18287329 (17.4×). Also 109564 and 255634 degree pairs, 120273 and 199260 scalar node visits, 23594 and 21645 scalar power terms. Keep 114395 and 203694 ordinary rows. Construction still costs 12483 reachable raw proofs and 1041316 propagation charges on double. See main.log for complete counters. On the small control, four pairs versus 54 cost 432 scalar node visits and 1800 term visits, evidence against assuming a universal saving. No elapsed-time claims. Next test transfer to remaining modal layers and separate dual tightness from work guards.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence f5eaf3a8c8049392c7bdb9629e1e95e4a2bcc2af675566d4b3f2f51b03bdce42.
