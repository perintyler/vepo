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


## linux

`https://github.com/torvalds/linux` at fixture HEAD `58123ed91b39` (pinned upstream commit not recorded) (97,376 tracked files). Apple M4, macOS-15.8.3-arm64-arm-64bit-Mach-O. 3 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 10.7, 13.5, 12.1.

Tools: vepo `vepo 0.1.0`, git `git version 2.53.0`, jj `jj 0.48.0`, worktrunk `wt v0.84.0`, ripgrep `ripgrep 15.2.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 530.7 ms | 253.8 ms–540.0 ms | 3 |  |  |
| git worktree | 18.88 s | 18.69 s–19.06 s | 3 |  | tracked files only; no dependencies in the new worktree |
| jj | 1.20 s | 1.18 s–1.20 s | 3 |  |  |
| **vepo** | 60.6 ms | 46.0 ms–62.4 ms | 3 |  |  |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 19.57 s | 19.20 s–19.71 s | 3 |  | sequential; deps: none |
| Worktrunk | 19.10 s | 19.00 s–20.05 s | 3 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 4.20 s | 4.20 s–4.63 s | 3 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 368.4 ms | 367.6 ms–398.2 ms | 3 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 8.1 ms | 7.8 ms–8.4 ms | 3 |  | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 79.84 s | 78.69 s–81.64 s | 3 |  | sequential; deps: none |
| Worktrunk | 90.62 s | 80.44 s–91.59 s | 3 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 16.71 s | 16.45 s–22.82 s | 3 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 1.50 s | 1.50 s–1.53 s | 3 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 33.2 ms | 31.9 ms–36.2 ms | 3 |  | lines of work that are edited without a checkout |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 2.55 s | 2.53 s–2.55 s | 3 |  |  |
| git grep | 3.68 s | 3.56 s–3.70 s | 3 |  |  |
| vepo grep (cold index) | 1.47 s | 1.43 s–1.57 s | 3 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 54.3 ms | 50.7 ms–56.6 ms | 3 |  | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 2.62 s | 2.46 s–2.77 s | 3 |  |  |
| git grep | 6.10 s | 5.92 s–6.22 s | 3 |  |  |
| vepo grep (cold index) | 1.47 s | 1.46 s–1.69 s | 3 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 94.8 ms | 93.4 ms–97.9 ms | 3 |  | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 9.5 ms | 9.2 ms–146.6 ms | 3 |  |  |
| git merge-tree + commit-tree + branch | 32.6 ms | 29.4 ms–33.3 ms | 3 |  | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 482.0 ms | 471.9 ms–519.7 ms | 3 |  |  |
| jj new A B | 393.6 ms | 376.0 ms–428.2 ms | 3 |  |  |
| vepo compose | 11.1 ms | 11.1 ms–12.5 ms | 3 |  |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 463.9 ms | 410.6 ms–483.8 ms | 3 |  |  |
| **vepo land** | 278.8 ms | 235.1 ms–407.1 ms | 3 |  |  |

## requests

`https://github.com/psf/requests` at fixture HEAD `76dfda3dbbe3` (pinned upstream commit not recorded) (130 tracked files). Apple M4, macOS-15.8.3-arm64-arm-64bit-Mach-O. 9 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 4.3, 5.1, 6.0.

