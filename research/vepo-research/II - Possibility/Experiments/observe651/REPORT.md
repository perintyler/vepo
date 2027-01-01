# Minimum fixed information to retrieve every tied repair and price

Private 2dfc8658b16c7eb98994bafdddcc371ac2f2505780fa79af347a067b42f1387a. Promise the old input x is a full model of F. Read a fixed subset of its raw variables and return exactly the nondominated triples and every corresponding edit mask, with the objectives and chunk semantics in factor650. This does not validate that promise, materialize source, index distinct images or price textual diffs. The result concerns a function on a constrained domain. Related [independent supports](https://www.cs.toronto.edu/~meel/Papers/iccad22.pdf) concern determined variables. Here the target is the complete solution relation of a nested optimization, and the lower bound covers any replacement raw variable including gate variables.

## Exact results

The coordinates are interval, number of old bits, variables in direct incidence for retained masks, and minimum fixed bits. Pairs give original and grounded layers respectively.

| Interval | Old | Incidence | Minimum |
|---|---:|---:|---:|
| 32→24 | 107 | 3,3 | 3,3 |
| 24→16 | 203 | 2,2 | 2,2 |
| 16→8 | 1132 | 47,51 | 19,17 |
| 8→0 | 697 | 10,10 | 7,7 |
| 16→0 | 1699 | 47,51 | 18,17 |

## Upper certificate

Use factor650 and its per-component plans. Read guard bits only for guards failing in at least one retained old pattern. Each old model has a pattern since pruning patterns requires a unit contradiction. For each mask on a pattern, list conjunctions witnessing violations in touched post clauses and caller indicators. Every untouched row is already valid or preserved. Remove impossible conjunctions via unit refutation on old inputs. Remove additional entries sequentially when refuted assuming all other surviving violations absent. This leaves exactly the same disjunction on the promised domain. For pricing, condition further on the absence of violations and propagate. If impossible remove the mask. Otherwise only touched chunks can change and each is active at most once across the two endpoints, as a toggled factor cannot be true at both. Record each possible endpoint as one conjunction after deleting forced factors. Sum active terms, count their paths by union, then use the counted factor650 diagram on these local choices. No untouched variables enter that readout.

For grounded 16→0 the reach-disabling repair on the faulty reconcile component works exactly when bit 2017 is off. Its byte cost is 1055 plus the selected sizes 46,25,77,35,56,45,89,106 on bits 2010 through 2016 and 2018. The paired alternative costs 1081 unconditionally in that region. This compact expression is derived, with no path templates. Relevant checks in main.log charge 180486 scans and 102683 lane operations for this readout compilation after factor650. A full query may use all 17 raw bits. Earlier all-nearest support counts concern different representations and do not imply necessity.

## Lower certificate

Every pair of old models with distinct answer sets forces a fixed reader to hit their raw difference set. Sol emphasized using disjoint sets so each contributes independently. For every reported minimum we exhibit that many pairs with pairwise disjoint difference sets within the theory. The base assignment is hex with bit i for variable i. Change exactly the bracketed indices to obtain the second assignment. Both must satisfy F. Recompute full factor650 results and check distinct answers. Thus every fixed reader requires at least that many raw variables, exactly matching the program.

First try singleton or equivalent flips using both polarities under the old theory. Then try whole mandatory masks and contextually forced changes. proof.log misses four across all theories and strong.log misses one. The remaining grounded 16→0 pair uses 25 changed variables found with two copies agreeing outside a candidate difference set. It removes (1,2,1144) while preserving (2,1,1081). See relax.log. The proof does not require minimum Hamming distance within each pair. No adaptive lower bound follows without further evidence. Test all 151 witnesses against full factor650 results and pareto647 costs, and all 19132 tiny inputs and 17581 masks via exhaustive search supplying the compiled reader only its declared subset. Next seek a common base per theory and tight adaptive bounds.

## Replay

Run bash "$E/replay.sh" from the pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 2c5ba2d481d511060380c44376386b04af7cf4b49be0d01a21adb426fb7b9e70.
