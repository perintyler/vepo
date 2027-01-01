# All tied repairs via conditional conflict search

Private 2dfc8658b16c7eb98994bafdddcc371ac2f2505780fa79af347a067b42f1387a. Same question as dominate648, now preserving every tied mask and admitting conditional activation reversals. All objectives minimized. Variables Boolean, all switch changes cost one, outputs are signed conjunctions, chunks are labelled conjunctions with nonnegative byte counts and one path each. Paths count once if any occurrence changes. No guarantee about compiled behavior. Closest ideas include [minimal hits](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf), [branching inside a Hamming ball](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/DantsinEtal02TCS.pdf) and [multiobjective network search](https://arxiv.org/abs/1802.08637). This synthesis branches on reversals of activation costs even at feasible intermediate solutions and compiles whole classes of unknown starting assignments.

## Coverage

Fix any old x satisfying F and nondominated feasible edit set T. Partition by exact old guard failures. Some minimal hit H of these failures is contained in T. For every H ⊆ S ⊊ T, test z=x xor S. A hard clause that fails on z must have a literal restored by T minus S. A caller newly active must lose a factor. A lost caller rules out T because the falsified factor stays false. Only touched constraints matter since S hits all failures. If z is feasible, every deactivated chunk relative to x stays deactivated at T. Unless a newly activated chunk loses a factor at T, every changed occurrence at S still changes at T. In that case z strictly improves toggle count, with no increase in paths or bytes, impossible. Thus there is always an eligible extra toggle. Sol independently derived this argument and emphasized preserving the baseline and every tie. The proof covers the empty edit and arbitrary arity conjunctions.

The first compiler collects such possible prefixes, merging by failure pattern and mask and forgetting x facts from earlier edges. Each edge must pass old unit refutation with the specific threat assumed. The stronger arm adds an existential final copy satisfying F+G and caller equivalence and forces each proposed toggle to differ. This still overapproximates possible paths. Query always tests the actual old model, feasibility and exact costs before filtering. Both variants ran out of work on six of ten historical theories, including every interval beginning at 16 or 8. Counters for rejected operations can exceed the threshold by the size of the failing charge. The generation of overapproximated prefixes alone can be prohibitive.

## Conditional version after negative result

Instead propagate old and final facts A,B separately, including root failed literal tests. Any opposite forced pair must toggle. Let M collect them. For every root hit, prove a universal upper bound using mandatory changes alone whenever old models cannot lose a hard clause or change a caller. Add these upper bounds to a shared list for the pattern. No recursive assumptions enter that list. For a branch with A,B, a lower bound counts mandatory toggles, distinct paths and bytes of occurrences pinned opposite. A universal upper bound weakly below this lower bound excludes every proper extension of M from the frontier, since the first coordinate increases strictly. Retain M on equality. On strict dominance even M can be skipped. Otherwise retain M and for each possible conflict or reversible activation condition A on the cause and B on a resolving literal. Its variable was outside M, and now has opposite forced values. Recurse. Hard and caller threats refuted under A cannot occur. Activation checks may be skipped if all potentially activated factors are already true under B. Only necessary conditions are used. If M is a proper subset of a target T, the preceding lemma therefore supplies a branch consistent with x,T. Induct on remaining toggles. Strict descent bounds recursion by variable count, but width can grow exponentially. Capped depth, guards, states and charges cause abstention. Final filtering of retained candidates is essential.

## Results

All four compilers matched 19132 exhaustive old inputs from 1200 random five-bit theories, 2492 infeasible, 470 with multiple cost vectors, 400 with ties. The latter two can overlap. Verified all 17581 nondominated masks. The x AND NOT y activation case and both singleton hits of a OR b survive. Eight independent pair guards with no costs except toggles have 6561 retained entries and up to 256 answers on one input. For n pairs these are 3^n and 2^n, motivating factoring.

Hybrid completed all ten historical theories within 18,185,420 scan charges, 1,841,791 packed lane charges, depth one beyond the root and at most 297 states per theory. Baseline numbers in main.log and hybrid.log use different work metrics and have no timing interpretation. Strict pruning lowered the maximum number of candidates in a single pattern from 48 to nine. All 151 historical witnesses matched pareto647 objective sets with no tied optima observed. The maximum across all possible old inputs is still open for masks. The inputs are overlapping and have similar code, so these results do not estimate performance on unseen repositories. Next derive a factored representation and certify a uniform bound on tied answers.

## Replay

Run bash "$E/replay.sh" from the pinned Slot with E here. Reuses fixed648 primitives, including the lower bound without the optional extra occurrence. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 1a7b88db595e918445e9143651634c352125ba854ea618f0316378b6ac7ad0b9.
