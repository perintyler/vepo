# Exact attribution and a factor certificate for the cargo target gate

Private 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, expose740 31149ff83c00d8482fbedcadd9fb43b8e8c915f4986e637a31ec1e4e567fe6f3. Across all 536 incident centers for (80,64) input 5, the fixed-mask extension union now equals **2106020151** exactly, zero pair corrections. The 122 residual outputs were accounted for. Sum across projections 50651 node creations, 3473943 scan units and 16927 memo entries. Input preparation, optimum selection and per-center formula construction are additional work. Agreement with the full projected series makes this coverage exact for this case. Complete as well on (32,24) 7 and (24,16) 5 and 7. In contrast the 482 centers of (80,64) 7 reach only 460052 of 461204. This falsifies universal coverage.

### Independent derivation

Toggle switch 667 after mask {136,137,558,559,585}. Its incident labels cover 54 occurrences of crates/vepo-project/src/cargo_target.rs and one of crates/vepo-project/src/lib.rs. Encode changed flags relative to the nearest label vector in both directions. Apply units, then eliminate hidden coordinates by [resolution](https://arxiv.org/abs/1502.02799). Replace positive and negative incident clauses with their non-tautological cross resolvents. The removed bit can be extended unless both values are blocked, exactly what these resolvents forbid. Track free flags even if no clauses remain. Only one implication survives, change 573 forces change 572. Changes 583 and 604 are fixed on, 29 flags are free and the remaining flags are fixed off except this pair. Direct local tables require four rows. Every satisfying flag assignment extends. Thus **3 × 2^29 = 1610612736** distinct outputs from this one source gate. Resolution charges 132 literal units in addition to scans. Input 7 starts with 667 on and blocks the extra flip. Center 668 gives 1152 choices there, exactly two implications times seven free bits. Width above 14 abstained in five of thirteen structural probes (665,80,425 on input 5, 425 on input 7, 146 on the other window). This cap affects the independent local table check only.

Sol refuted coverage even for unique optimal masks. Take three pairwise AND labels and old 111. Require a XOR b and b=c in the final. Allowed 011 and 100 have costs one and two. Mask {b,c} cannot extend {a}. For a fixed representative and intersection-closed feasible masks, every feasible mask must contain the minimum since the intersection would otherwise be smaller. Multiple representatives require checking that the intermediate mask works on the same representative. Replay bash "$E/replay.sh". Next identify whether 1152 absent outcomes on input 7 are additional responses of 668, another center, or a different repair.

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

Evidence 2421f6d28bad662700a48e259fa4e0c7682dc902378e67bca491c4c965752789.
