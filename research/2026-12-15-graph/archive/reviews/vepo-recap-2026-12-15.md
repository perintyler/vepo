# Vepo research and branch map

15 December 2026 • Local working base `0c04464` • Integration snapshot `5510c5e`

**Goal.** Make it cheap to answer which combination of changes works, which decision changes the outcome, and how to recover work without disturbing another contributor. Judge success by correct decisions, time to a verified result, tests consumed, and good changes retained.

## Decisions at a glance

| Work | What the evidence says | Decision |
|---|---|---|
| Shared Slot reconciliation | Multiple sync paths must protect the same local work, index entries and incoming changes. | Prioritize a correctness contract and reference oracle. No shared planner is implemented here. |
| Warm and cold execution | Starting state and total time through cleanup can reverse a launch-time win. | Keep platform-specific backends. Defer clever scheduling until it wins on the full workload. |
| Execution history | [Logging test](linux-run.pVAibN/results.md) measured 0.050 ms extra to capture an edit and 0.093 ms to apply one on a single Linux Slot. | Investigate linking existing evidence. Measure indexing, recovery writes and concurrency separately. |
| Research probes | All seven passed fresh review within the fixture boundaries. | Package as opt-in research. Validate on real repositories before changing default commands. |
| Queue rescue | A larger passing set can cost extra checks. | See the dedicated comparison below. Count every execution including final validation. |

## Seven experiments

These are local Vepo Deltas sharing a Git base. Each can be found with `vepo slot path exp-<name>` while its lease is active. The exact reviewed snapshot is recorded below. The [final readiness report](final-round.1p4TSf/review.md) includes the test logs. The [first](blind-20261215.BZ0AZE/review.md) and [second](blind-round2-20261215.JjLco9/review.md) review reports describe earlier revisions.

| Delta | ID | Finding | Boundary |
|---|---|---|---|
| [exp-queue-rescue](../research/experiments/queue-rescue/README.md) | `b6f1216e2c5c` | Recovered PCAB where the queue kept AB in a six-change case. | Test the cost of finding a larger group. Keep proposals optional. |
| [exp-interaction-tests](../research/experiments/interaction-tests/README.md) | `99f979bfead4` | Pinned a missing-value regression to a combination of two passing changes. | A developer or known requirement must supply the expected result. |
| [exp-type-preview](../research/experiments/type-preview/README.md) | `12bc7837a9ad` | Compared 108 TypeScript views in 27 variants against disk diagnostics. | Fixed project and compiler. Renames can confuse site matching. |
| [exp-live-refactors](../research/experiments/live-refactors/README.md) | `9244d248f9fc` | Replayed a direct TypeScript rename against a new caller and checked runtime output. | Narrow import forms. The empty-module composition can remain unreadable. |
| [exp-review-routing](../research/experiments/review-routing/README.md) | `10f66748d24e` | Routed a review to source copies and reproduced the target Git tree. | One-line Python functions. Preserve joint changes when ownership is ambiguous. |
| [exp-rollout-paths](../research/experiments/rollout-paths/README.md) | `38b674940e39` | Found a four-stage compatible route and rejected delayed deliveries in both directions. | Sample coverage and retention assumptions constrain the result. |
| [exp-check-reuse](../research/experiments/check-reuse/README.md) | `50561ef5e46b` | Predicted six groups across sixteen checks. A deliberately omitted input produced four disagreements. | Execute every check. Real projects have additional undeclared inputs. |

The parent research Delta `codex-20261215-113638-75608` at `b8fe53490a9f` holds the smoke examples and [research note](../research/10-experiments-across-deltas.md). The seven composed without conflict in 17 operations. The integrated preview `preview-seven-iwlxto` is based on `5510c5e` with an updated index. Its local ID is `1db456184da3`. All seven probes and the shared smoke test passed in the integrated preview. It remains local. The latest local tests used Python 3.14 and a second compatibility run on Python 3.9 with Git automatic identity disabled. The previous cloud run covered the earlier versions. It exposed the Git identity error that has since been addressed.

### Queue cost study

