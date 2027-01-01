# Removing implicit coupling before symbolic projection

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, symbolic721 ae2499c915d22ff6970c90b44a7060e700d855383492077b5bb24778aa5ef264. Probe every remaining variable in both polarities. If either refutes by unit propagation keep its opposite. If both force a literal keep it, and if they force opposite literals add an equivalence. Recompute units and signed equivalence components. In descending clause length test whether the remaining clauses refute the negation of the current clause. Remove it if so. Otherwise test dropping individual literals by refutation against the formula including the clause. Replace only by an implied subclause, so every model is preserved. This applies standard [unit propagation and vivification](https://arxiv.org/abs/1807.11061) to exact signed observation aliases and fees.

Sol provided x, (x or y), (x or ¬y). All are individually redundant given the others, yet deleting all changes the possible values of x. The test processes each deletion against the then current remaining clauses, preserving x. No inference from failure of propagation.

## Evidence

Under unchanged 40000 nodes the graded symbolic solver now finishes 17/24 historical inputs. Added (80,64) 5, (16,8) 5 and (8,0) 7. Both constructed cases still run out of nodes during hidden elimination. Double's boundary fell from 192 to 94. 106 fewer visible classes, 343 removed clauses, 59 shortened literals, 1034610 charged propagation literals plus 254766 scans. Greedy's boundary fell from 222 to 93. Five (8,0) cases are at 340. High-width (16,0) 5 remains at 370. No runtime inference.

The 136 conditioned checks include 133 feasible and agree with direct pinned solves on feasibility and minimum physical mismatch. Original aggregates match symbolic721 on all 14 common samples and decision719 on all 15. Counts for the two new cases without prior full projections need independent verification. Tiny exhaustive checks verify 1173 fixed effects and 4000 signed requests via dense and both symbolic orders, including earlier failures. Replay bash "$E/replay.sh" with E here.

Next exploit hidden gate assignments that force a visible cube. Instead of expanding a broad boundary, split along the cube and subtract overlap under the opposite gate assignment, accounting for alias fees at the overlap.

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

Evidence 1afdf17e2a2f18dff7df15745a9b4a684319321cab8e99e403460c16bad49dc6.
