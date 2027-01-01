# A conflict oracle for all protected source regions

Private 7028e840fae08e286cd196477b3f4017b5a1df42a1cc1b1fed9c003ec5f8dafb, native712 97e738aed0b71e72de58edd7a247a1a70341be80e41023f3f7434e72cf711b25. Protect any set of occurrence IDs from change. Exactly 56 minimal forbidden lock sets exist on the large example. 52 pairs and four triples. None are singletons. Of the 1923 occurrence positions, 112 influence feasibility. Exactly 1105562901045452986706183460 of the 2^112 assignments to those positions admit a repair. With independent locks of probability .01, .05 and .10 the success probabilities are approximately .99481, .87753 and .59076. This is a hypothetical input distribution, with no workload inference.

## Method

Sol emphasized downward closure. Every feasible support contains a retained support of weakly lower physical cost. Any subset also respects the locks. Thus intersecting a compiled antichain with disjointness from the locks preserves feasibility and every winning visible repair under positive fees. Requiring a change instead would invalidate this, since the empty edit can hide the only allowed effect. The physical aliases are still outside the counts.

From a diagram node with low failure A and high failure B the failure predicate is A AND (locked OR B). The terminal with no supports fails, and the empty set succeeds. Convert bottom up into an ordered Boolean diagram with lock bits. Compute exact counts incorporating skipped variables. Extract minimal true supports by minimizing the union of low minimal supports with high minimal supports extended by the pivot. This adapts [reliability analysis](https://www.altarica-association.org/members/arauzy/Publications/pdf/Rauzy2006-BDDForReliabilityStudies.pdf) to the dual of the priced repair family. Feasibility diagrams require 728 reachable nodes here. The conflict family needs 114. Price queries independently skip locked branches in the source family.

## Controls

Direct price queries agreed including identities on the constructed examples and original changed sample suite. For double, 52 queries took 32581 pricing states versus 3152 numeric solver states of a different kind. In check713, 217 additional direct queries include every blocker and each deletion. 132 successful repairs witnessed, all 85 failures also refuted by units. The solver and propagation checks charged 13048567 scans. Testing the Boolean diagram used 9806 node visits. A simple blocker scan used 9209 subset tests. Indexing by each locked occurrence gave 427 key probes and 442 subset tests. Counts omit preprocessing and sorting. A sparse index is a serious baseline.

Tiny cases included 12800 lock assignments, 6088 infeasible. A family of disjoint two-ID supports yields 2^60 blockers in 120 reachable nodes with adjacent ordering. Interleaving just ten pairs reached the 80k apply memo guard. The first test did not catch this exception. Limits713 records it as unknown. Replay bash "$E/replay.sh" from the Slot with E here. Next test whether minimal blockers reconstruct physical cost and independent products, and isolate failures.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence dba7e4b3e990cecaa9545b281a280f0decb5dd40c8b4196b9dd8134b5acff222.
