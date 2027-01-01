# A universal repair that preserves every caller bit

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. On both windows635 theories for every affected interval, the exact caller projection is unchanged by the entire seams636 guard set. Thus all functions of the caller vector, signed or otherwise, have identical achievable values. This neither preserves implementation counts nor guarantees compilation. It covers the pinned signed conjunctions, excluding untracked callers. Theoretical and machine-checked result on finite formulas.

Intervals | Worst minimum Hamming changes in V | One program for both layers
---|---:|---
32→24 | 1 | set -9 if either guard fails
24→16 | 1 | set +264 on failure
16→8 | 5 | set +1418 and +1420 together on first failure, skip entailed guard, set +270, +257 and +1 on their respective failures
8→0 | 1 | set -748 if any guard fails
16→0 | 5 | set +2005 and +2007 together on first failure, skip entailed guard, set +387, +360 and +1 on their respective failures

The four unaffected intervals have zero cost. V includes gates, excludes already projected physical choices. This is a minimax equality across old satisfying assignments for distance to any stronger assignment with identical caller vector. No claim yet that the listed program is optimal on each individual assignment.

## Certificate

For each added clause c choose a simultaneous consistent partial assignment P satisfying one of its literals. Trigger only if c is false. Under all prior clauses and the trigger, check that no old clause is falsified after P. An affected row with no set-true literal could fail only if every untouched literal is false. For any observed signed conjunction whose updated factors all become true, rule out each old false factor together with all untouched true factors. If some factor becomes false rule out the old conjunction. Contradiction by packed unit propagation proves each test. Omit a trigger only on proved contradiction of its guard violation. Identity on satisfied guards and induction prove a retraction. The reverse containment is by inclusion. Sol's two-step adversary from 00, first x OR y then NOT x, invalidates testing against only the original constraints. The checker includes the entire accepted prefix.

The one-pivot prediction fails, certifying only three of five intervals even with unit proofs. Retain that result. Extend the search with one neighbor in a threatened clause, ranked by frequency, and favor pivots shared across guards. On 16→0 grounded, this takes 27903 row visits, 82 assumption cells and 91785 literal-lane charges. No enumeration of caller vectors. The witness step pins the entire observed pattern of one old assignment. Propagate units in the stronger formula, count forced disagreements, then pack variable-disjoint violated residual clauses outside that set. Each requires one more distinct change. On 16→0 caller (2006,2017) pins 2006 true, which forces 2005 then 2007, both previously false. Three disjoint violations remain. The lower bound equals the total distinct variables touched by the program in every row of the table. Full old witnesses in double.log. All 8192 tiny plan trials and 3872 candidate override tests include exhaustive two-variable checks for soundness.

This specializes [blocked clause reconstruction](https://www.cs.helsinki.fi/u/mjarvisa/papers/jarvisalo-biere.sat10.pdf) and [generalized blocking](https://fmv.jku.at/papers/KieslSeidlTompitsBiere-IJCAI17.pdf) to guarded preservation of signed observable conjunctions with an explicit worst-case radius, using unit contradictions as sufficient certificates. No novelty claim for the underlying redundancy methods. Next derive a pointwise optimal repair, or a counterexample to locality. Then exploit observationally redundant source dependencies before projection.

## Replay

Byte-identical bash "$E/replay.sh" from pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f and seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca. Git pairs and file counts, 16→0 joins the last two.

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

Evidence 2607e218323140e5083fffb885cc70c1c272f97c5955b50600a2ba9719a2249e.
