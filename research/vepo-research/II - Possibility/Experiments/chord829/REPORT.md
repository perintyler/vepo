# Closed chord search on the efficient edit curve

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. spread828 4bc0857f77ddf7505f60b3968f178e3de1315d3ee243d6c6e21e58a4815a674b. Direct runs. From Slot bash "$E/replay.sh". Input includes the two exact lexicographic endpoints from bytes824 and width825 including counts and one witness each.

Between (x,y) and (u,v) choose positive P,Q in ratio (y−v)/(u−x). Recover all efficient points with Pk+Qb≤Px+Qy at target degree using dual827 on the combined price, comparing actual bytes when pruning and sorting by combined charge for early termination. This [bicriteria](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) query includes collinear and even locally unsupported points below the long chord. A positive cap preserves global dominance and all multiplicities within it. Keep only interior discoveries, splitting remaining gaps. If none, raise the cap to P(u−1)+Q(y−1). Every strict integer interior point satisfies this, closing the gap, as Sol verified. Either coordinate gap ≤1 needs no work. Never add counts across overlapping searches. Worst case linear many queries in frontier size, and a single wide gap can still be expensive. Sol suggested a constrained successor query as a rival.

Signed and byte exhaustive tests and through m=16 sharp and flat pass. All 233 objective pairs and counts agree across 26 workloads. 22 chords and five corner retries. Double and greedy take one chord each with 35859 and 75495 pair slots. The tilted cap drops panel candidate pairs from 42271256 to 15453902. However 16→0 case 5 uses 10819642 versus 25216057. The tenfold prediction fails. Its chord contains the entire curve including all six unsupported points, but allows far too much local slack near the middle.

Using the partial operation sum in spread828 gives 19303808 versus 51579935. Adding two native endpoint block scans only gives 41581380 with 21 individual wins, still excluding preprocessing and different per-operation costs. The 448 scalar traversals contribute 954456 node visits plus 102922 power terms. No performance conclusion. Next compute endpoints internally and limit early chord queries to a thin region near the best combined score, splitting at actual efficient witnesses before expensive completion.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 0313130a0d1c2959f1b81caff95ae73071c4fc527183c420d44c85dd23897afc.
