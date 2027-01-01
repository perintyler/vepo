# vepo research recap · 14–15 December 2026

Two days of research and engineering, written up from the research record and the repository on 15 December 2026, after pull request 16 merged (`origin/main` at `b30caf2`).

**How to read this.** Every number comes from a file in the repository and the row or sentence cites it. Paths are short:

- `S/` = `research/2026-12-15-sequence-and-cold-open/` (this session)
- `P/` = `research/2026-12-14-cold-slots/` (the 14 December session)
- `R/0N` = `research/0N-*.md` (older notes)

Labels: **measured** (timed, outputs verified), **inference** (reasoned from measurements or code, not timed), **idea** (discussed, nothing built or timed), **decision** (made by the owner). Items marked *[discussion]* come from the coordinating conversation and are not fully written down in the files. They have no numbers unless a file gives one.

---

## 1. Summary

vepo is clearly faster than tuned Git wherever no directory is needed on a large repository: starting a line of work, editing and warm-index search on the Linux kernel. It also serves a complete large tree faster than a full checkout. Anything that ends in a build or a test is a tie, including first builds with caches on both sides and up to eight concurrent builds. `GOAL.md` asks vepo to "beat or match", so ties meet the goal, but they are not wins. Directories still lose when a sparse cone would do. On Linux, a new opt-in btrfs snapshot Slot cut that gap from 31× (2.2 s against 71 ms) to 2.4× (276 against 113 ms). Small repositories pay about a millisecond per command. On macOS, a fresh cold Slot is not ready for Git work: its first `git status` takes about 12 s. An APFS clone path that would make it about 0.45 s has been measured by hand but not built. Large parts of `GOAL.md`'s Coverage table are still unmeasured: everyday commands against tuned Git, restacking, jj and Worktrunk in the new comparisons, and any macOS proof run. Several earlier headline wins shrank or disappeared once the baselines were tuned. Eleven pull requests and five branches merged, mostly Slot-correctness fixes found by the benchmarks. Eleven fix pull requests from another session are still open. The owner has not yet decided how to restate the project's claim.

## 2. The goal, and what "proven" means

From `GOAL.md`:

- **Goal.** Be the most performant way to edit code and use Git, for a person, a script or an agent. Prove it head to head against Git, jj and Worktrunk, with a single plain checkout as the baseline.
- **Premise.** A Delta (an immutable change) is read, searched, edited, composed and landed without a checkout. A Slot (a real directory with a lease daemon) is materialized only when something has to run.
- **"Most performant".** vepo must beat or match the best baseline on each everyday operation, measured as end-to-end wall time and disk where noted. The operations are: start and edit; switch and test, including differing lockfiles; keep 1, 4 and 16 lines open; edit then test; search cold and warm; combine; land.
- **Rules for proof.** A plain Git checkout in every comparison. Same fixture, machine and command for every tool, and outputs must match before timings count. The best-tuned configuration of every baseline (fsmonitor, untracked cache, commit-graph and sparse index where they apply). Real repositories at several sizes, on macOS and on Linux. Losses published next to wins. README claims only from this suite.
- **Coverage.** The goal covers everyday Git development as a whole. These areas are listed as not yet measured: everyday commands (`status`, `diff`, `log`, `blame`), rebasing onto a moving main, conflict resolution scored by tests, stacked branches, clone to first build, build caches in parallel directories, editor readiness, and long-term use.

`GOAL.md`'s Status section still reports the 12–14 December results (Apple M4 and a Linux VM on the same Mac) and is out of date (`S/STATUS-2026-12-15T0814Z.md`, "Undecided").

**One caveat about the older published numbers.** `S/BENCHMARK-INFRA-HANDOFF.md` found that the harness behind `docs/BENCHMARKS.md` (`scripts/git_workflow_bench.py`) never configured fsmonitor, the untracked cache or Scalar. It used a neutral Git configuration, so those published comparisons were against untuned Git, which falls short of `GOAL.md`'s own rule. This session's new comparisons used tuned Git (`feature.manyFiles`, `index.skipHash`, sparse index), but not fsmonitor.

## 3. Scoreboard against tuned baselines

Compare within a row only. Rows come from different machines. A "tie" is a difference inside the run-to-run spread.

### 3.1 Linux

The machine is a dedicated cloud VM (8 vCPU, 32 GB, Ubuntu 24.04, btrfs on local NVMe) unless the row says otherwise. Git is tuned with `feature.manyFiles=true` and `index.skipHash=true`, plus `--sparse-index` for sparse worktrees (`S/sequence-benchmark/SUMMARY.md`).

**Wins**

| Operation | vepo | Best alternative | Result | Status | Source |
|---|---:|---:|---|---|---|
| Start a line of work and edit, kernel | 8.1 ms | 127.5 ms (Git) | 15.7× faster | measured (cloud run on unmerged branch `bench/cloud-linux-2026-12-14`) | `S/STATUS-2026-12-15T0814Z.md` evidence table |
| Search, warm index, kernel, literal | 84 ms | 449 ms (ripgrep) | 5.4× faster | measured, same cloud run; warm regex 181 vs 440 ms (2.4×) | `S/STATUS…`; `S/repo-graph/vepo-repo-graph-idea.md` |
| Switch, complete kernel tree (live worker vs tuned full checkout) | 50 ms (48–55) | 123 ms (119–629) | 2.5× faster | measured at `7a63a7d` | `S/sequence-benchmark/SUMMARY.md` |
| Same, on main `da5f17b` | 54 ms | 125 ms | 2.3× faster | measured | `S/build-cache-baseline/results/kernel-main/results.md` |
| Allocate a complete kernel tree | 2.2 s | 8.1 s (full checkout) | 3.7× faster | measured | `S/sequence-benchmark/SUMMARY.md` |
| Whole 10-step sequence, complete tree, setup and teardown included | 4.5 s | 11.6 s | 2.6× faster | measured | same |
| Untracked file left before a switch shows up in the next line of work | 0 of 5 | 5 of 5 (every Git variant) | isolation by construction; Git's `git clean` costs 2–94 ms | measured | `S/sequence-benchmark/SUMMARY.md`; `S/build-cache-baseline/results/kernel-main/results.md` |
| Cold start of N concurrent ripgrep builds: seeded Slot vs sccache, N = 1–8 | 3,562–15,178 ms | 4,053–17,992 ms | 12–16% faster | measured; sccache is **not** the best Git setup (see ties) | `S/concurrent-builds/results/full1/analysis.txt` |

**Ties**

| Operation | vepo | Best alternative | Result | Source |
|---|---:|---:|---|---|
| Live worker vs retained tuned sparse worktree, kernel, per transition | 50 ms | about 47–48 ms at steady state | tie (switch 6–7 ms against 4 ms) | `S/sequence-benchmark/SUMMARY.md` |
| Live worker vs retained worktree, ripgrep, time to passing output | 824 ms | 808 ms | 2% slower; the build is 97% of each transition | same |
| Switch and rebuild, ripgrep, per transition, on main | 866–874 ms | 856–872 ms | tie | `S/STATUS…` box 1 addendum; `S/build-cache-baseline/results/ripgrep-btrfs-cache/results.md` |
| First build in a new directory, ripgrep | 3.33–3.51 s | 3.32 s (shared `CARGO_TARGET_DIR`) | tie: like-for-like differences 12–29 ms against a 70–130 ms spread | `S/STATUS…` box 1 addendum |
| vepo's own seeding vs a reflink copy of `target/` (allocate plus first build) | 3,564 ms | 3,543 ms | tie | `S/build-cache-baseline/results/ripgrep-btrfs-cache/results.md` |
| 1, 2, 4, 8 concurrent ripgrep builds, cold and steady state, each vepo variant against the Git setup starting from the same state | — | — | within about 2%; where the sign is consistent it is against vepo | `S/STATUS…` 15:50 addendum; `S/concurrent-builds/results/full1/analysis.txt` |
| Lockfile change and back, ripgrep | 2,006 / 485 ms | 1,947–2,007 / 472–476 ms | tie | `S/build-cache-baseline/results/ripgrep-btrfs-cache/results.md` |
| `git status` inside a live Slot vs a plain worktree, kernel, on main after the fixes | 120 ms | 119 ms | tie (was 131 ms before the fix) | `S/post-fix-verification/NOTES.md` |
| Switch lines and test, Vue | 3.84 s | 3.86 s (worktree) | tie | `S/STATUS…` evidence table |

Two notes on the concurrent-build ties:

- One shared Cargo target directory, the fastest Git setup for a single line of work, **fails verification** whenever two or more lines build together: N−1 of N lines get a binary built from another line's source, in every run (`S/concurrent-builds/NOTES.md`, `analysis.txt`). The best *correct* Git setup there is a reflink-seeded or retained worktree, and vepo ties it.
- At N = 8 in steady state, a seeded Slot was 265 ms (2.9%) faster than the reflink worktree in all five rounds. The notes explain why that is not counted as a win: the reflink worktree was also about 2.6% slower than plain and retained worktrees at N = 8, cause unknown (`S/concurrent-builds/NOTES.md`).

**Losses**

| Operation | vepo | Best alternative | Result | Source |
|---|---:|---:|---|---|
| Cold directory on the kernel when a sparse cone is enough, **before** the snapshot Slot | 2.2 s | 71 ms (tuned sparse `lib/` worktree) | 31× slower | `S/sequence-benchmark/SUMMARY.md` |
| Same, cold create to a clean `git status`, **opt-in btrfs snapshot Slot** on main | 276 ms (260–281) | 113 ms (tuned sparse `lib/` worktree) | 2.4× slower, but the Slot holds the complete tree | `S/post-fix-verification/NOTES.md` |
| Same run, default (non-snapshot) native path, cold create to a clean `git status` | 24,283 ms, of which 22.5 s is the first `git status` | — | the default cold path is not Git-ready quickly on Linux either; one run, read from logs | `S/post-fix-verification/NOTES.md` |
| Reopen a released Slot, then run, kernel, at `7a63a7d` | 371 ms | 47 ms (tuned sparse worktree) | 8× slower. Not re-measured after the lease-startup fix, which cut warm `slot create` from 322 to 22 ms | `S/sequence-benchmark/SUMMARY.md`; `S/post-fix-verification/NOTES.md` |
| Live worker allocation and teardown vs sparse worktree, kernel | +2.1 s allocate, +1.7 s teardown | — | never pays back in a realistic sequence | `S/sequence-benchmark/SUMMARY.md` |
| Record 10 files, Vue | 26.6 ms | 9.8 ms (Git) | 2.7× slower | `S/STATUS…` evidence table |
| Millisecond-scale operations on small repos (Linux VM, 12 Dec) | e.g. literal search 2.2 vs 1.3 ms; land 3.5 vs 2.8 ms | — | process startup about 0.9 ms against Git's 0.4 ms; accepted as a documented limit | `GOAL.md` Status; `docs/BENCHMARKS.md` |
| First regex search, kernel (Linux VM, 12 Dec) | 1.08 s | 0.75 s (ripgrep) | 1.4× slower | `docs/BENCHMARKS.md` |
| Bare `git merge-tree`; named combine on the kernel (Linux VM, 12 Dec) | — | — | 1.2–1.6× slower bare; 3.1 vs 2.8 ms named | `GOAL.md` Status |

**Resource costs (measured, not comparisons)**

- A kernel lease with search prewarm idles at about 1.05 GB and peaks at 2.7 GB. Without prewarm it uses 36 MB, with identical timings in the sequence workload (`S/sequence-benchmark/SUMMARY.md`; `S/build-cache-baseline/results/kernel-main/results.md`: 1,071 MB idle, 2,632 MB peak).
- A cold-index `vepo grep` on the kernel returns in 435 ms but uses 49.8 s of CPU and 2.6 GB peak memory, and the machine is quiet only 8.2 s later. The warm index answers in 87.8 ms (literal) and 135 ms (regex). This was an explore-tier run flagged noisy, and is not publishable (`S/real-daemon-check/results.md`).
- Lease memory in the concurrent ripgrep runs was 21–34 MB per Slot (`S/STATUS…` 15:50 addendum).
- Seed for a snapshot Slot: 12.8 s and 1.9 GB to build; 3 ms to rebuild when one is present; 11 ms to remove a snapshot Slot (`S/post-fix-verification/NOTES.md`).

