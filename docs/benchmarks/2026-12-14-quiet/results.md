> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: load average 32.2 at start on 10 cores (above half the cores) [linux.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - vue: load average 11.9 at start on 10 cores (above half the cores) [vue-open.json]
> - vue: no tier recorded (predates tiers), not proof [vue-open.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue-open.json]


## linux

`https://github.com/torvalds/linux` at fixture HEAD `bf5628ff6d9e` (pinned upstream commit not recorded) (97,376 tracked files). Apple M4, macOS-15.8.3-arm64-arm-64bit-Mach-O. 5 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 32.2, 40.9, 29.9.

Tools: vepo `vepo 0.1.0`, git `git version 2.53.0`, jj `jj 0.48.0`, worktrunk `wt v0.84.0`, ripgrep `ripgrep 15.2.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 273.2 ms | 264.0 ms–430.3 ms | 5 | 0.0 MB |  |
| git worktree | 15.56 s | 14.56 s–16.87 s | 5 | 1973.1 MB | tracked files only; no dependencies in the new worktree |
| git worktree (sparse: lib/) | 692.7 ms | 671.6 ms–699.5 ms | 5 | 24.3 MB | cone-mode sparse checkout of lib/ only |
| jj | 1.04 s | 1.03 s–1.08 s | 5 | 0.2 MB |  |
| **vepo** | 24.4 ms | 22.6 ms–32.1 ms | 5 | 0.1 MB |  |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 16.99 s | 15.32 s–20.92 s | 5 | 1975.3 MB | sequential; deps: none |
| git worktree (sparse: lib/) | 626.5 ms | 587.3 ms–634.2 ms | 5 | 24.3 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| Worktrunk | 19.00 s | 16.91 s–21.75 s | 5 | 1979.0 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 4.02 s | 3.76 s–5.30 s | 5 | 37.2 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 354.1 ms | 344.7 ms–534.2 ms | 5 | -0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 8.4 ms | 7.9 ms–11.4 ms | 5 | 0.1 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 80.95 s | 75.46 s–90.72 s | 5 | 7808.1 MB | sequential; deps: none |
| git worktree (sparse: lib/) | 1.57 s | 1.42 s–1.71 s | 5 | 98.2 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| Worktrunk | 90.75 s | 82.29 s–91.62 s | 5 | 7911.2 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 14.24 s | 13.93 s–15.85 s | 5 | 146.0 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 1.48 s | 1.43 s–1.70 s | 5 | 0.1 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 37.7 ms | 31.1 ms–40.1 ms | 5 | 0.0 MB | lines of work that are edited without a checkout |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 2.50 s | 2.35 s–2.53 s | 5 | 0.3 MB |  |
| git grep | 3.15 s | 2.83 s–3.31 s | 5 | 1.1 MB |  |
| vepo grep (cold index) | 1.38 s | 1.16 s–1.82 s | 5 | 0.0 MB | index directory deleted before each iteration |
| **vepo grep (warm index)** | 55.0 ms | 52.8 ms–67.8 ms | 5 | 0.0 MB | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 2.50 s | 2.41 s–2.65 s | 5 | 1.1 MB |  |
| git grep | 5.78 s | 5.40 s–5.83 s | 5 | 2.3 MB |  |
| vepo grep (cold index) | 1.25 s | 1.15 s–1.41 s | 5 | 0.1 MB | index directory deleted before each iteration |
| **vepo grep (warm index)** | 94.8 ms | 88.8 ms–97.7 ms | 5 | 0.0 MB | index built before timing |

## vue

`https://github.com/vuejs/core` at fixture HEAD `3a88522cdc53` (pinned upstream commit not recorded) (705 tracked files). Apple M4, macOS-15.8.3-arm64-arm-64bit-Mach-O. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 11.9, 10.9, 18.5.

Tools: vepo `vepo 0.1.0`, git `git version 2.53.0`, jj `jj 0.48.0`, worktrunk `wt v0.84.0`, ripgrep `ripgrep 15.2.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 1.89 s | 1.62 s–1.96 s | 7 | 20.2 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 3.29 s | 3.04 s–3.51 s | 7 | 16.8 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 240.0 ms | 193.2 ms–265.6 ms | 7 | 0.2 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 134.2 ms | 105.3 ms–185.6 ms | 7 | -0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 9.2 ms | 8.6 ms–11.0 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 7.26 s | 6.68 s–7.64 s | 7 | 69.8 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 13.02 s | 12.85 s–14.04 s | 7 | 72.9 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 827.6 ms | 802.2 ms–1.12 s | 7 | 2.6 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 438.0 ms | 412.2 ms–560.0 ms | 7 | -0.2 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 34.0 ms | 32.4 ms–35.2 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 29.41 s | 27.01 s–32.38 s | 7 | 313.6 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 65.92 s | 55.07 s–78.46 s | 7 | 303.5 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 3.57 s | 3.23 s–4.47 s | 7 | 9.1 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 1.97 s | 1.70 s–2.48 s | 7 | -0.1 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 161.9 ms | 145.7 ms–174.0 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |
