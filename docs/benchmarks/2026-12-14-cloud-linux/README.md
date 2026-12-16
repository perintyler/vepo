# Cloud Linux run, 2026-12-14

vepo `d911353` (`main`), built with `cargo build --release`. Runs started 2026-12-15 00:13 UTC (2026-12-14 local). Nothing in vepo, the harness or the compared tools was changed.

## Machine

| | |
|---|---|
| CPU | Intel Xeon @ 2.30 GHz (model name not exposed further), **2 vCPUs**, 1 thread per core |
| Memory | 7.8 GB, no swap |
| Virtualization | Firecracker microVM on KVM. `systemd-detect-virt` prints `docker`; PID 1 is a Firecracker init and `/proc/1/cgroup` shows root cgroups |
| Kernel / OS | Linux 6.18.44, Ubuntu 24.04.5 |
| Filesystem | ext4 on `/dev/vda` for `$HOME`, the fixtures and the work directory; 61 GB free at the start |
| Reflinks | **No** (`cp --reflink=always` fails on ext4) |
| overlayfs | Works, as root and in a user namespace. `vepo doctor` reports `Backend: linux-overlay (ready=true)` |
| Loop devices, btrfs | Work (`btrfs-progs` 6.6.3). clove's golden images are btrfs on a loop device |
| Background load | Idle for the kernel and end-to-end runs (start load 0.05–0.06); the requests/vue run started at load 1.5 on 2 cores and the btrfs supplement at 2–3 (see caveats) |

Tools: git 2.43.0, jj 0.48.0 and Worktrunk 0.85.1 (both official static musl release binaries), clove 0.1.50 (npm), ripgrep 14.1.0, hyperfine 1.18.0, Node 22.23.5, Python 3.13.18. Mergiraf was not installed.

## Files

- `small/results.json`, `linux/results.json`: raw data for the two requested commands (requests + vue with 7 iterations; kernel with 5).
- `summary.md`, `results.md`: rendered by `scripts/render_bench.py`.
- `e2e/e2e.json`: eight-agent end-to-end run, 3 runs per workflow.
- `uptime.txt`: `uptime` before and after each run.
- `btrfs-supplement/`: an extra run, not one of the requested commands. See below.

## Read `summary.md` with care

These runs predate benchmark tiers and record no vepo binary, so they are exploratory, not proof, and `render_bench.py` renders them only with `--draft`; it also flags the requests/vue run's start load (1.5 on 2 cores). `summary.md` and `results.md` are rendered from the raw files with the current renderer, which picks only vepo variants that perform each operation (a cold Slot for "open", a cold index for the first query, a warm one for the repeat):

```bash
cd docs/benchmarks/2026-12-14-cloud-linux
python3 ../../../scripts/render_bench.py linux/results.json small/results.json --draft --summary summary.md --full results.md
```

## Where vepo loses (medians, ext4)

| Scenario | Repo | vepo | Fastest alternative | |
|---|---|---:|---:|---|
| Open 1 directory, cold Slot pool | linux | 3,950 ms | 378 ms sparse worktree (`lib/` only); 520 ms clove (whole tree) | 10.4× / 7.6× slower |
| Open 4 directories, cold Slot pool | linux | 15,749 ms | 801 ms sparse worktree; 2,275 ms clove | 19.7× / 6.9× slower |
| Open 4 directories, warm Slot pool | linux | 1,417 ms | 801 ms sparse worktree | 1.8× slower |
| Open 16 directories, cold Slot pool | vue | 1,454 ms | 1,173 ms clove (2 valid samples only) | 1.2× slower |
| Switch and test with `vepo run` | requests | 1,206 ms | 453 ms `git worktree`, already open | 2.7× slower |
| Edit and test with `vepo edit` + `run` | requests | 550 ms | 226 ms single checkout | 2.4× slower |
| Search, first query, literal | linux | 632 ms | 449 ms ripgrep | 1.4× slower |
| Search, first query, regex | linux | 623 ms | 440 ms ripgrep | 1.4× slower |
| Search, first query, literal | vue | 14.4 ms | 6.4 ms `git grep` | 2.3× slower |
| Search, first query, regex | vue | 12.5 ms | 8.8 ms ripgrep | 1.4× slower |
| Search, repeat query, regex | vue | 9.7 ms | 8.8 ms ripgrep | 1.1× slower |
| Search, first query, literal | requests | 5.8 ms | 4.2 ms `git grep` | 1.4× slower |
| Combine into a bare tree | linux | 5.9 ms | 3.2 ms `git merge-tree` | 1.8× slower |
| Combine into a bare tree | vue | 3.4 ms | 2.5 ms `git merge-tree` | 1.4× slower |
| Combine into a bare tree | requests | 3.6 ms | 2.9 ms `git merge-tree` | 1.2× slower |
| Land | requests | 8.9 ms | 8.2 ms `git switch` + `merge --ff-only` | 1.1× slower |
| Start a line and record one edit | requests | 8.7 ms | 8.1 ms single checkout | 1.1× slower |
| Switch and test in open Slots | vue | 4,063 ms | 3,863 ms `git worktree`, already open | 1.05× slower, inside the spread |

