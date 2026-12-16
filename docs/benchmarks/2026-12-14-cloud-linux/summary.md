> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: no tier recorded (predates tiers), not proof [linux/results.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux/results.json]
> - requests, vue: load average 1.5 at start on 2 cores (above half the cores) [small/results.json]
> - requests, vue: no tier recorded (predates tiers), not proof [small/results.json]
> - requests, vue: no vepo revision recorded (meta.binary from `vepo --version`) [small/results.json]

| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative | vepo revision | Evidence |
|---|---|---:|---:|---:|---:|---|---|
| Start a line of work and record one edit | linux | 127.5 ms | 127.5 ms (git (single checkout)) | 8.1 ms (vepo) | **15.7× faster** | not recorded | exploratory |
| Start a line of work and record one edit | requests | 8.1 ms | 8.1 ms (git (single checkout)) | 8.7 ms (vepo) | 1.1× slower | not recorded | exploratory |
| Start a line of work and record one edit | vue | 9.2 ms | 9.2 ms (git (single checkout)) | 7.9 ms (vepo) | **1.2× faster** | not recorded | exploratory |
| Switch to line A, test, switch to line B, test | requests | 473.8 ms | 453.4 ms (git worktree (already open)) | 464.9 ms (vepo slot (already open)) | 0.98× (tie) | not recorded | exploratory |
| Switch to line A, test, switch to line B, test | vue | 3.96 s | 3.86 s (git worktree (already open)) | 3.84 s (vepo run) | 1.01× (tie) | not recorded | exploratory |
| Open 1 runnable directory | linux | — | 378.4 ms (git worktree (sparse: lib/)) | 3.95 s (vepo slot (cold pool)) | 10.4× slower | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | linux | — | 378.4 ms (git worktree (sparse: lib/)) | 312.2 ms (vepo slot (warm pool)) | **1.2× faster** | not recorded | exploratory |
| Open 1 runnable directory | requests | — | 19.1 ms (git worktree) | 14.2 ms (vepo slot (cold pool)) | **1.3× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | requests | — | 19.1 ms (git worktree) | 7.7 ms (vepo slot (warm pool)) | **2.5× faster** | not recorded | exploratory |
| Open 1 runnable directory | vue | — | 498.1 ms (Worktrunk) | 97.5 ms (vepo slot (cold pool)) | **5.1× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | vue | — | 498.1 ms (Worktrunk) | 65.6 ms (vepo slot (warm pool)) | **7.6× faster** | not recorded | exploratory |
| Open 4 runnable directories | linux | — | 801.2 ms (git worktree (sparse: lib/)) | 15.75 s (vepo slot (cold pool)) | 19.7× slower | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | linux | — | 801.2 ms (git worktree (sparse: lib/)) | 1.42 s (vepo slot (warm pool)) | 1.8× slower | not recorded | exploratory |
| Open 4 runnable directories | requests | — | 71.7 ms (git worktree) | 55.4 ms (vepo slot (cold pool)) | **1.3× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | requests | — | 71.7 ms (git worktree) | 28.1 ms (vepo slot (warm pool)) | **2.6× faster** | not recorded | exploratory |
| Open 4 runnable directories | vue | — | 2.49 s (Worktrunk) | 386.8 ms (vepo slot (cold pool)) | **6.4× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | vue | — | 2.49 s (Worktrunk) | 282.7 ms (vepo slot (warm pool)) | **8.8× faster** | not recorded | exploratory |
| Open 16 runnable directories | requests | — | 309.5 ms (git worktree) | 234.1 ms (vepo slot (cold pool)) | **1.3× faster** | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | requests | — | 309.5 ms (git worktree) | 118.5 ms (vepo slot (warm pool)) | **2.6× faster** | not recorded | exploratory |
| Open 16 runnable directories | vue | — | 1.17 s (clove) | 1.45 s (vepo slot (cold pool)) | 1.2× slower | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | vue | — | 1.17 s (clove) | 1.15 s (vepo slot (warm pool)) | 1.02× (tie) | not recorded | exploratory |
| Edit, then run the tests | requests | 225.6 ms | 225.6 ms (git (single checkout)) | 230.8 ms (vepo slot (already open)) | 0.98× (tie) | not recorded | exploratory |
| Edit, then run the tests | vue | 1.87 s | 1.87 s (git (single checkout)) | 1.84 s (vepo slot (already open)) | 1.02× (tie) | not recorded | exploratory |
| Search, first query (literal; cold index) | linux | — | 449.3 ms (ripgrep) | 632.5 ms (vepo grep (cold index)) | 1.4× slower | not recorded | exploratory |
| Search, repeat query (literal; warm index) | linux | — | 449.3 ms (ripgrep) | 83.6 ms (vepo grep (warm index)) | **5.4× faster** | not recorded | exploratory |
| Search, first query (literal; cold index) | requests | — | 4.2 ms (git grep) | 5.8 ms (vepo grep (cold index)) | 1.4× slower | not recorded | exploratory |
| Search, repeat query (literal; warm index) | requests | — | 4.2 ms (git grep) | 4.3 ms (vepo grep (warm index)) | 0.97× (tie) | not recorded | exploratory |
| Search, first query (literal; cold index) | vue | — | 6.4 ms (git grep) | 14.4 ms (vepo grep (cold index)) | 2.3× slower | not recorded | exploratory |
| Search, repeat query (literal; warm index) | vue | — | 6.4 ms (git grep) | 5.2 ms (vepo grep (warm index)) | **1.2× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | linux | — | 440.1 ms (ripgrep) | 623.0 ms (vepo grep (cold index)) | 1.4× slower | not recorded | exploratory |
| Search, repeat query (regex; warm index) | linux | — | 440.1 ms (ripgrep) | 181.3 ms (vepo grep (warm index)) | **2.4× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | requests | — | 6.2 ms (ripgrep) | 6.4 ms (vepo grep (cold index)) | 0.97× (tie) | not recorded | exploratory |
| Search, repeat query (regex; warm index) | requests | — | 6.2 ms (ripgrep) | 4.7 ms (vepo grep (warm index)) | **1.3× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | vue | — | 8.8 ms (ripgrep) | 12.5 ms (vepo grep (cold index)) | 1.4× slower | not recorded | exploratory |
| Search, repeat query (regex; warm index) | vue | — | 8.8 ms (ripgrep) | 9.7 ms (vepo grep (warm index)) | 1.1× slower | not recorded | exploratory |
| Combine two lines of work | linux | — | 3.2 ms (git merge-tree (no checkout)) | 5.9 ms (vepo compose) | 1.8× slower | not recorded | exploratory |
| Combine two lines of work into a named result | linux | — | 6.9 ms (git merge-tree + commit-tree + branch) | 5.9 ms (vepo compose) | **1.2× faster** | not recorded | exploratory |
| Combine two lines of work | requests | — | 2.9 ms (git merge-tree (no checkout)) | 3.6 ms (vepo compose) | 1.2× slower | not recorded | exploratory |
| Combine two lines of work into a named result | requests | — | 6.3 ms (git merge-tree + commit-tree + branch) | 3.6 ms (vepo compose) | **1.8× faster** | not recorded | exploratory |
| Combine two lines of work | vue | — | 2.5 ms (git merge-tree (no checkout)) | 3.4 ms (vepo compose) | 1.4× slower | not recorded | exploratory |
| Combine two lines of work into a named result | vue | — | 6.0 ms (git merge-tree + commit-tree + branch) | 3.4 ms (vepo compose) | **1.8× faster** | not recorded | exploratory |
| Land one line of work on main | linux | — | 273.1 ms (git switch + merge --ff-only) | 133.8 ms (vepo land) | **2.0× faster** | not recorded | exploratory |
| Land one line of work on main | requests | — | 8.2 ms (git switch + merge --ff-only) | 8.9 ms (vepo land) | 1.1× slower | not recorded | exploratory |
| Land one line of work on main | vue | — | 10.5 ms (git switch + merge --ff-only) | 9.9 ms (vepo land) | **1.1× faster** | not recorded | exploratory |
| Switch between lines with different lockfiles and test | vue | 5.03 s | 4.08 s (git worktree (already open)) | 3.98 s (vepo slot (already open)) | 1.02× (tie) | not recorded | exploratory |

Sources:

- `results.json`: vepo revision not recorded, tier not recorded, x86_64 Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. linux `https://github.com/torvalds/linux` at fixture HEAD `c7e6e95444f8` (pinned upstream commit not recorded).
- `results.json`: vepo revision not recorded, tier not recorded, x86_64 Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. requests `https://github.com/psf/requests` at fixture HEAD `76dfda3dbbe3` (pinned upstream commit not recorded); vue `https://github.com/vuejs/core` at fixture HEAD `c38f697f1784` (pinned upstream commit not recorded).
