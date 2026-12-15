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

## Rules for proof

- Every comparison includes a single plain Git checkout as a baseline.
- Same fixture, same machine, same command for every tool. Outputs must match before timings count.
- Real repositories at several sizes: small, medium, large, and a monorepo with real dependencies. macOS and Linux.
- Publish losses next to wins. A loss is either a bug to fix or a documented limit.
- README performance claims come only from this suite.

## Status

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
- **[Cold Slot research](docs/benchmarks/2026-12-14-cold-slots/results.md)** measured five kernel opening samples per workflow. The opt-in Git-backed Slot won on Linux (80 ms vs 2.79 s for one sparse worktree, 613 ms vs 5.13 s for four). It lost on macOS (1.24 vs 0.72 s for one, 5.74 vs 2.31 s for four). The Linux advantage disappeared in a separate workload through first Git use. Reusing a live native worker across same-base Deltas cut time through a passing generator test on both systems. Native projection remains the default.
- **Merge correctness:** 0 regressions against Git on 186 real merges (158 exact against Git's 154 and Mergiraf's 159). In 4 files Git leaves conflicted, vepo's clean result differs from the human merge.
- **Accepted limits (2026-12-14):** the remaining losses are accepted as documented limits rather than chased further. Closing them would take a resident vepo process or writing Git's index directly, and neither is worth its cost for gaps this small.
- **Not yet measured:** writable dependency installs, bare-metal Linux, reliable per-workflow disk attribution on btrfs, and the end-to-end benchmark with 16 agents.
- **Next:** add [clove](https://github.com/pierre-borckmans/clove) (copy-on-write worktrees from a golden disk image) to the end-to-end run. The opening comparisons above already include it.
