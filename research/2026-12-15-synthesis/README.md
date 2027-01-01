# Vepo research and product priorities

December 15, 2026 · 23:25 UTC snapshot · [Research index](../README.md) · [Evidence chronology](../TEST-LOG.md) · [Overhead explorer](../2026-12-15-run-overhead/vepo-warm-runs.html)

## What should Vepo make easy?

A developer pauses a half-finished change, starts a second task, lets an agent run tests on a third, and returns to the first exactly where they left it. The files, staging area, local configuration, dependencies and running services must belong to the intended task. If a directory cannot be released safely, Vepo must explain what remains there and how to recover it. A developer should be able to trust the outcome without understanding the internals.

The architecture makes the economics interesting. A named line of work points at an immutable Delta. Many lines can be searched, edited, compared and composed without a directory each. A native Slot supplies one when a tool needs ordinary files. The product bet is that the storage and setup costs can follow the number of tasks actually executing, even when many more tasks are saved. The 1, 4 and 16 task comparisons still need to establish this at realistic scale.

## What is running?

- [Upstream main at 4bf4914](https://github.com/perintyler/vepo/tree/4bf491454e6184691cce314f38434e2cb0401470) includes primary workspace switching and recovery [#29](https://github.com/perintyler/vepo/pull/29), ancestry and local file safety #30–32, Slot index and dependency work #34–37 and the #38 documentation update. [Main CI](https://github.com/perintyler/vepo/actions/runs/49671960099) and the [switch merge CI](https://github.com/perintyler/vepo/actions/runs/49671004662) succeeded.
- Local primary HEAD was 3d6ccde, nine commits behind. The installed CLI reported 3d6ccde, dirty. That revision follows #35 and precedes #37 and #29. Its local changes are unknown from the version string. Existing lease daemons may be older still.
- [The local field-dogfood preview](../2026-12-15-field/dogfood/README.md) was built from a different base, 15ebb92. It includes native reconciliation, observations, comparison tools and narrow language adapters. Reintegrate these selectively on current main. A binary switch to this older preview would also change the underlying Slot implementation.
- [PR #25](https://github.com/perintyler/vepo/pull/25) remains open for the queue benchmark. It does not ship automatic rescue. The [interface specification](https://github.com/perintyler/vepo/blob/4bf4914/docs/INTERFACE_SPEC.md) still labels D13 and D14 open even though #34 and #35 merged. Read it alongside the [independent review and compatibility record](../2026-12-15-review/README.md).

## Scorecard

These are historical comparisons within individual experiments. Timings in different rows need different interpretations. The latest revision has no equivalent full-day scorecard.

| Question | Evidence | Product implication |
|---|---|---|
| Can starting or inspecting a change be cheap? | In an [earlier cloud study](../2026-12-15-sequence-and-cold-open/RECAP.md) a kernel start and edit took 8.1 ms vs 127.5 ms for Git. Warm literal search took 84 ms vs 449 ms for ripgrep. | Preserve the direct path. Budget first-query indexing separately and distinguish a saved change from an execution-ready directory. |
| Does a whole developer task improve? | [Linux everyday loop](../2026-12-15-everyday/README.md), kernel on ext4. Vepo 6.08 s, plain Git 13.37 s, configured Git 13.18 s, Worktrunk 13.38 s, sparse Git 1.15 s. Loopback btrfs full-tree comparison 5.62 s vs 15.04 s for plain Git. | Strongest measured fit is frequent creation and cleanup of complete large trees. Sparse Git remains compelling when only part of the tree is needed. |
| What if the user keeps a directory warm? | [Sequence study](../2026-12-15-sequence-and-cold-open/sequence-benchmark/SUMMARY.md) found 50 ms for a live kernel worker vs 123 ms tuned full and 48 or 81 ms sparse. Ripgrep was 824 vs 808 ms for retained Git. On loopback btrfs the later kernel reassignment took 655 ms vs 386 ms for Git. | Offer a fast return to the same task. Manage ownership change separately. Measure setup, teardown, idle memory and retained disk. |
| What happens when dependencies dominate? | [Vue on ext4](../2026-12-15-everyday/RESULTS.md) with all eleven package directories took 3.98 s vs Git 1.40 s sharing or 2.50 s keeping a private copy. The active work was 1.22 vs 1.21 s for the private comparison. Separate root-only renewal cost 3.95 vs 3.62 s for Git rebuilding a private copy each time. | Explicitly distinguish sharing, same-owner retention and fresh private assignment. The largest opportunity here is outside the test runner. |
| Can we repair a writable install in place? | [372 MiB refresh trial](../2026-12-15-shipping/README.md) showed 534 ms vs 1,944 ms for a fresh copy. Hard links and an already-open descriptor both defeated the faster method. | Try a clean immutable seed with fresh private files per owner. Verify isolation after an old writer acts, even when a checksum initially matches. |
| Do parallel builds beat well-configured Git? | [Concurrent builds](../2026-12-15-sequence-and-cold-open/concurrent-builds/NOTES.md) and cache controls show broadly similar results through eight builds on the tested workload. A shared Cargo target across simultaneous revisions once selected the wrong binary. An [earlier Python relocation probe](../04-non-js-ecosystems.md) could run host code. | Verify which source actually ran. Separate writable build targets. Test Python editable installs and console entry points alongside Rust and JS. The old probes identify risks to retest. |
| Can parallel edits combine cleanly? | [Composition study](../09-combining-adoption.md) reproduced 14/14 compatible controlled outputs and both intended conflicts. A historical Python replay matched 55/55 vs Git 54/55. Three sampled stores showed no surviving multi-parent child among 1,943 retained child IDs. | Show a preview where users integrate work and measure adoption. Parent counts miss pruned and fast-forward history. Byte agreement alone cannot establish behavior. |

The [audit](../2026-12-15-audit/REVIEW.md) found 13 earlier directory rankings that allowed a directory-free Delta to win. Some Git comparisons used untuned settings or included installation that Vepo had already completed. Retire blanket headline ratios. Require equivalent outcomes, comparable cache state and recorded software revisions. The everyday study used 107 retained loops across six comparisons, with small samples per configuration and no quiet Mac result. Its timing paths used clean releases.

### Platform findings

The [macOS probes](../2026-12-15-sequence-and-cold-open/mac-probes/NOTES.md) suggest APFS prepared copies merit another look. In one kernel probe a spare took 550 ms and 28 MB to refill and 11 ms to claim. First Git status could dominate. Later stat-cache fixes changed the problem. Repeat on a quiet Mac before promising latency. The tested NFS server had permission friction and expensive Git traversal. [Lazy mounts](../2026-12-14-cold-slots/README.md) lost to sparse Git in the measured lifecycle. On Linux keep native ext4 as the ordinary baseline and measure opt-in btrfs snapshots on native storage separately from loopback. Shared reconciliation can unify decisions across operating systems. Cold creation remains dependent on filesystem primitives.

## What dogfooding changed

Early staged-index and dirty-switch probes reproduced cross-task leakage in 90/90 and 12/12 constructed cases. Those frequencies describe deliberately triggered defects on older builds. Subsequent fixes protect staged entries, isolate private Git metadata and writable dependencies, preserve ignored local files and quarantine interrupted switches. A real interaction between #34 and #35 broke a legacy test on both platforms. #37 restored it and added coverage for moved directories. The reviewed #37 tree passed 479 Linux and 460 macOS nextest tests with two skips each. Private Git metadata can exceed the cache cap. Hold an active Slot while staging matters. Stop writers before release.

The [overhead sample](../2026-12-15-run-overhead/README.md) matched the reported 378 events and 34 successful saves. It combines two older builds on a busy Mac. Of 120 warm runs, 81 had capture off, 39 had it on and zero were leased. Total overhead had a 3.40 s median and 24.85 s p95. Mounting accounted for 636.46 of 832.02 summed seconds. Twenty-six runs at or above ten seconds contributed 64.5% of the total. Summed durations can overlap. No causal speedup follows from these numbers. Isolated verification must keep test writes out of a live task. Other eligibility conditions restrict lease reuse even for capture-on runs.

## The seven experiments

| Experiment | Best evidence and next decision |
|---|---|
| Interaction detection | The preview CLI and MCP can run base, A, B and A+B twice on a trusted focused case. Keep opt-in. Require reproducibility and report unknowns. Cheap name overlap missed an incompatible pair. |
| Queue rescue | The [dedicated queue study](../2026-12-15-graph/archive/docs/benchmarks/2026-12-15-queue/README.md) retained 43/52 in 70 executions vs rescue 45 in 87, Git bisect 43 in 52 and Git drop 45 in 55 across seven deterministic Jinja batches. The current queue was fastest in elapsed time due to parallelism. Keep rescue bounded and advisory. |
| Type preview | Useful for selected closed TypeScript projects. Keep unsupported module resolution and ambiguous diagnostics explicit. |
| Live refactoring | A TypeScript rename can suggest updating a newly introduced sibling import. Require review and type-check the exact combined candidate. |
| Review routing | The Python adapter can propose destinations when two parents have unambiguous function ownership. Reject ambiguous ownership and stale bytes. |
| Rollout planning | Bounded probe. Try mixed reader/writer versions and order-dependent database migrations on controlled fixtures. |
| Check reuse | Apparent input equality can hide outcomes that disagree. Continue running every check and measuring would-be hits, disagreements and cost. |

[Preview capabilities](../2026-12-15-field/README.md) · [Independent reviews](../2026-12-15-field/dogfood/README.md) · [Research roadmap](../2026-12-15-graph/archive/ROADMAP.md)

Two other studies asked different questions. In a [constructed Jinja replay](../2026-12-15-graph/FINDINGS.md), grouping a split rename and ranking a repeated patch cut 51 calls to 42 and retained 45 vs 43. On [real Click, Packaging and attrs histories](../2026-12-15-field/FINDINGS.md), ordinary bisect used 24 executions per round, source-scoped Git and the graph each used 21, and import-scoped Git used 20. All found the same failures. Reconstructed trees only passed focused checks. The evidence supports better selection experiments and gives no general permission to skip checks.

## Recommended sequence

1. **Establish the baseline.** Produce a clean pinned current release build alongside the local binary. Record CLI, MCP and daemon versions. Protect active work before migrating. Reconcile stale spec entries. Replay staged, ignored, dirty, retarget, crash, dependency and private-index cases on macOS and Linux.
2. **Explain the slow tail.** Measure time waiting for a Slot, checking ownership, applying a tree, preparing dependencies, scanning, capturing and cleaning up. Record why reuse was ineligible, cold or warm state, machine load and resource use. Keep command content private. Report p50, p95 and summed overhead by mode.
3. **Choose one optimization from measurements.** Compare a retained eligible lease, current one-shot runs, and a disposable verification Slot that resets to an independently checked view. If package refresh dominates, benchmark a clean seed. If waiting dominates, measure pool pressure and idle resource budgets. Any cross-task write or wrong-tree pass disqualifies the optimization.
4. **Productize recovery.** Bring the [preview planner](../2026-12-15-graph/archive/ARCHITECTURE.md) forward. Compare previous, actual and incoming state. Classify managed, preserved and ignored paths. Journal intent before writes, rescan after watcher uncertainty, and compare results to a fresh materialization plus preserved exceptions. Test interruptions, case and Unicode collisions, executable bits and symlinks. Include clear status and recovery guidance. Current primary switching can quarantine and recover to a new ref. It cannot automatically resume every transition.
5. **Prove daily usability.** Compare a single checkout, tuned full, retained and sparse Git, Worktrunk, jj and Vepo on quiet macOS and dedicated Linux. Cover 1, 4 and 16 lines of work, switching lockfiles, editor readiness, first status, diff, search, rebase, restack, conflict resolution, landing, cleanup and a day of resource retention. Publish equivalence failures, exclusions, losses and disk/RAM alongside latency.
6. **Grow coordination from evidence.** Bind verdicts to the actual Git tree being published, expose incomplete searches, and keep private recovery records separate from execution observations. Use the graph to ask which other change invalidates a result, which migration order changes real data, or which call escaped a codemod. Start with [controlled hypotheses](../2026-12-15-field/independent/architecture-ideas.md). Require evidence on independent histories against strong Git baselines before enabling automatic decisions.

This is a synthesis of the decision-driving research, version checks and CI records. No new workload benchmark, cloud provisioning, binary upgrade or tracked repository edit was performed.

### Validation

At 23:26:47 UTC all 25 local report references resolved. At 23:27 UTC the two offline ledger audits passed, and the saved benchmark comparison was reproduced without differences. The constructed study validated 49 decisions, 330 calls and 222 pair summaries. The separate real-history study validated 330 charged executions and 54 audit executions. These are recalculations of historical data. See the [UTC command record](../events.jsonl).
