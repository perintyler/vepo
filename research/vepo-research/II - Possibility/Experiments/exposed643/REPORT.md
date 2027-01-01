# Zero exposure of maximal caller sets

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. Under either caller theory, every old assignment realizing an inclusion-maximal caller vector already receives a nearest syntax repair from the minimax rule. The other historical intervals have no possible overpayment by repair638 and nearest639. Model statements only. Neither unique implementation nor compilation is assumed.

Interval and model | Old maxima | Maxima conditional on overpayment | Common
---|---:|---:|---:
16→8 original | 138073371681226752 | 96111060162969600 | 0
16→8 grounded | 189552162496315392 | 8257469763551232 | 0
16→0 original | 258928391271481344 | 42949672960 | 0
16→0 grounded | 342500483392339968 | 17179869184 | 0

## Why the comparison works

Project positive requests under old theory F and its restriction F AND event from gap642 separately. A maximal feasible request equals the exact active caller set of each of its witnesses. Any old maximal request feasible under the event must be maximal under that restriction since all restricted extensions would be old extensions too. Thus intersection of the two maximal antichains computes existential exposure exactly. Sol pointed out the trap of selecting one witness of an old maximal vector and testing only that one. With observable bit x and hidden bit y, old models unrestricted, event y, the maximal vector has both kinds of witnesses. Re-project after adding the restriction.

Apply the saved common-refinement [knowledge compilation](https://arxiv.org/abs/1106.1819) and projected request construction of translate634, with event constraints newly supplied. Count intersecting paths by synchronized low-low and high-high traversal, rejecting dead branches and adding disjoint counts. No skipped live levels in these antichains. Exact empty intersection on both the min-fill tree order and its reversal. Old counts also agree with windows635. At 16→0 grounded in forward order the intersection ends in two nonterminal pairs, but needs projections of 99242 and 5109 candidate resolution pairs respectively, and the compiled frontiers. No speedup inferred from the number of represented maxima.

539 of 800 random six-variable controls have a satisfiable restricted formula. Both orders agree with complete enumeration on those 539, with direct witness checks for nonempty intersection. Two deterministic hidden-bit controls. Next compute the largest fixed set of extra caller labels guaranteed addable to every affected vector. Empty intersection by itself need not supply a common extra label.

## Replay

Byte-identical bash "$E/replay.sh" with E here in pinned Slot. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca and gap642. Git pairs and their concatenation.

```
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195
```

Evidence 8b9521563455de5fafda259311d7a1e85a46a1bf2dcd6fbf534c64bdbdf37874.
