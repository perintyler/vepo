# Goal

Be the most performant way to edit code and use Git, whether the editor is a person, a script or an agent. Prove it head to head against Git, jj and Worktrunk, with a single plain checkout as the baseline.

## Premise

Editing code does not require a checkout. A working directory is needed only when something has to run: a compiler, test runner, server or stock CLI. Git ties every line of work to a working tree, so starting, switching, keeping open and combining lines of work all pay for a full checkout.

**Code changes** want to be tiny, immutable, composable, forkable **values**: kilobytes, O(1) to create, combine and rewind, independent of disk layout.

**Code execution** needs a **native-speed POSIX directory** with warm dependencies and isolated writes.

`vepo` separates **Change Representation (Deltas)** from **Execution Projection (Slots)**. Deltas are read, searched, edited, composed and landed without a checkout. A Slot is materialized only to execute. This avoids the trade-off between:

- **Physical copies** (`worktree`, `cp -c`): fast execution, but a full checkout per line of work and line-based merging.
- **Userspace overlays** (FUSE, loopback NFS): cheap snapshots, but no change algebra and I/O cliffs.
- **VCS graphs** (Pijul, `jj`): strong change algebra, but detached from warm execution.

## What "most performant" means

End-to-end wall time (and disk, where noted) on everyday operations. vepo must beat or match the best baseline on each:

| Operation | Baselines |
|---|---|
| Start a line of work and make one edit | `git switch -c` + edit, `git worktree add` + edit, `jj new` + edit |
| Switch between two lines of work and run the tests, including differing lockfiles | `git switch`, `cd` between worktrees, `jj edit` |
| Keep 1, 4 and 16 lines of work open (time and disk) | `git worktree`, Worktrunk, sparse checkout |
| Edit, then run the tests | Edit and run in a single checkout |
| Search, cold and warm | `rg`, `git grep` |
| Combine two lines of work | `git merge-tree`, jj, Mergiraf |
| Land | `git commit` + `git merge` |

