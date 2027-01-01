# Equal-slope multiplicities as polynomial products

Private 7995315fa87895c6330ba10a5b1da86baf68340c749b245254c89bcf1ccb9c2f. chain834 da1e607f2b500b5062b52cdf0be16fa81f54951aabe2b159e32094498700257d. Direct serial runs. Replay bash "$E/replay.sh" from Slot.

Apply standard single-point [Kronecker substitution](https://arxiv.org/abs/0712.4046) only inside equal-slope faces of the chain merge. Translate degrees independently by their first points and divide by a common gcd of all differences. For positive count arrays A,B, any output coefficient is bounded by min(max A sum B, max B sum A), since at a given output degree each input position has at most one partner. Round this bound's bit length up to bytes. Multiply the two packed integers and decode digits. Ignore digit zero, the unique already-emitted start pair. The common affine price determines the bill at each nonzero output degree. Sol derived the same bound. Packing [1,1] into binary digits on both sides fails due to the middle carry. Offset normalization cannot independently rescale exponents. See PLAN.md for span and allocation cutoffs.

All 24489 results agree with full DP. 800 random sparse controls plus signed slope, unequal strides, large carry, sparse and wide declines, high interior and physical exhaustive checks pass. Unit objective explicit pairs fall from 10176086 in chain834 to **583278**. 5833 large multiplications replace 9592808 pair slots. Charge 515086 input preparatory terms, 477719 decoded digit positions, 13424508 combined operand and result buffer bytes across cases, 61688 largest single result buffer. 263 long groups declined by density. These counts exclude internal integer multiplication temporaries. Signed replaces only 59502 slots with 198 multiplications, byte replaces none. Sorting and nonproduct charges persist. No timing or uniform improvement claimed.

The panel has been reused for several design iterations. Next establish a genuinely disjoint temporal transfer control, including discovery costs and selection failures before comparing more optimizations.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 98edc81c80fdea5b13de631a69eb9ad7f359f54705640c2be9cae31d2fcd26f8.
