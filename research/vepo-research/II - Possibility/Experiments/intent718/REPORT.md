# Forcing edits needs the entire projection

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, native717 e03822d3583e1577f5294ab94d66a2037903c5a31c23855e3d01453f2675f0eb. A single free occurrence with zero input gives two feasible effects at fees 0 and 1 but the antichain retains only the empty edit. Requiring this ID reverses the answer. We seek a reusable representation before any requirements, protections, positive prices or path prepayment are known.

## Exactness

Use the paired constraints of effect_compile, add reverse implications for a distinct change bit per nonconstant occurrence, and drop positive reach pruning. For an active conjunction a change requires at least one lost term. For an inactive conjunction it requires every term to hold. Project each residual to a map from changed IDs to least physical fee. Unit propagation contributes a single set and offset. Split disconnected residuals into products on disjoint domains and combine alternative assignments by pointwise minimum without subset reduction. A positive one-way mismatch charge suffices since the gratuitous true case cannot improve a minimum. At an empty residual any unassigned flips can be false. No unassigned flag can disappear on a feasible path because it is a distinct functionally determined bit, and toggling that bit alone would otherwise preserve the satisfying completion. Sol supplied a counterexample when the output bit is itself a free decision. The clause (¬x or pay) after paying loses x, so the rule would be invalid there.

Store top products separately. Reject requested changes outside all domains. For each local ordered diagram delete forbidden high or required low branches and any edge skipping a required bit. This exactly intersects supports with the request. Subsequent local reduction suffices by disjointness. If a product competitor uses subsets in all components with at least one strict inclusion, that component must charge more and equal components cannot reduce fees. This synthesizes [projected counting](https://www.cril.univ-artois.fr/~marquis/lagniez-marquis-aaai19.pdf) and [edge-valued diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) for minimum-distance source aliases. No general polynomial bound.

## Limits and checks

Prediction failed on double. Its 341 residual components include one with 1631 variables. Compilation hit the 2M state-cell guard. Greedy hit the 40k diagram node guard. Only 14/24 historical samples finished compilation. Ordering the whole family together failed on three further samples. Among successful local compiles, sample (16,0) 9 has 832 active IDs, about 4.1641 × 10^195 outputs and 1953 live nodes. It cannot flatten within our depth bound.

Across the 14 successful historical instances, 227 noncontradictory signed requests agreed exactly with new directly pinned antichain solves on supports and minimum fees. Of 195 feasible, 170 require at least one ID absent from every original winner. Includes 14 empty queries. The direct solves scanned 3932232 literals. Full projection plus queries scanned 866789, charged 121167 node restrictions and 318403 diagram operations, in addition to encoding, components, counters and domain traversal. The repeated solves reuse neither preprocessing nor caches. No speed ratio or extrapolation to failures. Truth718 verifies 1173 supports, 400 cases and 4000 requests with 1376 feasible, after fixing a reference that kept every alias charge instead of minimizing over new aliases. Failed output retained. Replay bash "$E/replay.sh" with E here. Next preserve products recursively with projected decisions and minimize only at hidden residuals.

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

Evidence 5c2143f5a400bd318cd12be27a76da5c5601d9b414ff9c0b3369f7e63c87783d.
