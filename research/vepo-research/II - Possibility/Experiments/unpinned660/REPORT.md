# Minimum provider theory preserving all positive caller requests

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Remove the earlier convention that twelve grounding clauses used by the source repair certificate are compulsory. Minimize over every extra grounding clause individually. Original lexical and caller laws remain fixed. Recheck both with and without the additional syntax guards. The positive request language is the family of caller ID subsets able to occur simultaneously. This is projected [equivalent subset search](https://arxiv.org/abs/cs/0211031). It omits negative caller facts and any requirement to preserve every implementation.

| Interval | Grounding clauses | Minimum | Minimum clauses common to all | Distinct optima |
|---|---:|---:|---:|---:|
| 16→8 | 714 | 32 | 26 | 96 |
| 16→0 | 1137 | 28 | 20 | 640 |

Both exact solution families are unchanged on dropping guards. Endpoint positive languages also match, checked by mutual containment. This observation alone would not establish invariance of the intermediate subsets. Both forecasts in PLAN.md failed. Before, 27 and 25 were the minimum additional counts beyond 12 compulsory rows. Counting all 12 gave upper bounds of 39 and 37. The unrestricted optima use only 3–5 and 2–3 of the previously compulsory clauses respectively.

## Proof and work

Every old disjoint-cut witness satisfied all the formerly compulsory clauses. Hence every hit remains necessary in the expanded choice space. Sol pointed out that dropping guards can make an old forbidden request possible. Test each full contradiction again without guards. The two-bit control demonstrates the danger. Let g be forced and use an optional clause NOT g OR NOT r. The clause is necessary to block request r until the fixed guard g is removed.

Under equality at the old cut bound, select exactly one row per block, including singleton blocks. A flagged projection over these options shows no solution. Even activating every row in their union is insufficient. Find requests lost between that union and the full theory. For each, relax alternative proof rows until a model meets all protected laws and realizes the request. Its violated optional rows give another necessary cut disjoint from all previous cuts. The new cuts in extra.log are verified by direct models and full unit refutations for both variants. There are five and three respectively.

Run minimum659's projection and containment conditions with the enlarged blocks. Including guards, the larger case uses 180132 resolution pairs and 16926742 forward charges for the mixed projection, yielding 1067 terms and 15 distinct conditions. From 15360 candidate tuples at the lower bound, rule out any individual option failing with all other groups activated. Every remaining combination succeeds, proving tightness and completeness. The nonconstant menu sizes are one ternary and five binary in the smaller case, one five-way and seven binary in the larger case. Two endpoint choices per family are checked against full projection separately. Cost and timing of source extraction are excluded. Full options and fixed rows are in exact.log. Next characterize all sufficient subsets including redundant choices.

## Replay

Run bash "$E/replay.sh" from the pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 3a807a64db8cad8a31f55c8a0a1a55103bfa4aa901a28fbbedbbe1910488e239.
