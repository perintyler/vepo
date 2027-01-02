# Benchmarks

Head-to-head measurements of everyday editing and Git workflows, following the proof rules in [GOAL.md](../GOAL.md). Every tool runs the same scenario on the same pinned fixture and machine, and a single plain Git checkout is always a baseline. Outputs are checked before a timing counts, and losses are reported next to wins.

## Current verdicts

No result below meets the proof rules in [GOAL.md](../GOAL.md): every Git baseline is untuned (the harness sets no fsmonitor, untracked cache, commit-graph or sparse index), every macOS run was made on a busy laptop (Apple M4, 10 cores; 1-minute load average 4–42 at the start of each run, `meta.machine.loadavg_start`), and no result file records the vepo revision it measured. `render_bench.py` therefore renders all of them as exploratory. Each verdict uses the idle Linux VM measurement where one exists; every macOS figure is labelled with its machine and start load. macOS rows will be re-measured on an otherwise idle machine. Every row predates the 15 December changes on `main` (interface v1, lease startup, Slot index sync), so each needs a rerun at a recorded revision before it can be published as proof.

| Operation | Verdict | vepo vs best alternative | Source |
|---|---|---|---|
| Start a line of work and record one edit, Linux kernel | **Win** | 8.1 vs 127.5 ms (`git switch -c` + `commit -am`, untuned); macOS 24 vs 273 ms (busy laptop, start load 32) | [CL], [macOS, busy laptop](benchmarks/2026-12-14-quiet/summary.md) |
| Start and edit, small repositories | Tie or loss | vuejs/core 7.9 vs 9.2 ms; requests 8.7 vs 8.1 ms | [CL] |
| Repeat search (warm index), Linux kernel | **Win** | 84 vs 449 ms (ripgrep), 5.4×. The 47× on macOS came from the busy laptop (12 December, start load 11). A cold index build uses about 50 s of CPU and 2.6 GB after `vepo grep` returns | [CL]; research note at `da5f17b` |
| First search query (cold index) | **Loss** | Kernel 632 vs 449 ms (literal), 623 vs 440 ms (regex); vuejs/core 14.4 vs 6.4 ms (literal), 12.5 vs 8.8 ms (regex) | [CL] |
| Combine two lines of work into a named result | **Win** | 1.2–1.8× against `git merge-tree` + `commit-tree` + `branch` | [CL] |
| Combine into a bare tree | **Loss** | `git merge-tree` alone is 1.2–1.8× faster | [CL] |
| Eight agents in parallel, vuejs/core, search to land | **Win, 1.35×** | 10.5 vs 14.2 s (ext4), 10.4 vs 14.4 s (btrfs). The 2.5× and 7.3× below were measured on the busy laptop (start load 42) and are not reproduced | [CL] |
| Untracked file left in a directory before a switch | **Win** | Visible in the next line of work in 0 of 5 runs (reopened Slot) against 5 of 5 (any reused Git directory, until `git clean`) | [SEQ] |
| Open runnable directories, vuejs/core | Win, narrow against clove | open 4: 222 vs 296 ms (clove, btrfs); 387 ms vs 2.49 s (Worktrunk, ext4). open 16 on ext4: 1.45 vs 1.17 s against clove, a loss (2 valid clove samples) | [CL] |
| Open directories, Linux kernel, cold Slot | **Loss, 6–20×** | open 1: 3.95 vs 0.38 s (sparse worktree, ext4); 2.78 vs 0.34 s (sparse) and 0.72 s (clove) on btrfs. open 4: 15.7 vs 0.80 s (ext4); 10.8 vs 0.91 s (sparse) and 2.12 s (clove) on btrfs. macOS (busy laptop, start load 32): 4.02 vs 0.63 s and 14.2 vs 1.57 s | [CL], [macOS, busy laptop](benchmarks/2026-12-14-quiet/summary.md) |
| Open directories, Linux kernel, warm Slot pool | Tie for 1, loss for 4 on Linux; tie on macOS | 312 vs 378 ms; 1.42 vs 0.80 s; macOS 1.48 vs 1.57 s (busy laptop, start load 32) | [CL], [macOS, busy laptop](benchmarks/2026-12-14-quiet/summary.md) |
| Switch and test; edit and test (test time dominates) | Tie | vuejs/core 3.84 vs 3.86 s; edit and test 1.84 vs 1.87 s. Through `vepo run` / `vepo edit` + `run` on ext4 it loses: 1,206 vs 453 ms and 550 vs 226 ms on requests | [CL] |
| Switch between lines with different lockfiles | Tie | 3.98 vs 4.08 s | [CL] |
| Rust builds in Slots, 1–8 concurrent | Tie | Within about 2% of a plain checkout at every concurrency | research note at `da5f17b` |
| `git status` inside a Slot | Tie | 120 vs 119 ms (kernel, Linux, after the lease fix) | research note |
| Record and land against tuned Git (fsmonitor, untracked cache) | Tie on the kernel, loss on Chromium | Record 10 edited files: 152.9 vs 142.6 ms; Chromium 1.14 vs 0.62 s in the harness (in one ad-hoc run on an equally tuned repository vepo took 410 against 623 ms) | [EV] |
| Millisecond operations on small repositories | Loss or tie | requests: land 8.9 vs 8.2 ms; start and edit 8.7 vs 8.1 ms | [CL] |

[CL]: benchmarks/2026-12-14-cloud-linux
[SEQ]: https://github.com/perintyler/vepo/tree/bench/retained-worktree-sequence/docs/benchmarks/2026-12-15-sequence
[EV]: benchmarks/2026-12-14-everyday-linux

Sources: **CL** is a 2-vCPU Firecracker VM, ext4 with a loop-mounted btrfs repeat, vepo `d911353` (idle for the kernel and end-to-end runs, start load 0.05–0.06; the requests/vue run started at load 1.5 on 2 cores and the btrfs repeat at 2–3), Git 2.43.0 untuned, in [`docs/benchmarks/2026-12-14-cloud-linux`](benchmarks/2026-12-14-cloud-linux) (exploratory: it predates tiers and records no vepo binary). **SEQ** is the sequence benchmark at vepo `7a63a7d` on the unmerged branch `bench/retained-worktree-sequence`. **EV** is the everyday-commands run against Git with Watchman fsmonitor, vepo `60c6bad`/`202aef3`, in [`docs/benchmarks/2026-12-14-everyday-linux`](benchmarks/2026-12-14-everyday-linux) (exploratory: it predates tiers and records no vepo binary). "Research note" means a measurement in the project's research notes that is not in this repository.

The kernel comparison is not exactly like for like: a cold Slot holds the whole tree and the sparse worktree only `lib/`. clove holds the whole tree as well and also wins.

## The 12 December matrix

