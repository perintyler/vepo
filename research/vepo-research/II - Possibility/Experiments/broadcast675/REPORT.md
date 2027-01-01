# Checking 192631799808 provisional Pareto ties without enumerating masks

Private 24b645cc09ab32cc1db2d7f92ea12f43fc9dd22593a7d0b1436d121ced44f8dc. All 24 real cases from refine674 now complete under the stated limits using cached tests. The largest intermediate plan at 16→0 query 9 after adding the initial 180 failures represents 192631799808 tied flip masks. The final frontier for this query has just two masks. The large intermediate count measures the cost of a poor relaxation if expanded. Direct solution is separately available.

## Proof and cost

Convert each hard failure into the conjunction of flips and nonflips making its row false. An inactive observation becomes true under a single partial assignment to the incident flips. An active one becomes false under the union of single literal failures. Use the same encoding for omitted cost terms. Retain every requirement whose test has a witness in the current Pareto plan, including tied masks.

The plan represents finite sets by alternatives and products on disjoint coordinates with fixed additions. Store one bit per test at a node for existence of a witness on the node's own support. AND across product factors, since the witnesses can be combined. OR across alternatives, first excluding any test requiring a flip in the parent's variable support absent from that alternative and the fixed additions. Exclude tests forbidding fixed flips. Apply the same missing-variable correction at each root. Sol's union of singleton x and singleton y cannot satisfy both flips. Plain OR of local answers accepts that impossible request. This uses [decomposable circuit conditioning](https://arxiv.org/abs/1106.1819) with explicit zero defaults, applied twice in [refinement](https://ojs.aaai.org/index.php/ICAPS/article/download/13605/13454/17123).

For the final input guard fix the retained scopes. A final hard clause needs an exterior witness exactly when some mask falsifies the interior part. Test these interior events together. Treat omitted touched observations and cost conditions as false before and after, as in refine674. Under the fixed scopes the residual clauses agree exactly on all 15 earlier successes. Final masks and prices matched direct solutions at all 24 anchors and all three tested cube corners each. Exhaustive small comparison includes 1028 certified inputs with 72 changed feasible non-anchor cases. The first uncached run stopped at the memo guard on three cases. Cache the test encoding once per phase.

The packed query work after encoding scales with query words times arcs, missing and fixed incidences and root padding. Computing supports, packing and unpacking are extra. For the large real intermediate family, 6615 tests give 792 hits across 228 further hard rows, 132 caller and 410 charged occurrences. Plan traversal reached 214 nodes with 221520 lane charges, plus 2141776 packing and 687960 unpacking charges. A strong independent scalar algorithm maximizes overlap with required flips subject to forbidden flips, adding independent scores and taking maxima over alternatives. It skips disjoint subtrees. It agreed on every event with 5379 unique queries, 26399 visits and 17010 relevant visits. These are different units, and the bitset approach has no established end-to-end advantage. Both avoid expanding the 192 billion proposals.

A synthetic family of 512 independent binary choices has 2^512 ties. The left-associated product exceeded traversal depth 400. Flattening its product spine into 512 independent factors preserves each count and price. All 2050 tests match the closed form and scalar answers on that family. The product construction has no protection against exponential Pareto width or plan size. Replay bash "$E/replay.sh" from the pinned Slot with E here. Input refine674 d08e784dfb71ef6e49433d956abc54c4d8d54dd85803ee6eafaa15ebfc0cd403. Next minimize the frozen scope, including terms that were missed by a single refinement trajectory.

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

Evidence 99ea4ffb5705d5a31f7511f6d90112961dd93e9948fbb92909c3db94f39e467c.