### 3.2 macOS

**This session: rented Mac mini M6** (12 cores, 16 GB, macOS 27). Not comparable with the earlier M4 figures (`S/mac-probes/NOTES.md`).

| Operation | vepo | Alternative | Result | Status |
|---|---:|---:|---|---|
| Warm `vepo slot create`, kernel, old → new binary | 173 → 77 ms | — | lease-startup fix helps; about 50 ms of the warm open is untraced (Linux: 22 ms in total) | measured, n = 7 |
| Cold `vepo slot create`, kernel, old → new | 1,238 → 1,144 ms | — | nearly all skeleton clone | measured, n = 7 |
| First `git status` in a fresh cold Slot | about 12.0 s (four samples, 11,985–12,146 ms), both binaries | 1.5–1.9 s (first status in a new `git worktree`) | **loss**; full rehash; the Slot is usable for Git after about 13 s | measured |
| `git status` in a live Slot vs a plain worktree | 170 ms | 164 ms | about 4% slower (7 ms); no fsmonitor on either side | measured, n = 15 pairs |
| APFS whole-directory `clonefile` spare: refill / claim | 550 ms, 28 MB / 11 ms | `cp -c -R -p`: 7,017 ms | whole-directory clone is 13× faster than per-file | measured, n = 14 / 34 |
| First `git status` after a clone, default settings | 11,174 ms | — | Git rehashes because inode and ctime change | measured |
| First `git status` after a clone, `core.checkStat=minimal` + `core.trustctime=false` | 443 ms (clonefile), 237 ms (`cp -c -R -p`) | — | about 0.45 s on the critical path to a Git-ready complete kernel tree, if refill runs in the background | measured; the total is arithmetic in the notes |
| Loopback NFS (example `nfsserve` mirrorfs server): mount / cold `rg` / cold `git status` / compile | 40 ms / 2.4× native / 11.5 s vs 0.43 s native (27×) / 1.06× | native | not viable as is; the server spent 12 s of CPU on per-file metadata | measured, after Full Disk Access was granted on screen |

Setup findings, measured on the same machine:

- Spotlight indexed new kernel trees and held the load average at 11–16 for minutes. Placing Slots under a `.noindex` directory avoids this.
- `kern.maxvnodes` holds about 2.5 kernel trees. With three trees interleaved, every `git status` took 300–410 ms instead of 160–175 ms.
- `vepo slot remove` after a cold open took 11.7–11.9 s on both binaries. Not investigated.

**Earlier sessions: Apple M4, a busy laptop, Git in the harness's neutral configuration** (`GOAL.md`, `docs/BENCHMARKS.md`)

| Operation | vepo | Best alternative | Result |
|---|---:|---:|---|
| Eight agents end to end, Vue | 10.4 s | 26.4 s (`git worktree`), 75.4 s (Worktrunk) | 2.5× faster; highest peak memory (1.2 GB) |
| Open 4 / 16 runnable directories, Vue | 0.94 / 3.78 s | 7.04 / 27.0 s | 7.5× / 7.1× faster |
| Disk growth opening directories, Vue | 0.2–9 MB | 20–314 MB | less disk |
| Repeat search, kernel, warm index | 54 ms | 2.55 s (ripgrep) | 47× faster |
| Lockfile switch and test | 5.5 s | 7.2 s | faster |
| Open one directory, kernel, cold Slot vs sparse `lib/` | 4.02 s | 0.63 s | loss (warm Slot 0.35 s) |
| Repeat literal search, 130-file repo | 16.6 ms | 14.0 ms (`git grep`) | loss |
| First session, kernel lifecycle through teardown: cold native Slot vs new sparse worktree | 8.66 s | 2.27 s | loss (`P/README.md`) |

### 3.3 Unmeasured

- **Everyday commands** (`status`, `diff`, `log -- path`, `blame`, `add`, `commit`) against tuned Git with fsmonitor and Scalar. `GOAL.md` Coverage marks this as the most valuable next scenario.
- **Restacking onto a moving main** and **amending change 3 of a 10-change stack**. The design should win here, and no harness exists (`S/STATUS…`, "Undecided").
- **jj and Worktrunk** in any of this session's comparisons.
- Any **macOS proof run**. Everything on the M6 is exploratory probes.
- A Slot from a snapshot or clone on **ext4 or macOS**. There is a snapshot path on btrfs only.
- The **sequence benchmark on new main**, and **Slot creation without reflinks** after the timeout fix. Neither was reached in verification (`S/post-fix-verification/NOTES.md`).
- **Builds longer than a few seconds**, and a real test suite, in the sequence benchmark.
- **Sharing test verdicts across versions**. Idea only.
- **Merge quality scored by tests.** Only exact match on 186 merges is measured: 158 exact for vepo against 154 for Git and 159 for Mergiraf, with 0 regressions against Git (`docs/BENCHMARKS.md`).
- **Clone to first build, editor readiness, long-term store growth** (`GOAL.md` Coverage).

## 4. What changed in the code

The GitHub repository was recreated on 15 December after a history rewrite with identical content. Older commit ids (`a8a72d1`, `bb95ae0`) and pull request numbers from before that date no longer exist (`S/STATUS…`, "Repository state").

### 4.1 Merged to `main` on 15 December, in first-parent order

