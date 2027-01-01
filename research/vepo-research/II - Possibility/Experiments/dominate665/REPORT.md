# All exact caller preserving theories on nine revision intervals

Private b67095d60acc3636380260fec820e5e5c26e77436de3854e1f4a996e1e128cfb. Hard constraints are lexical laws and seam guards. Pick any subset of additional grounding clauses. Require exactly the full set of feasible joint truth vectors, recording inactive callers as well as active ones. The earlier positive selections in seedless662 provide necessary conditions. The six exact families from absence664 were independently reproduced. The other three now have complete families.

| Interval | Options | Essential | Minimal cuts | Free | Sufficient on essential bits | Minimum | Ties |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16→8 | 714 | 184 | 124 | 530 | 19755621855476787525873702472125 | 94 | 13824 |
| 8→0 | 410 | 110 | 95 | 300 | 990810824395146075 | 56 | 128 |
| 16→0 | 1137 | 279 | 201 | 858 | 1745655851059471430933847879277415412055932328350000 | 130 | 8847360 |

Multiply the sixth column by two to the free count. For positive requests the same minima were 32, 17, 28. The third interval overlaps the other two. These are theory counts with a static observation guarantee. They say nothing about exact source equality or runtime behavior.

## Why relative projection works

First strengthen the base by a clause per prior cut formed by disjoining every literal in its members. A model of any hitting selection satisfies every such clause. Conversely select every optional clause true at a model of this strengthened base. That gives a hitting selection admitting the model. As Sol noted, keep enforcing the prior cuts in the final Boolean function. Otherwise even the empty selection could pass by acquiring a mandatory clause at no cost.

Add equivalence bits for caller truth. Collapse signed literals proved equivalent under the strengthened base by propagating single signed assumptions in parallel. Equal implication signatures include the diagonal assumptions, so every identified pair implies each other. Retain observed representatives and any internal bit determined by them, proved by a unit contradiction in two renamed copies sharing observations with the queried bit opposite. This use of [support detection](https://www.cs.toronto.edu/~meel/Papers/iccad22.pdf) makes a larger boundary useful. All projections on the enriched boundary are equivalent to exact caller projections for hitting selections.

Resolve hidden variables from the full theory. Only boundary valuations realizable by the strengthened base matter. At each checkpoint keep completed pure boundary clauses P. Every mixed clause says its hidden part H must hold when the visible part is false, a conjunction q. Group by H. With the base and P, remove impossible contexts by unit conflict. If q implies another retained context r by propagation, H at r suffices for H at q. The same group may discard many q simultaneously since only retained contexts are used for coverage. Unresolved base variables in this implication test are existentially witnessed separately. A candidate boundary admits at least one base witness and the antecedent and consequent concern only that boundary. Thus the discards preserve every residual hidden solution on the promised domain. Outside P the remaining pure clauses already reject the boundary. This invariant survives further existential elimination.

Apply the same coverage test to the final pure clauses relative to the strengthened base alone, treating each as an obligation to forbid its falsifying context. Group requests into batches with a single negative-only selector implying each entire conjunction. Resolve all physical variables with the optional flags. For one active request only its singleton selector edges matter after folding equivalent selectors. The options that refute it form a monotone disjunction of terms. Dualize by minimal hitting sets and conjoin prior cuts, then delete supersets. The resulting minimal cuts are necessary and sufficient. Six old positive cuts at 16→0 ceased to be minimal. This combines [projected equivalent subset reasoning](https://arxiv.org/abs/cs/0211031) and [component caching](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf) with context reduction inside projection.

## Work and falsifiers

At 16→8 and 8→0, implication coverage reduces 3297 and 4157 requests to 308 and 153. The largest interval hits the 40M forward guard directly. Short-clause subset lookup instead reaches the million-pair guard. Filtering only impossible contexts reaches the backward guard. Adding implication coverage at intermediate levels gives 39442 resolution pairs in the full projection and 11341 final clauses. Filtering leaves 6930 contexts then 591 representatives. Groups of 16 exhaust the order cap. Groups of 32 cost 165284 further pairs, 35920437 ordering charges, 4277788 forward and 1187458 backward charges. The earlier positive compilation, cached source extraction, proof checking and versioned failed attempts cost extra. Arbitrarily many incomparable contexts can survive.

Some cut components exceed local enumeration budgets. Branch on a high-incidence option, decompose disconnected residuals and memoize after subsumption. Free options removed by a branch double its count per bit and stay absent at minimum. Return total, minimum, ties, multiplying independent counts and adding ties only at equal cost. The three rows above need 205, 116 and 305 residual nodes. Independently scan a fixed option order, carrying masks of unsatisfied cuts with counts and a minimum witness. Lexical order, greedy crossing count, degree and suffix merging after degree hit the 150k state cap on 8→0. Ordering recursively by separator then disconnected groups uses peaks 11, 6, 11 and the two computations agree on all nine. The returned minima hit every cut.

Checked 4128 tiny exhaustive selections. Each of 91, 77 and 173 new cuts admits a physical witness violating exactly that cut with an exact caller vector refuted in the full theory. Trace verification from saved assignments uses 25486, 15736 and 63516 lane charges. Original solving cost is substantial. Individual fixed-query solves on 16→0 total 361930785 ordering charges across 173 queries. All are within the specified per-query guard. No timing claim. Replay bash "$E/replay.sh" with E here from the pinned Slot. This rechecks saved witnesses, recomputes classification and verifies hashes. To regenerate individual assignments use witness665.py and final665.py with env. Next synthesize a universal lift recovering the exact caller vector on any model of any adequate selection.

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

Evidence 6e371a5dfa2c9f1500aa5521d8710208c6b6d828b52ba1d0a32039aeee2963b3.
