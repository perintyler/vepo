# Can I take the workspace fix and leave the pool rewrite for later?

**Yes, on both pinned parents.** A change that would have been held back by three conflicts can be reviewed on its own. [Workspace patch](solution/first.patch) · [Pool remainder](solution/rest.patch) · [Workspace patch after parent change](solution/moved.patch)

[Problem and predeclared criteria](PROBLEM.md) · [Solver notes](solution/README.md) · [Audit results](evidence/summary.txt)

## What was measured

The solver received a real six-file change, a named review boundary and the three workspace tests. It selected the workspace implementation and tests, and extracted the shared reconciliation logic while leaving the pool module declaration for later. This required splitting a file. It did not have to discover the maintainer's intent.

Before exposing Track A's unit 10a parent, the evaluator recorded the two patch hashes. A disposable Git index independently applied the patches and compared the recombined tree to an unsplit merge into 6b09f9c. Both yielded 2214dc80ca6ee0c7182f06d815829cb2202ba0e1. The first patch changed only the permitted files and retained the exact tests. The transferred workspace tree matches the earlier study's [independent reconstruction](../2026-12-16-changing-pr/evidence/follow.txt). We now have focused execution evidence for that previously unbuilt tree.

| RentAMac candidate | Workspace switch | Reconciliation | Additional checks |
|---|---|---|---|
| [Parent with just the three new tests](evidence/control.log) | 0/3 as expected | — | All three fail on the original implementation |
| [Workspace alone](evidence/first.log) | 18/18 | 11/11 | Formatting passed |
| [Recombined on original target](evidence/combined.log) | 18/18 | 11/11 | Formatting and [two additional pool tests](evidence/pool.log) passed |
| [Workspace on Track A through 10a](evidence/moved.log) | 18/18 | 11/11 | Formatting and 7/7 workspace publication tests passed |

The [remainder conflicted](evidence/conflicts.txt) in mac_skeleton.rs, reconcile.rs and reconcile/native.rs on the changed parent. It remains unresolved. The three original regressions concern links vs files with matching bytes, directory-to-link replacement and recovery of non-UTF-8 link targets. Filtered tests are outside the counts. The two pool cases were run as an additional check because the reconciliation filter did not select them.

## Interpretation

Git and a case-specific Python script solved the requested split. Humans supplied the intended boundary and the agent chose what belonged to it. No comparative speed, automatic intent discovery, Linux qualification, full CI, pool safety or approval claim follows. These are unpublished historical patches, not a recommendation to merge on today's head. The next harder question is whether an agent can discover a useful safe split from an unstructured request, before showing it which edits or tests belong together.

## Reproduce

From a checkout containing both pinned refs, use the [solver guide](solution/README.md). Run python3 with [validate.py](validate.py) and argument split, then move, to check both source states with isolated Git metadata. An optional second argument naming an existing private scratch directory writes the corresponding tar archives, including the control. The move check compares with the historical reference tree. [audit.py](audit.py) verifies recorded tests, source identities and patch hashes. Run both Python checks from the repository root.

Only on the existing rental, in a fresh private .noindex folder, run [run.sh](run.sh) via Bash with the cell name, its tar SHA-256 and expected Git tree in order control, first, combined, moved. The archive must be named after the cell with a .tar suffix. Run [pool.sh](pool.sh) there last. The harness checks source tree equality before each build. These are diagnostic builds from exported trees with no embedded commit identity. They share compiled dependencies and clean the Vepo crates between candidates. Retrieve the logs and remove only the study's fixtures. [Cleanup confirmation](evidence/cleanup.txt).
