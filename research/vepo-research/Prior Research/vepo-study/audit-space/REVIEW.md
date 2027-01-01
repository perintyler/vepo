# Independent review of the repository-space pilot

I accept the measured result for the declared six-file fixture. The retained observations match the exact saved evidence, verifier, pilot and executable digests. The saved binary has a dirty version label. Its digest identifies the tested artifact, while a source commit alone is insufficient to reconstruct it.

[Audit script](audit.py) independently implements the fixture's legality and verifier truth tables. The audit matches all 256 recorded masks against the SQLite store, including exact parent Delta IDs in order, conflict payloads, clean file operations, and the recorded results. It also verifies the 34 canonical receipts and checks that the 37 bounded candidates have the expected source projection and runner outcome. It exercises the separator recurrence against direct enumeration on 300 independently generated factor systems and orders, covering 76,800 raw masks and 28,800 clean fact assignments. [Audit output](audit.log)

A fresh end-to-end run under the retained binary gives the same summary, every normalized oracle row, every individual canonical receipt, and every bounded row's mask and verdict. The fixture commit and Delta IDs were freshly generated. [Replay comparison](replay-comparison.log)

## Native held-outs

[Held-out script](heldout.py) verifies two limits using the same native Vepo executable in a separate fixture.

- A trusted verifier on a fast-forwarded base reads telemetry in the wire predicate. All 34 canonical receipts agree after moving the axes to the new base. Exact mask 181 retains the same six facts and changes from unknown to fail. Checking the original immutable candidate still returns unknown. Scope agreement among canonical witnesses fails to establish scope completeness, even after receipt regeneration.
- An alias moves to a new exact head and adds a tracked file outside the six fact paths. The pilot accepts all three alias witnesses and reports matching fingerprints. Reading the old exact ID reports the file absent, and reading the new exact composition returns the file. The six-fact digest identifies the fixture projection, with source equality depending on the premise that those files cover all mutable inputs.

## Acceptance and follow-through

Observed reductions compare the projected phase against the exhaustive phase. The generic sampler receives 37 subset slots, whereas the projected phase uses 29 native checks plus structural observations and privileged scope knowledge. The fixture measures fewer checks against exhaustive evaluation and records what the sampler happened to see. It provides no matched-budget evidence about performance or workload productivity.

Before relying on the executable as a standalone regression oracle for the generic sampler, compare the sampler's reported runner outcome to the oracle, require exactly 37 rows in addition to 37 distinct masks, and retain exit and conflict reasons. The current archive passes the outcome and cardinality checks in the independent auditor. The retained bounded rows omit the reasons.

The pilot implements counts and a fixed set of projected witnesses. Adaptive selection of a useful candidate or an informative next check, invalidation across target moves, history-sensitive composition, and real queue or watcher comparisons remain open. An exact-effect mechanism needs both sufficient verifier input identity and proof that composing the remaining choices preserves the inputs being reused. Missing evidence leaves the candidate unresolved or requires an exact check. The held-outs support retaining both conditions in any planner admission rule.

From the investigation root, run:

```sh
python3 -B audit-space/audit.py
python3 -B audit-space/heldout.py --vepo ./vepo
```
