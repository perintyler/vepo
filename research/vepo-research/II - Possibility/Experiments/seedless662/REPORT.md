# Discover every sufficient theory from the two endpoint formulas

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Positive caller requests use implications from selectors. The fixed base combines lexical clauses and syntax guards. Optional clauses are every additional grounding clause, one Boolean per distinct row. The task asks which choices leave the same feasible positive requests as enabling all. Source extraction was cached. No solution seed, prior cut or witness enters classification. This extends alllaws661 by replacing the mandatory seed with batching of forbidden requests.

| Pair | Options | Essential | Free | Hits on essential bits | Irreducible | Minimum | Ties |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96→80 | 111 | 29 | 82 | 595 | 32 | 22 | 2 |
| 80→64 | 247 | 5 | 242 | 1 | 1 | 5 | 1 |
| 64→48 | 25 | 0 | 25 | 1 | 1 | 0 | 1 |
| 48→32 | 33 | 2 | 31 | 1 | 1 | 2 | 1 |
| 32→24 | 13 | 0 | 13 | 1 | 1 | 0 | 1 |
| 24→16 | 53 | 4 | 49 | 9 | 4 | 2 | 4 |
| 16→8 | 714 | 41 | 673 | 8505 | 192 | 32 | 96 |
| 8→0 | 410 | 20 | 390 | 15 | 4 | 17 | 2 |
| 16→0 | 1137 | 49 | 1088 | 152543250 | 12800 | 28 | 640 |

Multiply hits by two to the free power. The last interval overlaps the previous two. A wide number of source switches alone predicts little about the dependency graph on selectors.

## Proof and comparisons

Use the [equivalence subset](https://arxiv.org/abs/cs/0211031) objective with positive projection. Resolve physical variables on base and full separately. Their forbidden caller edges have OR aliases. On the common refinement, every new request contains a full edge selecting one caller per group, feasible under base. Thus it suffices to exclude precisely such choices. Sol warns that imposing absent callers false breaks this step even for a dropped tautological caller. Dropped selectors impose no constraints.

Pack at most 16 edges per batch greedily preferring overlapping individual callers. Resolve with every law flag and only the callers used by the batch. For each choice among the aliases, the projected clauses with caller parts contained in that choice give an OR of sufficient flag conjunctions, exact by elimination. Dualize these terms into [hitting constraints](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf). The conjunction over all batches is exact even when a caller occurs in many batches, since each request asks for its own existential witness. Subsumption across requests preserves the conjunction. This synthesis exploits the quantifier order. It would fail for a shared witness requirement.

Direct joint elimination and single-batch filtering agree in the first six intervals and 8→0. Filtering alone fails on both remaining intervals. 16→8 direct leaves a pivot beyond one million pairs and the filtered run hits the 40M forward guard. Both 16→0 variants hit that guard. Seven and fourteen batches respectively recover both results, exactly matching alllaws661 after the independent derivation. At 16→8 endpoint projections take 19669 pairs combined and batching takes 109765 more, 3141362 forward charges and 4488977 order charges. At 16→0 endpoints cost 108389 pairs and batches take 38193 more, 529935 forward and 20218158 order charges. The extra ordering passes are substantial. Smaller cases can favor direct projection when counting both endpoints. A batch containing one dense edge can still exhaust resources. Proof verification and history extraction are separate costs.

## Cross-check

Reconstruct every concrete request from the endpoint difference. For each, get proposed term sets from the mixed projection. Check by packed unit proofs on physical variables using only base plus that term. 16→0 has 7505 requests and 22702 request-term proofs. One fails pure propagation, under assumptions −205, −224 and 1241 with the single row (−1247,1210). Branching on switch 20 yields contradictions on both sides. Enumerating only products of minimal hit sets in touched cut components confirms that every hit activates some proven term. Check every cut independently by a physical model satisfying every other law and realizing a request refuted at full. The 34 individual solves for 16→0 total 40537882 ordering charges, under the recorded per-fixed-query bound for each. The sufficiency audit shares the endpoint projection, with separate logic to validate the flag dependence.

Replay bash "$E/replay.sh" from the pinned Slot with E here. Failed UP-only and diagnostic traces preserved. Next integrate the batch compiler, ranked and signed optimization, and lifting back to fully checked source models.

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

Evidence 675fb60b14d40e40ec3ae36ff50d15b745be58f68e02d79b9dd4641e66ad768d.