| Change | One line | Source |
|---|---|---|
| PR 1 `feat/interface-v1` | v1.0 interface spec: schema types, layered config, SQLite v3 (verdicts, assumptions, workspaces), triple-pinned publication, User Primary Workspace (`vepo switch`, `vepo workspace`), counterfactual verify, recorded assumptions, non-blocking MCP, `VEPO_SLOT_PREWARM=0` honoured. +5,402/−108 | `gh pr view 1` |
| PR 3 `fix/metrics-dedup-and-test-isolation` | Local metrics stop re-counting untouched ops; two test files stop writing to the user's real event log | `gh pr view 3` |
| PR 2 `feat/trace-replay` | Opt-in `VEPO_TRACE_LOG` recorder and `scripts/replay_trace.py` differential replay (rg shim, CLI, MCP) | `gh pr view 2` |
| Branch `fix/slot-retarget-dirty` (`556018b`) | Retargeting a Slot with pending writes now applies the new Delta to disk after rebasing those writes | `git log` |
| Branch `fix/slot-tracked-node-modules` (`d60f6d5`) | Git-tracked files under `node_modules` are kept in Slots, not replaced by the dependency symlink | `git log`; `S/post-fix-verification/NOTES.md` |
| Branch `fix/slot-create-timeout` (`d73a58e`) | `slot create` tracks lease-startup progress instead of a fixed 30 s timeout | `git log` |
| Branch `perf/lease-startup` (`fc8b3b2`) | Trace points ported; classifier built lazily; Linux watcher registration deferred, with the unmount rescan guarded; direct inotify watcher without `IN_OPEN`; prewarm switch ported. Warm Linux open 322 → 22 ms | `git log`; `S/post-fix-verification/NOTES.md` |
| Branch `feat/btrfs-snapshot-slot` (`0c04464`) | Opt-in Linux btrfs snapshot seeding and fast cold open (276 ms to a clean `git status` on the kernel) | same |
| PR 4 `bench/tiers-and-metrics` | Benchmark lock (one run per machine); explore, compare and proof tiers, with compare marked "orientation only, under 15% not meaningful"; CPU, peak and idle memory, p95 and max, quiet-after, twin noise floor, and run conditions per row | `gh pr view 4` |
| PR 7 `fix/ci-linux-tests` | The rg fast path returns after deferred watcher registration (it never did without a checkpoint); deterministic Slot-create progress test. Linux CI red → green | `gh pr view 7` |
| PR 5 `fix/grep-line-semantics` | `vepo grep` is line-oriented like ripgrep: no phantom last line for `^$`, no cross-line matches. Review fixes: quadratic time, and newline patterns now error where they used to report a silent empty result | `gh pr view 5` |
| PR 8 `fix/slot-correctness-followup` | Two silent-divergence gaps on retarget (late watcher cookie; MCP bare sync); `sync_all` forces a rescan when the ref moved and refuses to overwrite unsaved writes; `vepo run` in a live Slot refuses instead of overwriting; Cargo seed falls back to the next candidate | `gh pr view 8` |
| PR 6 `fix/btrfs-snapshot-correctness` | Empty directories dropped on Slot reuse (native Slots too); two disk leaks of `.trash-*`; the Slot marker file was being captured into Deltas (reproduced 1 in 12, 24 of 24 after the fix); symlink-safe removal | `gh pr view 6` |
| PR 9 `fix/publication-race-flake` | The test editor writes atomically. The flake was the test, not the product | `gh pr view 9` |
| PR 10 `fix/slot-marker-ops-and-refusal-advice` | Slot marker ops already stored in Deltas are stripped on load and on create; per-path advice in the unsaved-write refusal | `gh pr view 10` |
| PR 16 `bench/explore-default-and-weekly-proof` | `explore` becomes the harness's default tier. Publication safety does not depend on the default. No weekly proof run was added | `gh pr view 16` |

CI on `main` passed on the last four merges (PR 6, 9, 10 and 16), per `gh run list`. Earlier in the day the `ubuntu-latest` job was red at `0c04464` until PR 7 merged (`S/STATUS…` 15:50 addendum).

### 4.2 Open pull requests (from another session, all opened about 17:47–18:10 UTC)

| PR | Title | State |
|---|---|---|
| 11 | fix(core): use exact shared slot marker list instead of `.vepo-slot-*` prefix | open |
| 12 | fix(cargo_target): explicitly unlock flock probes and SeedLock on drop | open |
| 13 | fix(open): require file writes to settle across two polls before publishing | open |
| 14 | fix(mcp): align leased-run connect fallback with CLI (NotFound/ConnectionRefused only) | open |
| 15 | fix(lease): tailor sync-guard refusal advice per category and honor `core.fileMode=false` | open |
| 16 | git_workflow_bench: make explore the default tier | **merged** |
| 17 | fix(slot): prefer live cwd `.vepo-slot-meta` over stale `VEPO_SLOT_DIR` | open |
| 18 | ci: exercise live btrfs snapshot suite on loopback image | open |
| 19 | test: tighten stalled lease daemon timeout upper bound to 5s | open |
| 20 | fix(lease): increase sync read timeout and clarify timeout error | open |
| 21 | fix(vepo-project): do not cross mount-point boundaries when deleting trash/gc dirs | open |
| 22 | fix(project): guard force_remove_index_entries against base-tracked paths | open |

PRs 19–22 were not in the brief's 1–18 range but exist and are open. Each open PR describes a regression test that fails on `main` without its fix. None has a recorded review in the research files.

### 4.3 Unmerged branches that hold results

- `origin/bench/retained-worktree-sequence`: the sequence harness and results.
- `origin/research/cold-slot-projections` at `7a63a7d`: the prototype, with trace points, prewarm switch, lazy Slots and the snapshot harness.
- `origin/bench/cloud-linux-2026-12-14`: the source of the 8.1 ms and 84 ms rows.
- `origin/bench/everyday-commands`: the source of the Chromium reports.

(`S/STATUS…`; `S/IMPLEMENTATION-HANDOFF.md`; `S/repo-graph/vepo-repo-graph-idea.md`)

## 5. Withdrawn or corrected

