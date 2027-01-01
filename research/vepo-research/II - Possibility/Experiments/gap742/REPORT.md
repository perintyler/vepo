# The missing 1152 require a different physical repair

Private 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, stars741 e6baa804122a0faa5fa549636d96d83c70c3ebde775ecb096015cce60b61aa88. (80,64) input 7. Predicted marker 606 on and label 647 off. Refuted by minimum 61 for that combination, above the target of 60. Both flags on gives 2304 outputs at 60, halved by pinning all labels outside gate 668 to their nearest values. Marker absent gives the unique optimum at 59 and 458900 at 60. This partition by [algebraic counting](https://arxiv.org/abs/1211.4475) agrees with the earlier total 461204. Ten conditional ordinals and pinned independent physical solves agree. The observed difference outside this gate was exactly labels 148 and 152 in setup.rs.

## Proof for the entire family

These labels directly read physical switches 126 and 129, initially off and on respectively. The marker reads 668 initially off. The final theory contains implications 129 to 126 and 129 to 668, with 126 to 668 already in the base. Split only on the final value of 129 with 668 on. In both cases unit propagation forces 60 payment bits, leaving no room for another flip at the target. The complete masks are the original p plus 668 when 129 ends off and p without 129 plus 126 and 668 when 129 stays on. This establishes necessity across all representatives, addressing Sol's challenge that a single different mask cannot prove uniqueness.

For each forced mask substitute into all final clauses and caller equations on the old physical variables. Pin the original observations and derive equivalences for every final flag relative to the nearest output. Eliminate old bits by [resolution](https://arxiv.org/abs/1502.02799). Both formulas give exactly seven free flags (642–646,649,651), implications 654 to 641 and 652 to 650 and fixed changes 606 and 647. The second adds fixed changes 148 and 152. All other changes are absent. The flags have exactly 2^7 × 3 × 3 = 1152 solutions per case, every one extendible. No marker-on solution reaches 59. The second family cannot result from a single extra switch because its changes outside the gate do not involve 668. The first was counted by stars741. The new family is disjoint from that union and exactly exhausts its gap.

The conditional nearest index uses 38 diagram nodes after preprocessing. The two independent elimination certificates use 60 resolution literal charges each, over 16000 scans each. These are conditional correctness results on a historical model. No execution or timing. Replay bash "$E/replay.sh". Next exploit local lower bounds to clip expensive hidden alternatives before projection, targeting seven failed cases without imposing global cardinality width.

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

Evidence c48d5b2f721984a4e293638a01e291426bcb78db704aacf49330aa3dcbf10a9e.