`bench-queue-rescue-iwlxto` is a separate Vepo Delta containing the measurement harness. The study uses the existing queue, queue plus bounded rescue, Git bisect and Git single drops with bisect fallback. The sample has eight Jinja batches and one reference fixture, with three rounds each. The queue result stays authoritative. No proposal lands.

**Completed.** [PR #25](https://github.com/perintyler/vepo/pull/25) is open for review, unmerged. The measured run covered 1,050 invocations and 108 independently verified decisions. [Detailed results](https://github.com/perintyler/vepo/blob/3acedf0bc3b07f5d917d46016faf823c5ce45120/docs/benchmarks/2026-12-15-queue/README.md) and [tables](https://github.com/perintyler/vepo/blob/3acedf0bc3b07f5d917d46016faf823c5ce45120/docs/benchmarks/2026-12-15-queue/tables.md) include the flake and six-change cases separately.

| Seven deterministic Jinja batches | Tests per round | Seconds per round (median) | Changes retained per round |
|---|---:|---:|---:|
| Current queue | 70 | 100.58 | 43 |
| Queue + rescue | 87 | 151.43 | 45 |
| Git bisect | 52 | 145.33 | 43 |
| Git drop | 55 | 170.09 | 45 |

Keep the production queue as the default. Rescue recovered a split rename but spent more tests than either Git baseline. A better experiment would use dependency evidence before paying for all the solo tests. The VM and disk have been removed. 

After the inventory below, the remote integration tip advanced to `b30caf2` with the exploration-tier update. The new benchmark branch [bench/queue-rescue-cost](https://github.com/perintyler/vepo/tree/bench/queue-rescue-cost) is separate from the seven experiments.

### Other nonempty Deltas

`codex-20261215-012928-55095` at `bf401340c6ab` has local metrics and execution instrumentation work. It belongs to separate work in progress. `qa-fskit-dogfood` at `605f03596e35` is a single test-file Delta. Its presence provides no performance evidence. Empty historical session Deltas are excluded.

## What the earlier benchmarks establish

- [16-agent Vue integration](https://github.com/perintyler/vepo/blob/5510c5e/docs/BENCHMARKS.md) measured 16.71 s for Vepo, 54.50 s for Git worktrees and 61.59 s for Worktrunk in one Linux workload over three rounds. This does not estimate per-test performance.
- [Cold Slot experiments](https://github.com/perintyler/vepo/blob/7a63a7d/docs/benchmarks/2026-12-14-cold-slots/results.md) measured the full lifecycle including traversal and teardown. Sparse Git finished in 2,274 ms on macOS and 596 ms on Linux. A live native worker took 1,256 and 469 ms respectively, after it had already been created. Every fresh Slot path tested lost to sparse Git in that comparison.
- [Retained directory sequence](https://github.com/perintyler/vepo/blob/1c3e48b/docs/benchmarks/2026-12-15-sequence/results.md) showed a live worker close to a retained sparse Git checkout at steady state. The kernel total per transition favored a live worker over a full Git checkout, 50 versus 123 ms. On ripgrep, the retained worktree finished in 808 ms and the live worker in 824 ms. The study used a research revision.
- [Earlier cloud Linux run](https://github.com/perintyler/vepo/blob/551b446/docs/benchmarks/2026-12-14-cloud-linux/README.md) is a different two-vCPU environment. [Everyday commands follow-up](https://github.com/perintyler/vepo/blob/175f04b/docs/benchmarks/2026-12-14-everyday-linux/FOLLOWUP.md) corrects the Chromium landing result and discusses order effects. There is no verified NFS result in this inventory.

## Architecture research still open

1. **Source.** Keep Delta identity separate from directory state. Composition, cross-testing, verification and retained source history exist. Equal ancestry does not prove a working directory still has the intended content.
2. **Reconciliation.** Compare previous and desired views with observed disk contents and the Git index. Keep ownership separate from local modifications. Refuse destructive steps when observations are incomplete. Test recovery, idempotence, reversible clean transitions, convergence and path independence against a fresh checkout on actual macOS and Linux filesystems.
3. **Recovery.** A concurrent checkpoint can publish merged changes while the Slot still contains the earlier version plus local work. A private recovery graph could pin the latter and journal the transition outside the directory. Keep private history out of published ancestry. Design for concurrent writes and distinguish process-crash recovery from power-loss guarantees.
4. **Execution evidence.** Link tested input IDs, test source, environment, starting state and outcome. Execution telemetry can be incomplete. Recovery requires stronger durability. Automatic reuse, speculative execution and an optimized Slot scheduler remain deferred.
5. **Further hypotheses.** [A proposed evaluation plan](compatibility.HkCXAs/research.md) covers finding missing requirements via disagreements, choosing a test to distinguish explanations, revisiting abandoned changes with owner consent and replaying future requirements against earlier design alternatives.

## Research library

| Note | Question or lesson |
|---|---|
| [Mac projection](https://github.com/perintyler/vepo/blob/5510c5e/research/01-projection-benchmarks.md) | Which filesystem approaches make a directory ready, and what work happens later? |
| [Delta representation](https://github.com/perintyler/vepo/blob/5510c5e/research/02-delta-and-split-plane.md) | Separate source edits from artifacts and lift edits into a reusable representation. |
| [Tree-sitter](https://github.com/perintyler/vepo/blob/5510c5e/research/03-treesitter-diff-lifter.md) | Recover semantic operations from ordinary writes with text and blob fallbacks. |
| [Python and Rust](https://github.com/perintyler/vepo/blob/5510c5e/research/04-non-js-ecosystems.md) | Treat virtual environments, build paths and compiled artifacts as distinct dependencies. |
| [Linux projection](https://github.com/perintyler/vepo/blob/5510c5e/research/05-linux-overlayfs-and-synthesis.md) | Evaluate OverlayFS against native macOS mechanisms under their actual operating constraints. |
| [Parallel coding](https://github.com/perintyler/vepo/blob/5510c5e/research/06-parallel-coding-review.md) | Establish what a passing check observed before making concurrency claims. |
| [Competitive targets](https://github.com/perintyler/vepo/blob/5510c5e/research/08-best-in-class-targets.md) | Define stronger baselines and fair head-to-head tests. Published third-party numbers need local replication. |
| [Composition adoption](https://github.com/perintyler/vepo/blob/5510c5e/research/09-combining-adoption.md) | Three sampled stores retained no multi-parent Deltas in that sample. Retention and fast-forwarding limit inference. Make useful comparisons available at the point of failure. |
| [Cross-Delta experiments](../research/10-experiments-across-deltas.md) | The rationale and three original examples behind the seven probes. |

See also [alternatives](https://github.com/perintyler/vepo/blob/5510c5e/docs/COMPARISON.md), [the v2 roadmap](https://github.com/perintyler/vepo/blob/5510c5e/docs/V2_ROADMAP.md), [the VFS architecture](https://github.com/perintyler/vepo/blob/5510c5e/docs/VFS_ARCHITECTURE.md) and [benchmark rules](https://github.com/perintyler/vepo/blob/5510c5e/GOAL.md). The numbered notes skip 07 in this checkout.

## Git branch inventory

GitHub listed 45 branches in the snapshot. The local checkout also retained two remote-tracking names absent from the GitHub listing. “Included” means the branch tip is an ancestor of the inspected `origin/main` at `5510c5e`. A separate tip can contain overlapping work or earlier versions of changes already applied elsewhere. Branch names and titles alone establish no performance result.

### Benchmarking and research

| Branch | Tip | Relation to main | Focus |
|---|---|---|---|
| [bench/cloud-linux-2026-12-14](https://github.com/perintyler/vepo/tree/551b446) | `551b446` | Separate tip | Earlier two-vCPU Linux measurements with a separate btrfs supplement. |
| [bench/everyday-commands](https://github.com/perintyler/vepo/tree/175f04b) | `175f04b` | Separate tip | Everyday Git workflows. Read the correction before using any Chromium landing number. |
| [bench/explore-default-and-weekly-proof](https://github.com/perintyler/vepo/tree/0b8256f) | `0b8256f` | Separate tip | Default to exploratory runs and reserve more extensive measurements for scheduled checks. |
| [bench/focused-workflow-trials](https://github.com/perintyler/vepo/tree/3f6c9ab) | `3f6c9ab` | Included | Separate time to edit from the time to finish the complete workflow. |
| [bench/lock-and-load](https://github.com/perintyler/vepo/tree/8c3d319) | `8c3d319` | Separate tip | Prevent overlapping benchmarks and flag noisy machines. |
| [bench/retained-worktree-sequence](https://github.com/perintyler/vepo/tree/1c3e48b) | `1c3e48b` | Separate tip | Compare an already live worker with a retained Git directory across related versions. |
| [bench/sixteen-agents](https://github.com/perintyler/vepo/tree/1039446) | `1039446` | Included | Compare parallel Vue changes, integration and verification. |
| [bench/tiers](https://github.com/perintyler/vepo/tree/140b2c5) | `140b2c5` | Separate tip | Combine the tiered harness and machine-load controls. |
| [bench/tiers-and-metrics](https://github.com/perintyler/vepo/tree/c52fd83) | `c52fd83` | Included | Record time, memory and noise across benchmark tiers. |
| [planning/adr-0001-dogfood-reliability](https://github.com/perintyler/vepo/tree/98da83c) | `98da83c` | Separate tip | Draft ADR on local metrics. The design has not been approved. |
| [research/cold-slot-projections](https://github.com/perintyler/vepo/tree/7a63a7d) | `7a63a7d` | Separate tip | Compare materialization, snapshots, lazy mounts and existing workers. |

### Feature and performance branches

| Branch | Tip | Relation to main | Focus |
|---|---|---|---|
| [feat/agent-compose](https://github.com/perintyler/vepo/tree/ec845a3) | `ec845a3` | Included | Help agents find compatible changes and preview integration. |
| [feat/btrfs-snapshot-slot](https://github.com/perintyler/vepo/tree/273075f) | `273075f` | Included | Seed Linux Slots from btrfs snapshots on supported filesystems. |
| [feat/interface-v1](https://github.com/perintyler/vepo/tree/c863bdd) | `c863bdd` | Included | Shared command, verification and evidence contracts. |
| [feat/ruby-templates](https://github.com/perintyler/vepo/tree/82e08d3) | `82e08d3` | Included | Semantic changes to Ruby constants and ERB expressions. |
| [feat/trace-replay](https://github.com/perintyler/vepo/tree/6ca0b85) | `6ca0b85` | Local tracking ref only | Exercise workflow traces under replay. |
| [feat/vue-dual-script](https://github.com/perintyler/vepo/tree/d0ea8a5) | `d0ea8a5` | Included | Improve the handling of Vue components with two script blocks. |
| [main](https://github.com/perintyler/vepo/tree/5510c5e) | `5510c5e` | Base | Integration branch at the time of this snapshot. |
| [perf/lease-startup](https://github.com/perintyler/vepo/tree/dba7074) | `dba7074` | Included | Reduce blocking during Slot opening and handle watcher failures. |
| [perf/run-dep-inputs](https://github.com/perintyler/vepo/tree/30c7ca4) | `30c7ca4` | Included | Avoid repeated validation of unchanged dependencies within a lease. |

### Reliability fixes and CI

| Branch | Tip | Relation to main | Focus |
|---|---|---|---|
| [ci/btrfs-loopback-suite](https://github.com/perintyler/vepo/tree/087641b) | `087641b` | Separate tip | exercise live btrfs snapshot suite on loopback image |
| [ci/checkout-runtime](https://github.com/perintyler/vepo/tree/e17cad6) | `e17cad6` | Included | use checkout v7.0.1 on hosted Linux and macOS runners |
| [fix/btrfs-snapshot-correctness](https://github.com/perintyler/vepo/tree/408a828) | `408a828` | Included | Merge branch 'main' into fix/btrfs-snapshot-correctness |
| [fix/cargo-target-flock-unlock](https://github.com/perintyler/vepo/tree/d15b724) | `d15b724` | Separate tip | explicitly LOCK_UN flock probes and SeedLock drop |
| [fix/ci-linux-tests](https://github.com/perintyler/vepo/tree/455e71f) | `455e71f` | Included | drive slot-create copy progress through a gate instead of wall-clock delays |
| [fix/dependency-isolation](https://github.com/perintyler/vepo/tree/78ef240) | `78ef240` | Included | isolate Bun and shrinkwrap inputs and refuse stale lease execution |
| [fix/exact-slot-markers](https://github.com/perintyler/vepo/tree/d69ad67) | `d69ad67` | Separate tip | match exact slot marker files instead of .vepo-slot-* prefix |
| [fix/force-remove-tracked-index](https://github.com/perintyler/vepo/tree/5e89067) | `5e89067` | Separate tip | guard force_remove_index_entries against base-tracked paths |
| [fix/grep-line-semantics](https://github.com/perintyler/vepo/tree/81fe071) | `81fe071` | Included | strip \n from the pattern instead of re-searching lines (review) |
| [fix/lease-sync-guard-advice-and-filemode](https://github.com/perintyler/vepo/tree/05ec3f6) | `05ec3f6` | Separate tip | update IGNORED_ADVICE expectation to match reopened-slot wording |
| [fix/linux-readonly](https://github.com/perintyler/vepo/tree/a267116) | `a267116` | Included | Apply Linux readonly rules to MCP lease dispatch as well |
| [fix/mcp-lease-connect-error](https://github.com/perintyler/vepo/tree/2456e97) | `2456e97` | Separate tip | hold ENV_LOCK around UnixListener drop in lease connect test |
| [fix/metrics-dedup-and-test-isolation](https://github.com/perintyler/vepo/tree/5fd1e94) | `5fd1e94` | Local tracking ref only | avoid re-counting untouched ops and isolate export_pr/check_cmd tests |
| [fix/mount-request](https://github.com/perintyler/vepo/tree/ea9e5bf) | `ea9e5bf` | Included | publish complete switch requests before notifying the daemon |
| [fix/no-cross-mount-delete](https://github.com/perintyler/vepo/tree/06702d9) | `06702d9` | Separate tip | do not cross mount-point boundaries when deleting trash/gc dirs |
| [fix/open-settle-writes](https://github.com/perintyler/vepo/tree/c3538ec) | `c3538ec` | Separate tip | settle writes across two polls before publishing |
| [fix/project-dependency-checks](https://github.com/perintyler/vepo/tree/f179609) | `f179609` | Included | check external environments and publish complete directory caches on Linux |
| [fix/publication-race-flake](https://github.com/perintyler/vepo/tree/da017a8) | `da017a8` | Included | editor saves by rename so a poll never sees a truncated file |
| [fix/slot-correctness-followup](https://github.com/perintyler/vepo/tree/43586ca) | `43586ca` | Included | Slot refusals reach the user; vepo run saves before syncing (review) |
| [fix/slot-create-timeout](https://github.com/perintyler/vepo/tree/b2904c6) | `b2904c6` | Included | Emit deps/hydrate-base progress, isolate per-spawn progress files, and cfg(unix) guard |
| [fix/slot-head-moved](https://github.com/perintyler/vepo/tree/cbca032) | `cbca032` | Included | Keep source-only skeletons usable without Git metadata |
| [fix/slot-marker-ops-and-refusal-advice](https://github.com/perintyler/vepo/tree/9632ecb) | `9632ecb` | Included | advise per path whether a checkpoint can save it |
| [fix/slot-meta-precedence](https://github.com/perintyler/vepo/tree/fa1dd27) | `fa1dd27` | Separate tip | bind real Unix socket in slot guidance meta test |
| [fix/slot-retarget-dirty](https://github.com/perintyler/vepo/tree/b567d01) | `b567d01` | Included | Keep cur.id persisted across rebased checkpoints and track last_committed_id |
| [fix/slot-tracked-node-modules](https://github.com/perintyler/vepo/tree/c868b76) | `c868b76` | Included | Guard roll_forward_slot and warm-slot refresh against tracked/delta-touched node_modules |
| [fix/sync-all-timeout](https://github.com/perintyler/vepo/tree/a2ee5d1) | `a2ee5d1` | Separate tip | increase sync read timeout and clarify timeout error |
| [fix/tighten-stall-test-bound](https://github.com/perintyler/vepo/tree/7094871) | `7094871` | Separate tip | tighten stalled lease daemon timeout upper bound to 5s |