Measured 2026-12-12, vepo built from the working tree after `1251492`. These results are exploratory: they record no tier and no vepo revision, the Mac was loaded and Git was untuned. The kernel "open" rows compare against a full `git worktree` only; see [Current verdicts](#current-verdicts) for the sparse-worktree and clove results.

| Platform | Machine | Filesystem | Tools |
|---|---|---|---|
| macOS 15.8.3 | Apple M4 (10 cores) | APFS | Git 2.53.0, jj 0.48.0, Worktrunk 0.84.0, ripgrep 15.2.0, Mergiraf 0.20.0 |
| Linux 7.2 (Ubuntu 24.04 VM on the same M4, OrbStack, 6 vCPUs, 6 GB) | arm64 | btrfs | Git 2.43.0, jj, Worktrunk, Mergiraf (latest from crates.io), ripgrep 14.1.0 |

The Mac was a busy laptop shared with other work (1-minute load average 4–11 at the start of each run, 4–13 across the 1/5/15-minute figures), so differences under about 10% are noise. Raw data and per-tool tables are in [`benchmarks/2026-12-12/`](benchmarks/2026-12-12/): [macOS](benchmarks/2026-12-12/macos/results.md) and [Linux](benchmarks/2026-12-12/linux/results.md).

**Known gaps in this run:**
- The open-N results verified only that each directory contained the source files. The suite now also runs a dependency smoke check (untimed) in every opened directory: importing the test dependencies for requests, `vitest --version` for vue. It passes for all tools on both repos, but the timings above predate it.
- The Linux-kernel cases have only 3 timed iterations, and the first regex search there varies by several times with page cache.
- The kernel fixture was a depth-1 clone of the default branch, which happened to be `c7e6e95`. The suite now fetches that commit explicitly.
- The commit in these result files (`meta.fixtures.*.head`) is the fixture's HEAD, which includes the harness's own fixture commit on top of the upstream commit (case-colliding paths dropped, or the lockfile rewritten by pnpm). In a fixture cache, `3a88522` (vue, 14 December) is such a commit on `c38f697` and `bf5628f` (kernel) one on `c7e6e95`, so those files measured the documented upstream commits. `59bf32f` and `58123ed` (12 December, macOS) came from an earlier cache and can no longer be checked. The harness now records the upstream commit separately (`commit`); the fixture commit on top can still differ between machines with the pnpm or Git version.

## Sixteen agents on Linux

[Interactive dashboard](benchmarks/2026-12-14-scaling/index.html) · [Raw comparison](benchmarks/2026-12-14-scaling/linux-16.json)

The 16-agent run adds eight executable regression tests to the original eight source annotations in Vue core. Two workers add tests to different suites in the same spec. Integration checks every inserted block in the checkout and in the landed Git tree, runs the shared package suite and checks tracked files for changes.

| Workflow | Passed | Total median | Observed range | Median peak RSS |
|---|---:|---:|---:|---:|
| Git worktree | 3/3 | 54.50 s | 31.24–69.85 s | 3,530 MB |
| Worktrunk | 3/3 | 61.59 s | 30.11–71.66 s | 995 MB |
| Vepo | 3/3 | 16.71 s | 14.91–18.14 s | 3,081 MB |

Measured from Vepo `ab0f3c0` in a 6-vCPU, 6 GB Ubuntu OrbStack VM, 2026-12-14. Three interleaved rounds start in fresh working directories with provisioned package caches. The shared Mac host was busy, so these results describe this fixture and environment only. Physical free-space deltas include unrelated writes and even a negative sample. The dashboard excludes them from comparisons. Separate single-run probes at 1, 2, 4, 8 and 16 workers use growing workloads. They do not measure fixed-work scaling or a fully cold machine.

```sh
python3 scripts/agent_e2e_bench.py --vepo target/release/vepo --agents 16 --runs 3 --out results-16
python3 scripts/render_scaling.py
```

The renderer uses the archived JSON in `docs/benchmarks/2026-12-14-scaling`. Open its generated index locally. Set `--agents` to a smaller count and `--flows vepo --runs 1` for a probe.

## What these benchmarks cover

They measure one part of development: the local loop of starting, opening, switching, editing, testing, searching, combining and landing parallel lines of work, plus how often merges come out right. They do not yet support a claim about all Git-based development. Not measured yet:

| Area | Examples | Status |
|---|---|---|
| Everyday inspection and commit commands | `status`, `diff`, `log`, `blame`, `add -p`, `stash`, `commit --amend` | Not measured |
| History work | rebasing onto a moving `main`, interactive rebase, cherry-pick, bisect, long-lived branches | Not measured |
| Resolving conflicts as a workflow | time from a conflict to a resolved, tested result | Only merge accuracy is measured |
| Network and collaboration | clone, fetch, push, pull requests, review, CI, stacked branches | Not measured; vepo leaves these to Git |
| Compiled languages and build caches | Rust or Go builds, incremental compiles in a Slot, path-dependent caches | Not measured; test fixtures are Python and TypeScript |
| Realistic edits | multi-file refactors, renames, codemods, generated files, recorded agent sessions | Edits are single small insertions |
| Repository types and scale | monorepos larger than the kernel, LFS, submodules | One large repository |
| Editors and tools | IDE indexing, language servers, file watchers, containers on a Slot | Not measured |
| Long-term use | store growth, `gc`, daemons running for days, crash and reboot recovery | Every run starts fresh |
| Platforms | bare-metal Linux, Windows, other hardware | One Apple M4; Linux in a VM |

Planned next scenarios and their best-in-class baselines are tracked in [GOAL.md](../GOAL.md#coverage).

## Fixtures

| Repo | Tracked files | Dependencies | Test command |
|---|---:|---|---|
| [psf/requests](https://github.com/psf/requests) `76dfda3` | 130 | `.venv` (pytest, urllib3, …) | `pytest tests/test_hooks.py` |
| [vuejs/core](https://github.com/vuejs/core) `c38f697` | 705 | pnpm workspace, 15,550 files in `node_modules` | `vitest run packages/shared/__tests__/general.spec.ts` |
| [torvalds/linux](https://github.com/torvalds/linux) `c7e6e95` | 97,376 | none | none (no test scenarios) |

The Linux fixture drops 13 paths that collide on case-insensitive APFS, in one fixture commit, so every tool sees a clean checkout. vue's fixture commits the lockfile rewrite made by the installed pnpm for the same reason. Repository Git hooks are disabled for every tool.

## End to end: eight agents in one repository

[`scripts/agent_e2e_bench.py`](../scripts/agent_e2e_bench.py) runs eight simulated agents at once on independent tasks in vuejs/core. Each agent opens a workspace, searches for its target function, edits it and runs that function's spec. Then all eight changes are combined, the full `packages/shared` suite runs on the combined tree, and the result lands on `main`. Two pairs of agents edit different functions in the same file. A run counts only if all eight edits are committed on `main`, the final suite passes and the checkout is clean.

| Workflow | Total | Agents (parallel) | Combine, test, land | Peak memory | Disk growth | Correct runs |
|---|---:|---:|---:|---:|---:|---:|
| **vepo** (`vepo edit` without a checkout, tests in a Slot, `vepo queue --land --strict`) | **10.4 s** | **6.5 s** | **3.4 s** | 1,221 MB | **28 MB** | 3/3 |
| `git worktree` + `pnpm install --offline`, merges, full suite | 26.4 s | 22.4 s | 4.4 s | 966 MB | 243 MB | 3/3 |
| Worktrunk (`wt switch --create` + `copy-ignored`), merges, full suite | 75.4 s | 66.9 s | 8.9 s | 516 MB | 1,206 MB | 3/3 |

> **Note (added 2026-12-31).** These runs used `vepo queue --land --strict`, which is now unavailable (exit 6, `VERIFIED_LAND_UNAVAILABLE`). The script's vepo workflow now runs `vepo queue --strict` as the check, then `vepo compose` and `vepo land` ([`scripts/queue_land.py`](../scripts/queue_land.py)): three commands in the "Combine, test, land" step where there was one. The tables in this section have not been re-measured with that sequence, so a new run is not directly comparable with them.

Medians of three interleaved runs on macOS (Apple M4), 2026-12-14. The machine was the busy laptop, heavily loaded by other work (start load 42; load average 42–50), and disk growth is measured physically on a shared volume, so it is noisy: individual `git worktree` runs ranged from 77 MB to 1.1 GB. Raw runs: [`benchmarks/2026-12-14-e2e/macos.json`](benchmarks/2026-12-14-e2e/macos.json).

Under that load vepo finished 2.5× faster than `git worktree` and 7.3× faster than Worktrunk, and grew disk use the least. On an idle 2-vCPU VM the same benchmark gives vepo 10.5 s against 14.2 s for both, 1.35× ([CL]). On the busy laptop its peak memory was the highest (on the VM it was lower: 1,533 MB against 2,386 MB for `git worktree`). That peak is the eight test runs (vitest and its workers), not vepo: each lease daemon uses 6–10 MB on this repository. vepo's agents reach the test step sooner, so their test runs overlap more. Worktrunk's slower setup staggers them, which is why its peak is lower.

**Linux** (Ubuntu VM on the same M4, btrfs, 6 vCPUs, load average 13–22 at the start of the runs; [raw runs](benchmarks/2026-12-14-e2e/linux.json)):

| Workflow | Total | Agents (parallel) | Combine, test, land | Peak memory | Disk growth | Correct runs |
|---|---:|---:|---:|---:|---:|---:|
| **vepo** | **32.2 s** | **19.8 s** | 12.0 s | 1,587 MB | **0 MB** | 3/3 |
| Worktrunk | 37.2 s | 29.8 s | 5.5 s | 744 MB | 229 MB | 3/3 |
| `git worktree` | 55.8 s | 41.8 s | 6.5 s | 2,779 MB | 133 MB | 3/3 |

The runs varied a lot as the VM got busier: totals ranged from 10.1 to 34.9 s for vepo, 16.2 to 196 s for Worktrunk and 23.2 to 68.9 s for `git worktree`. vepo was fastest in each of the three runs. Its combine-test-land step was slower than the Git workflows' in the two later runs (12 s against 5.5–7.4 s). A follow-up check found no systematic overhead: over four alternating runs in the same VM, `vepo queue` (compose, project, run the suite) took 5.2–9.0 s, while the same suite run directly in the checkout took 6.1–15.5 s. The suite's own runtime varies by more than 2× there, which dominates that step.

## Disk use and sparse checkout

Re-run on 2026-12-14 on macOS with 7 iterations for vue and 5 for the Linux kernel. Physical disk growth is recorded around every case, so copy-on-write sharing counts once. The kernel now also has a sparse-worktree baseline: a cone-mode sparse checkout with only `lib/`, the edited directory. This was the same busy laptop, not an idle machine: 1-minute load average 12 at the start of the vue run and 32 at the start of the kernel run (11–41 across the 1/5/15-minute figures). The directory name is historical. Raw data and per-tool tables: [`benchmarks/2026-12-14-quiet/`](benchmarks/2026-12-14-quiet/results.md).

**Opening runnable directories with dependencies, vuejs/core** (time, then disk growth):

| | `git worktree` + `pnpm install --offline` | Worktrunk | vepo Slot, cold pool | vepo Slot, warm pool |
|---|---:|---:|---:|---:|
| 1 directory | 1.89 s, +20 MB | 3.29 s, +17 MB | **0.24 s, +0.2 MB** | 0.13 s, 0 MB |
| 4 directories | 7.26 s, +70 MB | 13.0 s, +73 MB | **0.83 s, +2.6 MB** | 0.44 s, 0 MB |
| 16 directories | 29.4 s, +314 MB | 65.9 s, +304 MB | **3.57 s, +9.1 MB** | 1.97 s, 0 MB |

**Linux kernel (97k files):**

| Operation | Git, one checkout | Full `git worktree` | Sparse worktree (`lib/`) | jj / Worktrunk | vepo |
|---|---:|---:|---:|---:|---:|
| Start a line of work and record one edit | 273 ms | 15.6 s, +1.97 GB | 693 ms, +24 MB | jj 1.04 s | **24 ms**, +0.1 MB |
| Open 1 directory | — | 17.0 s, +1.98 GB | **0.63 s**, +24 MB | Worktrunk 19.0 s | 4.02 s cold (+37 MB), 0.35 s warm |
| Open 4 directories | — | 81.0 s, +7.8 GB | 1.57 s, +98 MB | Worktrunk 90.7 s | 14.2 s cold (+146 MB), **1.48 s** warm |
| Search, first query (literal / regex) | `git grep` 3.15 / 5.78 s | — | — | ripgrep 2.50 / 2.50 s | **1.38 / 1.25 s** |
| Search, repeat query (literal / regex) | `git grep` 3.15 / 5.78 s | — | — | ripgrep 2.50 / 2.50 s | **55 / 95 ms** |

**A loss:** a sparse worktree opens faster than a cold vepo Slot on the kernel (0.63 s against 4.02 s for one, 1.57 s against 14.2 s for four). The two aren't equivalent: the Slot contains the whole tree, and the sparse checkout only `lib/`, but clove, which holds the whole tree, also beats a cold Slot on Linux ([Current verdicts](#current-verdicts)). On the busy laptop (macOS, start load 32) a warm Slot ties the sparse worktree (1.48 s against 1.57 s for four); on an idle Linux VM four warm Slots lose (1.42 s against 0.80 s). Editing without any directory (`vepo new` + `vepo edit`, 24 ms) is not opening a directory; compare it with the sparse worktree's start-and-edit (693 ms).

## Switching between lines with different lockfiles

Line B removes one dev dependency (`markdown-table`) from vuejs/core, so its `package.json` and `pnpm-lock.yaml` differ from `main`. Each tool switches to B and runs the tests, then switches back to `main` and runs them again. A run counts only if `markdown-table` resolves on `main` and does not on B, meaning the installed packages match each lockfile.

| Workflow | macOS (busy laptop, start load 32) | Linux |
|---|---:|---:|
| **`vepo run`** (private install for B, cached after the first run) | **5.5 s** | **9.4 s** |
| vepo Slots, already open | 6.0 s | 11.9 s |
| `git worktree`, already open (B's install done before timing) | 7.2 s | 15.4 s |
| Single checkout: `git switch` + `pnpm install --offline` | 9.7 s | 13.8 s |

Medians of 5 runs ([macOS](benchmarks/2026-12-14-lockfile/macos.json), [Linux](benchmarks/2026-12-14-lockfile/linux.json)); both machines were loaded (busy laptop at start load 32, load average up to 42, on macOS; 13 in the VM), so spreads are wide. On the VM (requests/vue run, start load 1.5 on 2 cores) the scenario is a tie: 3.98 s for an open vepo Slot against 4.08 s for an open `git worktree` ([CL]). On Linux, one `git worktree` iteration failed a vue test on its 5-second timeout under load.

This scenario exposed a real bug, now fixed. A Slot for a Delta that changed its lockfile got the host's installed packages instead of its own. On Linux, `vepo run` did the same through the overlay backend. vepo now installs (and caches) dependencies for such Deltas, and on Linux routes those runs through the Slot projector. The exception is when `--readonly`, `--net-isolate` or `--sudo` needs the overlay: vepo then keeps the overlay and warns. `diverged_lockfile_gets_its_own_dependencies_in_slots_and_runs` covers this.

## Summary of the 12 December matrix

The 12 December matrix, vepo against the fastest non-vepo tool that run measured. vepo's figure uses a cold Slot pool and a cold search index, except in the repeat-query row. Exploratory, like the rest of that run: where a later run disagrees, [Current verdicts](#current-verdicts) has it.

| Operation | Repo | macOS (busy laptop, start load 4–11) | Linux |
|---|---|---|---|
| Start a line of work and record one edit | requests | **1.5× faster** (19.6 vs 30.3 ms) | **1.3× faster** (3.0 vs 3.9 ms) |
| | vue | **1.7× faster** (18.2 vs 31.8 ms) | **1.3× faster** (2.6 vs 3.5 ms) |
| | linux | **8.8× faster** (61 vs 531 ms) | **2.3× faster** (37 vs 84 ms) |
| Open 4 runnable directories | requests | **1.2× faster** (179 vs 213 ms) | **1.5× faster** (30 vs 47 ms) |
| | vue | **7.5× faster** (0.94 vs 7.04 s) | **11.3× faster** (0.17 vs 1.90 s) |
| | linux | Full worktree only: 16.7 vs 79.8 s. Sparse worktree: **9.0× slower** (14.2 vs 1.57 s; 14 December run, start load 32) | Full worktree only: 11.8 vs 58.1 s. Sparse worktree, idle VM: **19.7× slower** (15.7 vs 0.80 s) |
| Open 16 runnable directories | requests | **1.1× faster** (0.78 vs 0.87 s) | **1.2× faster** (163 vs 197 ms) |
| | vue | **7.1× faster** (3.78 vs 27.0 s) | **13.4× faster** (0.62 vs 8.36 s) |
| Search, first query (literal) | requests | tie (13.9 vs 14.0 ms) | 1.7× slower (2.2 vs 1.3 ms) |
| | vue | **1.1× faster** (14.3 vs 15.2 ms) | 1.9× slower (3.7 vs 1.9 ms) |
| | linux | **1.7× faster** (1.47 vs 2.55 s) | **1.8× faster** (0.32 vs 0.58 s); 1.4× slower on an idle VM (632 vs 449 ms) |
| Search, first query (regex) | requests | **1.3× faster** (15.3 vs 19.5 ms) | **2.4× faster** (2.5 vs 6.0 ms) |
| | vue | **1.7× faster** (14.9 vs 25.2 ms) | **2.0× faster** (3.9 vs 7.6 ms) |
| | linux | **1.8× faster** (1.47 vs 2.62 s) | 1.4× slower (1.08 vs 0.75 s) |
| Search, repeat query (literal, warm index) | requests | 1.2× slower (16.6 vs 14.0 ms) | 1.6× slower (2.05 vs 1.3 ms) |
| | vue | **1.6× faster** (9.3 vs 15.2 ms) | **1.1× faster** (1.7 vs 1.9 ms) |
| | linux | **47× faster** (54 ms vs 2.55 s) | **12.6× faster** (46 vs 576 ms) |
| Combine two lines of work into a named result | requests | **2.5× faster** (11.6 vs 28.4 ms) | **1.4× faster** (1.6 vs 2.4 ms) |
| | vue | **3.1× faster** (9.2 vs 28.6 ms) | **1.3× faster** (1.9 vs 2.5 ms) |
| | linux | **2.9× faster** (11.1 vs 32.6 ms) | 1.1× slower (3.1 vs 2.8 ms) |
| Combine into a bare tree (`git merge-tree` alone) | requests | 1.2× slower (11.6 vs 9.3 ms) | 1.2× slower (1.6 vs 1.4 ms) |
| | vue | **1.1× faster** (9.2 vs 10.3 ms) | 1.6× slower (1.9 vs 1.2 ms) |
| | linux | 1.2× slower (11.1 vs 9.5 ms) | 1.6× slower (3.1 vs 2.0 ms) |
| Land one line of work on the current branch | requests | **1.2× faster** (36.7 vs 43.5 ms) | 1.2× slower (3.5 vs 2.8 ms) |
| | vue | **1.1× faster** (36.9 vs 42.2 ms) | **1.4× faster** (6.0 vs 8.2 ms) |
| | linux | **1.7× faster** (279 vs 464 ms) | **1.9× faster** (74 vs 140 ms) |
| Switch to line A and test, then line B and test | requests, vue | tie | tie |
| Edit, then run the tests | requests, vue | tie or **1.1× faster** | tie |

## Where vepo does not win

- **Bare `git merge-tree`.** It writes a tree object that nothing references and is 1.1–1.6× faster than `vepo compose` in most cases. Turning that tree into a reusable line of work takes `commit-tree` and `branch` too: the "named result" rows, which vepo wins in every case except the Linux kernel on Linux (3.1 vs 2.8 ms). Kernel C files have no Tree-sitter lifting here, so vepo composes them as line hunks.
- **Cold directories on a large repository.** On the Linux kernel a cold Slot opens 8–20× slower than a sparse worktree and 3.9–7.6× slower than clove (whole tree) on Linux, 6–9× slower than a sparse worktree on macOS (busy laptop, start load 32). A Slot was also not ready for Git when it opened: before #23 the first `git status` in a cold kernel Slot took about 12 s on macOS (busy laptop) (fixed in code, not re-measured).
- **First search query.** On the VM a cold-index `vepo grep` loses to ripgrep on the kernel (632 vs 449 ms, idle) and on vuejs/core (12.5 vs 8.8 ms, regex; start load 1.5 on 2 cores), and the kernel index build keeps running for about 8 s after the command returns.
- **Recording against tuned Git at Chromium scale**: 1.14 s against 0.62 s in the harness ([EV]).
- **Small, millisecond-scale operations on Linux.** There a Git command completes in 1–3 ms, and vepo's process startup alone is about 0.9 ms against Git's 0.4 ms. These are still slower:
  - literal search on the two small repos: first query 2.2 vs 1.3 ms and 3.7 vs 1.9 ms, repeat query on requests 2.05 vs 1.3 ms;
  - landing on requests: 3.5 vs 2.8 ms.
- **Repeat search on a 130-file repo on macOS** (busy laptop, start load 4): 16.6 ms against `git grep`'s 14.0 ms. Below 200 files vepo scans without an index, so a repeat query costs the same as the first.
- **First regex search on the Linux kernel on Linux.** 1.08 s against ripgrep's 0.75 s. Repeat queries use the index and take 80 ms.
- **`vepo run` for one-off commands** adds Slot setup per invocation over running in a directory that is already open, about 55 ms on macOS (busy laptop, 12 December, start load 4–11) and 320–370 ms on ext4 ([CL]): it projects a fresh view and reverts what the command wrote. For edit-and-test loops, open a Slot with `vepo slot create` and run commands in it. Those are the "already open" rows, which tie a plain checkout.
- **Cold Slot creation on the Linux kernel** takes 2–4 s for one directory. That beats a full `git worktree` (6.9–19 s) but loses to a sparse worktree and clove (above); reusing a warm Slot takes 0.15–0.37 s.

## Merge quality

Speed only counts if the merged result is right. [`scripts/merge_replay_bench.py`](../scripts/merge_replay_bench.py) replays real two-parent merges from five projects and compares each tool's clean output with the merge commit that was actually made ([raw data](benchmarks/2026-12-12/merge-quality.json)):

| Corpus | Cases | Git exact | Mergiraf exact | vepo exact |
|---|---:|---:|---:|---:|
| psf/requests (Python) | 55 | 54 | 55 | 55 |
| mermaid-js/mermaid (TypeScript) | 49 | 42 | 45 | 44 |
| serde-rs/serde (Rust) | 31 | 24 | 24 | 24 |
| spf13/cobra (Go) | 16 | 16 | 16 | 16 |
| expressjs/express (JavaScript) | 35 | 18 | 19 | 19 |
| **Total** | **186** | **154** | **159** | **158** |

- **Regressions against Git: 0.** Where `git merge-file` merges a file cleanly, vepo's result is identical to Git's.
- **Divergent resolutions: 4.** In four files that Git leaves conflicted, vepo produces a clean result that differs from the human merge:
  - an extra blank line;
  - a different import-specifier order;
  - a declaration placed at the end of the file instead of the top;
  - one block the human chose to drop.

  Review composed results like any other merge.
- **Controlled same-file cases:** vepo 14/14, Mergiraf 13/14, Git 2/14. Both true conflicts are reported as conflicts.

## Measuring parallel candidates

Use `scripts/agent_workload_bench.py` to compare simulated editing, testing and integration workflows in disposable repositories. Choose how Vepo prepares and tests the candidates.

- **Default.** Each worker edits a candidate with `vepo run` and runs its solo test. Only passing candidates go to the queue. Add `--batch-fork` to create the initial candidate names together while keeping the same worker tests.
- **Duplicate checks.** Add `--recheck-failures` to submit even the known failures after the workers finish. This diagnostic measures the cost of rediscovering those failures in the queue.
- **Direct variants.** Use `--direct-variants` to prepare edits from one pinned seed. The harness reads the original files for appends with `read-batch` and creates active candidate refs with one guarded `fork --variants`. It sends all candidates to the queue once. The queue handles failure isolation without a separate worker test pass. Before landing, the harness matches every queued input ID, including failures, and the selected IDs in acceptance order against the fork receipt. Use this mode on its own, without `--batch-fork` or `--recheck-failures`. The JSON field `direct_variants` records the choice.

Git workers always edit and test candidates individually and commit the passing changes. By default Git merges them in order and tests each result. The default pool uses linked worktrees. Shared clones have independent indexes and refs and share the integration repository’s object store. For disjoint edits, the tuned batch control applies the passing commits together with `git cherry-pick --no-commit`, tests once and creates one commit. Mixed edits exercise same-file composition and require sequential Git integration.

For the disjoint shared-clone batch comparison, add `--git-inprocess` to provision the pool concurrently and append to tracked files in the harness worker threads. Each worker still runs `sh test.sh` and commits passing changes with `git commit -a`. A forced checkout restores the pinned base before each task. This control avoids launching Python per edit and charges for pool setup once per run. JSON records `git_inprocess` and the backend `pooled-git-shared-clones-inprocess`.

```sh
python3 scripts/agent_workload_bench.py --vepo "$VEPO" --workload mixed --git-pool shared-clones --json
python3 scripts/agent_workload_bench.py --vepo "$VEPO" --workload disjoint --git-pool shared-clones --git-integration batch --json
python3 scripts/agent_workload_bench.py --vepo "$VEPO" --workload disjoint --git-pool shared-clones --git-integration batch --direct-variants --json
python3 scripts/agent_workload_bench.py --vepo "$VEPO" --workload disjoint --git-pool shared-clones --git-integration batch --direct-variants --git-inprocess --json
```

Repeat each command with `--git-first` to reverse the order and retain the load records. Hold the fixture, candidate count, dependency files and binaries fixed. The `--slots` value sets Git’s checkout pool size and caps Vepo’s edit workers when used. In every mode the harness also passes this bound to `vepo queue --jobs`. Equal worker limits still allow different test schedules and command counts. Measure actual Slot reuse separately from Vepo run events. Compare the first two disjoint commands to isolate the Vepo workflow change. Compare the last two to isolate the Git optimizations. The queue tries all candidates together first. Only a failed aggregate triggers parallel solo tests, capped by the available CPUs and candidate count as well as `--slots`. Use at least ten candidates to include both intentional failures.

**Scoring.** Timings include provisioning, integration, a final test and independent checks of the committed tree and checkout against the accepted edits, including tracked paths, contents and executable modes. Verification happens after publication in the fixture, so `publication_verified` stays false. The default 16 tasks include two designated failures (`cand-08` and `cand-09`, exit 23). A complete run integrates the other 14. Attempts count every task. Only accepted changes verified in the tree count toward `verified_per_min` and `verified_per_cpu_second`.

Check `both_complete`, compare `accepted_ids`, `solo_failed_ids` and `conflict_ids`, and review noise flags before comparing throughput. Report partial integrations separately. CPU totals include the harness and waited-for children, excluding detached services. The simulation excludes model time and token costs. The post-run `du` figure covers the whole fixture and may double count shared extents.

### Replaying edits on Vepo’s own source

Point `$REPO` at a local Git repository containing commit `7c7561cca55d6a483f6675031c96b66eb0ffb3d5` and `$VEPO` at the executable under test. Each command runs Vepo and both Git controls in disposable copies of that snapshot, then repeats in reverse order.

```sh
python3 -B scripts/vepo_workload_bench.py --vepo "$VEPO" --repo "$REPO" --slots 4
python3 -B scripts/vepo_workload_bench.py --vepo "$VEPO" --repo "$REPO" --slots 4 --all-pass
```

The default replay makes eight replacements in separate benchmark files. Two deliberately break the Python tests. `--all-pass` omits those two edits and keeps the same checks. Each workflow tests the combined change first. On failure, Git checks candidates serially in one writable checkout or concurrently in a pool of detached worktrees. Vepo checks them in private Slots and revalidates the sources.

Compare accepted and rejected candidates and final tree IDs before comparing times. Timing pairs report wall and CPU milliseconds. `total_ms` excludes fixture import and the initial copy, but includes pool setup when needed, editing, integration, the final test and the independent commit and checkout audit (`audit_ms`). This diagnostic uses scripted edits and trusted tests with different checkout isolation. It measures neither model work nor verified publication. The audit runs after landing in the fixture.

### Previewing retained alternatives

Compare individual `variant-group read` calls with one `variant-group read-batch` request against the same retained group. This example needs a local Vepo repository containing the specified Git commit and a binary that supports both commands.

```sh
python3 scripts/bench_variant_preview.py --vepo "$VEPO" --repo "$REPO" \
  --base 4f84ce67ab1005d1de1798811af6619269837bcd \
  --path crates/vepo-cli/src/mount.rs --needle precious.txt \
  --replacement 'precious{n}.txt' --count 4096 --sample 32 --rounds 3
```

Use a public file and a unique literal. Keep the binary, input commit and sample fixed across runs. Check that both arms verified the same choices and left just the seed ref. Compare wall time, child CPU and output bytes separately. This measures the cost of requesting previews. It excludes creating the group, selecting a winner and verifying a change for publication.

### Checking retained choices against active refs

Set `VEPO` to an absolute executable path and `REPO` to an ordinary or bare Vepo repository. Its Git `HEAD` must contain `scripts/render_scaling.py` and `scripts/scaling.html`. Keep the source commit, binary and filesystem fixed across runs.

```sh
python3 -IB scripts/bench_retained_compute.py --vepo "$VEPO" --source "$REPO" \
  --count 1024 --jobs 4
```

Use 2–1,024 choices and 1–8 jobs. In disposable repositories, the script checks the same edits as individual active refs and as one retained group with only the seed ref. Active refs include per-choice Delta records and history. The retained group leaves choices unpromoted. Both runs check every result and compute key, with one shared HTML check and one Python check per edit. This untimed diagnostic uses trusted native commands with selected inputs. Packed Git branches without reflogs provide a storage-only comparison.

The script samples `.vepo` at initialization, after creation and after checking, both before and after truncating the SQLite WAL at each checkpoint. Compare checkpointed growth from the initial sample. These snapshots sum regular-file allocations (`st_blocks × 512`). They exclude directory blocks and filesystem metadata, miss transient peaks and do not account for shared extents.

### Retained storage

Use two separate empty directories on independent idle filesystems with the same filesystem settings. Place the source repository, executable and result files outside the measured volumes. Use a full commit ID and a tracked regular text file.

```sh
python3 scripts/bench_candidate_storage.py --root "$GIT_VOLUME" --arm git --repo "$REPO" --base "$BASE" --path "$FILE" --count 32
python3 scripts/bench_candidate_storage.py --root "$VEPO_VOLUME" --arm vepo --repo "$REPO" --base "$BASE" --path "$FILE" --count 32 --vepo "$VEPO"
```

Run a third arm with Git and `--pack-git` on another fresh volume. This packs the base and refs before the baseline sample, then packs the new objects separately and packs refs again before the retained sample. Keep the default loose Git result alongside it. For a lower bound on Git's storage cost, add `--no-git-reflogs` to a separate packed run. This removes the candidate reflogs and their recovery history. The Git arms include a shared scratch index in initialization.

For a separate tuned Git comparison, use `--tuned-git`. This packs both samples without writing server metadata and disables reflogs. Report this arm separately because it omits recovery history. Keep the seed pack intact so the incremental pack accounts only for candidate objects.

For Vepo, `--checkpoint-vepo` records an extra sample after a SQLite checkpoint on the isolated fixture. Always report the live result too. The write-ahead log can grow and reset during a trial, so a small change in write volume can shift a checkpoint across the measurement boundary. `live_wal_bytes` reports the logical length of that log. Use the signed volume changes for physical comparisons. Checkpointed growth uses the same live initialization baseline and can be negative if the checkpoint releases space allocated at initialization.

For a comparison with both endpoints checkpointed, use `--checkpoint-seed` on a fresh Vepo volume. It also enables `--checkpoint-vepo`. Compare free bytes after the initial checkpoint with free bytes after the final checkpoint. Report this separately because the initial checkpoint changes subsequent WAL allocation. Retain the ordinary live trial as well.

Use identical edit options for all arms. These examples target `crates/vepo-cli/src/mount.rs` at `4f84ce67ab1005d1de1798811af6619269837bcd`.

| Options | What to check in Vepo’s `candidate_types` |
|---|---|
| `--edit hash-comment` (default) | The appended `# candidate` line breaks Rust syntax and exercises whole-file storage. |
| `--edit slash-comment` | A valid Rust comment exercises anchored text edits. |
| `--edit replace --needle precious.txt --replacement 'precious{n}.txt'` | Editing a string in a function exercises structural replacement. |

The replacement requires a unique match. The report includes both input strings verbatim, so use public text. Inspect the actual operation types for every fixture. Compressed operations require Python 3.14 with `compression.zstd` or a `zstd` executable.

The harness leaves the fixtures in place. It samples free space before initialization, after initialization and after saving all candidates. It inspects operations and exports Deltas for independent verification after sampling. Compare signed byte changes only for identical ordered tree IDs, counts, modes, bases, paths and edit settings. Alternate the arm order on fresh volumes and report the range across trials. Filesystem metadata and background activity affect the readings. Report both growth after initialization and total growth from the baseline. These measurements exclude execution pools, integration and garbage collection.

## Reproduce

```bash
cargo build --release -p vepo-cli
python3 scripts/git_workflow_bench.py --vepo target/release/vepo \
    --repos requests,vue,linux --tier proof --out bench-results
python3 scripts/render_bench.py bench-results/results.json --full bench-results/results.md
python3 scripts/merge_replay_bench.py --vepo target/release/vepo --controlled --multi-lang
```

`git_workflow_bench.py` has three tiers. Only `--tier proof` results can be published, and `render_bench.py` refuses the others. No table in this file comes from a proof run yet (see [Current verdicts](#current-verdicts)).

A proof row also needs the vepo revision: every `results.json` records `meta.binary` (SHA-256 of the binary and the revision and dirty flag from `vepo --version`), and `render_bench.py` refuses a file whose binary reports no revision or a dirty tree. A file that records no tier, as every file from before the tiers, is not proof either. With `--draft`, the summary marks every row `proof` or `exploratory` and gives the vepo revision it measured, and lists each source file's tier and fixture commits. The archived summaries under `docs/benchmarks/` are rendered that way:

```bash
cd docs/benchmarks/2026-12-14-quiet
python3 ../../../scripts/render_bench.py linux.json vue-open.json --draft --summary summary.md --full results.md
```

The summary picks, for each operation, only the vepo variants that perform it. `vepo new (no directory)` creates a Delta and opens no directory, so it is never an "open" result. Cold Slot pools are "open"; a warm pool is its own row ("Reopen N directories from a warm Slot pool"). A cold search index is the first query and a warm one the repeat query, each its own row.

Fixtures are pinned in `FIXTURES` and fetched at exactly that commit; a cached fixture prepared from another commit is prepared again. `--pin vue=<40-hex commit>` checks one fixture out at another commit for a run. Results record each fixture's `url`, upstream `commit`, whether it was `pinned`, and its `head` (the upstream commit plus the harness's fixture commits, which every tool starts from). `agent_e2e_bench.py` records the same fixture fields and the vepo binary.

| Tier | Measures | Iterations | Use it for |
|---|---|---|---|
| `--tier explore` (default) | vepo only | 1, no warm-up | checking whether a change moved a number |
| `--tier compare` | vepo, against competitor results stored by an earlier run on this machine | 3 after 1 warm-up | orientation only: differences under about 15% are not meaningful |
| `--tier proof` | every tool | 7 after 1 warm-up | published numbers |

A run without `--tier` is an explore run, the cheapest one, so a forgotten flag can't start an hour-long run on a shared machine. Ask for a proof run explicitly. Publication does not depend on the default: every `results.json` records its tier in `meta.tier`, `results.md` of any other tier opens with a "not for docs or the README" banner, and `render_bench.py` refuses anything that is not a quiet proof run unless given `--draft`. The first line a run prints names its tier and says when it was the default, and the last line repeats the tier.

`--tools` picks the tool families to measure in the explore and compare tiers: `git`, `git-tuned`, `worktree`, `sparse`, `worktrunk`, `clove`, `jj`, `ripgrep`, `git-grep`, `vepo`. `--iterations` and `--warmup` override a tier's defaults.

**Tuned Git.** The everyday-command scenarios (`--scenarios everyday`: `everyday-changed`, `everyday-history`, `everyday-record`, `everyday-slot`) measure Git with the settings `scalar register` applies to local commands (`TUNED_GIT_CONFIG`: `feature.manyFiles`, untracked cache, index v4, commit-graph with changed-path Bloom filters, multi-pack index, and so on), set by hand so no background maintenance is registered, plus a file-system monitor. On macOS (and Windows) that is Git's builtin `fsmonitor--daemon`, which is what `scalar register` turns on. Linux builds of Git have no builtin daemon, so on Linux the harness goes beyond `scalar register`: it installs Git's `fsmonitor-watchman` hook, patched to query a private Watchman server per working copy. Its rows are `git (tuned)` and, where the fixture has a sparse cone, `git (tuned, sparse: <dir>/)`; their family is `git-tuned`. Before every timed tuned command the harness checks, untimed, that the monitor is answering: the builtin daemon's `status` succeeds, or Watchman is watching the directory, and a traced `git status` (`GIT_TRACE_FSMONITOR`) shows Git got its answer from the monitor. If not, that iteration fails rather than running untuned. Where no monitor is available the rows are labelled `git (tuned, no fsmonitor)`. `render_bench.py` refuses proof for a file whose tuned rows ran without a monitor (`meta.tuned_git.fsmonitor` not `builtin` or `watchman`) or have no result. A proof run measures every family, so it always includes them; the everyday scenarios are not in the default scenario list and must be named:

```bash
python3 scripts/git_workflow_bench.py --vepo target/release/vepo \
    --repos vue,linux,chromium --scenarios everyday --tier proof --out bench-results
python3 scripts/render_bench.py bench-results/results.json --summary summary.md --full results.md --pivot tables.md
```

Results record the configuration and the monitor in `meta.tuned_git` (`fsmonitor`: `builtin`, `watchman` or `none`; with `none` the tuned rows have every setting but no monitor). On Linux this needs `watchman` and `perl`. In explore and compare runs, `--tools vepo,git,git-tuned` adds them. `--pivot` writes one scenario-by-tool table per fixture.

Stored competitor results live in `~/.cache/vepo-bench/baselines`. They are written only when a run is asked to with `--save-baselines`, which is off by default: a plain proof run measures no anchor and writes nothing outside its output directory. With the flag, a run that measured every tool stores its competitor rows, unless it was noisy or ran fewer iterations than the proof tier's 7 (so a compare run at its default 3 re-measures for itself and stores nothing); the reason is printed and recorded in `meta.baselines.not_saved`. Fill the store with `--tier proof --save-baselines`. An entry is used only if the tool versions, fixture commit, scenario, machine (CPU, core count, memory, filesystem) and the hash of the harness (`git_workflow_bench.py` and `proc_sampler.py`) all match. A competitor that had no result when the entry was stored is missing from a compare run that uses it; the run prints that and lists it in `meta.baselines.omitted`. Each compare run also times one anchor, a plain `git worktree add` of the fixture; if it is more than 10% off the value stored with the entry, the competitors are re-measured. Stored rows are marked as stored in `results.md` and `results.json`.

The compare tier is a comparison between two runs, and one machine can run several percent slower from one run to the next without the anchor moving 10%. So its terminal output, `results.md` and `results.json` (`meta.comparison`) all state that differences under about 15% are not meaningful, `render_bench.py --draft` does not call such a difference a win or a loss, and its results never feed a table in this file. Every tier checks each tool's result after every iteration.

Each row of `results.json` records, besides the median and quartiles:

| Field | Meaning |
|---|---|
| `max_ms`, `p95_ms`, `p95_is_max` | Worst and 95th-percentile wall time. Nearest rank, no interpolation: with fewer than 20 samples the 95th percentile is the maximum, and `p95_is_max` says so. |
| `cpu_ms` | User plus system CPU time of the tool's whole process tree per iteration: `cpu_waited_ms` (every process the harness waited for, from `wait4`) plus `cpu_detached_ms` (what the tool left running, sampled until it went quiet). |
| `quiet_ms` | Time from the last timed command returning until the processes the tool left running used under 5% of one core over 0.5 s, or were gone. 0 when nothing was left running. |
| `peak_rss_mb`, `idle_rss_mb` | Peak of the summed resident memory of that process tree during the case, and the resident memory of what was still running once quiet. |
| `quiet_timeouts` | Iterations in which the tree was still busy after 30 s (`VEPO_BENCH_QUIET_TIMEOUT`). Those iterations have no `quiet_ms` or `idle_rss_mb`. |
| `noise_floor_pct` | The scenario's noise floor, below. |
| `cache_state` | `warm` (an untimed round ran first and nothing is dropped), `no warm-up` (explore tier), or `cold tool cache` (the case deletes the tool's cache before every iteration). The operating system's page cache is never dropped. |

A field the run could not measure is absent, never zero. Processes left running are found by sampling the process table every 0.1 s ([`scripts/proc_sampler.py`](../scripts/proc_sampler.py)), so CPU time they use is known to about 10 ms and a process that starts and exits between two samples is missed. A left-running process must have started after the scenario's setup began. It counts for a vepo row if it runs the vepo binary under test and its command line names the work directory (vepo starts its daemons as `vepo -C <repository> ...`), and for any other row if it names the work directory or is a Git file monitor; child processes of either are followed. Slots are shared by the vepo rows of a scenario, so a lease daemon counts for each of them. The harness waits, untimed, for a tool's processes to go quiet before the next tool runs.

**Noise floor.** Every scenario runs one tool twice, as two rows in the same interleaved loop: the plain Git baseline where the run measures one, vepo itself in a vepo-only run. The second row is labelled `[noise control]`. The difference between the two medians, as a percentage of the smaller, is the scenario's noise floor (`noise_floor_pct` on every row, detail in `meta.noise_floor`). `results.md` and `render_bench.py` print it beside every comparison and call a smaller difference a tie. The floor is a single measurement and two twins can agree closely by chance, so the tie band is the larger of the measured floor and 5%: with a measured floor of 0.3%, a 2% difference is still a tie. Result files from before the noise control keep the fixed 5% band.

**Run conditions**, in `meta`: `tool_order` is the order the tools ran in for every round (the first round in the scenario's order, later rounds following a Williams design, so each tool runs in every position and after a different tool each time); `binary` is the SHA-256 of the vepo binary and the revision it reports in `vepo --version`; `filesystems` is the filesystem type of the work directory (which holds every tool's checkout and vepo's redirected caches), the fixture cache, the temporary directory and `~/.cache/vepo`, with `mixed` set when they differ.

**Known limits of these measurements.**

- Processes a tool leaves running are attributed per scenario, not per row: the vepo rows of a scenario share Slots, so one lease daemon is counted for each vepo row measured while it is alive.
- `quiet_ms` sees work that is running when the command returns. Work a tool schedules for later (a timer, a debounced rebuild) can start after the harness has judged the tool quiet and moved on; it is then missed, and it overlaps the next tool.
- Peak memory is sampled every 0.1 s. For a command shorter than that, `peak_rss_mb` is the largest single process the harness waited for, not the sum over the tree at one instant.
- The cost of the sampling itself has not been measured. It reads the process table (`ps` on macOS, `/proc` on Linux) every 0.1 s while a case runs, on the machine being measured, for every tool alike.
- A Git file monitor does not name its repository on its command line, so one started by anything else on the machine during a scenario is counted for the Git rows.
- Cache state covers the tools' own caches only; nothing drops the page cache or restarts a daemon between iterations.

`render_bench.py` checks every file it is given: if any one of them is a noisy run (for files from before the load record, a start load above half the cores), not proof tier, or lacks a clean vepo revision, it renders nothing without `--draft`, whatever the other files are. Result files write paths under the home directory with `~`.

Only one benchmark runs on a machine at a time. Every harness in `scripts/` takes a lock at `~/.cache/vepo-bench/lock` ([`scripts/bench_guard.py`](../scripts/bench_guard.py)) and waits if another holds it; set `VEPO_BENCH_LOCK=refuse` to exit with status 75 instead. `python3 scripts/bench_guard.py` shows who holds it. A harness also waits for benchmarks started from a checkout that predates the lock: Python processes running a `scripts/<harness>.py` of this repository (told by the script's path, so a `bench.py` elsewhere is ignored) that have not registered under `~/.cache/vepo-bench/participants/`. A harness registers before it first asks for the lock, so two that are waiting never hold each other up. The lock is per machine, so it does not cover a VM and its host together.

Each run records load average, swap in use and free disk at its start and end, in its results (`meta.load` in `results.json`) and in `~/.cache/vepo-bench/runs.jsonl`. A run is marked noisy if the 1-minute load average was above half the cores when it started, or above half the cores plus the harness's own parallelism when it ended. `render_bench.py` refuses noisy results, so they can't be published here or in the README.

This needs `git`, `jj`, `wt` (Worktrunk), `rg`, `pnpm` and Python 3. Fixtures are cloned into `~/.cache/vepo-bench`. The Linux kernel fixture needs about 2 GB per open directory for the `git worktree` baselines, and the kernel-sized cases need about 3 GB of free memory for vepo's search index build.

### Focused Slot experiments

For quick comparisons, use a fresh output directory and select just the workflows under investigation.

```sh
python3 scripts/git_workflow_bench.py --vepo target/release/vepo \
    --repos linux --scenarios open1,start-edit --tools vepo,clove,sparse,git \
    --slot-focus --out bench-slot-trial
```

This is an explore run (the default tier: one iteration, no warm-up); `--tools` brings in the other directory workflows.

`--slot-focus` skips full Git worktree, Worktrunk and jj setup and trials. It retains vepo, clove when installed, sparse worktrees where the fixture has a cone, and the single-checkout control for start-edit. Select from `open1`, `open4`, `open16` and `start-edit` explicitly. The kernel fixture still skips `open16`. Omit `--slot-focus` and `--tools` and pass `--tier proof` for the full comparison. Keep published comparisons within the same interleaved run.

Both modes write `progress.json` atomically after each measured round, including failures and verified sample counts. Warmups do not count. On interruption the last complete round is available for diagnosis. When a scenario finishes, the runner publishes `results.json` and removes the checkpoint. Start a fresh run for final results. With `VEPO_BENCH_LAZY_SLOT=1`, clove now records the same first-read and first-Git measurements as the other directory workflows.
