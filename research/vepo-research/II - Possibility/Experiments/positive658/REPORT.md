# Positive caller languages and a sufficient subset of grounding clauses

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Base B consists of original hard laws, fixed grounding rows from core656, and guards. A positive request asks for any superset of its caller IDs on a legal output. As in visible657, force both bits 1 and 2 false. Every request remains unchanged since no hard row or observation depends on these bits and this satisfies their only guard. Flipping 2 supplies a deliberately faulty predecessor with a certified optimal repair restoring the post model.

## Exact projection

Use [resolution and projection](https://arxiv.org/abs/2305.19212) on physical variables with negative-only request selectors. The resulting clauses specify forbidden caller sets. Subsumption drops weaker restrictions. Group selectors with identical contexts by disjunction, jointly refine groups of the full and base theories and expand both edge sets over the refinement. A full forbidden edge containing no base forbidden edge is a newly lost request. Verify these edges are inclusion minimal. The counts refer to grouped requests, many raw requests can induce the same grouped edge.

| Interval | Optional rows | Base edges | Full edges | New minimal losses | Proven independent | Sufficient rows |
|---|---:|---:|---:|---:|---:|---:|
| 16→8 | 702 | 290 | 343 | 105 | 8 | 35 |
| 16→0 | 1125 | 494 | 631 | 218 | 7 | 36 |

For each loss pick one caller in each required group. Extend to a maximal base request and reconstruct a legal physical assignment. Trace a contradicting unit proof for that request in the full theory. The extracted proofs use between one and four optional rows here, checked separately by packed refutation. For an independent selection require no witness to violate a row in any other selected proof. Sol supplied an adverse example for one-sided conflicts. Activate a union of selected proof bundles. Each selected request is denied exactly when its own bundle is active, since otherwise its witness survives. Thus at least 256 and 128 distinct positive repair languages respectively, correcting the inconclusive donor search. These are sufficient constructions, without a maximum claim. The positive and exact caller observations answer different questions.

## Separation and sufficiency

Union of the representative proofs gave 23 and 35 distinct optional clauses. Both proposed subsets failed exact equivalence. Selector aliases can split in the intermediate theory. Reproject the proposal and compare to full by joint refinement, then derive full proofs for a representative of each remaining mismatch. Monotonicity and a freshly missing request guarantee progress. The initial five-step limit left six mismatch patterns on 16→8. Seven steps suffice. On 16→0 the second projection verifies all requests after adding one clause. Check both inclusion directions. The 36-row proposal uses 61429 resolution pairs in verification, compared with 99243 for the full projection. This comparison excludes search and extra validation. It does not measure runtime.

This is projected [equivalence](https://www.aiinternational.org/Papers/JAIR/Vol18/JAIR-1811.pdf) over caller selectors with a subset constraint related to [irredundant equivalent subsets](https://arxiv.org/abs/cs/0211031). The implementation uses maximal request reconstruction, small conflict traces and exact separation on Vepo. Minimizing the full CNF can retain clauses irrelevant to the projection. Next determine the true minimum and whether it is unique.

## Reproduction

Run bash "$E/replay.sh" in the pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 8677a9c7593df53c3355fccfae1b27d952f920dfc006c2b3273ddf54e7224db5.
