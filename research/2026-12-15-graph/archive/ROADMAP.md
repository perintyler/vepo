# Making concurrent changes safe to combine

**Production plan · 15 December 2026**  
[Research guide](README.md) · [Architecture](ARCHITECTURE.md) · [Evidence from review](reviews/final-round.1p4TSf/review.md)

Two agents can each deliver a passing change and still break the application together. A useful first release should let someone ask **what would happen if these changes existed together?** Vepo can answer against immutable versions while both agents keep editing. A developer should receive an example they can reproduce, the versions that produced it and an explanation of any uncertainty.

The seven experiments have passed independent review within their documented fixtures. The product interfaces below are proposals. No automation or landing policy is enabled by this archive.

## The portfolio

| Priority | Feature | What works today | First production boundary |
|---|---|---|---|
| P0 | [Interaction testing](research/experiments/interaction-tests/README.md) | An independent test isolates a combination-only regression | Report reproducible failures with a known expected value |
| P0 | [Type preview](research/experiments/type-preview/README.md) | 108 views agree with disk diagnostics on one project and 27 variants | Show new errors for supported TypeScript projects |
| P1 | [Queue rescue](research/experiments/queue-rescue/README.md) | A bounded search recovers dependent changes at an extra cost | Suggest a verified set after a failure, by request |
| P1 | [Review routing](research/experiments/review-routing/README.md) | A split correction recreates the reviewed Git tree | Propose revised copies while preserving author refs |
| P1 | [Live refactoring](research/experiments/live-refactors/README.md) | A named import rename reaches a sibling's new caller | Offer missing edits for supported transformations |
| P2 | [Rollout planning](research/experiments/rollout-paths/README.md) | A four-stage migration works under a stated retention policy | Show sample-based compatibility and counterexamples |
| P2 | [Check reuse](research/experiments/check-reuse/README.md) | Six predicted groups across 16 executions, with four disagreements in the negative control | Run every check and compare predictions with observed results |

## Release 1 · Understand concurrent changes

### Start with a shared observation model

Extend [the comparison engine](crates/vepo-cli/src/verify_engine.rs) and [its recorded results](crates/vepo-core/src/interface.rs). The first implementation needs to answer one question across four pinned versions. Record independent observations, retain references to the relevant logs, and add an interface for replaying an observation. Keep the index small and populate it when a question arises. The [architecture proposal](ARCHITECTURE.md) describes evidence, costs and recovery.

### Interaction testing

**Proposed CLI output**

```text
$ vepo interactions auth-redesign session-cache
Found 1 interaction

tests/session.test.ts:84
Missing session should return anonymous user

Base             PASS
auth-redesign    PASS
session-cache    PASS
Combined         FAIL

Reproduce with vepo replay 8cf21a
```

The session example is illustrative. In the actual [probe](research/experiments/interaction-tests/probe.py), three versions returned 10 for a missing quantity. The combined version returned a missing value. A known requirement defined the expected answer. An independent assertion exited 17 only on the combined version.

1. Resolve both candidate IDs and the common base once. Compose without moving either ref. Reject incompatible bases and represent structural conflicts explicitly.
2. Use existing repository tests first. Run one independent test source across the base, A, B and A+B. Preserve its identity independently of the implementations. The existing `vepo compare A B AB --cross-test --test-from example` provides a starting point.
3. Check every row, log ID, exit and assertion. Repeat decisive observations. Classify pre-existing failures, missing inputs, setup problems, flakes and unsupported cases separately. Show a disagreement without an independent expected answer as a question for the maintainer.
4. Return evidence, costs and replay instructions through the CLI and MCP. Allow a confirmed example to become a separate regression Delta. Add automatic input generation and shrinking after replay is reliable.

**Validation.** Replay historical merges and matched clean controls from real repositories. Count confirmed new defects per minute, false reports, inconclusive cases, replay success and all checks consumed. Reject a release that labels a setup failure as a confirmed interaction.

### Type preview

**Proposed editor display**

```text
src/payment.ts:42    Future type error · TS2322
This assignment becomes invalid when combined with payment-status-redesign.

Current version    ✓
Combined version   ✗
```

Use a persistent TypeScript service that reads snapshots from [VirtualView](crates/vepo-direct/src/lib.rs). Resolve the project's own compiler version, configuration, imports, libraries and generated sources. Share immutable file content while keeping semantic state isolated per view. Invalidate dependent files on edits and discard stale responses when either Delta advances.

Compare diagnostics at matching declaration sites across all four snapshots. The fixture supports TS2322 at named variables. A rename can mislead the matcher. A missing declaration, unresolved dependency or ambiguous location should produce `unknown` or trigger a budgeted check in a Slot. Link each finding to both change IDs and its source location.

**Validation.** Start with 20 real change pairs spanning different project layouts. Compare the result for each view against materialized `tsc` on macOS and Linux. Measure cold startup, warm p50 and p95 update latency, memory per active project, false alarms and fallback rate. The 108 fixture comparisons reuse a single underlying pair.

### Optional queue rescue

**Proposed CLI output**

```text
$ vepo queue --rescue --max-checks 5
Current queue       3 changes accepted
Alternative         5 changes verified

+ provider-rename
+ update-consumer

These changes require each other.
Additional checks   4
Additional time     7.2s
```