| What was said | What holds now | Why | Source |
|---|---|---|---|
| A live native worker is 3.6–6× faster for repeated execution (14 Dec) | Tie on the kernel against a retained tuned sparse worktree (50 vs about 47 ms); 2% slower on ripgrep | It was measured against vepo's own reopen path (371 ms), not a retained Git directory. The worker-scheduler track was dropped | `S/sequence-benchmark/SUMMARY.md` |
| "28% faster builds on main" | Withdrawn | Leftover build output in the per-Slot cache; emptied, a Slot's first build is 7.3 s, the same as a bare worktree | `S/STATUS…` |
| "4% faster per transition" | Withdrawn | The Slot's build output was on ext4 and Git's on btrfs; on one filesystem 852 vs 852 ms (btrfs) and 805 vs 806 ms (ext4) | `S/STATUS…` box 1 addendum |
| `git status` and `diff` wins; a sparse kernel switch | Shrank when Git was tuned: sparse index, index v4 and no index hash cut a sparse kernel switch from 132 to 48 ms | Untuned baseline | `S/STATUS…`; `S/sequence-benchmark/SUMMARY.md` |
| Tuned sparse worktree medians of 48 and 81 ms | Steady state is 4 ms per switch; the first second is 38 ms | Git re-checks index entries written in the same second (inference, not verified) | `S/sequence-benchmark/SUMMARY.md` |
| Retarget still fails "3 of 23" on the new binary | 23 of 23 correct; the remaining case is a correct, explicit refusal | Those three runs used the old binary | `S/post-fix-verification/NOTES.md` Corrections |
| `node_modules` `pkg-changed`: 14 files wrong | Not a defect | vepo correctly refused and printed no path; the script then checked an empty path | same |
| Snapshot Slot: five unresolved failures | Three were script errors; two real defects were fixed in PR 6 | The native Slot was released before comparing; a 765 mode that Git cannot represent; an intent-to-add entry that both Slot kinds create | same; PR 6 |
| Chromium: vepo records 10 files in 3.02 s | 1.14 s otherwise | 3.02 s only when it ran right after jj's 6.9 s commit (run order) | `S/BENCHMARK-INFRA-HANDOFF.md` metric 8 |
| First three-way Slot/Slot/worktree `git status` on the M6 | Re-measured in pairs | The vnode cache holds about 2.5 kernel trees; three trees inflate every status to 300–410 ms | `S/mac-probes/NOTES.md` |
| M6 smoke run | Not used | It ran under Spotlight load (load average 11–16) | same |
| Compare-tier figures | Orientation only | The same cloud machine ran about 6% slower after a reboot; a withdrawn "win" was 4% | `S/BENCHMARK-INFRA-HANDOFF.md` |
| Published findings page: "nothing was measured on macOS in this session"; "ten changes merged" | Superseded | It was written before the M6 probes and before PRs 9, 10 and 16 merged; it also lists the default-tier question as open, which PR 16 settled | published findings page vs `S/STATUS…` macOS addendum, `gh pr list` |

Method lessons *[discussion, supported by the files above]*:

- Tuned baselines repeatedly shrank wins.
- Two results were withdrawn outright, for leftover build output and for build output on different filesystems.
- Several verification readings were wrong and were corrected the same day.
- Blind reviews found real blocking defects in most fix PRs. PRs 4, 5, 6 and 8 needed a second round, per the published findings page and the PR bodies.
- The development laptop is too busy for trustworthy benchmarks.

## 6. Ideas and research directions

Status values: **measured**, **prototyped**, **implemented**, **idea only**, **handed off**, **rejected**.

### 6.1 Base assumptions vepo's design lets us reconsider *[discussion]*

| Idea | What it would change | Evidence so far | Status | Where |
|---|---|---|---|---|
| (a) The Delta store is the truth and the directory is a cache, instead of the directory being the truth that tools observe | Source in Slots could be read-only, which would remove watchers and the divergence bugs | The watcher costs 225 ms per warm open on Linux (`S/cold-open-probes/NOTES.md`); most defects fixed this session were directory/ref divergence (PRs 6, 8, 10, 22) | idea only | coordinating conversation |
| (b) Versions as persistent Merkle trees sharing unchanged subtrees, instead of one version per directory | Cost proportional to the change, not the repository | btrfs snapshot 5 ms to copy a kernel tree and 276 ms to a Git-ready Slot (Linux); APFS clonefile 550 ms and 28 MB (Mac) | measured (filesystem level); implemented opt-in on btrfs | `S/cold-open-probes/NOTES.md`, `S/mac-probes/NOTES.md`, `0c04464` |
| (c) Test results keyed by the content of their inputs, instead of verifying a version by running it | Shared verdicts across versions; the merge queue becomes a graph problem | None. A related prototype found identical declared inputs can give different outcomes (see check reuse) | idea only | `S/STATUS…` "Leads"; conversation |
| (d) History as a partial order where independent changes commute, instead of a sequence | Restacking, and amending change 3 of 10, cost only the changed part | Commutative collection ops gave 0 conflicts where diff3 conflicted (`R/02`, `R/03`); no restack benchmark | idea only (benchmark proposed) | conversation; `GOAL.md` Coverage |
| (e) Symbols and a reference graph as the unit, instead of the file | Semantic merges, impact analysis, live refactors | Tree-sitter lifting prototyped (`R/03`); 158 of 186 exact merges | prototyped (merge); idea (beyond) | `R/02`, `R/03`, `docs/BENCHMARKS.md` |

### 6.2 Repository graph and search

| Idea | What it would change | Evidence so far | Status | Where |
|---|---|---|---|---|
| The repository as one content-addressed graph over all history and unfinished work; search split into "which content matches" and "which version contains it" | Search cost follows the change; many versions searched for about the cost of one; time questions become lookups; standing searches | Search is already a strength. Verdict: this extends a strength, it does not fix a loss | idea only | `S/repo-graph/vepo-repo-graph-idea.md` |
| Re-key the trigram index from commit id to tree hash | Index survives history rewrites (85 commits rewritten with identical trees on 15 Dec, as reported) | Code reading: index keyed by first 16 hex chars of the base commit | idea only (agreed first scope) | same |
| Seed-tree placement on the commit graph | Choose a few materialized seed trees that cover likely requests | Kernel: a tree at HEAD stays within 1,000 files of about the last 90 first-parent commits; ten trees per 1,000 commits keep 90% within about 2,300 files | measured (distance only) | `S/STATUS…` 15:50; `S/quick-checks/` |
| Search correctness on main | — | 248 comparisons, no misses; two over-matches (`^$`, `[^a-z ]at`) fixed in PR 5 | measured; fixed | `S/quick-checks/NOTES.md`, PR 5 |
| Saved searches warn when a fact goes stale ("your search for oldApi had zero matches; the combined candidate adds one") | Agents told when an assumption breaks | Assumption records are in PR 1 (interface spec §4.3); not evaluated | implemented (interface); not measured | `P/vepo-research-beyond-slots.md` §2; PR 1 |

