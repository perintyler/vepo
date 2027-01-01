# Deriving near-optimal implications removes the last targeted obstruction

Private 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, ablate750 c19e9927ff4ae2caa2a730cbcd16b76888915349ac059c0aeef4570aaeb80d36. Seven targeted successes. In (16,0) 5 **3840 outputs at 13 and 1308206768 more at 14**, with 17582 created nodes versus failure at 160000 for all four prior variants. Independent check still needed on that additional layer. On (8,0) inputs 0 through 3 the first extra layer is 613063, verified against credit749 including three new rechecks. Input 8 gets 647538. Input 0 drops from 149242 to 14236 nodes and double from 106379 to 15410. 400 small instances, 881 effects within one extra flip agree. The method still pays for the nearest index first. In (16,0) 5 it also charges 610056 propagation units, 472691 scans and 171525 units checking block costs during inference alone. No conversion to runtime.

## Method

Work with all original paired clauses including final label equivalences. Retain the certificate of disjoint payment groups and minima from native738. After simplifying units, assume each remaining literal in turn. Combine newly forced payments with prior units. Every completion must pay at least the maximum of the group minimum and the number of its forced payments, summed over groups, plus forced payments outside. This includes a constant for initially mandatory payments, which cancels against the same part of the cutoff. If the sum exceeds d+1, learn the opposite unit. Contradiction during propagation also certifies this unit. Batch updates and repeat up to four rounds. The induction preserves all assignments within budget and all cheapest representatives there. No counter wiring required. Minimize actual fees and keep two leading terms. Synthesis of [failed literal inference](https://arxiv.org/abs/1807.11061), [soft consistency bounds](https://miat.inrae.fr/degivry/Cooper10a.pdf) and paired projection.

For (16,0) 5 this adds 542 then three then zero units, over the full encoding including auxiliary variables. No implication of that many distinct physical switches. Sol's boundary has independent paid a,b,c and an optional free x disjoined with each edge clause of the triangle. Turning x off requires two payments. Unit propagation on any single assumption cannot detect the resulting one-unit-budget conflict. Absent implications are not witnesses of feasibility.

Direct runs recorded, replay bash "$E/replay.sh". Next check the remaining large answer by a different arithmetic representation and test all 26 under the same policy.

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

Evidence b5fe34690c29540b20fcb06bb21216a48a5cea3203aaf90346722ac007032565.
