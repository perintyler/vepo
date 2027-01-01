# Review A · Evidence audit · 15 December 2026

One of three independent reviews. Lens: what is actually proven, compared with what `README.md`, `GOAL.md` and `docs/BENCHMARKS.md` claim. Read-only. No benchmark was run.

Main at review time: `59db197`. Path shorthand:

- `S/` = `research/2026-12-15-sequence-and-cold-open/`
- `P/` = `research/2026-12-14-cold-slots/`
- `B12` = `docs/benchmarks/2026-12-12/`; `Bq` = `docs/benchmarks/2026-12-14-quiet/`; `Be2e`, `Block` = `2026-12-14-e2e/`, `2026-12-14-lockfile/`
- `CL` = `origin/bench/cloud-linux-2026-12-14:docs/benchmarks/2026-12-14-cloud-linux/` (2 vCPU Firecracker VM, ext4, vepo `d911353`, harness's neutral Git, idle)
- `EV` = `origin/bench/everyday-commands:docs/benchmarks/2026-12-14-everyday-linux/` (2 vCPU VM, ext4, **tuned Git with Watchman fsmonitor**, vepo `60c6bad`/`202aef3`)

## 0. Facts that apply to every published number

Each fact below was checked in the files.

1. **The main harness never tunes Git.** `scripts/git_workflow_bench.py` (`Env.__init__`, about line 596) writes a neutral gitconfig: user, `init.defaultBranch` and `core.hooksPath`. Nothing else. Its only `fsmonitor` match is the process-sampler regex (line 361). There is no `core.untrackedCache`, `index.version`, `feature.manyFiles`, commit-graph, Scalar or sparse index anywhere. The sparse worktree row runs `git sparse-checkout set --cone` without `--sparse-index`. Only the unmerged `EV` branch has a tuned-Git configuration. This breaks `GOAL.md` rule 3 for every table in `docs/BENCHMARKS.md` and the README.
2. **Every macOS figure that is published comes from a loaded laptop.** 1-minute load average at start, on a 10-core M4: `B12/macos` 4.3–10.7, `Bq` 11.9–32.2, `Block/macos.json` 32.1, `Be2e/macos.json` 41.6. Under the current rule (`bench_guard`: noisy if load is above half the cores), every one of these would now be refused. The Linux 12 December VM shared the same host, and the VM cannot see host load.
3. **The publication gate grandfathers all of them.** `scripts/render_bench.py:refusals` treats a file without `meta.tier` as `proof`. `bench_guard.refuse_noisy` passes any file without a `load.noisy` flag. So every legacy file renders as if it came from a quiet proof run.
4. **No published result records the vepo binary.** Every JSON says only `vepo 0.1.0`. `docs/BENCHMARKS.md` names a revision twice: "after `1251492`" for the matrix, now **181 commits behind main**, and `ab0f3c0` for the 16-agent run, **162 behind**. The 14 December e2e, lockfile and quiet runs name no revision.
5. **Fixture commits are not what the docs state.** `docs/BENCHMARKS.md` says vue `c38f697` and kernel `c7e6e95`. The result files say vue `59bf32f` (`B12/macos`, `Be2e/macos`, `Block/macos`), vue `3a88522` (`Bq`) and kernel `58123ed` (`B12/macos`). Within each run every tool used the same fixture, so comparisons inside a run hold. The cross-platform cells of the README table compare different commits.
6. **The renderer still counts creating a Delta as opening a directory.** `render_bench.summary` picks `min()` over all vepo rows unless `--exclude-vepo` is passed. `Bq/summary.md`, which is committed on main and linked from `docs/BENCHMARKS.md`, reports "Open 1/4/16 runnable directories" as **74×–213× faster** using `vepo new (no directory)`. `CL/summary.md` does the same (55×–173×). `CL/README.md` itself warns about this. The README and `docs/BENCHMARKS.md` summary tables do use the cold-pool Slot, so the error is in the committed summaries and in the tool's default behaviour.
7. **Timing stops when the command returns.** Before PR 4 nothing measured work that continued after return. `S/real-daemon-check/results.md` (explore tier, flagged noisy, not publishable) shows that a cold-index kernel `vepo grep` returns in 435 ms but uses **49.8 s of CPU and 2.6 GB**, and the machine is quiet only **8.2 s** later. In the 12 December interleaved runs that background build overlapped whichever tool ran next.

## 1. Every claim, classified

Classes:

- **T**: supported by a tuned-baseline measurement.
- **U**: supported only against an untuned or unfair baseline, or under unfit conditions (reason given).
- **C**: contradicted by the project's own data.
- **N**: unmeasured.

"Stale" means it was measured before main changed the measured path (see section 4).

### README.md

| # | Claim | Class | Evidence and reason |
|---|---|---|---|
| R1 | Start a line of work and record one edit: requests 1.5×/1.3×, vue 1.7×/1.3×, kernel 8.8×/2.3× faster | **U**, stale | `B12`: the baseline is `git switch -c` plus `commit -am` with untuned Git, which stats the whole tree. On a quiet machine (`CL/summary.md`): kernel **15.7× faster** (8.1 vs 127.5 ms), vue 1.2× faster, requests **1.1× slower** (8.7 vs 8.1 ms). Against tuned Git: not measured. Inference: the kernel win likely survives, since tuned clean `git status` alone is 47.8 ms (`EV/tables.md`). The requests cell is contradicted on the quiet machine. |
| R2 | Open 4 runnable directories, requests 1.2×/1.5× | U | `B12`: cold Slot against a worktree with a `.venv` symlink. `CL`: 55 vs 72 ms, so it holds. clove failed on requests (harness gap). |
| R3 | Open 4, vue 7.5×/11.3× | U | The baselines are `git worktree` plus `pnpm install --offline`, and Worktrunk. The best alternative was never on macOS: clove on btrfs gives vepo 222 ms against clove 296 ms, **1.3×** (`CL/README.md`, btrfs supplement). On ext4, open-16 vue **loses** to clove (1.45 vs 1.17 s, 2 samples). The direction holds; the magnitude depends on the dependency strategy. |
| R4 | Open 4, Linux kernel 4.8×/4.9× faster | **C** | The baseline was a full worktree only. With a sparse worktree: macOS 14.2 s against **1.57 s** (`Bq`). On Linux: ext4 15.75 s against **0.80 s** (`CL`); btrfs 10.8 s against 0.91 s, and clove 2.1 s (`CL` supplement). A single directory: 2.2 s against 71 ms (`S/sequence-benchmark/SUMMARY.md`); the opt-in snapshot gives 276 against 113 ms (`S/post-fix-verification/NOTES.md`). `docs/BENCHMARKS.md` admits the sparse loss in a later section, but the README cell still says 4.8×/4.9× faster. Sparse is not the same thing (`lib/` only), but clove is a whole tree and also wins. |
| R5 | Search, first literal: kernel 1.7×/1.8× faster | **C** (Linux); U (macOS) | Quiet `CL`: vepo 632 ms against ripgrep **449 ms** (1.4× slower). Wall time also hides ~50 s of CPU and 2.6 GB (fact 7). The macOS figure is from load 10.7. |
| R6 | Search, first regex: requests 1.3×/2.4×, vue 1.7×/2.0× faster; kernel 1.8× faster on macOS / 1.4× slower on Linux | **C** for small-repo Linux, otherwise U | Quiet `CL`: requests 6.4 vs 6.2 ms (tie), vue 12.5 vs 8.8 ms (**1.4× slower**), kernel 623 vs 440 ms (1.4× slower). |
| R7 | Search, repeat literal: kernel 47×/12.6× faster; vue 1.6×/1.1× faster; requests slower | Supported against GOAL's baselines (rg, git grep), but the magnitude is unreliable | Quiet `CL`: **5.4×** (84 vs 449 ms). 47× came from a loaded laptop. The index's cost (1 GB idle lease with prewarm, 49.8 s CPU per build; `S/sequence-benchmark/SUMMARY.md`, `S/real-daemon-check`) is not reported next to the claim. `CL` vue repeat regex is 1.1× slower. |
| R8 | Combine into a named result: 2.5–3.1× (macOS), 1.4×/1.3×/1.1× slower (Linux) | T-equivalent | Git tuning does not affect `merge-tree`, `commit-tree` or `branch`. `CL`: 1.2–1.8× faster on all three repositories, kernel included, so the Linux kernel cell flips between runs. Call it a tie there. jj (`jj new A B`) was measured on `B12` and loses. |
| R9 | Bare `git merge-tree` 1.1–1.6× faster than vepo | Supported | `CL`: 1.2–1.8×. |
| R10 | Land: kernel 1.7×/1.9× faster; requests 1.2× slower on Linux | **U** | The Git side is `git switch` plus `merge --ff-only` with untuned Git. The tuned-Git counterpart, "record 10 edited files" (`EV/tables.md`): kernel 152.9 ms against tuned 142.6 ms (≈ tie or slight loss); Chromium 1.14 s against 615 ms (**1.9× slower**, `EV/FOLLOWUP.md`). In an equally tuned repository vepo was faster (410 vs 623 ms), but that was an ad-hoc run, not a harness run. |
| R11 | Switch and test; edit-and-test loop: tie | Supported (test-dominated, so Git tuning is irrelevant) | `B12`, and `CL` (vue 3.84 vs 3.86 s; edit-and-test 1.84 vs 1.87 s). The tie uses "vepo Slot (already open)", which is a retained directory. vepo's own path loses on ext4: `vepo run` switch-and-test on requests 1,206 vs 453 ms, `vepo edit`+`run` 550 vs 226 ms (`CL/README.md`). |
| R12 | Footnote: "The Linux losses are 0.3–2 ms" | **C** | The same table has the kernel first regex at 1.08 vs 0.75 s, a 330 ms loss. |
| R13 | End to end, 8 agents: macOS 10.4 / 26.4 / 75.4 s; Linux 32.2 / 37.2 / 55.8 s; least disk; highest peak memory | **U** | macOS load was 41.6–49.7 at start and Linux VM load 13–22. Linux totals ranged 10.1–34.9 s (vepo) and 16.2–196 s (Worktrunk). On a quiet machine the win holds but shrinks: ext4 10.5 vs 14.2 s (**1.35×**), btrfs 10.4 vs 14.4 s (`CL/README.md`). The 2.5× and 7.3× magnitudes are not reproduced. No revision is recorded. |
| R14 | Merge quality: 158/186 exact (Git 154, Mergiraf 159), 0 regressions | Supported (exact match only), **stale** | `B12/merge-quality.json`. Since `1251492` the lifter has changed in 3 commits (`d543f12` "correct merges…", `a42170a`, `82e08d3`). Mergiraf is ahead by 1. Not scored by tests (GOAL Coverage). |
| R15 | "Lines of work cost kilobytes" | Supported | Start and edit, +0.1 MB (`Bq`). |
| R16 | Rust Slots get a warm build; the first build recompiles workspace crates, not dependencies | Supported, Linux only | Seeded first build 3.5 s against 7.2 s cold, 9 of 33 crates. This ties a reflink copy or a shared target (`S/build-cache-baseline/results/ripgrep-btrfs-cache/results.md`). One miss in 75 (`S/concurrent-builds/NOTES.md`). Not measured on macOS. |
| R17 | "Seeding never delays a lease" | **C** (minor) | Seeded allocation 51–393 ms against 20–83 ms fresh at N=1–8 (`S/concurrent-builds/results/full1/analysis.txt`); 55 against 23 ms on ripgrep. It is bounded by the 3 s budget, but it is not zero. |
| R18 | "Several lines of work… large repos, heavy dependencies → vepo" | Partly C | On large repositories, directories lose to sparse and clove (R4). Builds and tests tie (`S/concurrent-builds`). Parallel agents win (R13). |
| R19 | On ext4, Slots are plain copies | Supported | `CL`: a cold kernel Slot adds +1,948 MB, the same as a worktree. |
| R20 | Lifting never silently corrupts a file | N as a measured claim | Guaranteed by a round-trip check in code and tests. No adversarial corpus has been measured beyond the 186 merges. |

### GOAL.md (Status section)

| # | Claim | Class | Evidence and reason |
|---|---|---|---|
| G1 | "macOS: beats or matches the best baseline on every operation… with two exceptions" | **C** | It omits the kernel open loss against sparse, which GOAL itself reports two bullets later. It omits that a cold Slot is not Git-ready: the first `git status` took about **12 s** on the M6 (`S/mac-probes/NOTES.md`; fixed by #23 but not re-measured). Every baseline was untuned and the laptop loaded. |
| G2 | "Linux: beats or matches on starting…, opening runnable directories, switching, edit-and-test, regex search on small repos, and repeat searches on vue and the kernel" | **C** on opening and small-repo regex, U on the rest | Opening: R4. Small-repo regex: R6 (vue 1.4× slower). Vue repeat regex: 1.1× slower (`CL`). |
| G3 | "These are millisecond-scale operations where a Git command takes 1–3 ms" | **C** | Same as R12: the kernel regex loss is 330 ms. |
| G4 | Lockfile switch: `vepo run` 5.5 s (macOS) and 9.4 s (Linux), against 7.2 and 13.8 s | **U**, contradicted when quiet | macOS load 32–52, VM load 13. Quiet `CL`: vue 3.98 vs 4.08 s, a **tie** (1.02×). ripgrep lockfile change: a tie (`S/build-cache-baseline/…/ripgrep-btrfs-cache`). |
| G5 | End to end (as R13) | U | As R13. |
| G6 | Disk and sparse on macOS: 0.2–9 MB against 20–314 MB, 7.5–18× faster; kernel sparse loss documented | Supported on disk; speed is U | Load 12–40. Physical disk growth on a shared volume (see the caveat in `docs/BENCHMARKS.md`). clove was absent. |
| G7 | Merge correctness | Supported, stale | As R14. |
| G8 | "Accepted limits… remaining losses accepted" | Not evidence | This is a decision. It predates the losses found since (R4 Linux, R5, R6, G4). |
| G9 | Coverage: everyday commands "Not measured"; build caches "Partly: dependencies only, no compiled language" | Out of date in the other direction | `EV` measured everyday commands against tuned Git on Linux. `S/build-cache-baseline` and `S/concurrent-builds` measured Rust. Neither is merged or cited. |
| G10 | 16 agents on Linux: three interleaved rounds | U | `ab0f3c0`, VM on a busy host. Git runs ranged 31–70 s and vepo 14.9–18.1 s. |

### docs/BENCHMARKS.md (beyond R1–R14)

| # | Claim | Class | Evidence and reason |
|---|---|---|---|
| B1 | "Outputs are checked… same pinned fixture" | Partly C | Fixtures differ from the commits stated (fact 5). |
| B2 | 16-agent table: vepo 16.71 s against 54.50 / 61.59 s | U | As G10. |
| B3 | Sparse section: "warm Slot ties or beats it" | Mixed | macOS warm open-4 1.48 s against sparse 1.57 s: tie. Linux ext4 warm open-4 1.42 s against **0.80 s**: loss (`CL`). |
| B4 | "`vepo run` adds about 40–60 ms of Slot setup" | **C** on ext4 | macOS `B12` ≈ 55 ms per run (522 vs 413 ms over two runs). On `CL` ext4 it is about 320–370 ms per invocation (R11). |
| B5 | "Cold Slot creation on the kernel takes 2–4 s… warm 0.15–0.37 s" | Supported, stale | Now M6 1.14 s cold / 77 ms warm; Linux 1.91 s / 22 ms (`S/post-fix-verification/NOTES.md`). Not re-measured after #23, which adds an index-stat sync to every projection. |
| B6 | "Where vepo does not win" list | Incomplete | It leaves out: kernel open against sparse and clove on Linux; cold Slot Git-readiness (12 s macOS, 22.5 s Linux default, `S/post-fix-verification/NOTES.md`); first-query losses on a quiet Linux machine; `vepo run` on ext4; record against tuned Git on Chromium; Git-in-Slot `status` 1.2–1.3× slower before the lease fix (`EV`). |

## 2. Honest scoreboard today

"Best evidence" means the quietest, best-tuned and most recent measurement available. Rows are not comparable across machines. Every row is stale against main `59db197` (section 4).

### Linux

| Workflow | Verdict | Numbers (vepo vs best alternative) | Source, conditions |
|---|---|---|---|
| Start a line and edit, kernel | **Win** | 8.1 vs 127.5 ms (untuned Git); 15.7× | `CL/summary.md`, quiet 2 vCPU, `d911353`. Tuned Git not measured |
| Start a line and edit, small repos | Tie or loss | vue 7.9 vs 9.2 ms; requests 8.7 vs 8.1 ms | `CL` |
| Switch and test (tests dominate) | **Tie** | vue 3.84 vs 3.86 s; requests 465 vs 453 ms | `CL` |
| Switch on a complete kernel tree | **Win** against a full checkout, **tie** against sparse | 54 vs 125 ms (tuned full); 50 vs ~47 ms (tuned sparse) | `S/build-cache-baseline/results/kernel-main/results.md` (`da5f17b`); `S/sequence-benchmark/SUMMARY.md` (`7a63a7d`) |
| Switch with a different lockfile | **Tie** | vue 3.98 vs 4.08 s; ripgrep 2,006 vs 1,947–2,007 ms | `CL`; `S/build-cache-baseline/…/ripgrep-btrfs-cache` |
| Open 1/4/16, vue | **Win** (smaller against clove) | ext4 open-4 387 ms vs 2.49 s (Worktrunk); btrfs 222 vs 296 ms (clove); ext4 open-16 **loss** to clove 1.45 vs 1.17 s (n=2) | `CL` |
| Open, kernel, cold | **Loss** | ext4 3.95 s vs 0.38 s sparse; btrfs 2.78 vs 0.34 s (sparse), 0.72 s (clove); snapshot (opt-in) 276 vs 113 ms to a clean status; default path 24.3 s to a clean status | `CL`; `S/post-fix-verification/NOTES.md` (`0c04464`) |
| Open, kernel, warm pool | Tie for 1, **loss** for 4 | 312 vs 378 ms; 1.42 vs 0.80 s | `CL` (before the lease-startup fix) |
| Edit then test | **Tie** in an open Slot; **loss** via `vepo edit`+`run` | 1.84 vs 1.87 s; requests 550 vs 226 ms | `CL` |
| Builds: first build, transitions, 1–8 concurrent | **Tie** | 3.33–3.51 vs 3.32 s; within about 2% at every N; beats sccache by 12–16% (sccache is not the best setup) | `S/build-cache-baseline`, `S/concurrent-builds` (`da5f17b`) |
| Search, first query, kernel | **Loss** | 632 vs 449 ms (rg), plus 49.8 s of background CPU | `CL`; `S/real-daemon-check` |
| Search, warm index, kernel | **Win** | 84 vs 449 ms (5.4×) | `CL` |
| Search, small repos | Mixed, mostly loss on first query | vue literal 14.4 vs 6.4 ms; regex 12.5 vs 8.8 ms | `CL` |
| Combine into a named result | **Win** | 1.2–1.8× | `CL` |
| Combine into a bare tree | **Loss** | 1.2–1.8× | `CL` |
| Land / record against tuned Git | Tie (kernel), **loss** (Chromium, small repos) | 152.9 vs 142.6 ms; 1.14 vs 0.62 s; vue 26.6 vs 9.8 ms | `EV` |
| `git status` inside a Slot | **Tie** after the fix | 120 vs 119 ms (kernel) | `S/post-fix-verification/NOTES.md`. Vue not re-measured (was 4.3 vs 3.4 ms) |
| Everyday status and diff | Not like-for-like | `vepo status` 4–5 ms against tuned sparse 24–28 ms. vepo does not scan a tree | `EV` |
| 8 agents end to end | **Win** | 10.5 vs 14.2 s (ext4), 10.4 vs 14.4 s (btrfs); peak memory above Worktrunk | `CL` |
| 16 agents | Win, noisy | 16.7 vs 54.5 s | `docs/benchmarks/2026-12-14-scaling` (VM, busy host) |
| Untracked-file isolation | **Win** (capability) | 0/5 vs 5/5 leak | `S/sequence-benchmark/SUMMARY.md` |
| Merge accuracy | Tie with Mergiraf, ahead of Git | 158 / 159 / 154 exact | `B12/merge-quality.json` (stale) |
| Restack, stacks, conflict workflow, clone to build, editor readiness, long-term use | **Unmeasured** | — | GOAL Coverage |

### macOS

| Workflow | Verdict | Numbers | Source, conditions |
|---|---|---|---|
| Start and edit, kernel | Win (untuned, loaded) | 24 vs 273 ms | `Bq` (load 12–40) |
| Start and edit, small repos | Win (untuned, loaded) | 19.6 vs 30.3; 18.2 vs 31.8 ms | `B12` |
| Switch and test; edit and test | **Tie** | 412.7 vs 412.9 ms; 2.58 vs 2.63 s | `B12` |
| Lockfile switch | Unproven: "win" only under load 32–52 | 5.5 vs 7.2 s | `Block/macos.json` |
| Open, vue | Win (loaded; clove unmeasured) | 0.24 vs 1.89 s for 1 directory | `Bq` |
| Open, kernel, cold | **Loss** | 4.02 vs 0.63 s; 14.2 vs 1.57 s (sparse); plus about 12 s to the first `git status` before #23 | `Bq`; `S/mac-probes/NOTES.md` (M6, `5510c5e`) |
| Open, kernel, warm | Tie | 1.48 vs 1.57 s for 4 | `Bq` |
| `git status` in a live Slot | Slight loss | 170 vs 164 ms (no fsmonitor on either side) | `S/mac-probes/NOTES.md` |
| Search, kernel, warm | Win (loaded) | 54 ms vs 2.55 s | `B12`, `Bq` |
| Search, first query, kernel | Unproven (loaded only) | 1.38 vs 2.50 s | `Bq` |
| Search, repeat, 130 files | Loss | 16.6 vs 14.0 ms | `B12` |
| Combine named / bare | Win / loss | 2.5–3.1× / 1.2× | `B12` |
| Land | Win (untuned, loaded) | 1.1–1.7× | `B12` |
| 8 agents end to end | Win (load 42–50) | 10.4 vs 26.4 s | `Be2e/macos.json` |
| Everyday commands against tuned Git (builtin fsmonitor), builds, concurrent builds, restack, any proof-tier run | **Unmeasured** | — | — |

**Net:** wins are directory-free work on large repositories (start, warm search, named combine) and parallel agents. Ties are anything ending in a build or a test, including lockfile switching. Losses are cold directories on large repositories (against sparse and clove), first-query search, small-repository millisecond operations, and recording against tuned Git at Chromium scale. Nothing on macOS meets the proof rules.

## 3. Gaps between evidence and claim, ranked by how misleading they are

| Rank | Gap | Why it misleads | Smallest measurement that closes it |
|---|---|---|---|
| 1 | README kernel "Open 4: 4.8×/4.9× faster" and GOAL "Linux beats or matches on opening" (R4, G2) | The headline is the core claim of the Slot design, and the project's own data shows 8–20× **losses** against sparse and clove on both platforms | `git_workflow_bench.py --tier proof --repos linux --scenarios open1,open4 --tools vepo,sparse,clove,worktree` on main, on an 8-vCPU btrfs box and on the M6. Add the snapshot Slot as a row, and stop the clock at the first clean `git status` (Git-ready), not at `slot create` return |
| 2 | Every published Git baseline is untuned (fact 1), against GOAL rule 3 | Every "faster than Git" ratio is against a configuration GOAL forbids. On the one tuned run (`EV`), land/record moved from a win to a tie or loss | Port `EV`'s tuned-Git setup into main's harness as a `git (tuned)` row in `start-edit`, `land` and `switch`. One proof run of those three scenarios on kernel and vue, per platform |
| 3 | Macro wins rest on loaded machines (facts 2 and 3; R13, G4) | 2.5×/7.3× (e2e) and "faster" (lockfile) drop to **1.35×** and a **tie** on a quiet machine, yet the gate still renders the old files | Re-run `agent_e2e_bench.py --agents 8 --runs 3` and the lockfile scenario (5 runs) on the quiet Linux box and the M6 at main. Mark legacy files `tier: legacy` so the renderer refuses them |
| 4 | Search measured to command return only (fact 7; R5, R6) | "First query 1.7×/1.8× faster" hides about 50 s of CPU and 2.6 GB. On a quiet machine the first kernel query loses to rg, and small-repo regex wins do not reproduce | Proof-tier `search` scenario (kernel, vue) with the PR 4 fields (`cpu_ms`, `quiet_ms`, `peak_rss_mb`), with and without prewarm, on both hosts |
| 5 | Cold Slots are not Git-ready (G1, B6) | "Open" times stop roughly 12 s (macOS) or 22.5 s (Linux default) before Git works. #23 claims a fix; no timing exists | Kernel cold `slot create` followed by a timed first `git status`, n=7, at `59db197`, on the M6 and the Linux box (the `S/mac-probes` `m1` script works as is) |
| 6 | The renderer counts `vepo new` as opening a directory (fact 6) | The committed `Bq/summary.md` says 74–213× faster | No measurement. Exclude no-directory and warm-index rows from "open" and "first query" by default, and regenerate `Bq/summary.md` |
| 7 | Footnote and GOAL "losses are 0.3–2 ms" (R12, G3) | Describes a 330 ms loss as negligible | No measurement; correct the text |
| 8 | `vepo run` overhead stated as 40–60 ms (B4) | It is 6× more on ext4 | `--scenarios switch,edit-test --repos requests` on ext4 and APFS at main |
| 9 | Record and land against tuned Git (R10) | Chromium 1.9× loss is unpublished, and the kernel result is a tie | Add `vepo (tuned repo)` and `git (tuned)` rows to `everyday-record`, with tool order rotated (PR 4 has rotation), on kernel and Chromium |
| 10 | Fixture commits differ from the docs (fact 5) | Cross-platform cells imply the same input | No measurement; pin the commits in the harness and correct the docs |
| 11 | "Seeding never delays a lease" (R17) | It adds 30–310 ms | No measurement; reword, citing `analysis.txt` |
| 12 | Merge quality at a 181-commit-old revision, exact match only (R14) | The lifter changed, including "correct merges" | `merge_replay_bench.py --controlled --multi-lang` at main. It is cheap and takes no disk |
| 13 | jj and Worktrunk are absent from every 15 December comparison; clove is absent on macOS | GOAL names them as the baselines | Add `--tools jj,worktrunk,clove` to the reruns in rows 1–3 |
| 14 | GOAL Coverage marks everyday commands and builds "Not measured" (G9) | It understates the evidence, and the losses inside it go unpublished (`EV`: vue status/diff 1.3–1.7× slower, Git in Slot slower before the fix) | No measurement; merge `EV` and `S/` results and update Coverage |

## 4. Measurements made stale by changes to main

Main is `59db197`. Revisions measured:

| Revision | Commits behind main | Used by |
|---|---:|---|
| `1251492` | 181 | `B12` |
| `ab0f3c0` | 162 | 16 agents |
| `d911353` | 166 | `CL` |
| `60c6bad`, `202aef3` | about 165 | `EV` |
| `7a63a7d` | 166 | Sequence benchmark |
| `da5f17b` | 77 | Build cache, concurrent builds, quick checks, real-daemon check, cold-open probes |
| `0c04464` | — | Post-fix verification |
| `5510c5e` | 15 | M6 probes (PRs 11–24 not included) |

The 14 December e2e, lockfile and quiet runs name no revision.

| Change on main (15 December) | What it touches | Stale measurements that need a rerun |
|---|---|---|
| PR 1 `de2bb5d` interface v1 (+5.4k lines: SQLite v3, layered config, publication) | Startup of every command | Every millisecond-scale row: start and edit, combine, land, small-repo search (`B12`, `CL`, `Bq`) |
| `fc8b3b2` lease startup (deferred watcher, no `IN_OPEN`, lazy classifier) | Warm open 322 → 22 ms (Linux), 173 → 77 ms (M6) | All warm-pool open-N rows; "reopen a released Slot 371 vs 47 ms" (RECAP lists it as a loss, never re-measured); Git-in-Slot status (`EV` vue, and kernel 216 ms); e2e and 16-agent runs (a Slot per agent); the sequence benchmark live and reopen rows |
| `0c04464` btrfs snapshot Slot, then PR 6 `68aa3e7` (empty dirs, leaks, marker capture) | Snapshot path, Slot reuse | Snapshot 276 ms (n=7, measured before PR 6) |
| PRs 8, 10, 11, 22 (sync_all rescan, marker ops, exact marker list, index-entry guard) | Retarget and sync | Sequence-benchmark live transitions (54 ms); retarget correctness counts |
| PR 5 `53193fa` grep line semantics, quadratic fix | Every `vepo grep` | All search rows on both platforms, and the search-correctness count (248 comparisons, `S/quick-checks`) |
| PR 12 `983b751` flock unlock in Cargo seeding | Build seeding | Build-cache and concurrent-build rows (`da5f17b`), the 1-in-75 seed miss |
| PR 13 `aa31e2d` settle writes across two polls before publishing | `vepo open` and publication latency | Any MCP or IDE flow timing (none published) |
| PR 20 `ac0c2ed` sync read timeout | Lease sync | Low risk; rerun with the sequence benchmark |
| #24 `d6a6655` macOS pools under `~/.vepo/slots.noindex` | Spotlight load on every macOS Slot | Every macOS Slot timing in `B12`, `Bq`, `Be2e` and `Block`. Those Slots, and the competitors' worktrees, were indexed by Spotlight on a loaded laptop. The harness must now put every tool's work directory under `.noindex` too, or vepo gets an advantage the baselines lack |
| #23 `59db197` sync Slot `.git/index` stat cache after projection (macOS skeleton, plus mtime preservation in the Linux FICLONE path) | Cold Slot Git-readiness, `slot remove`, cold `slot create` time | M6 first status of about 12 s and `slot remove` of 11.7–11.9 s (probably fixed, unmeasured); Linux default-path 24.3 s to a clean status; cold `slot create` (1.14 s M6, 1.91 s Linux), which now includes the sync cost |
| PRs 4 and 16 harness changes (tiers, metrics, rotation, explore default) | Measurement method | Every legacy file lacks CPU, quiet time, memory, noise floor and rotation, so none can be compared with a new proof run except by rerunning both sides |

Never measured on any revision: the slot-create timeout fix without reflinks (`d73a58e`), and the sequence benchmark on main (`S/post-fix-verification/NOTES.md`, "Not reached").

## 5. The five most important evidence problems, in order

1. **There is no proof-grade run behind any published number.** Every table uses untuned Git, comes from a loaded laptop or a VM on it, is 160–181 commits old, and passes the publication gate only because the gate grandfathers legacy files. Smallest fix: port `EV`'s tuned-Git setup into main's harness. Then run one proof-tier pass of the GOAL table (start-edit, switch, open1/4, search, combine, land) on kernel and vue on a quiet 8-vCPU Linux box and on the M6, with jj, Worktrunk, clove and sparse included. Retire or flag the legacy files.
2. **The directory-opening headline is contradicted.** README "kernel open 4.8×/4.9× faster" and GOAL "Linux beats or matches on opening" are wrong against the project's own sparse and clove data (8–20× slower), and "open" is timed before the directory is Git-ready. Smallest fix: kernel open1/open4 timed to the first clean `git status`, at `59db197`, on both platforms, for default and snapshot Slots against sparse and clove. Change the README cell now.
3. **Search wins are measured to command return.** The cold index costs about 50 s of CPU and 2.6 GB. On a quiet machine the first kernel query and small-repo regex lose, and the warm-index ratio is 5.4×, not 47×. Smallest fix: a proof-tier search run with the PR 4 resource fields and prewarm on and off, on both hosts. Publish CPU and memory next to the ratio.
4. **The macro wins come from load averages of 32–50.** They shrink (e2e 2.5× → 1.35×) or vanish (lockfile → tie) on a quiet machine, and the README states the loaded numbers. Smallest fix: re-run the 8-agent e2e (3 runs) and the lockfile scenario (5 runs) at main on the quiet Linux box and the M6.
5. **The evidence is not reproducible from main, and the tool that renders it misreports.** The tuned-Git harness, the cloud results and the sequence, build-cache and concurrent harnesses live on unmerged branches or in git-ignored `research/`. `render_bench.py` still counts `vepo new` as opening a directory (committed `Bq/summary.md`: 74–213×). Fixture commits and revisions are not what the docs say. Smallest fix, with no measurement: merge the result branches and harnesses, exclude no-directory and warm variants from "open" and "first query" rows by default, record the binary revision, pin fixtures, and regenerate the summaries.
