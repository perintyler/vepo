# Independent graph audit

## Result

The structural claims about the six ci66 role heads are reproducible from the retained capture and independently re-read immutable heads with `R/control` (the Slot-built Vepo executable). The six roles share Git base `cbf4767e8b8402f18a547b2fde29ab2224f0f315`; their exact operation counts are 24, 4, 6, 17, 1, and 1. Re-reading each role head by immutable ID returned the same ordered path and operation-key inventory as `capture.json`. The inventories total 53 operations, with zero shared paths and zero shared `(path, operation-key)` pairs over all 15 role pairs.

The pinned original composition has six parents, exactly these six role IDs, and all six parents report zero altered and dropped operations. The selected Rust test sets intersect in three pairs, matching the report. I verified the base commit exists and read its workspace manifest using `git show`. The executable cross-check also runs an adversarial control: it injects one actual operation into a second role and confirms the overlap detector then rejects disjointness.

Run from the Slot:

```sh
python3 ~/.cache/vepo-investigations/three.psur2dmR/audit-graph/crosscheck.py
```

The captured output is in `crosscheck.json`. The script is read-only; it does not invoke a build, check, or benchmark.

## What the evidence supports

- The role changes are structurally disjoint according to Vepo's saved lifted operation inventories.
- All 53 operations survived the original composition review intact.
- Verifier scope couples some roles: three pairs select the same Rust test crates. This is a selection overlap, not evidence that those tests were run for each historical role.
- The static contract matches and the synthetic watcher fixture are useful hypotheses/fixture evidence, separate from the observed role-operation graph.

## Limits and falsification

This validates internal consistency and the underlying immutable operation inventories, not whether the original graph capture completely represents all real interactions. The capture's hypergraph and summary are analyzed from the same evidence file, so they are not independent observations. `git show` validates the common Git base, while Vepo's virtual delta object store supplies the actual changed operation inventories.

The evidence does not establish independent *productive* intelligence, a gain from more authors, or lower coordination cost. Actor mapping, exact historical check invocations, accepted outcomes, model effort, human time, and handoffs are unavailable (`null` in the source summary). A 0.654-second interval from the final role ref event to composition binding is not end-to-end development or coordination time. Treat the seven source-match contract edges as inferred associations, not necessary dependencies. Treat the six-parent composition as one observed integration event, not 15 pairwise integration events.

No structural counterexample was found in the original six-role composition. The adversarial injected-overlap control did falsify the detector's disjointness predicate when given overlapping data, as expected. An important remaining counterexample to any broad productivity inference is that structurally disjoint edits can still share verification scope and may interact semantically; this cohort lacks historical acceptance receipts to test whether that happened.
