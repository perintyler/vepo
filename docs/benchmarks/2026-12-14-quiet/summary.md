> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: load average 32.2 at start on 10 cores (above half the cores) [linux.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - vue: load average 11.9 at start on 10 cores (above half the cores) [vue-open.json]
> - vue: no tier recorded (predates tiers), not proof [vue-open.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue-open.json]

| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative | vepo revision | Evidence |
|---|---|---:|---:|---:|---:|---|---|
| Start a line of work and record one edit | linux | 273.2 ms | 273.2 ms (git (single checkout)) | 24.4 ms (vepo) | **11.2× faster** | not recorded | exploratory |
| Open 1 runnable directory | linux | — | 626.5 ms (git worktree (sparse: lib/)) | 4.02 s (vepo slot (cold pool)) | 6.4× slower | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | linux | — | 626.5 ms (git worktree (sparse: lib/)) | 354.1 ms (vepo slot (warm pool)) | **1.8× faster** | not recorded | exploratory |
| Open 1 runnable directory | vue | — | 1.89 s (git worktree) | 240.0 ms (vepo slot (cold pool)) | **7.9× faster** | not recorded | exploratory |
| Reopen 1 directory from a warm Slot pool | vue | — | 1.89 s (git worktree) | 134.2 ms (vepo slot (warm pool)) | **14.0× faster** | not recorded | exploratory |
| Open 4 runnable directories | linux | — | 1.57 s (git worktree (sparse: lib/)) | 14.24 s (vepo slot (cold pool)) | 9.0× slower | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | linux | — | 1.57 s (git worktree (sparse: lib/)) | 1.48 s (vepo slot (warm pool)) | **1.1× faster** | not recorded | exploratory |
| Open 4 runnable directories | vue | — | 7.26 s (git worktree) | 827.6 ms (vepo slot (cold pool)) | **8.8× faster** | not recorded | exploratory |
| Reopen 4 directories from a warm Slot pool | vue | — | 7.26 s (git worktree) | 438.0 ms (vepo slot (warm pool)) | **16.6× faster** | not recorded | exploratory |
| Open 16 runnable directories | vue | — | 29.41 s (git worktree) | 3.57 s (vepo slot (cold pool)) | **8.2× faster** | not recorded | exploratory |
| Reopen 16 directories from a warm Slot pool | vue | — | 29.41 s (git worktree) | 1.97 s (vepo slot (warm pool)) | **14.9× faster** | not recorded | exploratory |
| Search, first query (literal; cold index) | linux | — | 2.50 s (ripgrep) | 1.38 s (vepo grep (cold index)) | **1.8× faster** | not recorded | exploratory |
| Search, repeat query (literal; warm index) | linux | — | 2.50 s (ripgrep) | 55.0 ms (vepo grep (warm index)) | **45.4× faster** | not recorded | exploratory |
| Search, first query (regex; cold index) | linux | — | 2.50 s (ripgrep) | 1.25 s (vepo grep (cold index)) | **2.0× faster** | not recorded | exploratory |
| Search, repeat query (regex; warm index) | linux | — | 2.50 s (ripgrep) | 94.8 ms (vepo grep (warm index)) | **26.4× faster** | not recorded | exploratory |

Sources:

- `linux.json`: vepo revision not recorded, tier not recorded, Apple M4 macOS-15.8.3-arm64-arm-64bit-Mach-O. linux `https://github.com/torvalds/linux` at fixture HEAD `bf5628ff6d9e` (pinned upstream commit not recorded).
- `vue-open.json`: vepo revision not recorded, tier not recorded, Apple M4 macOS-15.8.3-arm64-arm-64bit-Mach-O. vue `https://github.com/vuejs/core` at fixture HEAD `3a88522cdc53` (pinned upstream commit not recorded).