Tools: vepo `vepo 0.1.0`, git `git version 2.53.0`, jj `jj 0.48.0`, worktrunk `wt v0.84.0`, ripgrep `ripgrep 15.2.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 30.3 ms | 29.6 ms–31.5 ms | 9 |  |  |
| git worktree | 83.5 ms | 81.9 ms–88.2 ms | 9 |  | tracked files only; no dependencies in the new worktree |
| jj | 132.9 ms | 126.6 ms–134.9 ms | 9 |  |  |
| **vepo** | 19.6 ms | 17.7 ms–22.0 ms | 9 |  |  |

### Switch to line A, test, switch to line B, test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 460.4 ms | 450.1 ms–472.9 ms | 9 |  |  |
| git worktree (already open) | 412.9 ms | 403.1 ms–419.3 ms | 9 |  | worktrees and their dependencies created before timing |
| jj | 591.8 ms | 573.0 ms–605.9 ms | 9 |  |  |
| vepo run | 522.5 ms | 517.3 ms–534.4 ms | 9 |  |  |
| **vepo slot (already open)** | 412.7 ms | 403.6 ms–421.0 ms | 9 |  | slots created before timing |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 50.8 ms | 48.8 ms–59.0 ms | 9 |  | sequential; deps: ln -s {main}/.venv .venv |
| Worktrunk | 430.1 ms | 419.1 ms–443.1 ms | 9 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 48.3 ms | 44.0 ms–53.6 ms | 9 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 21.0 ms | 19.4 ms–27.6 ms | 9 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 8.2 ms | 8.0 ms–9.1 ms | 9 |  | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 213.3 ms | 199.3 ms–254.1 ms | 9 |  | sequential; deps: ln -s {main}/.venv .venv |
| Worktrunk | 1.80 s | 1.75 s–1.90 s | 9 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 179.3 ms | 171.4 ms–196.5 ms | 9 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 80.0 ms | 76.3 ms–84.4 ms | 9 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 34.1 ms | 31.3 ms–42.1 ms | 9 |  | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 872.4 ms | 846.9 ms–920.3 ms | 9 |  | sequential; deps: ln -s {main}/.venv .venv |
| Worktrunk | 7.90 s | 7.65 s–8.14 s | 9 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 775.9 ms | 755.1 ms–878.8 ms | 9 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 354.0 ms | 332.0 ms–367.3 ms | 9 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 169.3 ms | 155.9 ms–186.6 ms | 9 |  | lines of work that are edited without a checkout |

### Edit, then run the tests

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 212.3 ms | 206.5 ms–218.3 ms | 9 |  |  |
| vepo edit + run | 258.8 ms | 252.6 ms–262.8 ms | 9 |  |  |
| **vepo slot (already open)** | 201.3 ms | 196.7 ms–209.2 ms | 9 |  |  |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 26.2 ms | 22.9 ms–28.8 ms | 9 |  |  |
| git grep | 14.0 ms | 12.8 ms–14.5 ms | 9 |  |  |
| **vepo grep (cold index)** | 13.9 ms | 12.9 ms–16.2 ms | 9 |  | index directory deleted before each iteration |
| vepo grep (warm index) | 16.6 ms | 14.5 ms–18.9 ms | 9 |  | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 25.5 ms | 23.8 ms–26.9 ms | 9 |  |  |
| git grep | 19.5 ms | 18.4 ms–20.7 ms | 9 |  |  |
| **vepo grep (cold index)** | 15.3 ms | 13.8 ms–16.3 ms | 9 |  | index directory deleted before each iteration |
| vepo grep (warm index) | 15.4 ms | 14.8 ms–18.9 ms | 9 |  | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 9.3 ms | 8.9 ms–10.6 ms | 9 |  |  |
| git merge-tree + commit-tree + branch | 28.4 ms | 27.9 ms–29.6 ms | 9 |  | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 33.3 ms | 30.5 ms–36.0 ms | 9 |  |  |
| jj new A B | 67.0 ms | 63.6 ms–71.0 ms | 9 |  |  |
| vepo compose | 11.6 ms | 8.9 ms–12.8 ms | 9 |  |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 43.5 ms | 35.9 ms–46.1 ms | 9 |  |  |
| **vepo land** | 36.7 ms | 32.2 ms–37.8 ms | 9 |  |  |

## vue

`https://github.com/vuejs/core` at fixture HEAD `59bf32ff3e44` (pinned upstream commit not recorded) (705 tracked files). Apple M4, macOS-15.8.3-arm64-arm-64bit-Mach-O. 5 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 9.3, 8.2, 7.1.