### 6.3 Cold open of a complete directory (target: under 300 ms on the kernel without a privileged extension)

| Idea | What it would change | Evidence so far | Status | Where |
|---|---|---|---|---|
| Strip incidental work from lease startup | Every open path gets cheaper | 313 ms fully explained (225 watcher, 69 classifier, 14 mount); fixed to 22 ms on Linux, 77 ms on M6 | implemented, measured | `S/cold-open-probes/NOTES.md`; `fc8b3b2`; `S/mac-probes/NOTES.md` |
| btrfs snapshot of a seed per base tree (keyed by tree id) | Cold complete tree without creating files | 276 ms to a clean `git status`; seed 12.8 s and 1.9 GB; opt-in, Linux btrfs only; `btrfs subvolume delete` needs privilege | implemented (opt-in), measured | `0c04464`; `S/post-fix-verification/NOTES.md` |
| Pre-built spares claimed by rename (both hosts; strongest Mac option) | Cold open becomes claim plus diff | Mac: clonefile refill 550 ms, claim 11 ms, first status 443 ms with persistent `checkStat=minimal` / `trustctime=false`; Linux reflink copy plus those settings: 126 ms first status | measured by hand; not built | `S/mac-probes/NOTES.md`; `S/cold-open-probes/NOTES.md` |
| Unprivileged overlayfs over an immutable seed checkout (Linux) | No files created at open | Mount about 1 ms, first `git status` 200 ms; blocked by AppArmor on stock Ubuntu 24.04 without one-time admin setup; Git and `make` fail from outside the namespace | measured; blocked | `S/cold-open-probes/NOTES.md` |
| Loopback NFS overlay (Mac fallback) | No system extension | Mount without sudo works, but reads need an on-screen privacy grant; first status 11.5 s, dominated by the example server's CPU | measured; not viable as is | `S/mac-probes/NOTES.md` |
| A lean NFS server serving vepo's view directly, with long attribute caching *[discussion]* | Could make NFS cold status far faster | Inference only: the 11.5 s was the example server's 12 s of CPU | idea only | conversation; `S/mac-probes/NOTES.md` |
| vepo answers Git's fsmonitor hook *[discussion]* | vepo knows every write, so `git status` could skip scanning, over NFS and on native Slots | None | idea only; not tried | conversation |
| Partial real tree with a fault shim (`LD_PRELOAD` / `DYLD_INSERT_LIBRARIES`) | Only touched directories materialize | Weak on macOS (system binaries strip injection) and for static binaries | idea only | `S/cold-open/vepo-cold-open-300ms.md` |
| seccomp user notification (Linux fault path) | Covers static binaries | Every path call pays two context switches | idea only | same |
| Read-set replay | Materialize recorded paths first | Useful only on top of a native-hit design | idea only | same |
| File Provider dataless files (macOS) | Hydrated files become ordinary APFS files | Needs a signed app extension under `~/Library/CloudStorage` | idea only | same |
| Bridge then graduate | Open through a lazy view, swap to native when idle | Untested anywhere; the swap is the hard part | idea only | same |
| Native `lib/` in an otherwise lazy tree (OverlayFS multiple lowers) | Sparse-cost traversal with a complete tree | Even with four phases set to zero, Linux missed sparse by about 50 ms (accounting exercise) | idea only | `P/vepo-research-directions.md` §1 |
| Reconstruct a private Git index from the host's stage-zero entries | Recover about 240 ms of the lazy first-Git gap | None | idea only | `P/vepo-research-directions.md` |
| Lazy Slots (FUSE / FSKit) | Lazy mount | Lost the lifecycle to sparse (Linux 1.59 s vs 0.60 s; Mac 7.60 s vs 2.27 s) | prototyped; not default | `P/README.md` |
| Rejected: directory symlinks to a shared tree; recursive clonefile in the foreground; hard-link farms; returning the path before files exist; composefs and FUSE passthrough; sandboxfs | — | Silent wrong content, 30 s per 200k files, write leakage, false missing files, privileges, small gains upstream | rejected | `S/cold-open/vepo-cold-open-300ms.md` |

### 6.4 Execution, builds and the run loop

| Idea | What it would change | Evidence so far | Status | Where |
|---|---|---|---|---|
| Graph-driven live-worker reuse and scheduler | Faster repeated execution | Tie with a retained worktree | rejected (on speed) | `S/sequence-benchmark/SUMMARY.md` |
| Share a build across Deltas with identical inputs (8 forks, 2 compilations) | Fewer compilations per batch | None | idea only | `P/vepo-research-directions.md` §2 |
| ClangTool with a Delta-backed VFS | Compile without a directory | None | idea only | same |
| Build-output seeding per Slot | Fast first build | Ties a reflink or shared target; beats sccache by 12–16% cold; one miss in 75 fixed in PR 8 | implemented; measured | `S/build-cache-baseline/`, `S/concurrent-builds/` |
| Search prewarm off by default | Memory from about 1 GB to 36 MB per kernel lease | Measured; the switch is ported; the default is not settled in the sources | measured; decision pending | `S/sequence-benchmark/SUMMARY.md`; `fc8b3b2` |
| Shared verdicts across versions | The only candidate lead for the run loop | None | idea only | `S/STATUS…` |
| Check reuse *[discussion]* | Skip re-running checks | Blind review: measure first; identical declared inputs can give different outcomes | prototyped; verdict "measure first" | other session |

