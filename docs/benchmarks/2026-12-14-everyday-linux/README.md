# Everyday commands against tuned Git: Linux, 2026-12-14

First run of the `everyday` scenario group in [`scripts/git_workflow_bench.py`](../../../scripts/git_workflow_bench.py): the commands developers run all day (`status`, `diff`, `log -- path`, `blame`, `add` + `commit`), on vuejs/core, the Linux kernel and Chromium, against plain Git, the best-tuned Git this machine supports, jj and vepo.

> **Exploratory, not proof.** This run predates benchmark tiers and records no vepo binary (`meta.binary`), so `render_bench.py` renders it only with `--draft`. A proof run of the same scenarios is `--scenarios everyday --tier proof` (see [BENCHMARKS.md](../../BENCHMARKS.md#reproduce)).

| File | Contents |
|---|---|
| [`tables.md`](tables.md) | One table per fixture: operations down, tools across, medians |
| [`results.md`](results.md) | Every row with median, p25–p75, iteration count and what the tool does in that state |
| [`FOLLOWUP.md`](FOLLOWUP.md) | Follow-up investigation and corrections, 2026-12-15 |
| [`summary.md`](summary.md) | vepo against the fastest other tool in each row (the suite's usual summary) |
| `vue.json`, `linux.json`, `chromium.json` | Raw results, tool versions, `uptime` at start and end |

> **Corrected on 2026-12-15.** A follow-up investigation ([FOLLOWUP.md](FOLLOWUP.md)) found that the Chromium figure for recording work (3.02 s for vepo) was inflated by the order tools ran in. It also explains the Slot slowdown and the Slot timeout. Affected statements below are marked.

## Result in short

- **vepo does not scan a working tree, so its status and diff do not grow with the repository.** `vepo status` takes 4–5 ms on all three fixtures. On Chromium that compares with 1.47 s for plain Git, 336 ms for tuned Git and 27 ms for tuned Git in a sparse checkout. This is not like-for-like: see [What is not like-for-like](#what-is-not-like-for-like).
- **`vepo diff` of 100 edited files ties tuned Git in a sparse checkout** on the kernel (37.4 against 36.9 ms) and Chromium (35.8 against 36.4 ms), and beats tuned Git on the full tree (49.8 and 122.8 ms).
- **vepo loses on vuejs/core.** Every status and diff row is 1.3–1.7× slower than plain Git, and recording 10 files takes 26.6 ms against 9.8 ms.
- **vepo loses on recording work at scale.** `vepo edit` + `vepo land` on Chromium takes 3.02 s against 0.57 s for tuned Git and 1.42 s for plain Git. On the kernel it is 152.9 ms against 142.6 ms for tuned Git. **Corrected:** without jj running just before it, vepo takes 1.14 s on Chromium (1.9× slower than tuned Git, faster than plain Git), and in an equally tuned repository it is faster than Git (410 against 623 ms). See [FOLLOWUP.md](FOLLOWUP.md).
- **A Slot makes `git status` slower:** 1.2× on vue and 1.3× on the kernel. `git diff` in a Slot is not slower.
- **`vepo slot create` fails on Chromium** on this machine: it times out after 30 s waiting for the lease daemon, so the Slot rows for Chromium could not be measured.

## Machine

| | |
|---|---|
| CPU | Intel Xeon @ 2.30 GHz (as reported by `lscpu`), 2 vCPUs, 1 thread per core |
| Memory | 8 GB (8,216,140 kB) |
| Filesystem | ext4 on a virtio disk. No reflinks, so every working copy is a full copy |
| Virtualization | KVM guest (kernel 6.18.44, Firecracker-style build), inside a container |
| OS | Ubuntu 24.04.5 |
| Git | 2.43.0 (Ubuntu package) |
| File-system monitor | **Watchman 4.9.0 through Git's `fsmonitor-watchman` hook** (hook version 2, Perl 5.38.2). `git fsmonitor--daemon` answers "not supported on this platform" here |
| jj | 0.48.0 |
| vepo | 0.1.0, release build of `60c6bad` |
| Kernel setting changed | `fs.inotify.max_user_watches` raised from 63,943 to 1,048,576. Chromium has 47,482 directories and Watchman needs one watch per directory. The first attempt failed on the old limit while two Watchman servers were watching the tree (the hook problem below), so the raise may no longer be needed; that was not retested |

`uptime` at the start and end of each run is in each JSON file (`meta.machine.uptime_start`, `meta.uptime_end`). The 1-minute load average at the start was 0.48 (vue), 0.32 (kernel) and 0.55 (Chromium). Nothing else ran during the runs, but the runs were back to back, so the 5- and 15-minute averages at the start of the Chromium run (2.2, 2.3) still show the run before it. Timed commands start several minutes into each run, after the working copies are made.

This is a small shared VM. Absolute numbers will be lower on real hardware; the ratios between tools on the same fixture are the result.

## Tuned Git

`scalar register` would also register background maintenance with cron or systemd, so the suite applies the settings by hand:

```
feature.manyFiles=true   core.untrackedCache=true   index.version=4   index.threads=true
core.preloadIndex=true   core.commitGraph=true      commitGraph.readChangedPaths=true
core.multiPackIndex=true pack.useSparse=true        status.aheadBehind=false   gc.auto=0
core.fsmonitor=<Git's Watchman hook>   core.fsmonitorHookVersion=2
git commit-graph write --reachable --changed-paths
git update-index --index-version 4 --untracked-cache
```

- On macOS the same code sets `core.fsmonitor=true` and uses the builtin daemon. The choice is recorded in `meta.tuned_git.fsmonitor`.
- Each tuned working copy has its own private Watchman server, so the user's Watchman is untouched and one tool's restart cannot make another tool cold. The hook is Git's own sample, with its three `watchman` calls pointed at that server.
- `index.sparse` applies only with a sparse checkout, so it has its own row: **tuned, sparse**, a cone-mode checkout of one directory (`lib/` on the kernel, `base/` on Chromium) with a sparse index. All 100 edits are inside that directory, so this row sees the same changed paths as the others.
- Before every warm measurement the harness asks Watchman for a synchronized clock, which blocks until it has seen every change, then runs the tool's own status twice.

## Fixtures

| Fixture | Pinned commit | Tracked files | History used for `log` and `blame` |
|---|---|---:|---|
| [vuejs/core](https://github.com/vuejs/core) | `c38f697` | 705 | depth 2000: 2,612 commits |
| [torvalds/linux](https://github.com/torvalds/linux) | `c7e6e95` | 97,402 | depth 50: 12,105 commits |
| [chromium/chromium](https://github.com/chromium/chromium) | `c4f8fb8` | 525,234 | depth 1000: 1,000 commits |

- **Chromium is the real repository**, not a synthetic tree. It is larger than the "about 350K files" asked for, and larger than the 393K files in GitHub's 2022 measurement. A checkout is about 6 GB plus 1.4 GB of `.git`.
- **History is fetched as a fixed depth of the pinned commit**, so it is the same everywhere. Git ignores the commit-graph in a shallow repository, so the history scenario works on a copy whose commit objects are rewritten to drop parents beyond the boundary. Trees and blobs are untouched and the result is checked to have the same tree; commit ids in that copy differ from upstream.
- The kernel's history is kept at depth 50 because one `jj log <path>` over depth 120 (147,001 commits) took more than five minutes.

## What each tool does in each state

Three states: **clean**, **100 edited** (warm, after the edits) and **cold**. Cold means right after the tool's monitor daemon starts with no state. The operating system's file cache is warm in every state; a cold page cache was not measured.

| Tool | Clean | 100 edited | Cold |
|---|---|---|---|
| Git, defaults | `lstat` of every tracked file and `readdir` of every directory | The same scan, then the diff of the edited files | No daemon and no cache, so the same work as clean |
| Git, tuned | Asks Watchman what changed since the token in the index; no `lstat`. About 20 ms of this is the Perl hook and the Watchman query | Stats only the paths Watchman reports | Watchman restarted with no state: Watchman crawls the tree, the hook reports everything as changed, and Git scans the whole tree |
| Git, tuned, sparse | The same, with only one directory on disk and a sparse index | The same | The same, but the crawl covers only the sparse cone |
| jj | Snapshots the working copy on every command: a stat of every tracked file | The same, then the diff | No daemon, so the same work as clean |
| jj, Watchman | `fsmonitor.backend = "watchman"`: snapshots only what Watchman reports | The same | Watchman restarted: full crawl and full snapshot |
| vepo | `vepo status` lists Deltas and Slots from the Delta store. `vepo diff <delta>` reads an empty Delta. Neither looks at a working tree | The 100 edits are recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back | No daemon and no cache for these commands (checked with `strace`), so the same work as clean |

## What is not like-for-like

- **`vepo status` and `vepo diff` answer a different question.** Git and jj find out what changed in a directory. vepo already has the change as a Delta and prints it. `vepo status` does not list changed paths at all, only Deltas and their operation counts, so its check is weaker: the Delta is listed with or without operations. `vepo diff` is checked against the same 100 paths as the other tools.
- **Git inside a Slot is the like-for-like comparison** for scanning a directory, and there vepo is slower on `status` (below).
- **The sparse rows** have one directory on disk, not the whole tree.
- **History:** `vepo log` shows a Delta's own revisions, not the Git history of a path. Those rows are recorded as not applicable.
- **jj history:** `jj log` shows only recent work by default, so the rows use `jj log -r ::@ <path>`. jj does not simplify history, so around merges it lists a few commits `git log -- <path>` leaves out, and the reverse (on vue: 851 against 854). The two agree exactly on non-merge commits once Git runs with `--full-history --no-merges`, and that is what jj's result is checked against. `jj file annotate` is checked only for the number of lines.
- **jj on Chromium** shows one file (`third_party/mako/mako/test/templates/crlf.html`) as modified in a clean checkout, because it does not apply Git's end-of-line attributes. That path is left out of jj's comparison, and `jj commit` is given the 10 edited paths there.
- **Recording work:** Git's and jj's rows include writing the 10 files to disk. vepo receives the same contents through `vepo edit --batch`. `vepo land` also updates the checkout. Every tool must produce the same tree with the same parent, and does.
- **The jj Watchman row is missing on Chromium** to save a 7.5 GB working copy.
- **Run versions:** vue and the kernel were measured at `202aef3`, Chromium at `c2b986b`. The commit between them changes only how jj lanes are set up.

## Where vepo is slower than tuned Git

| Fixture | Operation | Tuned Git | vepo | |
|---|---|---:|---:|---|
| Chromium | Record 10 edited files | 571.5 ms | 3.02 s | 5.3× slower. `vepo land` is 3.00 s of it. **Corrected:** an ordering effect; 1.14 s without it ([FOLLOWUP.md](FOLLOWUP.md)) |
| Kernel | Record 10 edited files | 142.6 ms | 152.9 ms | 1.07× slower. `vepo land` is 146.4 ms |
| Kernel | `diff`, 100 edited, against tuned Git in a sparse checkout | 36.9 ms | 37.4 ms | Tie (tuned Git on the full tree: 49.8 ms) |
| Chromium | `git status` in a Slot | not measured | failed | `vepo slot create` times out |

On vue, tuned Git is itself 2–7× slower than plain Git on warm status and diff, because the hook and the Watchman query cost more than scanning 705 files. vepo beats tuned Git there in every row but loses to **plain** Git, which is the best baseline on a small repository:

| vue | Plain Git | vepo | |
|---|---:|---:|---|
| `status`, clean / 100 edited / cold | 3.3 / 3.4 / 3.5 ms | 4.4 / 4.8 / 4.6 ms | 1.3–1.4× slower |
| `diff`, clean / 100 edited / cold | 2.2 / 14.5 / 2.3 ms | 2.9 / 25.3 / 3.1 ms | 1.3–1.7× slower |
| Record 10 edited files | 9.8 ms | 26.6 ms | 2.7× slower |

## Git inside a Slot

| | Plain checkout | `git worktree` | vepo Slot |
|---|---:|---:|---:|
| vue: `git status`, clean | 3.4 ms | 3.5 ms | 4.3 ms |
| vue: `git status`, 100 edited | 3.5 ms | 3.5 ms | 4.2 ms |
| vue: `git diff`, 100 edited | 14.3 ms | 14.0 ms | 16.4 ms |
| Kernel: `git status`, clean | 181.3 ms | 160.8 ms | 216.4 ms |
| Kernel: `git status`, 100 edited | 175.6 ms | 168.9 ms | 223.7 ms |
| Kernel: `git diff`, clean | 84.7 ms | 72.2 ms | 61.3 ms |
| Kernel: `git diff`, 100 edited | 100.6 ms | 92.4 ms | 85.7 ms |

- **`git status` in a Slot is slower** than in a worktree: 1.2× on vue, 1.3× on the kernel. On vue, `git diff` of 100 edits is also 1.2× slower.
- **The Slot's lease daemon is the cause on vue.** With the daemon paused (`SIGSTOP`), `git status` in the Slot took 2.62 ms against 2.57 ms in the main checkout; with it running, 3.48 against 2.56 ms (medians of 60 runs, measured separately from the benchmark). The daemon uses almost no CPU. Git's trace shows the extra time in the untracked-file directory scan. I did not establish the mechanism, and did not repeat the test on the kernel. **Since found:** the daemon's inotify mask includes `IN_OPEN`, and `git status` opens every directory ([FOLLOWUP.md](FOLLOWUP.md)).
- **On Chromium, `vepo slot create` fails** with `timed out waiting for lease daemon`. The wait is a fixed 30 s in `crates/vepo-cli/src/lease.rs`. Four attempts in a row each failed after 30 s, with 3.6–4.5 GB of a roughly 6 GB tree copied each time, so retrying does not get further. **Since found:** the Slot needs about 51 s to copy; started another way, it works but is missing 868 tracked files ([FOLLOWUP.md](FOLLOWUP.md)).

## Other observations

- **Tuned Git's cold start is expensive.** The first status after the monitor starts takes 6.75 s on Chromium, 753 ms on the kernel and 181 ms on vue, against 336, 48 and 23 ms warm. On a 705-file repository the monitor never pays for itself.
- **Chromium `git status` against the published bar.** GitHub reported 17.6 s falling to 0.83 s with fsmonitor and the untracked cache on a 393K-file Chromium. Here, on 525K files with a warm file cache, plain Git takes 1.47 s and tuned Git 0.34 s. The plain number is not comparable with the published one (different hardware and cache state); the tuned one is the bar for anything that scans a directory.
- **Tuned Git is slower than plain Git at `blame`** on all three fixtures (76.8 against 55.4 ms, 101.1 against 56.3 ms, 262.7 against 192.8 ms). The cause was not investigated; the fsmonitor hook runs for `blame` too and would account for part of it.
- **Changed-path filters help `log`**: 19.3 to 5.1 ms on Chromium, 7.7 to 4.5 ms on the kernel. The histories here are short, so the absolute times are small.
- **jj's path history is slow on the kernel**: 131.9 s for `jj log -r ::@ lib` over 12,105 commits, against 7.7 ms for Git.

## Problems in the harness, found and fixed during this run

- **The cold rows for tuned Git were not cold at first.** The Watchman 4.9 CLI ignores `WATCHMAN_SOCK`, so Git's hook queried the default Watchman server, not the private one the harness restarts. A full vue and kernel run was discarded.
- **Whole-second timestamps.** After the harness rewrote files, plain Git's status took twice as long until the second passed: this is what Git does when it compares whole-second mtimes, where files written in the same second as the index are re-hashed by every command. The harness now waits out the second before settling, and the effect is gone.
- **The inotify limit**, above.

## Reproduce

```bash
cargo build --release -p vepo-cli
for spec in "vue 7" "linux 7" "chromium 5"; do set -- $spec
  python3 scripts/git_workflow_bench.py --vepo target/release/vepo --repos $1 \
      --scenarios everyday --iterations $2 --warmup 1 --out bench-results/$1
done
python3 scripts/render_bench.py bench-results/*/results.json \
    --pivot tables.md --full results.md --summary summary.md
```

These files predate benchmark tiers and record no vepo binary, so they are exploratory, not proof; the tables here are rendered from the committed raw files with `--draft`:

```bash
cd docs/benchmarks/2026-12-14-everyday-linux
python3 ../../../scripts/render_bench.py vue.json linux.json chromium.json --draft \
    --pivot tables.md --full results.md --summary summary.md
```

Needs `git`, `jj`, Python 3 and, where Git has no builtin fsmonitor daemon, `watchman` and `perl`. vue also needs `pnpm`. Chromium needs about 40 GB of free disk without reflinks. `--scenarios everyday` stands for `everyday-changed`, `everyday-history`, `everyday-record` and `everyday-slot`.
