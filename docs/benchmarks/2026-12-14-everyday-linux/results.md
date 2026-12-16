> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - vue: no tier recorded (predates tiers), not proof [vue.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - chromium: no tier recorded (predates tiers), not proof [chromium.json]
> - chromium: no vepo revision recorded (meta.binary from `vepo --version`) [chromium.json]


## vue

`https://github.com/vuejs/core` at fixture HEAD `c38f697f1784` (pinned upstream commit not recorded) (705 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 0.5, 0.9, 1.1.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, watchman `4.9.0`, ripgrep `ripgrep 14.1.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### status: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 3.3 ms | 3.2 ms–3.5 ms | 7 | 0.0 MB | defaults: lstat of every tracked file, readdir of every directory |
| git (tuned) | 23.1 ms | 22.8 ms–23.4 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook, untracked cache, index v4: asks the monitor what changed since the last command |
| jj | 15.9 ms | 15.0 ms–16.6 ms | 7 | 0.0 MB | defaults: snapshots the working copy (stat of every tracked file) on every command |
| jj (watchman) | 13.0 ms | 12.9 ms–13.1 ms | 7 | 0.0 MB | fsmonitor.backend = watchman: snapshots only the paths Watchman reports |
| vepo | 4.4 ms | 4.3 ms–4.6 ms | 7 | 0.0 MB | reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths |

### status: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 3.4 ms | 3.2 ms–3.6 ms | 7 | 0.0 MB | defaults: full scan, then diff of the edited files |
| git (tuned) | 22.9 ms | 22.0 ms–24.3 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook: stats only the paths the monitor reports |
| jj | 20.0 ms | 19.1 ms–21.2 ms | 7 | 0.0 MB | defaults: snapshot, then diff of the edited files |
| jj (watchman) | 18.7 ms | 18.2 ms–19.7 ms | 7 | 0.0 MB | fsmonitor.backend = watchman |
| vepo | 4.8 ms | 4.6 ms–5.4 ms | 7 | 0.0 MB | the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store |

### status: cold

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 3.5 ms | 3.2 ms–3.6 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| git (tuned) | 180.5 ms | 173.2 ms–182.3 ms | 7 | 0.0 MB | monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan |
| jj | 16.2 ms | 15.2 ms–16.6 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| jj (watchman) | 172.2 ms | 170.7 ms–174.9 ms | 7 | 0.0 MB | Watchman restarted with no state: full crawl and full snapshot |
| vepo | 4.6 ms | 4.4 ms–4.8 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |

### diff: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 2.2 ms | 2.2 ms–2.3 ms | 7 | 0.0 MB | defaults: lstat of every tracked file, readdir of every directory |
| git (tuned) | 21.9 ms | 21.1 ms–22.3 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook, untracked cache, index v4: asks the monitor what changed since the last command |
| jj | 16.0 ms | 15.5 ms–16.4 ms | 7 | 0.0 MB | defaults: snapshots the working copy (stat of every tracked file) on every command |
| jj (watchman) | 14.0 ms | 13.4 ms–14.3 ms | 7 | 0.0 MB | fsmonitor.backend = watchman: snapshots only the paths Watchman reports |
| vepo | 2.9 ms | 2.7 ms–2.9 ms | 7 | 0.0 MB | reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths |

### diff: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 14.5 ms | 13.6 ms–14.6 ms | 7 | 0.0 MB | defaults: full scan, then diff of the edited files |
| git (tuned) | 34.0 ms | 33.4 ms–34.1 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook: stats only the paths the monitor reports |
| jj | 44.1 ms | 41.8 ms–44.8 ms | 7 | 0.0 MB | defaults: snapshot, then diff of the edited files |
| jj (watchman) | 39.8 ms | 38.9 ms–40.7 ms | 7 | 0.0 MB | fsmonitor.backend = watchman |
| vepo | 25.3 ms | 24.7 ms–25.5 ms | 7 | 0.0 MB | the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store |

### diff: cold

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 2.3 ms | 2.2 ms–2.5 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| git (tuned) | 174.0 ms | 164.9 ms–180.4 ms | 7 | 0.0 MB | monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan |
| jj | 17.2 ms | 16.1 ms–17.7 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| jj (watchman) | 170.8 ms | 169.8 ms–179.4 ms | 7 | 0.0 MB | Watchman restarted with no state: full crawl and full snapshot |
| vepo | 3.1 ms | 2.9 ms–3.7 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |

### history: log of a directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 48.8 ms | 48.3 ms–51.0 ms | 7 | 0.0 MB | `git log -- packages/runtime-core`; 2,612 commits of history; defaults, no commit-graph |
| **git (tuned)** | 34.3 ms | 32.6 ms–35.5 ms | 7 | 0.0 MB | packages/runtime-core; commit-graph with changed-path Bloom filters |
| jj | 408.5 ms | 406.2 ms–422.2 ms | 7 | 0.0 MB | `jj log -r ::@ packages/runtime-core`; no history simplification, so merges are listed differently from Git |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### history: log -1 of a file

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 3.9 ms | 3.8 ms–3.9 ms | 7 | 0.0 MB | `git log -1 -- packages/shared/src/general.ts`; 2,612 commits of history; defaults, no commit-graph |
| **git (tuned)** | 2.5 ms | 2.5 ms–2.6 ms | 7 | 0.0 MB | packages/shared/src/general.ts; commit-graph with changed-path Bloom filters |
| jj | 23.8 ms | 23.4 ms–24.2 ms | 7 | 0.0 MB | `jj log -r ::@ -n 1 packages/shared/src/general.ts`; no history simplification, so merges are listed differently from Git |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### history: blame of a large file

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 55.4 ms | 54.2 ms–56.7 ms | 7 | 0.0 MB | `git blame packages/runtime-core/src/renderer.ts`; 2,612 commits of history; defaults, no commit-graph |
| git (tuned) | 76.8 ms | 74.4 ms–79.2 ms | 7 | 0.0 MB | packages/runtime-core/src/renderer.ts, 2,721 lines; commit-graph with changed-path Bloom filters |
| jj | 266.5 ms | 263.2 ms–269.8 ms | 7 | 0.0 MB | `jj file annotate packages/runtime-core/src/renderer.ts` |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### record: 10 edited files

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 9.8 ms | 9.4 ms–9.9 ms | 7 | 0.0 MB | write the files, `git add`, `git commit` |
| git (tuned) | 52.7 ms | 47.9 ms–55.5 ms | 7 | 0.0 MB | the same, with Watchman via Git's fsmonitor hook |
| jj | 33.0 ms | 30.3 ms–37.2 ms | 7 | 0.1 MB | write the files, `jj commit` (snapshot and commit; no staging step) |
| vepo | 26.6 ms | 25.6 ms–26.8 ms | 7 | 0.1 MB | `vepo edit --batch` records the 10 files in a Delta, `vepo land` commits it and updates the checkout |

### in a Slot, git status: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 3.4 ms | 3.1 ms–3.4 ms | 7 | 0.0 MB | default Git configuration |
| git worktree | 3.5 ms | 3.2 ms–3.6 ms | 7 | 0.0 MB | default Git configuration |
| vepo slot (git inside) | 4.3 ms | 4.0 ms–4.4 ms | 7 | 0.0 MB | `vepo slot create`, then the same Git commands inside the Slot directory |

### in a Slot, git status: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 3.5 ms | 3.4 ms–3.6 ms | 7 | 0.0 MB | default Git configuration |
| **git worktree** | 3.5 ms | 3.3 ms–3.5 ms | 7 | 0.0 MB | default Git configuration |
| vepo slot (git inside) | 4.2 ms | 4.0 ms–4.3 ms | 7 | 0.0 MB | files edited inside the Slot; its lease daemon is running |

### in a Slot, git diff: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 2.2 ms | 2.1 ms–2.3 ms | 7 | 0.0 MB | default Git configuration |
| git worktree | 2.3 ms | 2.1 ms–2.4 ms | 7 | 0.0 MB | default Git configuration |
| **vepo slot (git inside)** | 2.2 ms | 2.0 ms–2.3 ms | 7 | 0.0 MB | `vepo slot create`, then the same Git commands inside the Slot directory |

### in a Slot, git diff: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 14.3 ms | 14.1 ms–14.6 ms | 7 | 0.0 MB | default Git configuration |
| **git worktree** | 14.0 ms | 13.8 ms–14.4 ms | 7 | 0.0 MB | default Git configuration |
| vepo slot (git inside) | 16.4 ms | 15.9 ms–16.7 ms | 7 | 0.0 MB | files edited inside the Slot; its lease daemon is running |

## linux

`https://github.com/torvalds/linux` at fixture HEAD `c7e6e95444f8` (pinned upstream commit not recorded) (97,402 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 7 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 0.3, 0.5, 0.9.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, watchman `4.9.0`, ripgrep `ripgrep 14.1.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### status: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 167.7 ms | 152.7 ms–170.7 ms | 7 | 0.0 MB | defaults: lstat of every tracked file, readdir of every directory |
| git (tuned) | 47.8 ms | 42.2 ms–50.5 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook, untracked cache, index v4: asks the monitor what changed since the last command |
| git (tuned, sparse: lib/) | 23.8 ms | 21.7 ms–24.5 ms | 7 | 0.0 MB | cone-mode sparse checkout of lib/ only, sparse index, Watchman via Git's fsmonitor hook |
| jj | 247.4 ms | 237.0 ms–250.6 ms | 7 | 0.0 MB | defaults: snapshots the working copy (stat of every tracked file) on every command |
| jj (watchman) | 41.7 ms | 40.2 ms–43.9 ms | 7 | 0.0 MB | fsmonitor.backend = watchman: snapshots only the paths Watchman reports |
| **vepo** | 4.5 ms | 4.3 ms–4.6 ms | 7 | 0.0 MB | reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths |

### status: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 160.0 ms | 151.7 ms–166.4 ms | 7 | 0.0 MB | defaults: full scan, then diff of the edited files |
| git (tuned) | 46.6 ms | 44.0 ms–47.6 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook: stats only the paths the monitor reports |
| git (tuned, sparse: lib/) | 23.7 ms | 22.4 ms–24.0 ms | 7 | 0.0 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| jj | 259.2 ms | 240.6 ms–261.4 ms | 7 | 0.0 MB | defaults: snapshot, then diff of the edited files |
| jj (watchman) | 49.4 ms | 47.1 ms–52.3 ms | 7 | 0.0 MB | fsmonitor.backend = watchman |
| **vepo** | 4.8 ms | 4.5 ms–5.1 ms | 7 | 0.0 MB | the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store |

### status: cold

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 167.2 ms | 160.2 ms–171.2 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| git (tuned) | 752.8 ms | 714.5 ms–761.5 ms | 7 | 0.0 MB | monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan |
| git (tuned, sparse: lib/) | 45.6 ms | 45.0 ms–47.2 ms | 7 | 0.0 MB | monitor restarted with no state; only the sparse cone is on disk |
| jj | 252.7 ms | 244.5 ms–252.9 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| jj (watchman) | 821.0 ms | 801.6 ms–842.4 ms | 7 | 0.0 MB | Watchman restarted with no state: full crawl and full snapshot |
| **vepo** | 4.8 ms | 4.5 ms–5.0 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |

### diff: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 77.8 ms | 73.0 ms–81.7 ms | 7 | 0.0 MB | defaults: lstat of every tracked file, readdir of every directory |
| git (tuned) | 32.4 ms | 32.4 ms–33.2 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook, untracked cache, index v4: asks the monitor what changed since the last command |
| git (tuned, sparse: lib/) | 20.7 ms | 20.3 ms–21.5 ms | 7 | 0.0 MB | cone-mode sparse checkout of lib/ only, sparse index, Watchman via Git's fsmonitor hook |
| jj | 237.5 ms | 234.6 ms–243.9 ms | 7 | 0.0 MB | defaults: snapshots the working copy (stat of every tracked file) on every command |
| jj (watchman) | 36.1 ms | 35.4 ms–36.7 ms | 7 | 0.0 MB | fsmonitor.backend = watchman: snapshots only the paths Watchman reports |
| **vepo** | 2.9 ms | 2.8 ms–3.0 ms | 7 | 0.0 MB | reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths |

### diff: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 93.7 ms | 91.9 ms–103.1 ms | 7 | 0.0 MB | defaults: full scan, then diff of the edited files |
| git (tuned) | 49.8 ms | 49.0 ms–52.9 ms | 7 | 0.0 MB | Watchman via Git's fsmonitor hook: stats only the paths the monitor reports |
| **git (tuned, sparse: lib/)** | 36.9 ms | 36.2 ms–38.3 ms | 7 | 0.0 MB | cone-mode sparse checkout of lib/ only (not the whole tree) |
| jj | 267.7 ms | 260.2 ms–284.2 ms | 7 | 0.0 MB | defaults: snapshot, then diff of the edited files |
| jj (watchman) | 59.5 ms | 58.9 ms–61.7 ms | 7 | 0.0 MB | fsmonitor.backend = watchman |
| vepo | 37.4 ms | 37.0 ms–37.6 ms | 7 | 0.0 MB | the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store |

### diff: cold

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 79.0 ms | 72.8 ms–88.8 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| git (tuned) | 694.1 ms | 677.4 ms–702.2 ms | 7 | 0.0 MB | monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan |
| git (tuned, sparse: lib/) | 43.1 ms | 41.8 ms–44.2 ms | 7 | 0.0 MB | monitor restarted with no state; only the sparse cone is on disk |
| jj | 250.6 ms | 242.1 ms–253.8 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| jj (watchman) | 833.3 ms | 819.4 ms–841.5 ms | 7 | 0.0 MB | Watchman restarted with no state: full crawl and full snapshot |
| **vepo** | 3.0 ms | 2.8 ms–3.1 ms | 7 | 0.0 MB | no daemon or cache to start: the same work as the clean state |

### history: log of a directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 7.7 ms | 7.4 ms–7.8 ms | 7 | 0.0 MB | `git log -- lib`; 12,105 commits of history; defaults, no commit-graph |
| **git (tuned)** | 4.5 ms | 4.3 ms–4.8 ms | 7 | 0.0 MB | lib; commit-graph with changed-path Bloom filters |
| jj | 131.93 s | 130.46 s–132.91 s | 7 | 0.0 MB | `jj log -r ::@ lib`; no history simplification, so merges are listed differently from Git |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### history: log -1 of a file

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 7.6 ms | 7.5 ms–8.0 ms | 7 | 0.0 MB | `git log -1 -- lib/string.c`; 12,105 commits of history; defaults, no commit-graph |
| **git (tuned)** | 3.5 ms | 3.4 ms–3.5 ms | 7 | 0.0 MB | lib/string.c; commit-graph with changed-path Bloom filters |
| jj | 1.07 s | 1.05 s–1.09 s | 7 | 0.0 MB | `jj log -r ::@ -n 1 lib/string.c`; no history simplification, so merges are listed differently from Git |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### history: blame of a large file

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 56.3 ms | 55.2 ms–58.2 ms | 7 | 0.0 MB | `git blame kernel/sched/core.c`; 12,105 commits of history; defaults, no commit-graph |
| git (tuned) | 101.1 ms | 98.6 ms–110.9 ms | 7 | 0.0 MB | kernel/sched/core.c, 11,428 lines; commit-graph with changed-path Bloom filters |
| jj | 1.72 s | 1.70 s–1.75 s | 7 | 0.0 MB | `jj file annotate kernel/sched/core.c` |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### record: 10 edited files

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 199.8 ms | 197.4 ms–210.5 ms | 7 | 0.0 MB | write the files, `git add`, `git commit` |
| **git (tuned)** | 142.6 ms | 142.2 ms–153.4 ms | 7 | 0.0 MB | the same, with Watchman via Git's fsmonitor hook |
| jj | 682.2 ms | 657.9 ms–689.8 ms | 7 | 0.1 MB | write the files, `jj commit` (snapshot and commit; no staging step) |
| vepo | 152.9 ms | 146.8 ms–159.1 ms | 7 | 0.1 MB | `vepo edit --batch` records the 10 files in a Delta, `vepo land` commits it and updates the checkout |

### in a Slot, git status: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 181.3 ms | 168.0 ms–187.8 ms | 7 | 0.0 MB | default Git configuration |
| **git worktree** | 160.8 ms | 154.8 ms–168.8 ms | 7 | 0.0 MB | default Git configuration |
| vepo slot (git inside) | 216.4 ms | 212.6 ms–219.7 ms | 7 | 0.0 MB | `vepo slot create`, then the same Git commands inside the Slot directory |

### in a Slot, git status: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 175.6 ms | 166.3 ms–181.2 ms | 7 | 0.0 MB | default Git configuration |
| **git worktree** | 168.9 ms | 159.1 ms–171.1 ms | 7 | 0.0 MB | default Git configuration |
| vepo slot (git inside) | 223.7 ms | 221.6 ms–228.3 ms | 7 | 0.0 MB | files edited inside the Slot; its lease daemon is running |

### in a Slot, git diff: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 84.7 ms | 82.9 ms–88.4 ms | 7 | 0.0 MB | default Git configuration |
| git worktree | 72.2 ms | 70.1 ms–82.2 ms | 7 | 0.0 MB | default Git configuration |
| **vepo slot (git inside)** | 61.3 ms | 58.4 ms–68.0 ms | 7 | 0.0 MB | `vepo slot create`, then the same Git commands inside the Slot directory |

### in a Slot, git diff: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 100.6 ms | 94.8 ms–113.1 ms | 7 | 0.0 MB | default Git configuration |
| git worktree | 92.4 ms | 90.0 ms–101.9 ms | 7 | 0.0 MB | default Git configuration |
| **vepo slot (git inside)** | 85.7 ms | 79.9 ms–90.2 ms | 7 | 0.0 MB | files edited inside the Slot; its lease daemon is running |

## chromium

`https://github.com/chromium/chromium` at fixture HEAD `c4f8fb85b391` (pinned upstream commit not recorded) (525,234 tracked files). x86_64, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39. 5 timed iterations after 1 warmup, tools interleaved per iteration. Load average at start 0.6, 2.2, 2.3.

Tools: vepo `vepo 0.1.0`, git `git version 2.43.0`, jj `jj 0.48.0-7c41378fabc3603d72c4b77fc3ab77cc0aab1412`, watchman `4.9.0`, ripgrep `ripgrep 14.1.0`

vepo revision: not recorded. Tier: not recorded. Exploratory, not proof.


### status: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 1.47 s | 1.36 s–1.51 s | 5 | 0.0 MB | defaults: lstat of every tracked file, readdir of every directory |
| git (tuned) | 336.3 ms | 332.5 ms–339.5 ms | 5 | 0.0 MB | Watchman via Git's fsmonitor hook, untracked cache, index v4: asks the monitor what changed since the last command |
| git (tuned, sparse: base/) | 27.1 ms | 25.7 ms–27.3 ms | 5 | 0.0 MB | cone-mode sparse checkout of base/ only, sparse index, Watchman via Git's fsmonitor hook |
| jj | 2.16 s | 2.11 s–2.19 s | 5 | 0.0 MB | defaults: snapshots the working copy (stat of every tracked file) on every command; ignores 1 path(s) jj shows as modified in a clean checkout (Git end-of-line attributes) |
| **vepo** | 4.3 ms | 4.2 ms–4.5 ms | 5 | 0.0 MB | reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths |

### status: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 1.46 s | 1.43 s–1.52 s | 5 | 0.0 MB | defaults: full scan, then diff of the edited files |
| git (tuned) | 323.9 ms | 316.2 ms–343.3 ms | 5 | 0.0 MB | Watchman via Git's fsmonitor hook: stats only the paths the monitor reports |
| git (tuned, sparse: base/) | 28.3 ms | 26.2 ms–29.6 ms | 5 | 0.0 MB | cone-mode sparse checkout of base/ only (not the whole tree) |
| jj | 2.15 s | 2.11 s–2.19 s | 5 | 0.0 MB | defaults: snapshot, then diff of the edited files; ignores 1 path(s) jj shows as modified in a clean checkout (Git end-of-line attributes) |
| **vepo** | 4.9 ms | 4.7 ms–5.1 ms | 5 | 0.0 MB | the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store |

### status: cold

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 1.43 s | 1.42 s–1.52 s | 5 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| git (tuned) | 6.75 s | 6.54 s–7.08 s | 5 | 0.0 MB | monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan |
| git (tuned, sparse: base/) | 91.2 ms | 88.3 ms–93.5 ms | 5 | 0.0 MB | monitor restarted with no state; only the sparse cone is on disk |
| jj | 2.19 s | 2.15 s–2.24 s | 5 | 0.0 MB | no daemon or cache to start: the same work as the clean state; ignores 1 path(s) jj shows as modified in a clean checkout (Git end-of-line attributes) |
| **vepo** | 4.8 ms | 4.4 ms–5.2 ms | 5 | 0.0 MB | no daemon or cache to start: the same work as the clean state |

### diff: clean

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 523.0 ms | 515.5 ms–569.1 ms | 5 | 0.0 MB | defaults: lstat of every tracked file, readdir of every directory |
| git (tuned) | 114.3 ms | 106.8 ms–122.2 ms | 5 | 0.0 MB | Watchman via Git's fsmonitor hook, untracked cache, index v4: asks the monitor what changed since the last command |
| git (tuned, sparse: base/) | 23.1 ms | 22.3 ms–23.4 ms | 5 | 0.0 MB | cone-mode sparse checkout of base/ only, sparse index, Watchman via Git's fsmonitor hook |
| jj | 2.17 s | 2.16 s–2.17 s | 5 | 0.0 MB | defaults: snapshots the working copy (stat of every tracked file) on every command; ignores 1 path(s) jj shows as modified in a clean checkout (Git end-of-line attributes) |
| **vepo** | 3.0 ms | 2.7 ms–3.1 ms | 5 | 0.0 MB | reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths |

### diff: 100 edited

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 549.8 ms | 541.7 ms–590.7 ms | 5 | 0.0 MB | defaults: full scan, then diff of the edited files |
| git (tuned) | 122.8 ms | 118.8 ms–133.3 ms | 5 | 0.0 MB | Watchman via Git's fsmonitor hook: stats only the paths the monitor reports |
| git (tuned, sparse: base/) | 36.4 ms | 35.8 ms–37.8 ms | 5 | 0.0 MB | cone-mode sparse checkout of base/ only (not the whole tree) |
| jj | 2.13 s | 2.12 s–2.20 s | 5 | 0.0 MB | defaults: snapshot, then diff of the edited files; ignores 1 path(s) jj shows as modified in a clean checkout (Git end-of-line attributes) |
| **vepo** | 35.8 ms | 35.5 ms–38.1 ms | 5 | 0.0 MB | the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store |

### diff: cold

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 543.7 ms | 516.6 ms–554.9 ms | 5 | 0.0 MB | no daemon or cache to start: the same work as the clean state |
| git (tuned) | 6.16 s | 5.97 s–6.28 s | 5 | 0.0 MB | monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan |
| git (tuned, sparse: base/) | 81.0 ms | 76.5 ms–84.8 ms | 5 | 0.0 MB | monitor restarted with no state; only the sparse cone is on disk |
| jj | 2.13 s | 2.06 s–2.17 s | 5 | 0.0 MB | no daemon or cache to start: the same work as the clean state; ignores 1 path(s) jj shows as modified in a clean checkout (Git end-of-line attributes) |
| **vepo** | 2.9 ms | 2.8 ms–3.0 ms | 5 | 0.0 MB | no daemon or cache to start: the same work as the clean state |

### history: log of a directory

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 19.3 ms | 19.1 ms–19.4 ms | 5 | 0.0 MB | `git log -- base`; 1,000 commits of history; defaults, no commit-graph |
| **git (tuned)** | 5.1 ms | 5.1 ms–5.3 ms | 5 | 0.0 MB | base; commit-graph with changed-path Bloom filters |
| jj | 1.60 s | 1.58 s–1.63 s | 5 | 0.0 MB | `jj log -r ::@ base`; no history simplification, so merges are listed differently from Git |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### history: log -1 of a file

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 18.3 ms | 17.5 ms–19.6 ms | 5 | 0.0 MB | `git log -1 -- base/strings/string_util.cc`; 1,000 commits of history; defaults, no commit-graph |
| **git (tuned)** | 3.1 ms | 2.9 ms–3.4 ms | 5 | 0.0 MB | base/strings/string_util.cc; commit-graph with changed-path Bloom filters |
| jj | 1.63 s | 1.59 s–1.65 s | 5 | 0.0 MB | `jj log -r ::@ -n 1 base/strings/string_util.cc`; no history simplification, so merges are listed differently from Git |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### history: blame of a large file

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| **git (single checkout)** | 192.8 ms | 191.5 ms–196.8 ms | 5 | 0.0 MB | `git blame net/http/http_network_transaction_unittest.cc`; 1,000 commits of history; defaults, no commit-graph |
| git (tuned) | 262.7 ms | 245.7 ms–265.3 ms | 5 | 0.0 MB | net/http/http_network_transaction_unittest.cc, 31,442 lines; commit-graph with changed-path Bloom filters |
| jj | 2.10 s | 2.08 s–2.13 s | 5 | 0.0 MB | `jj file annotate net/http/http_network_transaction_unittest.cc` |
| vepo | n/a | | 0 | | not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path |

### record: 10 edited files

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| git (single checkout) | 1.42 s | 1.29 s–1.48 s | 5 | 0.0 MB | write the files, `git add`, `git commit` |
| **git (tuned)** | 571.5 ms | 563.8 ms–606.5 ms | 5 | 0.0 MB | the same, with Watchman via Git's fsmonitor hook |
| jj | 6.91 s | 6.61 s–7.20 s | 5 | 0.1 MB | write the files, `jj commit` (snapshot and commit; no staging step); commits only the edited paths, because jj shows 1 other path(s) as modified in a clean checkout |
| vepo | 3.02 s | 2.63 s–3.28 s | 5 | 0.1 MB | `vepo edit --batch` records the 10 files in a Delta, `vepo land` commits it and updates the checkout |

### everyday-slot

| Tool | Median | p25–p75 | n | Disk growth | Notes |
|---|---:|---:|---:|---:|---|
| (setup) | failed | | 0 | | /home/claude/vepo/target/release/vepo slot create everyday (cwd=/home/claude/bench-out/run-chromium/work/chromium/slot-vepo/chromium) rc=1 |