The table is the part measured so far. The goal covers everyday Git development as a whole, so the operations under [Coverage](#coverage) have to be measured too before the claim holds in full.

## Rules for proof

- Every comparison includes a single plain Git checkout as a baseline.
- Same fixture, same machine, same command for every tool. Outputs must match before timings count.
- Compare against the best-tuned configuration of each baseline, not its defaults: for example, Git with the builtin fsmonitor, untracked cache, commit-graph and sparse index where they apply (`scalar register` sets these up).
- Real repositories at several sizes: small, medium, large, and a monorepo with real dependencies. macOS and Linux.
- Publish losses next to wins. A loss is either a bug to fix or a documented limit.
- README performance claims come only from this suite.

## Coverage

Researched on 2026-12-14 ([full report with sources](.research-archive/08-best-in-class-targets.md)). Each row names the best-in-class baseline to beat, the strongest published number found, and the scenario to add. Numbers are the publishers' own, on their hardware; they set the bar to measure against on our fixtures, not results to compare directly.

| Area | Best-in-class baseline | Published reference | Scenario to add | Status |
|---|---|---|---|---|
| Everyday commands: `status`, `diff`, `log -- path`, `blame`, `add`, `commit` | Git with fsmonitor, untracked cache, sparse index and changed-path Bloom filters (Scalar); Sapling with Watchman | Chromium (393K files): `git status` 17.6 s → 0.83 s with fsmonitor and untracked cache ([GitHub, 2022](https://github.blog/2022-06-29-improve-git-monorepo-performance-with-a-file-system-monitor/)); 2M-file repo, sparse index: 1.3 s → under 0.2 s ([GitHub, 2021](https://github.blog/2021-11-10-make-your-monorepo-feel-small-with-gits-sparse-index/)) | Each command cold, warm-clean and warm with 100 dirty files, on the kernel and a ~350K-file tree, against plain and tuned Git and jj | Partly: `status`, `diff` and recording edits measured against tuned Git on Linux (vuejs/core, kernel, Chromium), 2026-12-14, exploratory ([results](docs/benchmarks/2026-12-14-everyday-linux/summary.md)); no proof run, no jj |
| Rebasing onto a moving `main` | merge-ort; in-memory rebases (`git replay`, git-branchless, git-revise); jj's automatic rebase; Sapling `restack` | GitHub's move to merge-ort: P50 merge 71 → 7.7 ms ([GitHub, 2023](https://github.blog/2023-07-27-scaling-merge-ort-across-github)); fixup 11 commits deep: 16.9 s → 0.54 s with git-revise ([docs](https://git-revise.readthedocs.io/en/stable/performance.html), author calls it unscientific) | Restack K = 1/10/50 commits onto `main` moved by M, with and without one conflict; count working-tree files written | Not measured |
| Conflict resolution | Mergiraf (any language), Spork (Java), jj's first-class conflicts | Merge-Bench: 7,938 real conflicts in 11 languages; best LLMs under 60% ([Merge-Bench, 2026](https://homes.cs.washington.edu/~mernst/pubs/merge-bench-icpr2026.pdf)); test-based scoring ([ASE 2024](https://arxiv.org/abs/2410.09934)) | Replay a Merge-Bench subset (TypeScript, Python, Rust) and score clean-correct, clean-wrong and conflicted, judged by tests | Partly: 186 merges, judged by exact match |
| Stacked branches | Graphite, Sapling + ReviewStack, ghstack, spr, GitButler, git-town | No published performance numbers found | Amend commit 3 of a 10-commit stack; time until every descendant is ready to push, no network | Not measured |
| Huge repositories and fresh workspaces | EdenFS + Sapling; Scalar; partial clone with cone-mode sparse checkout | Linux kernel: shallow clone 4× faster than full, blobless 1.5× ([GitHub, 2020](https://github.blog/2020-12-22-git-clone-a-data-driven-study-on-cloning-behaviors/)) | Clone to first build on the kernel over a local `git daemon`: full, blobless + cone, treeless, vepo; time and bytes | Not measured |
| Build caches in parallel directories | Bazel/Buck2 remote cache, sccache, Turborepo/Nx caches, a shared `CARGO_TARGET_DIR`; Worktrunk's copy-on-write `copy-ignored` | No verified published numbers found | Time to a passing test in a new directory: cold, copy-on-write cache copy, shared target dir, sccache; on requests, vuejs/core and ripgrep | Partly: dependencies only, no compiled language |
| Editors and language servers | Shared IDE indexes (JetBrains) | One anecdote: first workspace symbol search in a fresh rust-analyzer worktree took 67 s against 0.1 s warm (unverified blog post) | Time until `workspace/symbol` answers in a new directory, and peak memory for 1, 4 and 8 directories, with rust-analyzer and tsserver | Not measured |
| Long-term use and platforms | — | — | Store growth and `gc` over weeks of history; crash and reboot recovery; bare-metal Linux | Not measured |

Next, in order of value: everyday commands against tuned Git, restacking onto a moving `main`, merge replay scored by tests, time to a passing test with each build-cache strategy, editor readiness, and clone to first build. Stacked-branch tools, jj and Sapling rebases, build caches and per-directory editor indexing have no published numbers, so measuring them would also be new public data.

## Status

**Where the goal stands (note added 2026-12-31).** It is not proven. No published number meets the rules above: every Git baseline in the main comparison is untuned, the macOS runs were made on a busy laptop, and no result file records the vepo revision it measured, so every result is exploratory. The verdict for each operation, taken from the quietest measurement available, is in [docs/BENCHMARKS.md](docs/BENCHMARKS.md#current-verdicts), and it supersedes the entries below wherever they disagree. The main corrections:

- Opening a directory on the Linux kernel with a cold Slot is a loss, 8–20× slower than a sparse worktree on Linux; clove, which holds the whole tree, also opens faster. The "opening runnable directories" wins below hold for vuejs/core, narrowly against clove.
- Eight agents end to end is 1.35× faster than `git worktree` and Worktrunk on an idle VM (10.5 against 14.2 s). The larger ratios below were measured on the busy laptop and are not reproduced.
- The first search query with a cold index loses to ripgrep on an idle VM (kernel: 632 against 449 ms).
- Switching, edit-and-test and the lockfile switch are ties (3.84 against 3.86 s; 3.98 against 4.08 s), not wins.

The entries that follow are the 12 and 14 December results as first reported, kept as the record of those runs.

Measured on 2026-12-12 on macOS (Apple M4, APFS) and Linux (Ubuntu VM on the same machine, btrfs), on requests, vuejs/core and the Linux kernel. Full results: [docs/BENCHMARKS.md](docs/BENCHMARKS.md).

- **macOS: beats or matches the best baseline on every operation in the table above, with two exceptions.** On the 130-file repo, a repeat literal search takes 16.6 ms against `git grep`'s 14.0 ms. The bare `git merge-tree` step (an unreferenced tree) is 1.2× faster than `vepo compose` on requests and the kernel; combining into a named result, the like-for-like operation, is 2.5–3.1× faster with vepo.
- **Linux: beats or matches on starting a line of work, opening runnable directories, switching, the edit-and-test loop, regex search on small repos, and repeat searches on vue and the kernel.** It still loses on:
  - literal search on small repos: first query 2.2 vs 1.3 ms and 3.7 vs 1.9 ms, repeat query on requests 2.05 vs 1.3 ms;
  - the first regex search on the kernel (1.08 vs 0.75 s);
  - bare `merge-tree` (1.2–1.6×);
  - the named combine on the kernel (3.1 vs 2.8 ms);
  - landing on requests (3.5 vs 2.8 ms).

  These are millisecond-scale operations where a Git command takes 1–3 ms in total, and vepo's process startup alone is about 0.9 ms against Git's 0.4 ms.
- **Lockfile switch (2026-12-14):** switching between lines with different lockfiles and testing took `vepo run` 5.5 s on macOS and 9.4 s on Linux, against the best Git workflow's 7.2 s and 13.8 s. The scenario found and fixed a bug: Slots, and Linux `vepo run`, used the host's packages for a Delta that changed its lockfile.
- **End to end (2026-12-14):** eight concurrent agents searched, edited, tested, combined and landed in vuejs/core. All runs were correct, and vepo was fastest on both platforms.
  - macOS: vepo 10.4 s, `git worktree` 26.4 s, Worktrunk 75.4 s. vepo grew disk use the least (28 MB) but had the highest peak memory (1.2 GB against 0.97 GB and 0.52 GB). That peak is concurrent test processes overlapping more, not vepo's daemons, which use 6–10 MB each.
  - Linux: vepo 32.2 s, Worktrunk 37.2 s, `git worktree` 55.8 s. vepo's peak memory (1.6 GB) was below `git worktree`'s (2.8 GB) but above Worktrunk's (0.7 GB), and its combine-test-land step was slower in two of three runs. A follow-up check traced that to test-runtime variance in the VM, not queue overhead: `vepo queue` took 5.2–9.0 s against 6.1–15.5 s for the same suite run directly. See [docs/BENCHMARKS.md](docs/BENCHMARKS.md#end-to-end-eight-agents-in-one-repository).
- **Disk use and sparse checkout (macOS, 2026-12-14):** opening runnable directories in vuejs/core grew disk use by 0.2–9 MB with cold vepo Slots, against 20–314 MB for `git worktree` and Worktrunk, and opened 7.5–18× faster. On the Linux kernel, a sparse worktree with only `lib/` opens faster than a cold vepo Slot (0.63 s against 4.0 s), which is a documented loss. A warm Slot (0.35 s) and editing without a directory (24 ms) still win.
- **Merge correctness:** 0 regressions against Git on 186 real merges (158 exact against Git's 154 and Mergiraf's 159). In 4 files Git leaves conflicted, vepo's clean result differs from the human merge.
- **Accepted limits (2026-12-14):** the remaining losses are accepted as documented limits rather than chased further. Closing them would take a resident vepo process or writing Git's index directly, and neither is worth its cost for gaps this small.
- **Scope of proof so far:** the results above cover the local loop for parallel lines of work and merge accuracy. They don't yet prove the goal for everyday Git development as a whole; see [Coverage](#coverage).
- **Not yet measured:** the rows marked so under [Coverage](#coverage); also writable dependency installs. Sparse-worktree baselines on Linux have since been measured ([Current verdicts](docs/BENCHMARKS.md#current-verdicts)). The [16-agent Linux run](docs/BENCHMARKS.md#sixteen-agents-on-linux) now has three interleaved rounds.
- **Done since:** [clove](https://github.com/pierre-borckmans/clove) (copy-on-write worktrees from a golden disk image) is a baseline for opening directories (`scripts/git_workflow_bench.py --tools clove`). It beats a cold Slot on the Linux kernel (0.72 against 2.78 s for one directory on btrfs) and is narrowly behind on vuejs/core for four directories (296 against 222 ms).
- **Next:** a proof-tier run at a recorded vepo revision on an idle machine, with tuned Git baselines, for every row of the table above.
