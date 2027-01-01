# Hidden projection creates much larger separators than ordinary elimination

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, decision719 03b94c674f92a04d253db1a13189235573b2db1b7017d3d49ea8b6e6ef7028a1. The constructed double case has a hidden connected component with 614 distinct visible neighbors after units. Merge equivalent literals using binary implication components and that boundary drops to 192. Ordinary minimum-degree elimination then reaches width 35. A full hidden-first table still needs at least 2^192 entries for this graph. The largest original clause after substitution has only 36 literals. Greedy's analogous bound drops from 710 to 222. For historical (16,0) 9 the change is 120 to 13. See scope.log. Fields before each elimination are variable count, visible count and maximum clause length. Graded then unrestricted each show boundary, width on hidden, width on visible, total assignments (negative bit length for large totals) and edges including fill.

## Why

Binary implications within each strongly connected component force equal literal truth. Substitute one signed representative per pair of complementary components. Retain both polarities' physical charges with multiplicity. Every class containing a change flag is visible. Projected classes determine the original output and conversely a consistent output fixes those classes. All residual dependencies are preserved by literal substitution, including tautologies removed afterwards. Unconstrained hidden bits disappear with zero minimum. As Sol emphasized, the last member of each connected hidden component under any hidden-first order still faces every distinct visible neighbor. Every path with only eliminated internal vertices has become an edge. A hidden star shows the gap from unrestricted width one. This is a lower bound for dense primal fill on the resulting formula. Semantic simplification, different encodings and sparse representations can escape it.

## Baseline

Adapt [graded project-join trees](https://escholarship.org/content/qt6484j1kw/qt6484j1kw.pdf?v=lg#page=165) to the per-output minimum-distance problem. Hidden elimination takes minimum. After that every remaining assignment has at most one fee. Visible elimination combines the count, total minimum fees, minimum and number at that minimum by the product and sum rules in decision719. A variable must still contribute both assignments if it has no remaining clauses. Unit propagation fixes some outputs, forcing or prohibiting incoming requests. No hardware timing.

Prediction of at least ten tractable historical cases failed. Seven of 24 are within width 18 and two million assignments, and neither constructed one. All seven agree on the four statistics with intent718. The largest finished at 166332 assignments for (16,0) 9. A 400-case grid independently checks 1173 completely pinned supports and 4000 mask queries. The scripts use exact integers and preserve resource refusals. Replay bash "$E/replay.sh" here. Next keep graded elimination but replace dense factors by normalized decision diagrams and test whether visible boundary size predicts actual function complexity.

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

Evidence 58ae2166e68ccbf9058486dd52e32e3ee8394b835dc18d64fc1f79bc2e96c7e2.
