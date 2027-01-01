# Repairing source mixtures while preserving callers

From the pinned Vepo Slot, run the following with Python 3.13 and the local offline grammar archives used by [caller translation](TRANSLATE_CALLERS.md).

```sh
python3.13 -B research/possibility/repair_sources.py > "$TMPDIR/repair.json"
python3.13 -B research/possibility/repair_sources.py --model "$TMPDIR/repair.json"
```

The first run builds an adversarial example from the Rust projections at Git `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b` and `d6036f206787580a4b0f6d8548b43e1579589ecf`. The second reads a specific old model from the JSON fields `mapping` and `active`. All unlisted switch and gate IDs are false. Mismatched mappings and infeasible assignments are rejected. The model-specific run omits the separate universal augmentation calculation. Use `Repairs.nearest` for many in-memory queries. The code reads and parses mixed files without writing or executing them.

## What is optimized

For an old satisfying assignment find every minimum-cardinality set of variable toggles satisfying all added syntax guards and preserving the truth of all 617 caller conjunctions. Variables include reach gates and source switches with invisible occurrences. The cost measures Hamming distance in this representation. It does not minimize path or byte changes. Project private switches by resolution and recover an extension when materializing. An image can have multiple old models. The returned `active` assignment identifies the selected one.

Each isolated chunk contributes file-level inner attributes, items, both or neither, as determined by Syn. A reached item followed by a reached inner attribute violates [Rust file order](https://doc.rust-lang.org/reference/crates-and-source-files.html), including [inner documentation](https://doc.rust-lang.org/reference/comments.html). An earlier item and later file attribute are forbidden together. Require compatible LF seams and reject unsupported fragments. This exactly tests order under the chunk summaries. Reparse selected outputs separately. Neither the order test nor the [grounded caller model](GROUNDED_CALLERS.md) implies compilation or semantic equivalence.

## Certificate

1. For each guard, condition on its failure. Synthesize a simultaneous update of one or two switches. Prove by unit refutation that no old clause, previously enforced guard or caller observation can break. Skip a step only for an entailed guard. This is related to [solution reconstruction](https://www.cs.helsinki.fi/u/mjarvisa/papers/jarvisalo-biere.sat10.pdf).
2. Partition old assignments by failed guards. Every repair hits each failed scope. Let k be the smallest hit size. Check that no update can falsify another guard literal and that the number of distinct bits the fallback can touch in the partition is at most k+1.
3. Every optimum contains an inclusion-minimal hit. If it contains one extra bit, the hit alone must fail a constraint or observation involving that bit, or it would be cheaper. The failed scope touches the hit, since it was initially satisfied or was an initially violated guard. Consider old rows, every new guard and observed conjunctions. This proves completeness of one-step neighbor expansion for this bound.
4. Each proposed change has a predicate over the old bits. Recheck every touched hard row after toggling, and require each touched conjunction false both before and after. For a touched conjunction at least one literal flips, precluding simultaneous truth. Suppress larger changes wherever a size-k answer exists. Keep all ties and share reduced decision nodes between outputs.

The compiler can decline when the bound cannot be established or a resource limit is reached. It caps guard count at ten, generated candidates per enumeration stage at 200000, decision nodes per diagram at 150000 and Apply cache entries at 400000. Exponential cases remain. An optimal answer assumes an old model. The predicates alone need not describe behavior outside that domain.

## A separate caller expansion

On this input the fallback can overpay only on one coupled guard. Every other effective guard uses an independent free pair. The paired update always costs two on failure. Rule out one single-bit alternative by unit refutation and express feasibility of the other as an event. Preserve an inactive caller as well as an active one.

For a fixed set of requested additions, allow the implementation to change while retaining all previous callers. Project positive requests under the original and event-restricted theories. Among groups absent from every event vector, seek a largest fixed bundle usable alongside **every** event vector. For an original forbidden edge remove its absent groups. If the remainder is event-feasible, the removed groups constitute a forbidden bundle, since the remainder has an implementing witness. If the remainder is infeasible, no event vector can complete that edge. These conditions are also sufficient by examining any violated original edge. Optimize the resulting hypergraph by group size and count ties. Apply the repair program afterward to restore syntax at fixed caller labels.

## Pinned result

The grounded example derives five guards and 189 possible toggle masks with 374 shared decision nodes, depending on 38 input bits. Construction allocates 102619 nodes before compaction. The unique nearest change toggles 2006, preserving 272 callers. It changes `reconcile.rs` and removes the attached `reconcile/candidate.rs`. Inversion recovers the same files with hidden bit 2011 different and the recovered assignment is feasible. The fallback toggles 2005 and 2007. The largest universal bundle has 133 labels and is unique. A selected extension retains 405 labels and changes 66 paths. The JSON includes image fingerprints, parser diagnostics, change lists and work counters.
