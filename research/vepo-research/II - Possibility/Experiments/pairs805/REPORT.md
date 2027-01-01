# Binary exclusions plus affine balances describe the tied families

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. laws804 222ba8c02b95030d4c74016b6c437f89603ca25ae0bb1107d793a4330cf21e24. bash "$E/replay.sh" from Slot. Direct serial runs. This tests [lossless reconstruction by projections](https://www.cs.ox.ac.uk/files/4439/GottlobMinimalCP11.pdf) with additional exact affine equations, over a compiled optimum family.

## Extraction and verification

Use only the reachable optimal proof and degree states as in laws804. Limit to the representatives of varying output bits. Compute a bit mask of individually realizable literals at each state. At a sum alternative, insert negative literals for bits positive elsewhere in that sum and omitted on the whole alternative. Take unions over alternatives. Within one product, record every pair across its independently realizable child masks and fixed literals. For a tied group with r selected of k, any two distinct items can take given orientations iff the high count among them is at most r and the low count at most k−r. Process low and high literal masks against the preceding unions accordingly. At a free group both orientations are available. A pair inside one item must share its branch. This computes every one-bit-conditioned support row jointly.

Each recorded pair has a joint witness extendible to the root by reachability and product independence. Every true pair occurs at a product or fixed assignment, or passes to a child containing both, so none are lost. Translate back to occurrence indices and complements. Forbid all missing pair patterns. Enumerate these clauses only within connected components. For each such local assignment add one count to its vector of contributions to the affine equations. Group unconstrained identical columns binomially. Multiply component sizes for binary-only counts. Convolve the grouped tables with interval pruning for the joint count. Both sides count distinct visible patterns. Since the exact optimal set is contained in the reconstruction, equality of counts proves equality of sets. All 402 small fixtures and targeted step cases agree with direct projections and reconstruction. Sol independently supplied the minimal even-parity failure. Three bits with even parity have all pairs and full rational dimension, yielding twice as many reconstructed as true solutions. With at most three members, at most two coordinates already identify points within the affine hull.

## Finite result

All **26 of 26** recovered exactly, versus 19 affine alone and five binary alone. Seven cases strictly improve on both. Double gives 17697865843019474796544 from five equations on 82 optional flags plus 12 pair exclusions, binary components of sizes 4, 2, 2 and singleton flags. Greedy gives 1551819110732672237568 from seven equations on 83 optional flags plus 18 exclusions, nontrivial components 4, 3, 2, 2. In both the only pair relation needed beyond the affine aliases is that changing 217 requires changing 91. The other excluded pairs follow from equality or complement equations and that implication.

The panel saw 465760 directed cross-mask bit visits, 79696 original sign queries, 71880 component enumeration work units and 2007 DP state insertions across both counts. Excludes compiling the original proofs, pricing and extracting the affine laws. No speedup from output cardinality claimed. These are synthetic scores on real Vepo histories. For the test price j mod 13 minus six, 74 of 82 and 72 of 83 optional occurrences on the two largest cases have zero charge. Next test transfer to nonzero prices and objectives tied to source costs.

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

Evidence 461acabbe0533aa47d733f2ee15f19009d2545f7f617b8040dd38d51df30bcfc.
