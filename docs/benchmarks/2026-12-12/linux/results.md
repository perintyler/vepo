> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: load average 3.6 at start on 6 cores (above half the cores) [linux.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - requests: no tier recorded (predates tiers), not proof [requests.json]
> - requests: no vepo revision recorded (meta.binary from `vepo --version`) [requests.json]
> - vue: no tier recorded (predates tiers), not proof [vue.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue.json]


## linux

`https://github.com/torvalds/linux` at fixture HEAD `c7e6e95444f8` (pinned upstream commit not recorded) (97,402 tracked files). aarch64, Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. 3 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 3.6, 3.9, 4.0.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0`, worktrunk `wt 0.84.0`, ripgrep `ripgrep 14.1.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 84.2 ms | 70.0 ms–184.2 ms | 3 |  |  |
| git worktree | 6.50 s | 6.03 s–6.63 s | 3 |  | tracked files only; no dependencies in the new worktree |
| jj | 1.58 s | 1.23 s–3.56 s | 3 |  |  |
| **vepo** | 36.8 ms | 5.5 ms–39.9 ms | 3 |  |  |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 6.85 s | 6.69 s–7.15 s | 3 |  | sequential; deps: none |
| Worktrunk | 9.80 s | 8.74 s–11.14 s | 3 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 1.98 s | 1.57 s–2.15 s | 3 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 154.1 ms | 142.4 ms–173.1 ms | 3 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 1.1 ms | 1.0 ms–1.4 ms | 3 |  | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 58.12 s | 49.14 s–81.76 s | 3 |  | sequential; deps: none |
| Worktrunk | 63.30 s | 53.37 s–82.25 s | 3 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 11.84 s | 9.57 s–14.08 s | 3 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 886.2 ms | 788.3 ms–1.57 s | 3 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 5.8 ms | 5.5 ms–10.1 ms | 3 |  | lines of work that are edited without a checkout |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 1.32 s | 1.27 s–1.61 s | 3 |  |  |
| git grep | 575.6 ms | 459.5 ms–675.1 ms | 3 |  |  |
| vepo grep (cold index) | 322.5 ms | 322.4 ms–553.9 ms | 3 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 45.7 ms | 43.2 ms–46.1 ms | 3 |  | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 748.2 ms | 562.8 ms–1.23 s | 3 |  |  |
| git grep | 1.80 s | 1.36 s–2.08 s | 3 |  |  |
| vepo grep (cold index) | 1.08 s | 248.7 ms–1.26 s | 3 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 79.8 ms | 75.5 ms–81.8 ms | 3 |  | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 2.0 ms | 1.6 ms–2.1 ms | 3 |  |  |
| git merge-tree + commit-tree + branch | 2.8 ms | 2.6 ms–3.0 ms | 3 |  | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 160.8 ms | 135.2 ms–183.6 ms | 3 |  |  |
| jj new A B | 246.7 ms | 204.0 ms–261.2 ms | 3 |  |  |
| vepo compose | 3.1 ms | 2.5 ms–4.1 ms | 3 |  |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 139.5 ms | 123.7 ms–176.0 ms | 3 |  |  |
| **vepo land** | 73.7 ms | 70.0 ms–74.0 ms | 3 |  |  |

## requests

`https://github.com/psf/requests` at fixture HEAD `76dfda3dbbe3` (pinned upstream commit not recorded) (130 tracked files). aarch64, Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 2.0, 3.1, 4.2.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0`, worktrunk `wt 0.84.0`, ripgrep `ripgrep 14.1.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 3.9 ms | 2.9 ms–4.7 ms | 7 |  |  |
| git worktree | 21.8 ms | 21.2 ms–26.2 ms | 7 |  | tracked files only; no dependencies in the new worktree |
| jj | 39.0 ms | 34.7 ms–46.9 ms | 7 |  |  |
| **vepo** | 3.0 ms | 2.8 ms–3.1 ms | 7 |  |  |

### Switch to line A, test, switch to line B, test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 224.1 ms | 218.6 ms–267.1 ms | 7 |  |  |
| git worktree (already open) | 224.2 ms | 219.0 ms–224.6 ms | 7 |  | worktrees and their dependencies created before timing |
| jj | 289.9 ms | 264.4 ms–307.3 ms | 7 |  |  |
| vepo run | 301.2 ms | 278.3 ms–356.4 ms | 7 |  |  |
| **vepo slot (already open)** | 222.9 ms | 214.0 ms–242.1 ms | 7 |  | slots created before timing |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 12.5 ms | 11.6 ms–13.4 ms | 7 |  | sequential; deps: ln -s {main}/.venv .venv |
| Worktrunk | 71.5 ms | 68.3 ms–74.3 ms | 7 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 7.8 ms | 7.8 ms–8.9 ms | 7 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 2.9 ms | 2.4 ms–5.5 ms | 7 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 0.9 ms | 0.9 ms–0.9 ms | 7 |  | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 46.7 ms | 45.9 ms–50.3 ms | 7 |  | sequential; deps: ln -s {main}/.venv .venv |
| Worktrunk | 275.8 ms | 244.3 ms–286.2 ms | 7 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 30.2 ms | 29.8 ms–32.6 ms | 7 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 19.9 ms | 14.5 ms–22.7 ms | 7 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 4.9 ms | 4.1 ms–5.5 ms | 7 |  | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 197.2 ms | 192.2 ms–227.0 ms | 7 |  | sequential; deps: ln -s {main}/.venv .venv |
| Worktrunk | 1.08 s | 981.5 ms–1.18 s | 7 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 162.8 ms | 125.8 ms–172.3 ms | 7 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 84.9 ms | 68.5 ms–88.5 ms | 7 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 18.9 ms | 16.1 ms–43.8 ms | 7 |  | lines of work that are edited without a checkout |

### Edit, then run the tests

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 112.5 ms | 104.3 ms–112.9 ms | 7 |  |  |
| vepo edit + run | 136.6 ms | 135.5 ms–143.7 ms | 7 |  |  |
| **vepo slot (already open)** | 108.1 ms | 105.8 ms–112.4 ms | 7 |  |  |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 5.9 ms | 3.9 ms–6.3 ms | 9 |  |  |
| **git grep** | 1.3 ms | 1.2 ms–2.5 ms | 9 |  |  |
| vepo grep (cold index) | 2.2 ms | 2.1 ms–3.1 ms | 9 |  | index directory deleted before each iteration |
| vepo grep (warm index) | 2.0 ms | 1.9 ms–2.2 ms | 9 |  | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 6.0 ms | 2.5 ms–6.4 ms | 9 |  |  |
| git grep | 14.1 ms | 13.9 ms–14.8 ms | 9 |  |  |
| vepo grep (cold index) | 2.5 ms | 2.3 ms–2.8 ms | 9 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 2.2 ms | 2.1 ms–2.8 ms | 9 |  | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 1.4 ms | 1.3 ms–1.5 ms | 7 |  |  |
| git merge-tree + commit-tree + branch | 2.4 ms | 2.2 ms–2.7 ms | 7 |  | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 5.4 ms | 4.4 ms–6.3 ms | 7 |  |  |
| jj new A B | 24.4 ms | 22.6 ms–25.0 ms | 7 |  |  |
| vepo compose | 1.6 ms | 1.4 ms–1.7 ms | 7 |  |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git switch + merge --ff-only** | 2.8 ms | 2.6 ms–3.0 ms | 7 |  |  |
| vepo land | 3.5 ms | 3.2 ms–3.6 ms | 7 |  |  |

## vue

`https://github.com/vuejs/core` at fixture HEAD `c38f697f1784` (pinned upstream commit not recorded) (705 tracked files). aarch64, Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. 5 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 2.0, 2.9, 4.0.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0`, worktrunk `wt 0.84.0`, ripgrep `ripgrep 14.1.0`, mergiraf `mergiraf 0.20.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 3.5 ms | 3.3 ms–3.9 ms | 5 |  |  |
| git worktree | 43.8 ms | 40.9 ms–45.8 ms | 5 |  | tracked files only; no dependencies in the new worktree |
| jj | 37.9 ms | 35.6 ms–40.9 ms | 5 |  |  |
| **vepo** | 2.6 ms | 2.5 ms–2.9 ms | 5 |  |  |

### Switch to line A, test, switch to line B, test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 2.77 s | 2.75 s–2.95 s | 5 |  |  |
| git worktree (already open) | 2.87 s | 2.69 s–2.95 s | 5 |  | worktrees and their dependencies created before timing |
| jj | 2.85 s | 2.82 s–3.39 s | 5 |  |  |
| vepo run | 2.76 s | 2.72 s–3.08 s | 5 |  |  |
| **vepo slot (already open)** | 2.74 s | 2.69 s–2.77 s | 5 |  | slots created before timing |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 698.5 ms | 619.8 ms–748.4 ms | 5 |  | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 404.5 ms | 394.0 ms–435.2 ms | 5 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 41.6 ms | 37.1 ms–50.6 ms | 5 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 18.3 ms | 14.7 ms–18.6 ms | 5 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 1.0 ms | 1.0 ms–1.2 ms | 5 |  | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 2.51 s | 2.42 s–2.74 s | 5 |  | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 1.90 s | 1.57 s–2.56 s | 5 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 168.5 ms | 154.3 ms–288.4 ms | 5 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 61.2 ms | 60.0 ms–68.3 ms | 5 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 5.0 ms | 4.0 ms–5.3 ms | 5 |  | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 12.13 s | 10.73 s–13.64 s | 5 |  | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| Worktrunk | 8.36 s | 7.54 s–8.59 s | 5 |  | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 623.4 ms | 573.4 ms–725.4 ms | 5 |  | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 306.4 ms | 262.1 ms–541.5 ms | 5 |  | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 21.0 ms | 17.5 ms–65.1 ms | 5 |  | lines of work that are edited without a checkout |

### Edit, then run the tests

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 1.63 s | 1.41 s–1.89 s | 5 |  |  |
| vepo edit + run | 1.76 s | 1.55 s–2.23 s | 5 |  |  |
| vepo slot (already open) | 1.66 s | 1.49 s–1.85 s | 5 |  |  |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 5.9 ms | 5.2 ms–6.8 ms | 9 |  |  |
| git grep | 1.9 ms | 1.8 ms–2.1 ms | 9 |  |  |
| vepo grep (cold index) | 3.7 ms | 3.2 ms–4.4 ms | 9 |  | index directory deleted before each iteration |
| **vepo grep (warm index)** | 1.7 ms | 1.6 ms–1.8 ms | 9 |  | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 7.6 ms | 6.6 ms–8.9 ms | 9 |  |  |
| git grep | 13.4 ms | 12.8 ms–14.3 ms | 9 |  |  |
| **vepo grep (cold index)** | 3.9 ms | 3.2 ms–4.7 ms | 9 |  | index directory deleted before each iteration |
| vepo grep (warm index) | 4.1 ms | 3.5 ms–4.6 ms | 9 |  | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 1.2 ms | 1.1 ms–1.8 ms | 5 |  |  |
| git merge-tree + commit-tree + branch | 2.5 ms | 2.2 ms–4.3 ms | 5 |  | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 6.4 ms | 6.0 ms–10.3 ms | 5 |  |  |
| jj new A B | 24.6 ms | 21.7 ms–32.1 ms | 5 |  |  |
| vepo compose | 1.9 ms | 1.6 ms–3.1 ms | 5 |  |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 8.2 ms | 5.7 ms–9.5 ms | 5 |  |  |
| **vepo land** | 6.0 ms | 4.9 ms–10.1 ms | 5 |  |  |