Tools: vepo `vepo 0.1.0`, git `git version 2.53.0`, jj `jj 0.48.0`, worktrunk `wt v0.84.0`, ripgrep `ripgrep 15.2.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 31.8 ms | 30.3 ms–35.3 ms | 5 |  |  |
| git worktree | 189.2 ms | 183.9 ms–190.8 ms | 5 |  | tracked files only; no dependencies in the new worktree |
| jj | 143.2 ms | 140.6 ms–145.2 ms | 5 |  |  |
| **vepo** | 18.2 ms | 17.7 ms–20.1 ms | 5 |  |  |

### Switch to line A, test, switch to line B, test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 2.63 s | 2.62 s–2.64 s | 5 |  |  |
| git worktree (already open) | 2.63 s | 2.60 s–2.71 s | 5 |  | worktrees and their dependencies created before timing |
| jj | 2.83 s | 2.79 s–2.86 s | 5 |  |  |
| vepo run | 2.71 s | 2.65 s–2.77 s | 5 |  |  |
| **vepo slot (already open)** | 2.58 s | 2.55 s–2.64 s | 5 |  | slots created before timing |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 2.14 s | 2.02 s–2.55 s | 5 |  | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 3.43 s | 3.34 s–3.70 s | 5 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 284.8 ms | 260.3 ms–346.4 ms | 5 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 145.8 ms | 113.2 ms–147.8 ms | 5 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 10.0 ms | 8.9 ms–10.9 ms | 5 |  | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 7.04 s | 6.98 s–7.13 s | 5 |  | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 13.31 s | 13.03 s–13.76 s | 5 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 939.0 ms | 899.0 ms–944.4 ms | 5 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 461.6 ms | 444.3 ms–477.3 ms | 5 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 34.0 ms | 31.9 ms–40.6 ms | 5 |  | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 27.04 s | 26.68 s–28.94 s | 5 |  | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 58.41 s | 57.11 s–60.87 s | 5 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 3.78 s | 3.62 s–4.29 s | 5 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 2.02 s | 1.83 s–2.15 s | 5 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 155.0 ms | 141.2 ms–158.4 ms | 5 |  | lines of work that are edited without a checkout |

### Edit, then run the tests

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 1.28 s | 1.24 s–1.37 s | 5 |  |  |
| vepo edit + run | 1.32 s | 1.31 s–1.44 s | 5 |  |  |
| **vepo slot (already open)** | 1.27 s | 1.23 s–1.30 s | 5 |  |  |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 32.4 ms | 31.8 ms–34.0 ms | 7 |  |  |
| git grep | 15.2 ms | 15.1 ms–16.2 ms | 7 |  |  |
| vepo grep (cold index) | 14.3 ms | 13.7 ms–16.0 ms | 7 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 9.3 ms | 8.9 ms–10.4 ms | 7 |  | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 32.7 ms | 31.4 ms–33.2 ms | 7 |  |  |
| git grep | 25.2 ms | 24.7 ms–25.5 ms | 7 |  |  |
| vepo grep (cold index) | 14.9 ms | 13.9 ms–15.6 ms | 7 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 11.4 ms | 10.9 ms–12.0 ms | 7 |  | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git merge-tree (no checkout) | 10.3 ms | 9.3 ms–11.5 ms | 5 |  |  |
| git merge-tree + commit-tree + branch | 28.6 ms | 26.9 ms–29.4 ms | 5 |  | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 35.5 ms | 33.6 ms–40.1 ms | 5 |  |  |
| jj new A B | 76.1 ms | 67.2 ms–81.5 ms | 5 |  |  |
| **vepo compose** | 9.2 ms | 8.6 ms–10.2 ms | 5 |  |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 42.2 ms | 39.2 ms–54.0 ms | 5 |  |  |
| **vepo land** | 36.9 ms | 35.0 ms–47.8 ms | 5 |  |  |
