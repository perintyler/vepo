
## vue

`https://github.com/vuejs/core` at `c38f697f1784` (705 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 2.0, 2.9, 2.1.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, worktrunk `wt v0.85.1`, clove `clove 0.1.50`, ripgrep `ripgrep 14.1.0`


### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 880.5 ms | 817.2 ms–903.5 ms | 7 | 0.0 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| clove | 67.5 ms | 65.1 ms–74.7 ms | 7 | 0.0 MB | clove new from a golden image built before timing (clove init) |
| Worktrunk | 601.9 ms | 565.1 ms–702.5 ms | 7 | 28.7 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 53.6 ms | 52.1 ms–55.8 ms | 7 | 0.0 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 24.5 ms | 23.9 ms–26.4 ms | 7 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 3.4 ms | 3.0 ms–3.5 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 3.59 s | 3.46 s–3.76 s | 7 | 49.7 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| clove | 296.1 ms | 282.1 ms–304.6 ms | 7 | 0.0 MB | clove new from a golden image built before timing (clove init) |
| Worktrunk | 2.49 s | 2.48 s–2.72 s | 7 | 118.6 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 221.6 ms | 209.7 ms–229.5 ms | 7 | 0.0 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 106.8 ms | 99.5 ms–115.6 ms | 7 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 13.3 ms | 11.4 ms–14.5 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

### Open 16 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 15.11 s | 14.95 s–15.77 s | 7 | 303.4 MB | sequential; deps: pnpm install --offline --frozen-lockfile --config.confirmModulesPurge=false |
| clove | 1.08 s | 1.08 s–1.08 s | 1 | 0.0 MB | clove new from a golden image built before timing (clove init) (2 failed iterations) |
| Worktrunk | 10.71 s | 10.44 s–11.10 s | 7 | 639.4 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 900.5 ms | 890.7 ms–968.8 ms | 7 | 12.9 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 413.8 ms | 405.7 ms–444.0 ms | 7 | 7.8 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 56.4 ms | 49.9 ms–81.9 ms | 7 | 0.0 MB | lines of work that are edited without a checkout |

## linux

`https://github.com/torvalds/linux` at `c7e6e95444f8` (97,402 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 5 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 3.0, 2.9, 2.4.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, worktrunk `wt v0.85.1`, clove `clove 0.1.50`, ripgrep `ripgrep 14.1.0`


### Open 1 runnable directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 6.85 s | 6.58 s–7.30 s | 5 | 1950.1 MB | sequential; deps: none |
| git worktree (sparse: lib/) | 343.6 ms | 289.7 ms–434.3 ms | 5 | -6.1 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| clove | 716.2 ms | 710.7 ms–784.9 ms | 5 | 0.0 MB | clove new from a golden image built before timing (clove init) |
| Worktrunk | 7.18 s | 6.50 s–7.83 s | 5 | 1922.5 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 2.78 s | 2.63 s–2.97 s | 5 | 148.5 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 277.1 ms | 270.8 ms–291.8 ms | 5 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 3.1 ms | 3.0 ms–3.1 ms | 5 | 0.0 MB | lines of work that are edited without a checkout |

### Open 4 runnable directories

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git worktree | 28.25 s | 27.39 s–28.74 s | 5 | 7875.3 MB | sequential; deps: none |
| git worktree (sparse: lib/) | 906.5 ms | 782.0 ms–957.5 ms | 5 | 2.0 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| clove | 2.12 s | 1.99 s–2.25 s | 5 | 0.0 MB | clove new from a golden image built before timing (clove init) |
| Worktrunk | 28.64 s | 27.29 s–29.53 s | 5 | 7840.1 MB | wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv) |
| vepo slot (cold pool) | 10.83 s | 10.65 s–11.39 s | 5 | 637.6 MB | sequential; pool deleted before each iteration |
| vepo slot (warm pool) | 1.34 s | 1.27 s–1.37 s | 5 | 0.0 MB | sequential; slots released by the previous iteration are reused |
| **vepo new (no directory)** | 15.1 ms | 14.9 ms–16.5 ms | 5 | 0.0 MB | lines of work that are edited without a checkout |
