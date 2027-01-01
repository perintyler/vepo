# 63 observations suffice and are necessary for one uniform paired lower bound

Private 3e3e846784b1b4a8a987abbfae4c445c8e73196b9bef251f3abbc77da6ee610f. Start with the 515-bit cube of family684 and its three priced changed-occurrence sets. Of 1923 occurrences, 1399 are invariant on these inputs. Select any subset of those 1399. Fix only those old activity labels, preserve only the corresponding caller labels, and charge only those occurrences and distinct paths with charged changes. Still require the old and final theories and charge all physical mismatches. Require equality of the entire efficient set of pairs (price, set of changed occurrence IDs). The minimum sufficient size in this problem is **63**. This does not say that every input agreeing on 63 bits admits the three desired lifts.

## Lower bound

All 17 distinct occurrences changed by the desired outputs must be selected. Each desired pair of endpoint models remains feasible at its price under every such selection. Suppose a feasible competitor has an undesired price and change set with no strictly better desired price. Mark all eligible omitted observations where either endpoint differs from the prescribed baseline. Every successful selection must pick one of these. Otherwise this competitor remains feasible at weakly lower price. A strict drop would put it beyond weak domination by any desired price. With no drop, the changed set is identical by positivity of byte lengths. Sol stressed that even an equal price with a different image must be excluded. A finite chain of strict improvements then still ends outside the desired family.

Witness685 checks both endpoint formulas, labels, prices and strict comparison for 42 singleton cuts and four more disjoint cuts of sizes 9,28,2,6, all disjoint from the 59 mandatory occurrences. This gives the lower bound directly. To construct the four, search locally and extend the endpoint pair by a common setting on outside coordinates, minimizing deviation from the anchor. The proof checks the actual pairs independently of the quality of that extension. It combines [implicit hitting sets](https://www.cs.toronto.edu/~fbacchus/Papers/DB_CP2011.pdf) with lower and upper Pareto witnesses.

## Upper bound and hazards

The 59 with 206,1059,1151,1888 suffice. Even retaining only 34 old and 60 final hard clauses inside 86 physical coordinates, with three retained caller labels, gives exactly the desired efficient priced images. This solve uses 55 states and 14761 scan charges. Full solutions witnessing all three prices exist by family684 and transfer across the cube. Any efficient full solution of this selected-observation problem also solves the relaxation at the same price and label changes or is strictly dominated by a known lift. The 81-coordinate restriction alone found 64. Looking beyond it allowed one observation to cover two conflicts.

The initial 17-label full solve reached 2M cells. Lazy hard-row addition encountered 49680 ties then the cumulative cell guard with sparse witness checks. Fixed-endpoint probes reached the tied-mask and then price sampling caps. An unset local target and indexing a frozen set both failed and are retained beside their corrections. Successful full singleton deletion probes cost 4542 states and 4999068 scans. The local 64-label search cost another 2395 states in 36 oracles. These exclude cut generation, proof verification, prior theory extraction and upper witnesses. The 63-label solution gives a proof of optimal price and effect conditional on attainability. The lower bound is for this precise benchmark of eligible observations and price definition.

Tiny685 checked 2240 observation sets on 70 feasible cases by brute force over endpoints and found eight requiring more than the seeds. Replay bash "$E/replay.sh" in the pinned Slot with E here. Prior family684 803ae4004a8b335cd5f4c9fb2c737673c4213f8a8fd11264200b9e530544f270. Next turn the 63 observed labels into a recognition procedure for arbitrary attached inputs beyond the cube.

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

Evidence aae5e4d32f2f3bd481306f59d6c1119e64832041bb33d9df53016e96004d4849.