### 6.5 Integration, review and agent features

| Idea | What it would change | Evidence so far | Status | Where |
|---|---|---|---|---|
| Queue rescue *[discussion]* | Fewer test runs when a combined batch fails | In its review it recovered 4 of 6 changes where the current queue recovered 2. A measurement brief (current queue vs queue rescue vs Git bisection, by test executions and wall time) was handed off | prototyped; verdict "proceed cautiously"; handed off | other session |
| Graph-guided suspect before the queue's fallback | Fewer serial checks after a failed batch | None | idea only | `P/vepo-research-directions.md` §3 |
| Type preview *[discussion]* | — | Blind review | prototyped; verdict "proceed" | other session |
| Interaction tests *[discussion]* | — | Blind review | prototyped; verdict "revise" | other session |
| Rollout paths *[discussion]* | — | Blind review | prototyped; verdict "revise" | other session |
| Live refactors *[discussion]* | — | Blind review found silent behaviour change | prototyped; verdict "redesign" | other session |
| Review routing *[discussion]* | — | Blind review | prototyped; verdict "redesign" | other session |
| Regression test vs fix matrix (counterfactual verify) | Shows whether a test catches the bug | Counterfactual verify is in PR 1; not evaluated | implemented; not measured | `P/vepo-research-beyond-slots.md` §1; PR 1 |
| Review what integration changed | Shows dropped or new outcomes after compose | 4 divergent clean merges as a test set | idea only | `P/vepo-research-beyond-slots.md` §3 |
| History query across forks ("which edit removed this") | Recovery without rewinding | None | idea only | same §4 |
| Portable bundle to reproduce a failed CI candidate | Reproduce and fork a repair | None | idea only | same §5 |
| Restacking benchmark *[discussion]*: amend change 3 of a 10-change stack, rebase a stack onto a moved main; git rebase, git replay, jj, vepo; time and files rewritten | Tests where the design should win | None | idea only; suggested next | conversation; `GOAL.md` Coverage |

### 6.6 Slot correctness and reconciliation

| Idea | What it would change | Evidence so far | Status | Where |
|---|---|---|---|---|
| Shared reconciliation planner *[discussion]*: last materialized A, desired B, actual directory W; an independent from-scratch reference oracle; property tests (idempotence, reversibility, path independence, convergence, recovery, macOS cases); a crash-recovery journal; explicit watcher-trust rules; Git index preservation; a private recovery graph of unpublished Deltas | One planner for every Slot transition instead of per-path fixes | Agreed refinements: define path categories (managed, preserved local work, ignored) before stating properties; recovery needs a journal; knowing W is not free | being designed | other session |
| Enforce "Slot directory equals its Delta's view" in sync | Divergence becomes a checked invariant | Requested as a one-paragraph proposal in Brief A; the outcome is not in the files | requested; unknown | `S/IMPLEMENTATION-HANDOFF.md` |
| Place Slots under `.noindex` on macOS | Avoid minutes of Spotlight CPU per kernel Slot | Measured on the M6 for fixtures | inference for Slots | `S/mac-probes/NOTES.md` |
| Persistent `core.checkStat=minimal` + `core.trustctime=false` per Slot, or a background index refresh | Avoid the full rehash after a clone or copy | One-off `-c` flags do not repair the index; the settings must persist | measured requirement | `S/mac-probes/NOTES.md`, `S/cold-open-probes/NOTES.md` |

### 6.7 Benchmark infrastructure

| Idea | Status | Where |
|---|---|---|
| Lock, tiers, metrics 1–4 and 8 | implemented (PR 4) | `S/BENCHMARK-INFRA-HANDOFF.md` |
| Explore as the default tier | implemented (PR 16); **decision** | PR 16 |
| (d) Scratch volume, attributable disk, adaptive iterations, side effects, correctness as a count | not started; needs the owner's go-ahead | `S/BENCHMARK-INFRA-HANDOFF.md` |
| (e) CI regression check with a same-build noise floor and a large-repository case | not started | same |
| (f) Weekly scheduled proof run | **rejected by the owner** *[discussion]* | same |
| (g) `GOAL.md` and `docs/BENCHMARKS.md` updates | not started; waits on the claim decision | same |
| Metric 9: cost to an agent (tool calls, round trips, output size) | depends on PR 2 (merged); not in scope yet | same |

## 7. Open problems, ranked

1. **Builds and tests are only at parity.** Nothing measured makes a build or test faster than a tuned Git setup. That meets "match", not "beat". The only candidate lever is content-keyed verdicts, which are untested, and check reuse showed that keying is not trivial.
2. **A cold Slot on macOS is not ready for Git.** Its first `git status` takes about 12 s, a full rehash. The measured way out is APFS clone plus persistent stat settings, about 0.45 s, still to be built into vepo. A Mac proof run is queued behind this.
3. **The default cold path on Linux has the same rehash problem.** In one verification run, cold create to a clean `git status` took 24.3 s, 22.5 s of it the first status. The snapshot path avoids this but is opt-in and needs btrfs plus a seed (12.8 s, 1.9 GB). There is no fast path on ext4.
4. **A complete tree still loses to a sparse cone.** 276 ms against 113 ms. That leaves two questions: whether the claim should compare against a sparse cone, and whether a pre-built, unassigned spare counts as "cold".
5. **The goal's coverage is mostly unproven.** Everyday commands against Git with fsmonitor and Scalar, restacking, jj and Worktrunk in new comparisons, merges scored by tests, macOS proof. Older published numbers used untuned Git.
6. **Slot fidelity.** Eleven fix PRs are open, each a place where the directory, index or ref could disagree. No checked invariant or shared planner exists yet. The Linux btrfs suite does not run in CI until PR 18 lands.
7. **Resident and deferred cost.** A cold-index search costs 49.8 s of CPU and 2.6 GB. A prewarming kernel lease idles at about 1 GB. The prewarm default is unsettled.
8. **macOS operational issues.** Spotlight indexing of Slots, the vnode limit (about 2.5 kernel trees on 16 GB), `slot remove` taking about 12 s after a cold open, and about 50 ms of untraced warm-open time.
9. **Small-repository overhead.** About 1 ms per command, accepted as a documented limit. No new lead.
10. **The proof record is scattered.** Results live on four unmerged branches. `research/` is git-ignored. `GOAL.md` Status dates from 12–14 December. The development laptop cannot produce trustworthy numbers.

