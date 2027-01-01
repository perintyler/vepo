# Exact schedules in a 1401-digit universe with little practical upside

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. types799 ac243d81c3a0d5542c734a5b21153c7bdc7bf8a3977ed3f448760a587ad40af4. Direct runs, bash "$E/replay.sh". Solve the all-reachable-degrees variant only. Isolated maximum-arity group of each panel case, no sharing. Dense forward scans plus every in-range reverse split at supported parent degrees.

## Exception algorithm

Shift supports to minimum zero. Remove zero spans. Combining zero with zero costs two. Combining zero with a positive subtree of support S costs span(S)+1+|S|. Every such S contains each constituent leaf support by choosing zero elsewhere. Thus contracting all zero leaves and attaching them together at a cheapest leaf is optimal. If all leaves have span zero any tree works.

Let h be the maximum successive support gap, at least two by convention. An ordinary leaf is dense with span ≥h−1. Everything else is exceptional. A product containing an ordinary leaf has dense support, since adding any next leaf unions translates of an interval long enough to leave no holes. A dense parent therefore charges exactly twice the full rectangle even when its children are gapped. This specifically requires all supported parent degrees.

Tabulate optimal exceptional-only groups by types799. Enumerate multiset partitions of the exceptions. For each partition complete the resulting groups together with ordinary leaves using [Huffman](https://facultyweb.cs.wwu.edu/~wehrwes/courses/csci241_23s/lectures/L20/L20A.pdf) under dense accounting, using batches of repeated spans. Minimize over these totals. A completion can join two exceptional groups, making actual work *lower* than the dense surrogate. However every surrogate costs at least the true optimum, since it upper bounds a realizable tree. Conversely take the maximal exceptional-only subtrees of a true optimum. All higher products have an ordinary descendant, hence dense cost. Replacing each package by its local optimum preserves support. Huffman can only improve the dense completion cost by the tree argument of ablate796. This partition's surrogate is at most the optimum, proving equality. Sol independently verified the two bounding directions. Cost remains combinatorial in the number of exceptions. Dense leaf multiplicities need only a histogram for planning, plus linear output for an explicit tree.

## Evidence

21380 explicitly enumerated labelled trees on 100 seeded small fixtures. Another 200 random type-DP comparisons and a wider gap control. Selected plans replayed at actual supports and exact integer costs. All 26 source groups solved, including the seven matching prior type DP. The 540-leaf 16→0 case 9 has 19 exceptional leaves and 490 partitions. Its (2n−3)!! trees number 1401 decimal digits, but its unshared cost drops only 466112 → 465812. Across all groups the exact optima beat the span-first baseline 26 times, 3334922 → 3332065 (0.08567% reduction). Planning took 3792 partitions and 72399 heap batches plus type DP, support computation and reconstruction. It would be misleading to present the tree count as a speedup. No inference for shared execution, one target degree, or source correctness. Next change the operations available to the optimizer by evaluating exchangeable two-term choices as one block.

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

Evidence d705051bac0594e97332497c002524b28acac064ae4a6e1b2d96be28e33035f4.
