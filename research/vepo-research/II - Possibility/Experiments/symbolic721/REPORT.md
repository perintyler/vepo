# Symbolic hidden minimization and visible moments

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, graded720 a656055a4e65b09aa5cf7bd2e7d242abc1c3729118e89b31887fc220a332e1b0. On the same 24 historical inputs graded symbolic elimination with either natural or elimination decision order finishes the same 14. Dense tables reached 7, recursive flag decisions 15. Both constructed examples hit 40000 nodes before hidden elimination finished. The forecast failed. On (16,8) 5 only elimination order finished the hidden pass. Both orders reached visible counting on (8,0) 7 then failed. These are resource abstentions, with no conclusion on feasibility.

## Method

Use the graded720 signed substitution, cost model and bucket order. Replace dense functions by normalized [edge-valued diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) with moment terminals, combining [project-join trees](https://arxiv.org/abs/2008.08748) with a minimum then sum projection. A terminal carries count u, sum s of fees above its minimum and tie count w. At accumulated offset v the tuple is (u,s+uv,v,w). Use a separate empty terminal. Both edges of an internal node point to normalized residuals. Subtract their minimum finite offset from each feasible edge, adding it to the entering edge. Eliminate tests only when both full edges agree. Thus each residual has minimum zero. Multiplication extracts the sum of offsets, min and disjoint union can extract the lesser common shift by translation invariance. Memoize the remaining operation. The earliest remaining elimination position determines a factor's bucket independently of the decision order.

At each variable split the factors before multiplication. Compare hidden branches by pointwise minimum and visible branches by adding distinct counts and totals, merging tie counts only at common minima. If no factor mentions a visible variable, still sum both unary-cost choices. As Sol pointed out, two identical zero-fee branches have summary (2,0,0,2), while branches with fees 0 and 1 sharing a terminal give (2,1,0,1). A duplicate hidden realization contributes only one projected answer.

## Evidence

The last sample of 16→0 gives about 4.1641 × 10^195 distinct outputs, 96 at minimum 117. Elimination order used 1832 nodes through the hidden phase and 2996 total with 6183 apply calls plus planning. Direct and prior full projections verify 84 signed requests on 14 samples, 168 symbolic evaluations without mismatches. Tiny checks compare both orders, dense and exhaustive summaries on 4000 masks and 1173 fixed effects. Neither hypothetical multiplicity nor node counts imply wall-clock improvements. Replay bash "$E/replay.sh" from the Slot. Next seek semantic simplifications and identify the hard component remaining after propagation.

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

Evidence 647b1448a6082fa533f61640cf75bc0b5709926d5744c011ae8c1625b3cd9035.