**Cold Slots are full copies on this filesystem.** Each cold kernel Slot grew disk use by 1,948 MB, the same as a full `git worktree`. Working overlayfs did not prevent that. The cold-Slot rows therefore measure vepo's plain-copy fallback.

## End to end, eight agents (ext4, medians of 3)

| Workflow | Total | Agents | Combine, test, land | Peak memory | Disk growth | Correct |
|---|---:|---:|---:|---:|---:|---:|
| vepo | 10.5 s | 6.4 s | 4.07 s | 1,533 MB | 101 MB | 3/3 |
| Worktrunk | 14.2 s | 10.0 s | 3.73 s | 1,297 MB | 3,395 MB | 3/3 |
| `git worktree` | 14.2 s | 10.2 s | 3.92 s | 2,386 MB | 229 MB | 3/3 |

vepo's combine-test-land step was the slowest of the three, and its peak memory was above Worktrunk's. Eight agents ran on two vCPUs.

## Failures

No vepo, Git, jj or Worktrunk case failed. All failures are clove rows, and none was fixed:

- **requests, open 1/4/16: clove `FAILED`, 0 samples.** The dependency smoke check cannot find `.venv/bin/python` in a clove clone. The harness links `.venv` into Git worktrees but gives clove no way to get the ignored `.venv`. This is a harness gap on any machine, so it was left alone.
- **vue, start+edit (3 of 7 samples), open 1 and open 4 (0 samples), open 16 (2 samples).** `clove rm --all --purge --force` intermittently exits 1 with `Directory not empty (os error 39)` and leaves state behind, so the next `clove new` fails with "clone `s0` already exists". The harness ignores the exit status of that teardown. Reproduced outside the harness: 1 failure in 8 create-smoke-remove cycles. On the btrfs volume the same cases passed 7 of 7 for open 1 and open 4, and failed again in open 16.

There were no harness changes.

## btrfs supplement

Because cold Slots turned out to be plain copies on ext4, the open-N scenarios (vue, kernel) and the end-to-end run were repeated with `--out` on a 45 GB btrfs image, loop-mounted from the same ext4 disk. Reflinks work there. Fixtures stayed on ext4.

| Open directories | git worktree | Sparse worktree | clove | Worktrunk | vepo cold Slot | vepo warm Slot |
|---|---:|---:|---:|---:|---:|---:|
| vue, 1 | 881 ms | — | 67.5 ms | 602 ms | **53.6 ms** | 24.5 ms |
| vue, 4 | 3.59 s | — | 296 ms | 2.49 s | **222 ms** | 107 ms |
| vue, 16 | 15.1 s | — | 1.08 s (1 sample, then failed) | 10.7 s | **0.90 s** | 0.41 s |
| linux, 1 | 6.85 s | **344 ms** | 716 ms | 7.18 s | 2.78 s (+149 MB) | 277 ms |
| linux, 4 | 28.2 s | **907 ms** | 2.12 s | 28.6 s | 10.8 s (+638 MB) | 1.34 s |

On the kernel, a cold Slot still loses to clove (3.9× and 5.1×) and to the sparse worktree (8.1× and 11.9×), and four warm Slots lose to the sparse worktree (1.5×). On vue, cold Slots beat clove by 1.2–1.3×.

End to end on btrfs: vepo 10.4 s, Worktrunk 14.4 s, `git worktree` 15.6 s, all 3/3 correct. Disk growth 141, 553 and 314 MB.

This supplement started 47 seconds after the ext4 end-to-end run finished, and its scenarios ran back to back, so load averages were 2–3 throughout (`btrfs-supplement/uptime.txt`). A loop-mounted image adds a filesystem layer. Treat it as indicative.

## What makes these numbers less trustworthy

- **Two vCPUs.** Parallel steps (eight agents, `pnpm install`, kernel checkouts, index builds) are CPU-bound here. Ratios will differ on a wider machine.
- **Shared cloud VM.** Steal time and neighbours are not visible from inside the guest.
- **Load at the start of the first run.** The requests + vue run began seconds after the cargo build ended (1-minute load average 1.45). The kernel and end-to-end runs began at 0.06 and 0.05.
- **No reflinks on the main filesystem.** Each tool's fixture copy, Worktrunk's `copy-ignored` and vepo's cold Slots are full copies. This penalizes Worktrunk's disk growth (424 MB per vue directory, 3.4 GB end to end) as well as vepo's cold kernel Slots.
- **Disk headroom.** Free space fell to about 31 GB during the kernel open-4 scenario.
- **clove coverage is partial** (see Failures), and its golden images live in `~/.clove` outside the work directory, so its disk growth on the btrfs volume reads 0.
- **jj and Worktrunk are musl release builds**, not the crates.io builds used in earlier runs. Mergiraf is absent.
- **Kernel cases have 5 iterations.** Cold kernel Slot timings spread widely (3.5–4.5 s for one, 15.5–18.5 s for four).
- Millisecond-scale differences under about 10% (start+edit, land on requests) are close to the spread between quartiles.
