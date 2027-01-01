# Linking source history to execution evidence

[Research guide](README.md) · [Production roadmap](ROADMAP.md) · [Further hypotheses](reviews/compatibility.HkCXAs/research.md)

**Design proposal.** Keep a change independent of the directory that executes it. The source graph describes which versions exist. A linked execution history would describe what we observed when we tried them. A third, private recovery history could retain work that has no published source version yet. These histories have different lifetimes and sharing rules.

## One question, four views

```text
                Base
               /    \
              A      B
               \    /
                A+B

Observation     Base    A    B    A+B
Type check       ✓      ✓    ✓     ✗
Unit tests       ✓      ✓    ✓     ✓
Regression       ✓      ✓    ✓     ✗
```

This example illustrates how an integration fault could coexist with a passing suite. A failed combination rules out that combination under those test conditions. It cannot tell us which contributor made a mistake. Two failing changes can likewise repair one another.

Use virtual views for reads and analysis. Allocate a Slot only when a command needs one. Ask for combinations on demand. Avoid enumerating every subset of a large batch. Select the next comparison by whether its result could change the decision and by its expected cost.

## A minimum useful observation

| Group | Preserve |
|---|---|
| Question | Requested comparison, base Git object, ordered immutable Delta IDs, original ref labels and independent test source |
| Execution | Exact command or replayable reference, harness and policy revision, dependency and environment fingerprints, relevant initial state and platform |
| Evidence | Unique attempt ID, complete outcome and exit, matching log reference, observed value or diagnostic, uncertainty and retry relationship |
| Cost | Execution count, wall time, resources, cache or warm-state information and remaining budget |
| Decision | Proposed change, exact reviewed tree, stale-input status, approval and required fresh verification |

A rerun creates a separate attempt without changing source identity. Keep disagreements available for diagnosis. Store references to existing logs, expire bulky output separately and mark missing evidence explicitly. Keep private inputs and secrets out of shared records. A shortened Delta ID cannot establish equality of materialized trees.

[Vepo events](crates/vepo-core/src/events.rs), [verdicts and matrix records](crates/vepo-core/src/interface.rs), [comparison execution](crates/vepo-cli/src/verify_engine.rs) and [the store](crates/vepo-core/src/store.rs) provide starting points. A complete linked history, general replay and private recovery graph remain proposals.

## What the graph could cost

The [Linux study](reviews/linux-run.pVAibN/results.md) compared existing event logging on and off in 600 randomized pairs on one warm Slot. Median paired increases were 0.050 ms for capturing a local edit, 0.093 ms for applying an incoming edit, 0.115 ms for idle sync and 0.060 ms for diff. The run-command interval included zero. Read the [cost analysis](reviews/blind-round2-20261215.JjLco9/performance.md) for sensitivity to retained output and warm transitions.

The next study should measure indexing, concurrent writers, hashing, durable recovery writes, log expiry and garbage collection separately. Compare disabled recording, existing events and linked records under the same workload. Track p50, p95, storage growth and missing observations. Report time through verification and cleanup alongside transition latency. Measure cold materialization separately on each platform.

## A separate correctness project for Slots

A common reconciliation planner could protect local work across macOS and Linux while leaving filesystem operations platform-specific. The design must account for the last synchronized view **A**, target view **B**, actual working directory **W** and any staged Git index state. Classify managed paths, preserved local work, ignored outputs and Vepo metadata before planning. An incoming path that collides with protected data must cause a refusal unless an explicit migration is available.

| Managed path condition | Proposed action |
|---|---|
| W matches A | Apply B |
| B matches A and W changed | Preserve the local change and report it |
| W matches B | Converge without rewriting |
| Both changed differently | Stop and show the conflict |

Track modes, symlinks, deletions and file-to-directory transitions. Protect staged entries independently. Write a durable intent record before mutating the directory, verify postconditions before publishing the new state and check for intervening user edits on recovery. Lossy telemetry cannot substitute for this journal.

Use watcher evidence only when coverage is continuous from a trusted baseline. On overflow, restart, missed events or uncertain ownership, rescan relevant paths or the full tree. Compare changes against a fresh materialization of the target and the explicit list of preserved exceptions. Test idempotence, reversibility and path independence on clean managed paths, preservation on dirty paths, and convergence after interrupted writes. Generate random Delta graphs with case-insensitive and Unicode filename collisions, symlinks and executable bits on native filesystems.

This work addresses correctness. Whether a fresh directory can be created cheaply depends on each backend. Keep platform-specific measurements separate from claims about the planner.

## Further research

The [hypothesis memo](reviews/compatibility.HkCXAs/research.md) outlines ways to uncover missing requirements by comparing two passing patches, isolate source and environment failures with crossed versions, revisit abandoned work with consent and assess designs against later requirements. Those pilots remain unrun.
