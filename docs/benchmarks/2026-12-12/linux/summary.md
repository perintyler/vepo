> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: load average 3.6 at start on 6 cores (above half the cores) [linux.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - requests: no tier recorded (predates tiers), not proof [requests.json]
> - requests: no vepo revision recorded (meta.binary from `vepo --version`) [requests.json]
> - vue: no tier recorded (predates tiers), not proof [vue.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue.json]

| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative | vepo revision | Evidence |
|---|---|---:|---:|---:|---:|---|---|
| Start a line of work and record one edit | linux | 84.2 ms | 84.2 ms (git (single checkout)) | 36.8 ms (vepo) | **2.3× faster** | not recorded | exploratory |
| Start a line of work and record one edit | requests | 3.9 ms | 3.9 ms (git (single checkout)) | 3.0 ms (vepo) | **1.3× faster** | not recorded | exploratory |
| Start a line of work and record one edit | vue | 3.5 ms | 3.5 ms (git (single checkout)) | 2.6 ms (vepo) | **1.3× faster** | not recorded | exploratory |
| Switch to line A, test, switch to line B, test | requests | 224.1 ms | 224.1 ms (git (single checkout)) | 222.9 ms (vepo slot (already open)) | 1.01× (tie) | not recorded | exploratory |
| Switch to line A, test, switch to line B, test | vue | 2.77 s | 2.77 s (git (single checkout)) | 2.74 s (vepo slot (already open)) | 1.01× (tie) | not recorded | exploratory |
| Open 1 runnable directory | linux | — | 6.85 s (git worktree) | 1.98 s (vepo slot (cold pool)) | **3.5× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | linux | — | 6.85 s (git worktree) | 154.1 ms (vepo slot (warm pool)) | **44.5× faster** | not recorded | exploratory |
| Open 1 runnable directory | requests | — | 12.5 ms (git worktree) | 7.8 ms (vepo slot (cold pool)) | **1.6× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | requests | — | 12.5 ms (git worktree) | 2.9 ms (vepo slot (warm pool)) | **4.3× faster** | not recorded | exploratory |
| Open 1 runnable directory | vue | — | 404.5 ms (Worktrunk) | 41.6 ms (vepo slot (cold pool)) | **9.7× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | vue | — | 404.5 ms (Worktrunk) | 18.3 ms (vepo slot (warm pool)) | **22.1× faster** | not recorded | exploratory |
| Open 4 runnable directories | linux | — | 58.12 s (git worktree) | 11.84 s (vepo slot (cold pool)) | **4.9× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | linux | — | 58.12 s (git worktree) | 886.2 ms (vepo slot (warm pool)) | **65.6× faster** | not recorded | exploratory |
| Open 4 runnable directories | requests | — | 46.7 ms (git worktree) | 30.2 ms (vepo slot (cold pool)) | **1.5× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | requests | — | 46.7 ms (git worktree) | 19.9 ms (vepo slot (warm pool)) | **2.3× faster** | not recorded | exploratory |
| Open 4 runnable directories | vue | — | 1.90 s (Worktrunk) | 168.5 ms (vepo slot (cold pool)) | **11.3× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | vue | — | 1.90 s (Worktrunk) | 61.2 ms (vepo slot (warm pool)) | **31.1× faster** | not recorded | exploratory |
| Open 16 runnable directories | requests | — | 197.2 ms (git worktree) | 162.8 ms (vepo slot (cold pool)) | **1.2× faster** | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | requests | — | 197.2 ms (git worktree) | 84.9 ms (vepo slot (warm pool)) | **2.3× faster** | not recorded | exploratory |
| Open 16 runnable directories | vue | — | 8.36 s (Worktrunk) | 623.4 ms (vepo slot (cold pool)) | **13.4× faster** | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | vue | — | 8.36 s (Worktrunk) | 306.4 ms (vepo slot (warm pool)) | **27.3× faster** | not recorded | exploratory |
| Edit, then run the tests | requests | 112.5 ms | 112.5 ms (git (single checkout)) | 108.1 ms (vepo slot (already open)) | 1.04× (tie) | not recorded | exploratory |
| Edit, then run the tests | vue | 1.63 s | 1.63 s (git (single checkout)) | 1.66 s (vepo slot (already open)) | 0.98× (tie) | not recorded | exploratory |
| Search, first query (literal; cold index) | linux | — | 575.6 ms (git grep) | 322.5 ms (vepo grep (cold index)) | **1.8× faster** | not recorded | exploratory |
| Search, repeat query (literal; warm index) | linux | — | 575.6 ms (git grep) | 45.7 ms (vepo grep (warm index)) | **12.6× faster** | not recorded | exploratory |
| Search, first query (literal; cold index) | requests | — | 1.3 ms (git grep) | 2.2 ms (vepo grep (cold index)) | 1.7× slower | not recorded | exploratory |
| Search, repeat query (literal; warm index) | requests | — | 1.3 ms (git grep) | 2.0 ms (vepo grep (warm index)) | 1.5× slower | not recorded | exploratory |
| Search, first query (literal; cold index) | vue | — | 1.9 ms (git grep) | 3.7 ms (vepo grep (cold index)) | 1.9× slower | not recorded | exploratory |
| Search, repeat query (literal; warm index) | vue | — | 1.9 ms (git grep) | 1.7 ms (vepo grep (warm index)) | **1.1× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | linux | — | 748.2 ms (ripgrep) | 1.08 s (vepo grep (cold index)) | 1.4× slower | not recorded | exploratory |
| Search, repeat query (regex; warm index) | linux | — | 748.2 ms (ripgrep) | 79.8 ms (vepo grep (warm index)) | **9.4× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | requests | — | 6.0 ms (ripgrep) | 2.5 ms (vepo grep (cold index)) | **2.4× faster** | not recorded | exploratory |
| Search, repeat query (regex; warm index) | requests | — | 6.0 ms (ripgrep) | 2.2 ms (vepo grep (warm index)) | **2.7× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | vue | — | 7.6 ms (ripgrep) | 3.9 ms (vepo grep (cold index)) | **2.0× faster** | not recorded | exploratory |
| Search, repeat query (regex; warm index) | vue | — | 7.6 ms (ripgrep) | 4.1 ms (vepo grep (warm index)) | **1.8× faster** | not recorded | exploratory |
| Combine two lines of work | linux | — | 2.0 ms (git merge-tree (no checkout)) | 3.1 ms (vepo compose) | 1.6× slower | not recorded | exploratory |
| Combine two lines of work into a named result | linux | — | 2.8 ms (git merge-tree + commit-tree + branch) | 3.1 ms (vepo compose) | 1.1× slower | not recorded | exploratory |
| Combine two lines of work | requests | — | 1.4 ms (git merge-tree (no checkout)) | 1.6 ms (vepo compose) | 1.2× slower | not recorded | exploratory |
| Combine two lines of work into a named result | requests | — | 2.4 ms (git merge-tree + commit-tree + branch) | 1.6 ms (vepo compose) | **1.4× faster** | not recorded | exploratory |
| Combine two lines of work | vue | — | 1.2 ms (git merge-tree (no checkout)) | 1.9 ms (vepo compose) | 1.6× slower | not recorded | exploratory |
| Combine two lines of work into a named result | vue | — | 2.5 ms (git merge-tree + commit-tree + branch) | 1.9 ms (vepo compose) | **1.3× faster** | not recorded | exploratory |
| Land one line of work on main | linux | — | 139.5 ms (git switch + merge --ff-only) | 73.7 ms (vepo land) | **1.9× faster** | not recorded | exploratory |
| Land one line of work on main | requests | — | 2.8 ms (git switch + merge --ff-only) | 3.5 ms (vepo land) | 1.2× slower | not recorded | exploratory |
| Land one line of work on main | vue | — | 8.2 ms (git switch + merge --ff-only) | 6.0 ms (vepo land) | **1.4× faster** | not recorded | exploratory |

Sources:

- `linux.json`: vepo revision not recorded, tier not recorded, aarch64 Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. linux `https://github.com/torvalds/linux` at fixture HEAD `c7e6e95444f8` (pinned upstream commit not recorded).
- `requests.json`: vepo revision not recorded, tier not recorded, aarch64 Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. requests `https://github.com/psf/requests` at fixture HEAD `76dfda3dbbe3` (pinned upstream commit not recorded).
- `vue.json`: vepo revision not recorded, tier not recorded, aarch64 Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. vue `https://github.com/vuejs/core` at fixture HEAD `c38f697f1784` (pinned upstream commit not recorded).
