# Starting factors at the first test reduces key size but increases states

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, fuse726 d84ca929284a558e1b44aa21120b43797db2637f5ec3a991adf6310f2f1d3721. Reused the fused hidden pass on all 20 completed hidden examples, retaining six prior unknowns. Two visible evaluation approaches share the same hidden accounting. We tested the 160000 cumulative node, 260000 memo and 2M tuple controls with peak RSS guard.

In a forward sweep start each remaining factor at its first test. Carry only the sorted multiset of unfinished factor nodes. At a fixed level the untouched factors are identical. The incoming prefix contributes a fee shift per prior assignment. Count, sum, minimum and ties are sufficient to aggregate prefixes sharing the same active multiset by distributivity. Account for every variable even when no test uses it. Sol highlighted the zero-fee bit doubling all counts, totals and ties. This is [layered dynamic programming](https://arxiv.org/abs/1802.08637) applied to already minimized costs. The second strategy uses the symbolic721 [bucket plan](https://arxiv.org/abs/2008.08748) to build functions with four-statistic terminals over later variables.

The sweep solves 13/20, bucket contraction 18/20. Both match prior successful totals. Double reaches 41472 simultaneous forward states at step 1376 before exhausting tuple cells. Bucket contraction completes through step 1874 and fails at step 1875 with 132570 cumulative nodes before that step. Greedy's bucket stop is step 1985. Neither constructed input is solved here. On historical (16,0) 7 bucket contraction needs 49887 cumulative nodes after fusion versus 71310 before. All 400 tiny cases and 4000 signed masks checked by both and dense. Replay bash "$E/replay.sh" here with direct runs recorded. No separate hardware claims.

Next exploit the asymmetry by switching from bucket contraction to a factored residual evaluator before large moment diagrams form. Check exact treatment of offsets and active factors representing already summed variables.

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

Evidence 94b22bc8261bb392753430041d7b32947ffaffeb29988f3fde8ce41c3785ebf6.