## 8. Decisions pending for the owner

| Decision | Options | Recommendation given |
|---|---|---|
| How to state the project's claim *[discussion]* | (1) Narrow it to what is proven. (2) Keep the goal and rewrite the Status section from measured results. (3) Keep the goal and close the gaps first | Option 2 now, working toward 3. `GOAL.md` says "beat or match", so ties on builds and tests already meet it. The earlier status note recommended restating after the three workstreams landed, and they have (`S/STATUS…`) |
| Next research for this session *[discussion]* | Restacking as a partial order (amend 3 of 10; rebase a stack onto a moved main; vs git rebase, git replay, jj; time and files rewritten), or the fsmonitor experiment on the rented Mac | Either; both were suggested. Restacking is where the design should win and is unmeasured |
| macOS proof run *[discussion]* | Run now, or after the 12 s first-status fix; on the rented Mac mini M6 (one week from 15 December) or the laptop | After the fix, on the rented or another quiet machine; never on the busy laptop (**decision**: proof runs off the laptop) |
| Does a pre-built, unassigned spare count as "cold"? | Yes: lease startup and spares are the plan. No: only overlay and NFS qualify, and the Mac has no confirmed path | Decide first (`S/cold-open/vepo-cold-open-300ms.md`) |
| Open PRs 11–15 and 17–22 | Review and merge, or not | Blind review before merge, as done for PRs 4–8 *[discussion]* |
| Search prewarm default | On (fast first search, about 1 GB idle and 49.8 s of CPU on a cold kernel index) or off (36 MB idle) | Brief B asked for a proposal; none is recorded in the files |
| Snapshot Slot as the default on btrfs | Keep opt-in, or make default once the correctness suite runs in CI | No recommendation recorded |
| Harness follow-ups (d), (e), (g) | Go ahead or not | Needs the owner's go-ahead (`S/BENCHMARK-INFRA-HANDOFF.md`). (f) weekly proof: declined |
| Consolidating the proof | Merge result branches and update `GOAL.md` and `docs/BENCHMARKS.md` | Waits on the claim decision |
| Which prototyped features proceed *[discussion]* | Type preview, queue rescue, interaction tests, check reuse, rollout paths, live refactors, review routing | Follow the blind-review verdicts (proceed / proceed cautiously / revise / measure first / revise / redesign / redesign). Queue rescue awaits its measurement |

Already decided: explore is the default tier (merged); no scheduled weekly proof run; Mac proof runs on a quiet or rented machine; a Mac mini M6 is rented for one week from 15 December *[discussion]*.

## 9. Proposed next steps

1. Fix the macOS first-status rehash in cold Slots: persistent stat settings per Slot or a background index refresh, plus the APFS clonefile spare. Then run a proof-tier Mac comparison on the rented M6 before the rental ends.
2. Build the restacking benchmark (amend 3 of 10; rebase a stack onto a moved main) against git rebase, git replay and jj.
3. On the rented Mac, try vepo answering Git's fsmonitor hook in a native Slot, measured with the same pairs method as `S/mac-probes/`.
4. Review and land PRs 11–15 and 17–22. Get the btrfs suite into CI (PR 18).
5. Rerun the sequence benchmark and the no-reflink Slot creation on current main, and investigate the 22.5 s first status on the Linux default path.
6. Choose the claim wording (option 2), then consolidate results into `GOAL.md` and `docs/BENCHMARKS.md`.
7. Collect the queue-rescue measurement when the other session reports it.

## 10. Where everything lives

| What | Path (relative to the repository root) |
|---|---|
| Goal and proof rules | `GOAL.md` |
| Published results (12–14 Dec) | `docs/BENCHMARKS.md`, `docs/benchmarks/` |
| Older notes (projection mechanisms, Delta algebra, Tree-sitter lifter, non-JS ecosystems, Linux overlayfs, parallel-coding and UX reviews, best-in-class targets, combining adoption) | `research/01-…` to `research/09-…` |
| 14 December session | `research/2026-12-14-cold-slots/` (`README.md`, `vepo-research-directions.md`, `vepo-research-beyond-slots.md`, `NEXT-SESSION.md`) |
| 15 December status, addenda and correction | `research/2026-12-15-sequence-and-cold-open/STATUS-2026-12-15T0814Z.md` |
| Live worker vs retained Git directories | `…/sequence-benchmark/SUMMARY.md`, `results/` |
| Build caches | `…/build-cache-baseline/results/*/results.md` |
| Concurrent builds | `…/concurrent-builds/NOTES.md`, `results/full1/` |
| Search correctness, commit distance | `…/quick-checks/NOTES.md`, `results/` |
| Linux cold-open probes | `…/cold-open-probes/NOTES.md` |
| Post-fix verification and corrections | `…/post-fix-verification/NOTES.md` |
| First run with the new harness fields | `…/real-daemon-check/results.md` |
| macOS probes (rented M6) | `…/mac-probes/NOTES.md` |
| Cold-open ideas | `…/cold-open/vepo-cold-open-300ms.md` |
| Repository-graph idea | `…/repo-graph/vepo-repo-graph-idea.md` |
| Implementation and benchmark-infrastructure handoffs | `…/IMPLEMENTATION-HANDOFF.md`, `…/BENCHMARK-INFRA-HANDOFF.md` |
| Cloud machine recipe | `…/cloud-machine/` |
| This recap | `…/RECAP.md`, with a copy in the Desktop mirror folder `Vepo Research 2026-12-15/` |
| Unmerged result branches | `origin/bench/retained-worktree-sequence`, `origin/research/cold-slot-projections`, `origin/bench/cloud-linux-2026-12-14`, `origin/bench/everyday-commands` |
