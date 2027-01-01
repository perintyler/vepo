# Find all physically nearest visible outputs by restricting payments alone

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, integer735 d18e8be6bf051f8b5e79049ccd8130dc1fda60eeffad62e9680bafd79d69075f. **26/26** complete on the nearest-output problem. Double minimum 53, exactly 211344603217920000 ties. Greedy minimum 50, exactly 121734491453521920 ties. All 19 results available from moments729 match. Seven previously missing. Each (8,0) 0,1,2,3,8 has 35 outputs at distance 2. (16,0) 5 has 3840 at distance 13. No generalization to the whole distribution.

## Exact reduction

Construct two explicit copies of the physical variables in flip coordinates around the fixed initial model. Require old legality and old image, final hard clauses and caller equality. A distinct payment variable per physical bit is forced by either mismatch, never required to be false when matched. At minimum every gratuitous payment vanishes. Keep final activity biconditionals separately.

Propagate fixed literals in the physical hard theory. On the residual start from positive clauses and activate clauses when every negatively mentioned variable is live. Make positive variables in active clauses live. Every active clause uses only live variables, and clearing everything else satisfies each inactive clause. The componentwise minima of true payments in the active formula sum to the exact minimum beyond fixed charges. Compute each by recursively deciding a variable from a violated all-false clause, propagating, recomputing reach and splitting, with base fee zero when all-false succeeds.

Every optimum must meet each lower bound with equality and set all remaining payments false. Impose only those restrictions in the **original unpruned formula** plus exact activity flags. Use explicit forbidden subsets or a [sequential counter](https://www.carstensinz.de/papers/CP-2005.pdf). The counter marks thresholds reached in prefixes, propagating prior thresholds and incrementing on a true input. It forbids crossing the cap and actual prefix thresholds witness any satisfying budget. Count projected flags by the [graded procedure](https://escholarship.org/content/qt6484j1kw/qt6484j1kw.pdf?v=lg#page=165) of integer735. Sol pointed out that (p) and (¬z or p) can have projected z either way while only payment p is live. Clearing z permanently would undercount.

## Evidence

Double's 39 active blocks use 164 candidate or fixed payments, 210 search states and 3195 cells. Reprojecting took 7279 diagram nodes versus 109611 for the more informative four-statistic solver. All 26 together use 1173 search states, 92157 nodes (maximum 16018) and 13315268 charged propagation literals. Shared source constraints and propagation routines. Independent encoding, optimization and integer count from moments729. These metrics give no timing ratio.

Initial tiny oracle caught reversed constant handling. The corrected version passed 400 cases with 352 minimizing effects before source runs. A later review fixed an unused counter boundary above 250 inputs with zero cap. Final source rerun matched all output bytes. Extra threshold tests and full evidence preserved. Replay bash "$E/replay.sh" from Slot. Next provide random access and physical certificates on all 26, particularly the seven new cases.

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

Evidence 96d34be7bf6e2a08be53fb1b18256a2bd7dd2ffe053e9150ef667ca553072dc5.
