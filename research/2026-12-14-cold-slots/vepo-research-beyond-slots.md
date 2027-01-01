# Beyond faster Slots · Vepo research opportunities

Three additional research agents examined parallel integration, editor and agent workflows, and CI or debugging. Two independently proposed testing a fix by removing it while keeping its regression test. This is the first experiment I would run. The strongest idea that needs no new execution environment is to replay an agent’s assumptions when other work is combined.

These are proposed capabilities. No performance or accuracy results are claimed for them. The [archive](vepo-research-2026-12-14/START-HERE.md) captures the research branch at `7a63a7d`. We also checked current local main at `fd79b9a`. See the [separate execution study proposals](vepo-research-directions.md) for ways to improve Slot performance.

## 1. Show whether a regression test catches the bug

**A reviewer should be able to ask which fix satisfies the same test.** Pin the base and all candidate Delta IDs. Build a disposable test-only change, then combine it with each implementation. Never move the author’s refs. This extends the existing operation selection, composition and verification machinery. Today `Cmd::Split` rewrites the source ref, so reuse its selection logic on private candidates.

Here is an illustrative review for a parser that should reject a trailing comma. The outcomes are hypothetical.

| Same test applied to | Observation | What the reviewer learns |
|---|---|---|
| Original parser | Fails at the trailing-comma assertion | Reproduces the reported behavior |
| Fix A | Passes | A satisfies this example |
| Fix B | Same assertion fails | B leaves the example broken |
| Fix A with only its validation edit removed | Same assertion fails | This example depends on that edit in A |
| Proposed combined tree | Passes | The example still passes after integration |

If the original already passes, the test does not distinguish this regression. An import failure, skipped test, incompatible API, missing fixture or inconsistent rerun is inconclusive. Pin test contents and runner configuration. Verify the expected assertion actually ran. Require valid, comparable dependency states. Report a conflict if the test cannot be separated safely. Keep full final verification in place.

**First trial.** Use ten known regressions, weak tests that already pass, and broken-setup controls. Compare each result with an independent checkout. Include a case where two agents supply fixes and a third supplies the test. Require zero false claims of reproducing a regression and measure time to choose the fix. The [16-agent Vue study](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-scaling/index.html) contributed eight executable tests and eight annotations. Use it to exercise composition, since those annotations alone do not establish real bugs.

Implementation entry points on main are `crates/vepo-cli/src/main.rs` at `Cmd::Split` (2937), `Cmd::Verify` (4633) and the pinned queue verifier (5019). Use private workers for native tests. Charge their startup and cleanup to the comparison.

## 2. Warn when a fact an agent checked becomes stale

Agent A confirms there are no remaining calls to `oldApi` and removes it. Agent B adds a caller in a different file. The edits can compose cleanly. A useful preview would say **“Your search for oldApi had zero matches. The combined candidate adds one in src/export.ts.”**

Vepo already has immutable reads, scoped searches and a stale-read check against an expected Delta ID. This proposal watches the answer to an explicit question across work that can sit on a different ref. A changed ID by itself is rarely worth interrupting a developer.

- Start with opt-in, local records of exact fixed-string queries or declaration bodies. Record scope, options, pinned ID, completeness and a digest of normalized results. Store only what is needed and allow removal.
- At resume or composition preview, replay on the pinned candidate. Start with exhaustive comparison. Later, reuse an answer only for provably unchanged relevant subtrees, including additions and removals. Show new or lost matches with their origin, avoiding churn from line offsets.
- Never infer absence from capped results, failed reads or an incomplete index. Display uncertainty. A text search provides evidence about that text and scope. It cannot prove the absence of all semantic references.

**First trial.** Inject additions, removals, moves, irrelevant edits, capped searches and ref changes into a Vue session. Compare every alert with a full rescan, counting missed changes, false alarms, elapsed time and context tokens. Reject silent misses. Compare effort with simply rereading context.

Main entry points are `crates/vepo-mcp/src/lib.rs` at `vepo_grep` (756), `vepo_context` (849) and `expected_delta_id` (965). The [earlier UX review](vepo-research-2026-12-14/research/07-performance-and-ux-review.md) documented search misses on an older build.

## 3. Review what integration changed

A reviewer who has seen both parents wants to know whether composition dropped an edit, retained something unexpected, or created a new outcome neither parent supplied. Compare the actual projected result with the base and each parent. Link the before-and-after snippets to contributing operations. Keep a review comment attached only when the mapping remains unambiguous. A matching operation hash is useful evidence of identity and cannot certify behavior.

**First trial.** The [merge replay](vepo-research-2026-12-14/docs/BENCHMARKS.md#merge-quality) found four clean results different from the historical human merges, ranging from whitespace to a block the human dropped. Use the historical merge only to score the preview. The preview itself can show retained or altered blocks, but it cannot know what the author intended. Mix these cases with exact controls. Count missed material differences and distracting warnings, then amend change three in a ten-change stack and measure repeat review time.

Start with `DeltaOp::op_hash`, path, semantic key and Delta provenance in `crates/vepo-core/src/types.rs`. Render the actual result for text-level or ambiguous operations.

## 4. Ask when a result changed before anything landed

A developer selects a validation check and asks which edit removed it and which forks still contain it. Replay the same scoped query across retained parent edges and sibling refs. Show removal, restoration and ambiguous parentage with immutable IDs. Permit forking a recovery from the selected state without rewinding active work.

**First trial.** Build a 20-edit history with a deletion, restoration, rename, fork and composition. Compare against exhaustive reads and time a recovery against manual history inspection. Label missing history as unknown. On main, `VepoStore::history` at `crates/vepo-core/src/store.rs:1190` follows the first parent. The [adoption study](vepo-research-2026-12-14/research/09-combining-adoption.md) found no surviving multi-parent Deltas in three sampled stores. Start with linear history and sibling forks. Do not infer usage from retained nodes alone.

## 5. Reproduce a failed CI candidate and fork a repair

When a combined candidate fails before it becomes a branch, preserve enough information to reconstruct it in another clone. Include the base commit, pinned operations, necessary blobs, expected final tree, dependency and toolchain fingerprints, selected test and redacted failure signature. Rebuild privately, compare the tree and environment, and let a developer explicitly choose to rerun and fork a repair. Keep import separate from execution. Omit secrets and caches. Treat imported code as untrusted and use a suitable isolated runner.

**First trial.** Use the [lockfile-switch fixture](vepo-research-2026-12-14/docs/BENCHMARKS.md#switching-between-lines-with-different-lockfiles), which previously exposed a real wrong-package bug. Try a second clone, deliberately change dependencies, remove a blob and change the failure. Require exact tree equality and separate statuses for missing inputs, environment mismatch, different failure and reproduced failure. Compare time and bundle size with sharing a temporary Git branch plus logs.

Vepo already exports Git branches and stores content-addressed blobs. The additional work is a portable manifest, validation and a connection between the failure and a pinned, potentially unpublished candidate. See `crates/vepo-git/src/lib.rs::export_to_branch_with_parents` and `crates/vepo-core/src/cas.rs`.

## Suggested order

Start with the test comparison and the changed-search preview. Both can be evaluated with existing primitives and small controlled cases. If saved questions help, reuse their comparison logic for history. If candidate verification is reliable, carry the same pinned inputs into review and CI handoff. Measure time to a correct decision, false confidence and interruption cost alongside latency.
