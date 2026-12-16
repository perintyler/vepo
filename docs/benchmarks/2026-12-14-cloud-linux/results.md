> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - linux: no tier recorded (predates tiers), not proof [linux/results.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux/results.json]
> - requests, vue: load average 1.5 at start on 2 cores (above half the cores) [small/results.json]
> - requests, vue: no tier recorded (predates tiers), not proof [small/results.json]
> - requests, vue: no vepo revision recorded (meta.binary from `vepo --version`) [small/results.json]


## linux

`https://github.com/torvalds/linux` at fixture HEAD `c7e6e95444f8` (pinned upstream commit not recorded) (97,402 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 5 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 0.1, 0.7, 1.0.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, worktrunk `wt v0.85.1`, clove `clove 0.1.50`, ripgrep `ripgrep 14.1.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 127.5 ms | 124.5 ms–134.6 ms | 5 | 0.0 MB |  |
| git worktree | 5.26 s | 5.10 s–5.86 s | 5 | 1948.0 MB | tracked files only; no dependencies in the new worktree |
| git worktree (sparse: lib/) | 296.3 ms | 270.0 ms–395.6 ms | 5 | 24.6 MB | cone-mode sparse checkout of lib/ only |
| clove | 806.8 ms | 785.3 ms–918.8 ms | 5 | 22.0 MB | golden image built before timing (clove init) |
| jj | 867.2 ms | 855.8 ms–901.6 ms | 5 | 0.1 MB |  |
| **vepo** | 8.1 ms | 7.8 ms–8.4 ms | 5 | 0.1 MB |  |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 5.87 s | 5.35 s–6.36 s | 5 | 1948.0 MB | sequential; deps: none |
| git worktree (sparse: lib/) | 378.4 ms | 340.0 ms–425.6 ms | 5 | 24.6 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| clove | 519.6 ms | 502.7 ms–704.0 ms | 5 | 22.0 MB | clove new from a golden image built before timing (clove init) |
| Worktrunk | 5.91 s | 5.50 s–6.43 s | 5 | 1948.0 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 3.95 s | 3.48 s–4.51 s | 5 | 1948.3 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 312.2 ms | 300.8 ms–328.1 ms | 5 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 3.4 ms | 3.2 ms–3.5 ms | 5 | 0.0 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 23.44 s | 22.97 s–24.99 s | 5 | 7791.9 MB | sequential; deps: none |
| git worktree (sparse: lib/) | 801.2 ms | 761.7 ms–1.00 s | 5 | 98.3 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| clove | 2.27 s | 2.14 s–2.41 s | 5 | 89.4 MB | clove new from a golden image built before timing (clove init) |
| Worktrunk | 22.68 s | 21.49 s–23.67 s | 5 | 7796.4 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 15.75 s | 15.46 s–18.51 s | 5 | 7793.0 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 1.42 s | 1.38 s–1.48 s | 5 | 0.2 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 14.5 ms | 13.1 ms–16.5 ms | 5 | 0.1 MB | lines of work that are edited without a checkout |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 449.3 ms | 435.7 ms–472.7 ms | 5 | 0.0 MB |  |
| git grep | 598.4 ms | 565.1 ms–630.5 ms | 5 | 0.0 MB |  |
| vepo grep (cold index) | 632.5 ms | 606.9 ms–690.1 ms | 5 | 0.0 MB | index directory deleted before each iteration |
| **vepo grep (warm index)** | 83.6 ms | 82.9 ms–87.0 ms | 5 | 0.0 MB | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 440.1 ms | 436.6 ms–458.1 ms | 5 | 0.0 MB |  |
| git grep | 3.68 s | 3.64 s–3.70 s | 5 | 0.0 MB |  |
| vepo grep (cold index) | 623.0 ms | 586.2 ms–699.2 ms | 5 | 0.0 MB | index directory deleted before each iteration |
| **vepo grep (warm index)** | 181.3 ms | 175.8 ms–191.7 ms | 5 | 0.0 MB | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 3.2 ms | 3.1 ms–3.8 ms | 5 | 0.0 MB |  |
| git merge-tree + commit-tree + branch | 6.9 ms | 6.7 ms–8.2 ms | 5 | 0.0 MB | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 380.6 ms | 353.7 ms–403.0 ms | 5 | 0.0 MB |  |
| jj new A B | 495.7 ms | 483.1 ms–529.5 ms | 5 | 0.0 MB |  |
| vepo compose | 5.9 ms | 5.7 ms–6.4 ms | 5 | 0.0 MB |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 273.1 ms | 268.7 ms–278.7 ms | 5 | 0.0 MB |  |
| **vepo land** | 133.8 ms | 128.2 ms–137.2 ms | 5 | 0.0 MB |  |

## requests

`https://github.com/psf/requests` at fixture HEAD `76dfda3dbbe3` (pinned upstream commit not recorded) (130 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 1.5, 1.0, 0.4.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, worktrunk `wt v0.85.1`, clove `clove 0.1.50`, ripgrep `ripgrep 14.1.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 8.1 ms | 7.8 ms–8.8 ms | 7 | 0.0 MB |  |
| git worktree | 34.6 ms | 33.9 ms–36.3 ms | 7 | 5.0 MB | tracked files only; no dependencies in the new worktree |
| clove | 77.9 ms | 70.5 ms–83.2 ms | 7 | 0.7 MB | golden image built before timing (clove init) |
| jj | 36.3 ms | 35.1 ms–37.2 ms | 7 | 0.1 MB |  |
| vepo | 8.7 ms | 8.5 ms–9.0 ms | 7 | 0.1 MB |  |

### Switch to line A, test, switch to line B, test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 473.8 ms | 466.2 ms–478.1 ms | 7 | 0.0 MB |  |
| **git worktree (already open)** | 453.4 ms | 446.1 ms–467.2 ms | 7 | 0.0 MB | worktrees and their dependencies created before timing |
| jj | 513.9 ms | 505.7 ms–587.8 ms | 7 | 0.1 MB |  |
| vepo run | 1.21 s | 1.12 s–1.34 s | 7 | 0.0 MB |  |
| vepo slot (already open) | 464.9 ms | 453.8 ms–508.8 ms | 7 | 0.0 MB | slots created before timing |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 19.1 ms | 18.2 ms–19.4 ms | 7 | 4.9 MB | sequential; deps: ln -s {main}/.venv .venv |
| clove | failed | | 0 | | [Errno 2] No such file or directory: '.venv/bin/python' |
| Worktrunk | 88.0 ms | 85.4 ms–92.0 ms | 7 | 28.2 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 14.2 ms | 14.1 ms–14.9 ms | 7 | 5.0 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 7.7 ms | 7.6 ms–8.0 ms | 7 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 3.1 ms | 3.0 ms–3.8 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 71.7 ms | 69.1 ms–77.6 ms | 7 | 19.8 MB | sequential; deps: ln -s {main}/.venv .venv |
| clove | failed | | 0 | | [Errno 2] No such file or directory: '.venv/bin/python' |
| Worktrunk | 382.3 ms | 325.8 ms–393.3 ms | 7 | 112.9 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 55.4 ms | 54.0 ms–57.7 ms | 7 | 20.0 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 28.1 ms | 27.6 ms–29.8 ms | 7 | 0.2 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 12.4 ms | 11.4 ms–15.2 ms | 7 | 0.1 MB | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 309.5 ms | 289.5 ms–315.3 ms | 7 | 79.1 MB | sequential; deps: ln -s {main}/.venv .venv |
| clove | failed | | 0 | | [Errno 2] No such file or directory: '.venv/bin/python' |
| Worktrunk | 1.52 s | 1.41 s–1.53 s | 7 | 451.7 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 234.1 ms | 222.4 ms–247.6 ms | 7 | 79.6 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 118.5 ms | 107.9 ms–134.8 ms | 7 | 0.2 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 50.8 ms | 49.0 ms–64.2 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Edit, then run the tests

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 225.6 ms | 223.0 ms–232.0 ms | 7 | 0.0 MB |  |
| vepo edit + run | 550.1 ms | 548.0 ms–559.5 ms | 7 | 0.0 MB |  |
| vepo slot (already open) | 230.8 ms | 227.7 ms–234.0 ms | 7 | 0.0 MB |  |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 6.1 ms | 6.0 ms–6.6 ms | 7 | 0.0 MB |  |
| **git grep** | 4.2 ms | 3.8 ms–4.4 ms | 7 | 0.0 MB |  |
| vepo grep (cold index) | 5.8 ms | 5.6 ms–6.2 ms | 7 | 0.0 MB | index directory deleted before each iteration |
| vepo grep (warm index) | 4.3 ms | 4.3 ms–4.5 ms | 7 | 0.0 MB | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 6.2 ms | 6.1 ms–6.2 ms | 7 | 0.0 MB |  |
| git grep | 25.3 ms | 25.0 ms–25.9 ms | 7 | 0.0 MB |  |
| vepo grep (cold index) | 6.4 ms | 6.2 ms–6.6 ms | 7 | 0.0 MB | index directory deleted before each iteration |
| **vepo grep (warm index)** | 4.7 ms | 4.6 ms–4.7 ms | 7 | 0.0 MB | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 2.9 ms | 2.8 ms–2.9 ms | 7 | 0.0 MB |  |
| git merge-tree + commit-tree + branch | 6.3 ms | 6.2 ms–6.5 ms | 7 | 0.0 MB | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 7.9 ms | 7.9 ms–8.1 ms | 7 | 0.0 MB |  |
| jj new A B | 23.0 ms | 22.2 ms–23.3 ms | 7 | 0.0 MB |  |
| vepo compose | 3.6 ms | 3.5 ms–3.6 ms | 7 | 0.0 MB |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git switch + merge --ff-only** | 8.2 ms | 8.0 ms–8.3 ms | 7 | 0.0 MB |  |
| vepo land | 8.9 ms | 8.6 ms–9.1 ms | 7 | 0.0 MB |  |

## vue

`https://github.com/vuejs/core` at fixture HEAD `c38f697f1784` (pinned upstream commit not recorded) (705 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 1.5, 1.0, 0.4.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, worktrunk `wt v0.85.1`, clove `clove 0.1.50`, ripgrep `ripgrep 14.1.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### Start a line of work and record one edit

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 9.2 ms | 8.9 ms–10.4 ms | 7 | 0.0 MB |  |
| git worktree | 61.4 ms | 60.2 ms–62.3 ms | 7 | 9.2 MB | tracked files only; no dependencies in the new worktree |
| clove | 82.4 ms | 81.5 ms–88.1 ms | 3 | 1.4 MB | golden image built before timing (clove init) (2 failed iterations) |
| jj | 43.9 ms | 41.5 ms–44.7 ms | 7 | 0.1 MB |  |
| **vepo** | 7.9 ms | 7.6 ms–8.0 ms | 7 | 0.1 MB |  |

### Switch to line A, test, switch to line B, test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 3.96 s | 3.82 s–4.15 s | 7 | 0.0 MB |  |
| git worktree (already open) | 3.86 s | 3.76 s–4.01 s | 7 | 0.0 MB | worktrees and their dependencies created before timing |
| jj | 3.88 s | 3.77 s–4.08 s | 7 | 0.1 MB |  |
| **vepo run** | 3.84 s | 3.75 s–4.13 s | 7 | 0.0 MB |  |
| vepo slot (already open) | 4.06 s | 3.94 s–4.09 s | 7 | 0.0 MB | slots created before timing |

### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 666.0 ms | 645.1 ms–741.4 ms | 7 | 28.5 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| clove | failed | | 0 | | clove new s0 --base main --no-fetch --no-cd --json (cwd=/root/vepo-bench-out/small/work/vue/clove-open1/vue) rc=1 |
| Worktrunk | 498.1 ms | 472.7 ms–517.4 ms | 7 | 424.2 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 97.5 ms | 90.3 ms–137.6 ms | 7 | 12.3 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 65.6 ms | 63.4 ms–69.9 ms | 7 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 3.0 ms | 2.8 ms–3.3 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 2.93 s | 2.79 s–3.02 s | 7 | 113.8 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| clove | failed | | 0 | | clove new s0 --base main --no-fetch --no-cd --json (cwd=/root/vepo-bench-out/small/work/vue/clove-open4/vue) rc=1 |
| Worktrunk | 2.49 s | 2.27 s–2.82 s | 7 | 1696.9 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 386.8 ms | 352.5 ms–438.5 ms | 7 | 49.3 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 282.7 ms | 263.4 ms–285.3 ms | 7 | 0.2 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 14.4 ms | 12.7 ms–18.6 ms | 7 | 0.1 MB | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 11.62 s | 10.98 s–11.74 s | 7 | 455.2 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| clove | 1.17 s | 1.14 s–1.21 s | 2 | 27.0 MB | clove new from a golden image built before timing (clove init) (2 failed iterations) |
| Worktrunk | 12.14 s | 11.77 s–12.40 s | 7 | 6787.5 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 1.45 s | 1.43 s–1.67 s | 7 | 196.6 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 1.15 s | 1.06 s–1.16 s | 7 | 0.2 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 53.4 ms | 46.9 ms–61.6 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Edit, then run the tests

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 1.87 s | 1.85 s–1.93 s | 7 | 0.0 MB |  |
| vepo edit + run | 1.85 s | 1.84 s–1.97 s | 7 | 0.0 MB |  |
| **vepo slot (already open)** | 1.84 s | 1.81 s–1.89 s | 7 | 0.0 MB |  |

### Search (literal)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| ripgrep | 8.7 ms | 8.4 ms–8.8 ms | 7 | 0.0 MB |  |
| git grep | 6.4 ms | 6.2 ms–7.0 ms | 7 | 0.0 MB |  |
| vepo grep (cold index) | 14.4 ms | 9.0 ms–15.0 ms | 7 | 0.0 MB | index directory deleted before each iteration |
| **vepo grep (warm index)** | 5.2 ms | 5.0 ms–5.5 ms | 7 | 0.0 MB | index built before timing |

### Search (regex)

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **ripgrep** | 8.8 ms | 8.7 ms–9.7 ms | 7 | 0.0 MB |  |
| git grep | 46.1 ms | 45.4 ms–48.7 ms | 7 | 0.0 MB |  |
| vepo grep (cold index) | 12.5 ms | 9.2 ms–13.1 ms | 7 | 0.0 MB | index directory deleted before each iteration |
| vepo grep (warm index) | 9.7 ms | 9.6 ms–10.0 ms | 7 | 0.0 MB | index built before timing |

### Combine two lines of work

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git merge-tree (no checkout)** | 2.5 ms | 2.4 ms–2.7 ms | 7 | 0.0 MB |  |
| git merge-tree + commit-tree + branch | 6.0 ms | 5.8 ms–6.6 ms | 7 | 0.0 MB | same output as `vepo compose --as`: a named, reusable result |
| git merge (single checkout) | 9.2 ms | 9.1 ms–10.3 ms | 7 | 0.0 MB |  |
| jj new A B | 21.6 ms | 21.1 ms–25.4 ms | 7 | 0.0 MB |  |
| vepo compose | 3.4 ms | 3.3 ms–3.5 ms | 7 | 0.0 MB |  |

### Land one line of work on main

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git switch + merge --ff-only | 10.5 ms | 9.7 ms–11.1 ms | 7 | 0.0 MB |  |
| **vepo land** | 9.9 ms | 9.7 ms–10.4 ms | 7 | 0.0 MB |  |

### Switch between lines with different lockfiles and test

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) + pnpm install | 5.03 s | 4.80 s–5.18 s | 7 | 0.0 MB | `pnpm install --offline --frozen-lockfile` after each switch |
| git worktree (already open) | 4.08 s | 3.91 s–4.27 s | 7 | 0.0 MB | line B's worktree and its install created before timing |
| vepo run | 4.03 s | 3.83 s–4.28 s | 7 | 0.0 MB |  |
| **vepo slot (already open)** | 3.98 s | 3.84 s–4.21 s | 7 | 0.0 MB | slots (with each line's dependencies) created before timing |
