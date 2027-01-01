# Native syntax removes most masks yet leaves three winners untouched

2026-12-19, relative17. For one 76-bit Vepo family native parser constraints reduce 36,310,989,573,980,160 lexical masks to 6,212,253,741,219,840. All three prespecified winning masks **and** scores survive. Removing most masks does not imply useful optimization changes for a particular objective.

## Fixed contract and data

Git 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 → 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99, from the held-out sources in search14. The existing 376 lexical choices group differing regions by their index modulo min(3,region count) per file. 23 files have one bit, one has two, 17 have three. There are 140 lexical implications. Independently project all 186 local variants (13,008,966 bytes) into one disposable Rust fixture. Require clean native syntax only for paths clean at both endpoints. Empty source stands for absence. This rule was chosen before observing outcomes after borrow16 showed a parser false positive on legal Rust. It excludes seven paths from the syntax requirement. It is not a clean-revision or compilation claim.

Every acquired receipt must match the requested Delta, path, grammar, executable flag and reported issue status. Native projection files were byte-verified. Missing or ambiguous results abort. Stable grammar and bytes determine the parse label under this contract. The fault model and recent Director observation prohibit treating a target-level error as a label for all its files.

## Measurement

On 34 eligible paths there were twelve rejected patterns, exactly indices 1,3,4,6 on stats.rs, query_plan.rs and vepo-mcp/src/lib.rs. All other eligible patterns passed. Each restriction is equality of first and third local bits, verified over the full table. Thus six implications replace twelve explicit prohibitions. Lexical and joint counts agreed between component-cached decision circuits and the independent antichain algorithm of closure13. The latter needed 28 and 26 branching nodes, respectively. Exact induced slices checked 9,216 masks.

Endpoint-aware lazy acquisition used four requests, 103 path entries and 87 reported parses across the three objectives. It acquired both endpoints and needed only 3,9,9 additional patterns. No failed interior pattern appeared in those optima. Eager acquisition needed twelve requests, 186 entries and 170 parses. Lazy therefore certified these winners without discovering the true feasible count or all implied equalities. Three selected checks used another 123 entries and 78 parses, reporting 7,7,6 errors outside eligibility. The net growth optimum was 15,049. The two alternating signed objectives scored 30 and 26. Totals include 209 Vepo commands for fixture staging, reads and the three streams. All variants were preconstructed for comparison, so this is a parser-work result only.

After preserving those negative optimization results we used 32 seeded random sign vectors (121917) as stress controls. Scores and winners changed for 22. At the first change the lexical winner 54261592516695775187216 scored 32. The admissible winner 54242857542245913923856 scored 30. Two fresh cold streams and 82 independent byte reads confirmed removal of eligible errors on query_plan.rs and vepo-mcp/src/lib.rs. Each stream reported 37 parses and each winner still had seven excluded errors. This follow-up used 85 Vepo commands. The sample is not a population estimate of programmer preferences.

Over all 35 objectives, the same signed closure optimizer on raw local prohibitions used 141 subproblems and 289,570 residual adjacency visits. With verified equalities it used 35 and 57,928. The lexical baseline needed 35 and 56,652. DPLL agreed on every score and least tied mask and used 267,435 restriction slots for raw joint constraints and 220,815 for compiled ones. These units differ. Discovery is charged separately. No timing claim.

## Exact structural boundary

A fresh Sol reviewer supplied the following sharp form of the mixed-clause obstruction. In a language of arbitrary local predicates of at most three bits admitting both uniform assignments, allow disjoint file scopes, unrestricted cross-file implications and signed integer benefits. If every predicate equals the intersection of its binary projections, each projection only excludes 10 or 01, giving maximum closure. Otherwise take a forbidden triple with all pairs individually possible. Up to permutation it is 110 or 100. In the first case pin the last bit zero. Pair witnesses force 100 and 010, and 000 is automatic, giving NAND. In the second pin the first bit one to get OR. Use a disjoint copy per edge and equality wires to vertex bits. Use gains larger than total absolute vertex reward to impose the pins, possible simultaneously by constant vertex choices. Positive gains give maximum independent set in the first case, negative gains minimum vertex cover in the second. This concerns arbitrary wiring and local predicates. It does not assert every such predicate is produced by the native parser. Compare [weighted Boolean constraint optimization](https://people.seas.harvard.edu/~madhusudan/papers/2001/kstw.pdf).

All 64 endpoint-valid ternary predicates were checked. 35 required more than binary projections. A forbidden tuple obstructs binary representation of a particular joint relation iff each opposite-valued pair extends to a global model. Indeed, under that premise forward closure of its ones under all true implications avoids its zeros. The resulting mask violates that predicate. Conversely an implication-hull model violating the full system violates some such predicate. Two copies excluding 110 can both become binary in context via y1=y2, x1⇒y2, x2⇒y1. The effective extra implications are xi⇒zi.

Even a promised implication relation on m bits may require 2^m−2 black-box local probes to learn. Only the two constants may pass. Adding any single intermediate tuple preserves closure under meet and join. Each alternative differs at one input. Checked through m=9. Structural promises can ease solving without making acquisition cheap.

## Replay

Python 3.13.12 and clean Vepo 2bb27f6. Git base d6036f206787580a4b0f6d8548b43e1579589ecf, assigned Delta 0adc44d7fb38818e528c316612c9cf647efc004bff646dac6ecb9f2dc3dabbc7 unchanged. Fixture bec936bb01d7f1a015f46ac0b6ed5bb8ac7eccea40d62f803388500e64055125 → da08006f934a3142fb8e39acf010a07976e8f49ea3644d661212d9481cd6bcde. No new configured check. Inference counts unknown. Manifest SHA-256 6294ce51319a693ffc9343f0456e36e640318c40905fa466d4ca026d6615a0ae. Frozen dependencies search14, obligations11 and closure13.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/relative17"
    bash "$E/replay.sh"

The next test is exact sensitivity across all 2^76 signed unit preferences rather than selected objectives.
