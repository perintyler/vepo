# What still holds on December 15, 2026?

[Research home](../README.md) · [Recalculated results](MEASUREMENTS.md) · [Catalog](CATALOG.md) · [All copies](inventory.tsv) · [Git pins](refs.tsv)

**The strongest case for Vepo is a developer who needs several complete working directories with dependencies ready, then switches between them repeatedly.** The evidence is weaker for a single long-lived branch, a small project or a job that fits in a sparse checkout. Whether the default build is best across a full day of development remains open.

## Which version do we mean?

| Layer | State at review | Implication |
|---|---|---|
| Default local checkout and CLI | Main at `59db197`, CLI reports `0.1.0 (59db197, dirty)` | Three commits behind upstream. The version string alone cannot establish build equivalence. |
| [Upstream main](https://github.com/perintyler/vepo/commits/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/) | `15ebb92` | Adds Linux build-clone mtime handling, limits clean index stats to proven bytes and gates trusted Slot loading to macOS. |
| [Opt-in review build](../2026-12-15-field/dogfood/README.md) | `field-dogfood` at `49540027baaa`, based on `15ebb92` | Latest local engineering candidate. Use `vepo-preview` or `vepo-codex-preview` for a new session. Debug timing is unsuitable for release comparisons. |
| Earlier previews | `eng-preview` → `field-preview` → `field-dogfood` | Older instructions and pass counts apply to older pins. The dogfood guide supersedes their binary paths. |

One current UX problem is visible locally. `vepo status` calls the preview “behind HEAD” and recommends rebasing. The [condition](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-cli/src/main.rs#L1819-L1826) tests unequal IDs for a nonempty, unlanded Delta. Git reports zero local-only commits and three preview-base-only commits. In this case the preview base is ahead. Check ancestry before following that advice.

## Findings that change decisions

1. **Thirteen runnable-directory rankings mix two outputs.** [Five M4 rows](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/docs/benchmarks/2026-12-14-quiet/summary.md) and eight Linux ext4 rows picked a directory-free Delta. The [harness](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/scripts/git_workflow_bench.py#L1075) puts both in the open scenario. The [renderer](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/scripts/render_bench.py#L151-L167) picks the fastest eligible variant. The Linux report warns about this. [Recomputed tables](MEASUREMENTS.md) keep cold, warm, sparse and full separate. The older December 12 summaries avoid this specific mistake.
2. **Dependency readiness is part of the advantage.** For one Vue directory the M4 summary reports 203.9×. The recorded Git workflow took 1,886 ms including about 1,701 ms for dependencies. Cold and warm Slots took 240 and 134 ms, or 7.86× and 14.05× versus the full Git workflow. Git worktree creation alone took about 163 ms. The Mac was busy. Do not publish these as proof for the current build.
3. **Retaining a directory changes the answer.** The [Linux sequence study](../2026-12-15-sequence-and-cold-open/sequence-benchmark/SUMMARY.md) used research revision `7a63a7d`. Kernel time to passing output was 50 ms on a complete live worker, 123 ms on a tuned full checkout and 48 or 81 ms on a tuned sparse worktree. Including setup and teardown, ten transitions took 4.46–4.49 s, 11.64 s and 0.75–0.85 s respectively. Ripgrep took 824 vs 808 ms per transition against retained Git. There is little evidence for a scheduler on latency alone.
4. **The first Git status after a cold open needs new measurements.** The [older recap](../2026-12-15-sequence-and-cold-open/RECAP.md) lists about 12 s on macOS and 22.5 s on Linux for the kernel. [PR 23](https://github.com/perintyler/vepo/pull/23) added stat-cache handling and targeted regressions. It documented zero scans in a focused test. The subsequent hardening matters. I found no comparable post-hardening kernel timing for the full cold-open, first-status and removal path on both platforms. Keep the old numbers as baselines. The [M6 probes](../2026-12-15-sequence-and-cold-open/mac-probes/NOTES.md) also measured the example NFS server at 11.5 s for first status despite a 40 ms mount. A different server remains hypothetical.
5. **Everyday commands have partial evidence.** The [Linux study](https://github.com/perintyler/vepo/blob/175f04bba972d7f4075ca5473bbdb11c79c5e1eb/docs/benchmarks/2026-12-14-everyday-linux/README.md) found Vue status and diff slower than plain Git. Delta status omits a working-tree scan. The [follow-up](https://github.com/perintyler/vepo/blob/175f04bba972d7f4075ca5473bbdb11c79c5e1eb/docs/benchmarks/2026-12-14-everyday-linux/FOLLOWUP.md) withdrew the 3.02 s Chromium record headline. The rerun without jj took 1.14 s. Alternating commands in the same tuned checkout measured 410 ms for Vepo vs 623 ms for Git. That diagnostic probe needs a controlled replication. With a native Git hook, kernel diff favored Git 30.0 to 37.4 ms.
6. **Concurrency evidence covers different workloads.** Local `63ba413` contains a scripted 16-agent Vue trial in `docs/benchmarks/2026-12-14-scaling/linux-16.json`. All three methods passed three rounds. Median totals were 16.71 s Vepo, 54.50 s Git and 61.59 s Worktrunk on a shared VM using Vepo `ab0f3c0`. The separate three-agent dogfood trial found correctness defects. Neither establishes a sustained speedup on real developer tasks. [Concurrent builds](../2026-12-15-sequence-and-cold-open/concurrent-builds/NOTES.md) and the Vue switch-and-test result of 3.84 vs 3.86 s support parity once both setups are prepared.

## What changed since the earlier handoffs?

- **PR status.** The open-fix list in §4.2 of the [sequence recap](../2026-12-15-sequence-and-cold-open/RECAP.md) is obsolete. Main includes the marker, lease fallback, write settling, refusal advice, stale Slot environment, btrfs CI, timeout, mount boundary, index removal and macOS pool changes through PR 24. [PR 25](https://github.com/perintyler/vepo/pull/25) was the only open PR at review and contains the queue benchmark. The `PR-24-smoke` archive belongs to an older snapshot. Match commit IDs before using a PR number.
- **Withdrawn bugs.** Read the corrections in [post-fix notes](../2026-12-15-sequence-and-cold-open/post-fix-verification/NOTES.md). The three retarget mismatches ran the old binary. The fourteen missing dependency files came from checking an empty path after a valid refusal. Snapshot index differences came from comparing a released directory. Real retarget and cleanup bugs were addressed separately in PRs 8 and 6.
- **Slot reconciliation.** The [architecture proposal](../2026-12-15-graph/archive/ARCHITECTURE.md) now has a native preview implementation. It reasons about prior state, working files and target, guards staged paths and uses a recovery journal. Review fixes cover staged ancestors and descendants and a changed destination during recovery. Virtual retarget still requires reopening. Recovery refuses a moved ref. The Mac startup failure remains unexplained after 15 passing repeats. Require more tests of interruption, case and Unicode collisions, executable bits, symlinks, ignored files, watcher loss and concurrent writes before general availability.
- **Release evidence.** Upstream `docs/RELEASE_EVIDENCE.md` covers `468287f` on December 11. `docs/COMPARISON.md` says 18 MCP tools. The [upstream declaration](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-mcp/src/lib.rs#L324-L693) contains 27. The preview adds interaction and observation access. Old setup notes cannot tell you which executable a live agent loaded.
- **Build isolation.** A cross-Slot Cargo target reused the wrong test binary during dogfooding. Treat concurrent comparisons with shared writable output as suspect. Require independent target directories and verify the revision actually exercised. The corrected [dogfood results](../2026-12-15-field/dogfood/README.md) used separate targets.

## What happened to the seven experiments?

The [blind reviews](../2026-12-15-graph/archive/reviews/final-round.1p4TSf/review.md) covered bounded fixtures. The [engineering guide](../2026-12-15-field/README.md) describes the later adapters. Use the [dogfood guide](../2026-12-15-field/dogfood/README.md) for the current preview path and remaining limitations.

| Experiment | Present evidence | Decision |
|---|---|---|
| Queue rescue | In a deterministic Jinja round, queue kept 43/52 in 70 calls, rescue 45 in 87, Git drop 45 in 55. Rescue took 151.43 s vs queue 100.58 s and drop 170.09 s. | Offer a proposal on request. Existing queue stays authoritative. |
| Interaction detection | Opt-in CLI and MCP can compare the combined view against controls. Ambiguous failure evidence leads to an unknown result. | Collect reproducible examples with explicit consent to record. |
| Type preview | Closed TypeScript project and supported sites only. Review added CommonJS and diagnostic-position safeguards. | Advisory diagnostics. |
| Live refactoring | A direct TypeScript rename and a new sibling named import can produce a type-checked suggestion. | Keep author approval and a narrow scope. |
| Review routing | One Python file, two retained parents, unique function-body ownership and byte checks. | Suggest destinations. Require fresh verification after applying. |
| Rollout planning | The [probe](../2026-12-15-graph/archive/research/experiments/rollout-paths/README.md) checks bounded sample histories. | Experimental. No general deployment guarantee. |
| Check reuse | The [probe](../2026-12-15-graph/archive/research/experiments/check-reuse/README.md) observes disagreement even with matching declared inputs. | Run every check and record potential savings in shadow mode. |

### Keep the three graph studies separate

- [Queue cost](../2026-12-15-graph/archive/docs/benchmarks/2026-12-15-queue/README.md) measured fixed-order strategies, including audits. Across nine cases and three rounds all 108 selected sets passed their audits. The six-change batch went from AB in 9 executions to PCAB in 27. Git bisect found PCAB in 10. The current preview replay also needed 18 extra attempts. The studies do not estimate how often real batches contain this pattern.
- [Constructed Jinja replay](../2026-12-15-graph/FINDINGS.md) tested ranking. Linear bisection used 51 calls and retained 43. Grouping used 47 and retained 45. Prior evidence cut that to 42. One rename and one recurring patch account for the gains. Accounting and algorithms differ from the queue comparison above.
- [Real upstream regressions](../2026-12-15-field/FINDINGS.md) studied localization in Click, Packaging and attrs. Calls per round were 24 for ordinary Git bisect, 21 for source-restricted Git, 21 for graph selection and 20 for Git with import information. The graph showed no advantage over comparable Git scopes. A failing-history search cannot establish queue throughput.

## How to read the remaining research

| Sources | What remains useful | What needs refreshing |
|---|---|---|
| Numbered notes 01–05, [cold Slot research](../2026-12-14-cold-slots/README.md) | Projection mechanisms, semantic edits, relocation risks across languages and OS constraints | Early prototypes, privilege assumptions and seed costs need separate default-path measurements. |
| Notes 06–08, Desktop reviews, Codex field reports, comparison and token studies | Candidate workflows and reported friction in specific revisions | Retest install, help, new task, recovery, agent handoff, context usage and cleanup with current binaries. Competitor versions and features were not independently refreshed. |
| [09 combining](../09-combining-adoption.md), 10 experiments, archived research roadmap | Controlled merges and design examples | Three stores with zero retained multi-parent entries cannot establish present adoption. Byte agreement cannot establish behavior. |
| [Repository graph](../2026-12-15-sequence-and-cold-open/repo-graph/vepo-repo-graph-idea.md), [search probes](../2026-12-15-sequence-and-cold-open/quick-checks/NOTES.md), [daemon results](../2026-12-15-sequence-and-cold-open/real-daemon-check/results.md) | Distance and search measurements inform seed and index designs | Confirm indexed path usage, include background CPU and memory, repeat under the benchmark lock. PR 5 changed grep semantics. |
| [Independent hypotheses](../2026-12-15-field/independent/architecture-ideas.md), developer workflows and beyond-Slots notes | Migration ordering, missed codemods, deployment compatibility, squash diagnosis and debugger handoffs | Research backlog. No demonstrated productivity impact. |

## Next evidence to collect

1. Run the current optimized upstream build on quiet macOS/APFS and Linux/ext4 and btrfs. Separate clean pool, prepared seed, warm reuse, existing worktree and sparse checkout. Record machine load and the Git settings for each. Include plain Git, tuned Git and Worktrunk, with matched dependency policies.
2. Time the complete user task from creation through first clean status, edit, diff, focused test, switch with staged and untracked work, release, resume and removal. Report p50, tail, peak memory, retained disk and time until background work stops. A lost edit, wrong index, wrong binary or unrecoverable interruption fails the run.
3. Repeat the same sequence on the preview with independent build outputs. Investigate startup failures, misleading rebase advice and recovery first. Defer scheduling, speculative execution and automatic check skipping pending a repeatable gain over the strongest applicable baseline.

## Audit boundary

Inventory covers 986 report locations and 241 distinct contents at review. The [catalog](CATALOG.md) specifies discovery scope. I reviewed the decision-driving reports and checked selected claims against code, raw data and PR history. This was not a line-by-line reread of every archived copy. I did not rerun timed workloads, create cloud resources, change tracked sources or update historical files.

I reran both offline study audits, matched the saved queue ledger to the remote-tracking benchmark commit, recomputed its totals and all 13 open rows, and checked 12, 24 and 27 source hashes for the three successive previews. The installed preview binary matched its recorded SHA-256. Saved logs count 352 macOS Rust passes with two ignored, 62 focused Linux passes and 26 overlapping check passes. These are archived results. They cannot certify current main.

To recheck the saved calculations from this directory, run the following with Python assertions enabled. The two graph audits use separate datasets even though both report 330 calls.

```sh
python3 -B recount.py | diff -u MEASUREMENTS.md -
python3 -B ../2026-12-15-graph/audit.py
python3 -B ../2026-12-15-field/audit.py
```

