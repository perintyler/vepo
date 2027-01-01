# Exact minimum unit price and tie count at every distance

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. face815 a4485fbcd5e8abb0884b54aaea6507a2f41731e757c8135d202a4eded068d4d1. Direct serial runs. From Slot bash "$E/replay.sh". This closes the missing-layer gap against full minimum-and-count dynamic programming.

Keep the maximizing degree polynomials at all reached local states of the face815 solve. For an arbitrary requested local degree j, if the polynomial is positive the minimum is (A j − M)/B with multiplicity that coefficient for local maximum M of A d − B k and B positive. This holds regardless of the parent objective because substitution at the same degree leaves the context unchanged. Sol emphasized preserving every tied branch. Otherwise recurse, skipping absent degrees by the count spectrum, combining alternatives and product splits by lowest cost and exact multiplicities. Cache fallback states. Thus even interior holes are harmless, though they may cost work. This combines [weighted scalarization](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) with top-down demand propagation. Power blocks use sorted price differences as in native802.

All **8163** occupied layer answers across all **26** source cases exactly match face815 full DP. A=B=1 has 3575270 face pairs plus 1369345 fallback degree slots, totaling 4944615 against 12300717 supported pairs for full DP. Every case uses fewer product slots. Double 595242 vs 868977, greedy 1693011 vs 2689001. The state charge including fallback and power construction is 1173202 vs 1942450. There are 3235795 recursive visits including 463988 local coefficient hits. Coverage lookup, sorting, integer operations, extra memory, index compilation and the original full spectrum are separate costs. No timing claim. The naive count of represented possibilities is irrelevant to these savings.

Changing B to two covers just one degree per case in three controls, leaving ratios 0.9999, 1.0002 and 1.0299. Fallback scans some unsupported splits. 402 exhaustive tiny grids and stride tests passed. Two independently switchable bits with labels x, y, x AND ¬y, ¬x AND y yield degrees 0,1,2 with minimum k=0,2,2. The middle hole has two winners. Next compress the surviving face polynomials themselves and avoid relying on prior full coefficient evaluation.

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

Evidence 6397ba14454c86bfec84175a8afda9d0bbf3080d1a536399a1b2e16c3e68654f.
