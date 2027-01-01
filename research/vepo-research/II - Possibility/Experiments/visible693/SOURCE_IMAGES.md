# Ideal repairs of an attached source image

Run from the Vepo Slot with the pinned Git objects, Python 3.13, Cargo and cached parser dependencies.

```sh
python3.13 -B research/possibility/source_images.py --compare --audit-all
python3.13 -B -m unittest discover -s research/possibility -p test_source_images.py
```

The default input is `lift_example.json`. Supply another `source_lift` model with `--model`. The input specifies a source image through a valid physical representative. An image contains the attached source paths and exact occurrence streams in the pinned interval. The source model and label inventory follow [SOURCE_POLICY.md](SOURCE_POLICY.md). This query permits the old hidden choices to vary across repairs. It preserves the entire old image and every caller label. It orders results by Pareto dominance on changed paths, total byte lengths of changed labelled occurrences, and Hamming distance between physical assignments including reach gates.

`--choice` selects a zero-based efficient output in lexicographic price and changed-ID order. A matching input has three results. The example has prices (10, 2195, 14), (11, 1960, 13), (12, 1953, 13). The shared old witness changes hidden switches 1033, 1038, 1039 and 1048 on the example at no image cost. The audit reports those changes separately from the paid flips. `--audit-all` reparses all three on a match. On a miss, the CLI solves the image problem directly and audits one selected output. `--compare` also computes the direct solution on a match. The checked source is never executed. These static guarantees exclude compiler, runtime and developer intent claims.

## Direct solver

`ImageFront.effects()` returns one attaining pair per efficient price and XOR set. XOR specifies the changed occurrence IDs, which determine the output given the input. Fix old activities by conjunction definitions. Propagate the old theory and add a copy of each remaining old variable to the existing final flip formulation. For each such pair both variables have zero cost and their mismatch forces a paid flag. Extra positive flags make a solution dominated. Clearing unreachable variables in the residual search preserves feasibility and cannot clear any positive charge of an efficient solution. In particular every changed occurrence group remains represented, including distinct images tied in price. The count of physical witnesses can change. The solver bounds residual sizes, work and depth, and stops before expanding more than 512 plans into images. A resource limit yields unknown.

## A compiled query with an exact minimum observation set

The checked predicate in `ImagePolicy.accepts(active)` takes the set of active zero-based occurrence IDs of a promised base image. It needs 374 of 1923 coordinates. Each guard literal encodes an ID plus 6000, negated for absence. Its 357 clauses contain 623 literals. On acceptance the three recorded XOR sets are the entire efficient result, with the recorded prices. Conversely even equality just of efficient XOR sets implies acceptance. This promise is specific to the pinned formulas. The CLI verifies the proof once per launch. Reuse a certified object across queries to amortize that cost.

The proof is checked by `certify` against the native formulas and direct inventory.

1. Give each effect separate old and final representatives sharing only the old labels. If a physical mismatch can be undone without losing feasibility or adding an observed difference, it contradicts efficiency. Probe necessary clauses for the incident mismatches. Undoing 989 and 995 together on the first output forces the sign of occurrence 615. Every paid sign and each required physical flip follows by contradiction.
2. From the second final representative, undo its required mask. Verify that this reconstructs the shared input image and that all three masks then realize their desired effects. Their required mismatch counts are therefore tight. On this common preimage, alternate masks exclude the wrong signs of 206 and 1125 or simultaneous activity of 1888, 1880, 1882 and 1883. Each competitor has an upper price outside weak domination by the three targets.
3. With these exclusions the common preimage is the region Q. Verify that a relaxation on 86 physical coordinates retains exactly the efficient effects across eight surviving sign cases. It retains all charged target occurrences. Any full extra efficient solution would project to a weakly cheaper solution. Some target must weakly dominate the projection and has a full lift. Equality in all prices leaves no omitted changed occurrence since every occurrence has positive length.
4. Verify that Q implies the visible guard. For any base representative with that guard, setting 28 fixed values produces a Q witness and preserves every observed label. This eliminates existential search. The JSON also records 374 opposite pairs as physical differences from the example. The two endpoints of every pair pass the base formula and have opposite guard decisions. Their nonempty visible difference sets are pairwise disjoint. Any fixed sufficient set must intersect every one, proving minimality. This bound concerns fixed sets of coordinates, not adaptive probes or formula size.

These checks certify one specialized inverse query. Verification, discovery, direct optimization, lookup and native audit incur distinct costs. Counts of images are not speedup factors.
