> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: load average 10.7 at start on 10 cores (above half the cores) [linux.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - requests: no tier recorded (predates tiers), not proof [requests.json]
> - requests: no vepo revision recorded (meta.binary from `vepo --version`) [requests.json]
> - vue: load average 9.3 at start on 10 cores (above half the cores) [vue.json]
> - vue: no tier recorded (predates tiers), not proof [vue.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue.json]

| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative | vepo revision | Evidence |
|---|---|---:|---:|---:|---:|---|---|
| Start a line of work and record one edit | linux | 530.7 ms | 530.7 ms (git (single checkout)) | 60.6 ms (vepo) | **8.8× faster** | not recorded | exploratory |
| Start a line of work and record one edit | requests | 30.3 ms | 30.3 ms (git (single checkout)) | 19.6 ms (vepo) | **1.5× faster** | not recorded | exploratory |
| Start a line of work and record one edit | vue | 31.8 ms | 31.8 ms (git (single checkout)) | 18.2 ms (vepo) | **1.7× faster** | not recorded | exploratory |
| Switch to line A, test, switch to line B, test | requests | 460.4 ms | 412.9 ms (git worktree (already open)) | 412.7 ms (vepo slot (already open)) | 1.00× (tie) | not recorded | exploratory |
| Switch to line A, test, switch to line B, test | vue | 2.63 s | 2.63 s (git worktree (already open)) | 2.58 s (vepo slot (already open)) | 1.02× (tie) | not recorded | exploratory |
| Open 1 runnable directory | linux | — | 19.10 s (Worktrunk) | 4.20 s (vepo slot (cold pool)) | **4.5× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | linux | — | 19.10 s (Worktrunk) | 368.4 ms (vepo slot (warm pool)) | **51.8× faster** | not recorded | exploratory |
| Open 1 runnable directory | requests | — | 50.8 ms (git worktree) | 48.3 ms (vepo slot (cold pool)) | **1.1× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | requests | — | 50.8 ms (git worktree) | 21.0 ms (vepo slot (warm pool)) | **2.4× faster** | not recorded | exploratory |
| Open 1 runnable directory | vue | — | 2.14 s (git worktree) | 284.8 ms (vepo slot (cold pool)) | **7.5× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | vue | — | 2.14 s (git worktree) | 145.8 ms (vepo slot (warm pool)) | **14.7× faster** | not recorded | exploratory |
| Open 4 runnable directories | linux | — | 79.84 s (git worktree) | 16.71 s (vepo slot (cold pool)) | **4.8× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | linux | — | 79.84 s (git worktree) | 1.50 s (vepo slot (warm pool)) | **53.3× faster** | not recorded | exploratory |
| Open 4 runnable directories | requests | — | 213.3 ms (git worktree) | 179.3 ms (vepo slot (cold pool)) | **1.2× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | requests | — | 213.3 ms (git worktree) | 80.0 ms (vepo slot (warm pool)) | **2.7× faster** | not recorded | exploratory |
| Open 4 runnable directories | vue | — | 7.04 s (git worktree) | 939.0 ms (vepo slot (cold pool)) | **7.5× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | vue | — | 7.04 s (git worktree) | 461.6 ms (vepo slot (warm pool)) | **15.3× faster** | not recorded | exploratory |
| Open 16 runnable directories | requests | — | 872.4 ms (git worktree) | 775.9 ms (vepo slot (cold pool)) | **1.1× faster** | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | requests | — | 872.4 ms (git worktree) | 354.0 ms (vepo slot (warm pool)) | **2.5× faster** | not recorded | exploratory |
| Open 16 runnable directories | vue | — | 27.04 s (git worktree) | 3.78 s (vepo slot (cold pool)) | **7.1× faster** | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | vue | — | 27.04 s (git worktree) | 2.02 s (vepo slot (warm pool)) | **13.4× faster** | not recorded | exploratory |
| Edit, then run the tests | requests | 212.3 ms | 212.3 ms (git (single checkout)) | 201.3 ms (vepo slot (already open)) | **1.1× faster** | not recorded | exploratory |
| Edit, then run the tests | vue | 1.28 s | 1.28 s (git (single checkout)) | 1.27 s (vepo slot (already open)) | 1.01× (tie) | not recorded | exploratory |
| Search, first query (literal; cold index) | linux | — | 2.55 s (ripgrep) | 1.47 s (vepo grep (cold index)) | **1.7× faster** | not recorded | exploratory |
| Search, repeat query (literal; warm index) | linux | — | 2.55 s (ripgrep) | 54.3 ms (vepo grep (warm index)) | **47.0× faster** | not recorded | exploratory |
| Search, first query (literal; cold index) | requests | — | 14.0 ms (git grep) | 13.9 ms (vepo grep (cold index)) | 1.01× (tie) | not recorded | exploratory |
| Search, repeat query (literal; warm index) | requests | — | 14.0 ms (git grep) | 16.6 ms (vepo grep (warm index)) | 1.2× slower | not recorded | exploratory |
| Search, first query (literal; cold index) | vue | — | 15.2 ms (git grep) | 14.3 ms (vepo grep (cold index)) | **1.1× faster** | not recorded | exploratory |
| Search, repeat query (literal; warm index) | vue | — | 15.2 ms (git grep) | 9.3 ms (vepo grep (warm index)) | **1.6× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | linux | — | 2.62 s (ripgrep) | 1.47 s (vepo grep (cold index)) | **1.8× faster** | not recorded | exploratory |
| Search, repeat query (regex; warm index) | linux | — | 2.62 s (ripgrep) | 94.8 ms (vepo grep (warm index)) | **27.6× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | requests | — | 19.5 ms (git grep) | 15.3 ms (vepo grep (cold index)) | **1.3× faster** | not recorded | exploratory |
| Search, repeat query (regex; warm index) | requests | — | 19.5 ms (git grep) | 15.4 ms (vepo grep (warm index)) | **1.3× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | vue | — | 25.2 ms (git grep) | 14.9 ms (vepo grep (cold index)) | **1.7× faster** | not recorded | exploratory |
| Search, repeat query (regex; warm index) | vue | — | 25.2 ms (git grep) | 11.4 ms (vepo grep (warm index)) | **2.2× faster** | not recorded | exploratory |
| Combine two lines of work | linux | — | 9.5 ms (git merge-tree (no checkout)) | 11.1 ms (vepo compose) | 1.2× slower | not recorded | exploratory |
| Combine two lines of work into a named result | linux | — | 32.6 ms (git merge-tree + commit-tree + branch) | 11.1 ms (vepo compose) | **2.9× faster** | not recorded | exploratory |
| Combine two lines of work | requests | — | 9.3 ms (git merge-tree (no checkout)) | 11.6 ms (vepo compose) | 1.2× slower | not recorded | exploratory |
| Combine two lines of work into a named result | requests | — | 28.4 ms (git merge-tree + commit-tree + branch) | 11.6 ms (vepo compose) | **2.5× faster** | not recorded | exploratory |
| Combine two lines of work | vue | — | 10.3 ms (git merge-tree (no checkout)) | 9.2 ms (vepo compose) | **1.1× faster** | not recorded | exploratory |
| Combine two lines of work into a named result | vue | — | 28.6 ms (git merge-tree + commit-tree + branch) | 9.2 ms (vepo compose) | **3.1× faster** | not recorded | exploratory |
| Land one line of work on main | linux | — | 463.9 ms (git switch + merge --ff-only) | 278.8 ms (vepo land) | **1.7× faster** | not recorded | exploratory |
| Land one line of work on main | requests | — | 43.5 ms (git switch + merge --ff-only) | 36.7 ms (vepo land) | **1.2× faster** | not recorded | exploratory |
| Land one line of work on main | vue | — | 42.2 ms (git switch + merge --ff-only) | 36.9 ms (vepo land) | **1.1× faster** | not recorded | exploratory |

Sources:

- `linux.json`: vepo revision not recorded, tier not recorded, Apple M4 macOS-15.8.3-arm64-arm-64bit-Mach-O. linux `https://github.com/torvalds/linux` at fixture HEAD `58123ed91b39` (pinned upstream commit not recorded).
- `requests.json`: vepo revision not recorded, tier not recorded, Apple M4 macOS-15.8.3-arm64-arm-64bit-Mach-O. requests `https://github.com/psf/requests` at fixture HEAD `76dfda3dbbe3` (pinned upstream commit not recorded).
- `vue.json`: vepo revision not recorded, tier not recorded, Apple M4 macOS-15.8.3-arm64-arm-64bit-Mach-O. vue `https://github.com/vuejs/core` at fixture HEAD `59bf32ff3e44` (pinned upstream commit not recorded).