The figures in this CLI sketch are illustrative. Here are the [measured results](docs/benchmarks/2026-12-15-queue/README.md) for seven deterministic Jinja batches per round. Each round covered 52 changes. Times are the medians of three rounds.

| Strategy | Suite executions | Elapsed seconds | Changes retained |
|---|---:|---:|---:|
| Current Vepo queue | 70 | 100.58 | 43 |
| Queue with rescue | 87 | 151.43 | 45 |
| Git bisect | 52 | 145.33 | 43 |
| Git single drops and bisect fallback | 55 | 170.09 | 45 |

Rescue recovered the split rename, using 17 extra executions and 50.6% more time than the current queue. With two independent failures it paid nine extra executions without gaining a change. Git drop retained as many changes overall with fewer tests, and sometimes chose the other side of an incompatible pair. The [full tables](docs/benchmarks/2026-12-15-queue/tables.md) separate the flaky case and six-change fixture. All 108 decisions passed independent audit across 1,050 charged executions.

**Production behavior.** Keep the current queue authoritative. Capture the original batch failure, verify it independently and stop on unstable or unexplained outcomes. Respect an explicit check and time budget. Count retries, speculative work and confirmation. Return the proposed set, omissions, remaining uncertainty and cost. Require fresh verification of the exact chosen tree before publication.

**Next algorithm.** Use declared dependencies or failure evidence to try likely groups before the full set of solo checks. Compare strategies under equal budgets, varied ordering and independent audits. Post-processing a complete queue always incurs at least its original cost. A default change needs evidence of lower end-to-end cost or enough recovered work to justify the burden.

## Release 2 · Repair concurrent changes

### Review routing

A reviewer fixes two functions in a combined file. Identify ownership from [parent reports](crates/vepo-cli/src/assumptions.rs) and [lifting](crates/vepo-lift/src/lib.rs). Route only uniquely attributable edits to proposed copies. Keep shared and ambiguous corrections together. Verify each copy independently, then recompose and compare the entire target tree including file modes, deleted files and unrelated paths. An exact match is necessary, and a person should still confirm the attribution.

The current probe handles one-line Python functions. Expand language coverage incrementally. Start with 30 seeded edits including overlapping ownership, comments, renames and mode changes. Track misrouting and abstentions independently. Any silent misroute should block expansion.

### Live refactoring

Record the approved transformation and require it to reproduce the original edit on the base. Replay it against the sibling, compare with ordinary composition and offer only missing changes. Discover the full project and verify symbol bindings, generated files and affected tests. Decline ambiguous aliases, name capture and unsupported dynamic access. Present an explicit diff for approval.

Start with direct TypeScript imports. Test at least 20 cases, including the regression where a successful compilation hid a changed runtime string. Require zero incorrect rewrites in the supported cases and record refusals. The five-file probe still reports `unknown` when an empty-module projection cannot be read.

Preserve confirmed examples as test Deltas that can be replayed against a repair and its parents. Do not silently move a contributor's ref.

## Release 3 · Optimize execution and plan releases

### Check reuse

Predict reuse while continuing to execute every check. Track observed inputs, toolchain, dependency set, test discovery, environment, directory membership and negative lookups. Keep both observations on any mismatch and measure the CPU and storage costs of obtaining trustworthy evidence. A shell trace can miss inputs. Restrict any future skipping to independently validated, isolated runners with complete input accounting. Retain an independent final check.

### Rollout planning

Let a repository define a writer, reader and value assertion. Run every serialization and delivery in isolated processes. Assess both directions for each version pair, including delayed messages, persistent data, skipped releases and rollback. Show a counterexample for every blocked transition. The invoice fixture found a path through **Old → Prepare → Activate → New**. Retaining an older message could invalidate it. Require evidence of migration or drainage before recommending that an old reader be removed. Keep guidance advisory.

Advance dependency-aware queue selection only if the earlier comparison supports it. Defer speculative execution and Slot scheduling until measured workloads justify their resource use.

## Release gates

| Stage | Evidence required |
|---|---|
| Research | Controlled fixture, documented limits and independent review. All seven have reached this stage. |
| Alpha | Native integration with opt-in CLI and MCP, structured output, regression tests and safe cancellation |
| Beta | Real repositories, macOS and Linux coverage, failure injection and measured overhead |
| Stable | Independent review of product code, documented limitations, recovery behavior and demonstrated utility |
| Default | Evidence that enabling the feature improves the current workflow at an acceptable resource cost |

**Shared invariants** apply from the first alpha. Pin immutable inputs. Mark stale results when refs advance. Return `unknown` for incomplete evidence. Bound exploration. Keep proposals separate from applying edits. Make consequential decisions reproducible.

## Parallel work and the next delivery

| Workstream | First deliverable |
|---|---|
| Foundation | Four-version observation schema, log references, persistence and replay |
| Semantic integration | Independent test matrix and disk-checked TypeScript adapter |
| Change transformation | Proposed child Deltas and whole-tree equivalence checks |
| Verification optimization | Bounded rescue suggestion and check reuse predictions |
| Compatibility | Versioned reader and writer contracts with retention tests |
| Independent validation | Historical examples, cross-platform fixtures, cost ledger and blind review |

Use separate Deltas and agree on interfaces first. Begin with one end-to-end interaction report from existing tests. In parallel, compare the TypeScript service against disk. Both efforts should publish evidence through the same model. This provides an early opportunity to reject a poor abstraction before the remaining features depend on it.
